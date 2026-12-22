// =============================================================================
// SYNAPSE-M1 / NC-1000 Neurosynaptic Core RTL (Synthesizable SystemVerilog)
// =============================================================================
// Implements:
//   - Q8.8 signed saturating CUBA-LIF neuron pipeline
//   - Binary & graded spike payload emission (32-bit AER NoC packet)
//   - Refractory counter gating & reset-by-subtraction
//   - Event-driven 3-factor local STDP/R-STDP weight updater with
//     12-bit Galois LFSR stochastic rounding
//   - Valid/Ready AER ingress and egress router interfaces
// =============================================================================

`timescale 1ns / 1ps

module neuro_core_lif #(
    parameter int unsigned CORE_X       = 0,
    parameter int unsigned CORE_Y       = 0,
    parameter int unsigned NUM_NEURONS  = 256,   // Scaled per-bank instance (full core: 8192)
    parameter int unsigned NEURON_BITS  = 8,
    parameter int unsigned DELAY_SLOTS  = 16
) (
    input  logic        clk,
    input  logic        rst_n,

    // Epoch barrier synchronization
    input  logic        tick_start,
    input  logic        epoch_bit,
    output logic        core_done,

    // Core configuration registers (Q8.8 fixed-point)
    input  logic [8:0]  cfg_alpha_i,         // Synaptic current decay [0..256]
    input  logic [8:0]  cfg_alpha_v,         // Membrane potential decay [0..256]
    input  logic signed [15:0] cfg_v_thresh, // Firing threshold
    input  logic signed [15:0] cfg_v_reset,  // Hard reset level
    input  logic        cfg_reset_sub,       // 1 = reset-by-subtraction, 0 = hard reset
    input  logic        cfg_graded_mode,     // 1 = graded 8b spike payload, 0 = binary
    input  logic [3:0]  cfg_refrac_ticks,

    // On-chip 3-factor plasticity configuration
    input  logic        cfg_learn_en,
    input  logic        cfg_three_factor,
    input  logic [7:0]  cfg_trace_decay,
    input  logic [3:0]  cfg_lr_shift,
    input  logic signed [7:0]  mod_reward,   // Global neuromodulator M[t] from VC1
    input  logic        mod_valid,

    // AER Ingress Interface (from local 5-port 2D Mesh Router)
    input  logic        aer_in_valid,
    output logic        aer_in_ready,
    input  logic [31:0] aer_in_flit,

    // AER Egress Interface (to local 5-port 2D Mesh Router)
    output logic        aer_out_valid,
    input  logic        aer_out_ready,
    output logic [31:0] aer_out_flit,

    // Telemetry counters
    output logic [31:0] cnt_synops,
    output logic [31:0] cnt_spikes
);

    // -------------------------------------------------------------------------
    // State SRAM Arrays (Synthesized to 12nm single/dual-port 6T SRAM macros)
    // -------------------------------------------------------------------------
    logic signed [15:0] v_mem_sram   [0:NUM_NEURONS-1];
    logic signed [15:0] i_syn_sram   [0:NUM_NEURONS-1];
    logic signed [15:0] i_inj_buf    [0:NUM_NEURONS-1];
    logic        [3:0]  refrac_sram  [0:NUM_NEURONS-1];
    logic        [7:0]  post_tr_sram [0:NUM_NEURONS-1];

    // Simplified direct-mapped synaptic weight & eligibility SRAM (1:1 axon->neuron demo bank)
    logic signed [7:0]  weight_sram  [0:NUM_NEURONS-1];
    logic signed [15:0] elig_sram    [0:NUM_NEURONS-1];
    logic        [7:0]  pre_tr_sram  [0:NUM_NEURONS-1];

    // Outgoing route table (dst_x, dst_y, dst_axon)
    logic [3:0]  route_dst_x    [0:NUM_NEURONS-1];
    logic [2:0]  route_dst_y    [0:NUM_NEURONS-1];
    logic [12:0] route_dst_axon [0:NUM_NEURONS-1];

    // -------------------------------------------------------------------------
    // 12-bit Galois LFSR for Stochastic Rounding (matches simulator LFSR12)
    // -------------------------------------------------------------------------
    logic [11:0] lfsr_q;
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            lfsr_q <= 12'hACE ^ {CORE_X[3:0], CORE_Y[2:0], 5'b10101};
        end else begin
            lfsr_q <= {1'b0, lfsr_q[11:1]} ^ (lfsr_q[0] ? 12'hB40 : 12'h000);
        end
    end

    // -------------------------------------------------------------------------
    // Saturating Fixed-Point Helpers
    // -------------------------------------------------------------------------
    function automatic logic signed [15:0] sat16(input logic signed [23:0] x);
        if (x > 24'sd32767)       return 16'sd32767;
        else if (x < -24'sd32768) return -16'sd32768;
        else                      return x[15:0];
    endfunction

    function automatic logic signed [7:0] sat8(input logic signed [15:0] x);
        if (x > 16'sd127)        return 8'sd127;
        else if (x < -16'sd128)  return -8'sd128;
        else                     return x[7:0];
    endfunction

    function automatic logic signed [7:0] stoch_round_delta(
        input logic signed [15:0] scaled_delta,
        input logic [3:0]         shift,
        input logic [11:0]        rnd_bits
    );
        logic [15:0] mag, whole, rem, mask;
        logic        neg;
        neg   = scaled_delta[15];
        mag   = neg ? (~scaled_delta + 16'd1) : scaled_delta;
        whole = mag >> shift;
        mask  = (16'd1 << shift) - 16'd1;
        rem   = mag & mask;
        if ((shift != 4'd0) && ({4'd0, rnd_bits} & mask) < rem) begin
            whole = whole + 16'd1;
        end
        return neg ? sat8(-$signed(whole)) : sat8($signed(whole));
    endfunction

    // -------------------------------------------------------------------------
    // Core FSM: IDLE -> INGRESS_DRAIN -> COMPARTMENT_SWEEP -> DONE
    // -------------------------------------------------------------------------
    typedef enum logic [1:0] {
        ST_IDLE    = 2'd0,
        ST_INGRESS = 2'd1,
        ST_SWEEP   = 2'd2,
        ST_DONE    = 2'd3
    } state_t;

    state_t state_q;
    logic [NEURON_BITS-1:0] sweep_idx_q;
    logic signed [7:0]      latched_mod_q;
    logic                   latched_mod_valid_q;

    // Unpack incoming 32-bit AER flit
    wire [1:0]  in_vc      = aer_in_flit[31:30];
    wire [12:0] in_axon    = aer_in_flit[21:9];
    wire [7:0]  in_payload = aer_in_flit[8:1];

    assign aer_in_ready = (state_q == ST_INGRESS);
    assign core_done    = (state_q == ST_DONE);

    // Combinational neuron update datapath for sweep_idx_q
    logic signed [23:0] i_decayed, i_next_wide;
    logic signed [15:0] i_next;
    logic signed [23:0] v_decayed, v_cand_wide;
    logic signed [15:0] v_cand, v_next;
    logic               will_spike;
    logic        [7:0]  spike_payload;

    always_comb begin
        i_decayed   = ($signed(i_syn_sram[sweep_idx_q]) * $signed({1'b0, cfg_alpha_i})) >>> 8;
        i_next_wide = i_decayed + $signed(i_inj_buf[sweep_idx_q]);
        i_next      = sat16(i_next_wide);

        v_decayed   = ($signed(v_mem_sram[sweep_idx_q]) * $signed({1'b0, cfg_alpha_v})) >>> 8;
        v_cand_wide = v_decayed + i_next;
        v_cand      = sat16(v_cand_wide);

        will_spike = (refrac_sram[sweep_idx_q] == 4'd0) && (v_cand >= cfg_v_thresh);
        if (refrac_sram[sweep_idx_q] != 4'd0) begin
            v_next = cfg_v_reset;
        end else if (will_spike) begin
            v_next = cfg_reset_sub ? sat16(v_cand - cfg_v_thresh) : cfg_v_reset;
        end else begin
            v_next = v_cand;
        end

        if (cfg_graded_mode) begin
            logic [15:0] excess;
            excess = (v_cand - cfg_v_thresh) >> 4;
            spike_payload = (excess >= 16'd254) ? 8'd255 : (excess[7:0] + 8'd1);
        end else begin
            spike_payload = 8'd1;
        end
    end

    // -------------------------------------------------------------------------
    // Sequential Pipeline & Plasticity Control
    // -------------------------------------------------------------------------
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_q             <= ST_IDLE;
            sweep_idx_q         <= '0;
            aer_out_valid       <= 1'b0;
            aer_out_flit        <= 32'd0;
            cnt_synops          <= 32'd0;
            cnt_spikes          <= 32'd0;
            latched_mod_q       <= 8'sd0;
            latched_mod_valid_q <= 1'b0;
        end else begin
            // Clear egress valid once router accepts packet
            if (aer_out_valid && aer_out_ready) begin
                aer_out_valid <= 1'b0;
            end

            // Latch third-factor reward broadcast when present
            if (mod_valid) begin
                latched_mod_q       <= mod_reward;
                latched_mod_valid_q <= 1'b1;
            end

            case (state_q)
                ST_IDLE: begin
                    if (tick_start) begin
                        state_q <= ST_INGRESS;
                    end
                end

                ST_INGRESS: begin
                    if (aer_in_valid) begin
                        if (in_vc == 2'b00) begin
                            // Spike packet -> accumulate weighted current & pre-trace LTD
                            logic [NEURON_BITS-1:0] idx;
                            logic signed [15:0]     w_prod;
                            idx    = in_axon[NEURON_BITS-1:0];
                            w_prod = $signed(weight_sram[idx]) * $signed({1'b0, in_payload});
                            i_inj_buf[idx] <= sat16($signed(i_inj_buf[idx]) + w_prod);
                            cnt_synops     <= cnt_synops + 32'd1;

                            if (cfg_learn_en) begin
                                pre_tr_sram[idx] <= (pre_tr_sram[idx] > 8'd223) ? 8'd255
                                                                                : (pre_tr_sram[idx] + 8'd32);
                                if (post_tr_sram[idx] != 8'd0) begin
                                    if (cfg_three_factor) begin
                                        elig_sram[idx] <= sat16(elig_sram[idx] - $signed({8'd0, post_tr_sram[idx]}));
                                    end else begin
                                        logic signed [7:0] dw_ltd;
                                        dw_ltd = stoch_round_delta(-$signed({8'd0, post_tr_sram[idx]}), cfg_lr_shift, lfsr_q);
                                        weight_sram[idx] <= sat8($signed(weight_sram[idx]) + dw_ltd);
                                    end
                                end
                            end
                        end
                    end else begin
                        // Ingress FIFO drained -> start compartment sweep
                        sweep_idx_q <= '0;
                        state_q     <= ST_SWEEP;
                    end
                end

                ST_SWEEP: begin
                    // Pause sweep if egress router applies backpressure
                    if (!aer_out_valid || aer_out_ready) begin
                        i_syn_sram[sweep_idx_q] <= i_next;
                        v_mem_sram[sweep_idx_q] <= v_next;
                        i_inj_buf[sweep_idx_q]  <= 16'sd0;

                        if (refrac_sram[sweep_idx_q] != 4'd0) begin
                            refrac_sram[sweep_idx_q] <= refrac_sram[sweep_idx_q] - 4'd1;
                        end else if (will_spike) begin
                            refrac_sram[sweep_idx_q] <= cfg_refrac_ticks;
                            cnt_spikes               <= cnt_spikes + 32'd1;

                            // Emit 32-bit AER packet tagged with next epoch parity
                            aer_out_valid <= 1'b1;
                            aer_out_flit  <= {
                                2'b00,                        // VC0: Spike
                                1'b0,                         // Unicast
                                route_dst_x[sweep_idx_q],     // dst_x[3:0]
                                route_dst_y[sweep_idx_q],     // dst_y[2:0]
                                route_dst_axon[sweep_idx_q],  // axon_id[12:0]
                                spike_payload,                // payload[7:0]
                                ~epoch_bit                    // next epoch parity
                            };
                        end

                        // Decay traces & apply post-triggered LTP / 3-factor reward update
                        if (cfg_learn_en) begin
                            logic [7:0] tr_pre_dec, tr_post_dec;
                            tr_pre_dec  = (pre_tr_sram[sweep_idx_q] * cfg_trace_decay) >> 8;
                            tr_post_dec = (post_tr_sram[sweep_idx_q] * cfg_trace_decay) >> 8;
                            pre_tr_sram[sweep_idx_q]  <= tr_pre_dec;
                            post_tr_sram[sweep_idx_q] <= will_spike
                                ? ((tr_post_dec > 8'd227) ? 8'd255 : (tr_post_dec + 8'd28))
                                : tr_post_dec;

                            if (will_spike && (tr_pre_dec != 8'd0)) begin
                                if (cfg_three_factor) begin
                                    elig_sram[sweep_idx_q] <= sat16(elig_sram[sweep_idx_q] + $signed({8'd0, tr_pre_dec}));
                                end else begin
                                    logic signed [7:0] dw_ltp;
                                    dw_ltp = stoch_round_delta($signed({8'd0, tr_pre_dec}), cfg_lr_shift, lfsr_q);
                                    weight_sram[sweep_idx_q] <= sat8($signed(weight_sram[sweep_idx_q]) + dw_ltp);
                                end
                            end else if (cfg_three_factor && latched_mod_valid_q && (elig_sram[sweep_idx_q] != 16'sd0)) begin
                                logic signed [23:0] mod_prod;
                                logic signed [7:0]  dw_mod;
                                mod_prod = ($signed(latched_mod_q) * elig_sram[sweep_idx_q]) >>> 4;
                                dw_mod   = stoch_round_delta(sat16(mod_prod), cfg_lr_shift, lfsr_q);
                                weight_sram[sweep_idx_q] <= sat8($signed(weight_sram[sweep_idx_q]) + dw_mod);
                                elig_sram[sweep_idx_q]   <= (elig_sram[sweep_idx_q] * 16'sd240) >>> 8;
                            end
                        end

                        if (sweep_idx_q == NUM_NEURONS - 1) begin
                            latched_mod_valid_q <= 1'b0;
                            state_q             <= ST_DONE;
                        end else begin
                            sweep_idx_q <= sweep_idx_q + 1'b1;
                        end
                    end
                end

                ST_DONE: begin
                    if (!tick_start) begin
                        state_q <= ST_IDLE;
                    end
                end

                default: state_q <= ST_IDLE;
            endcase
        end
    end

endmodule
