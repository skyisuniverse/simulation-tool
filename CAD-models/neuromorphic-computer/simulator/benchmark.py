"""SYNAPSE-M1 / NC-1000 Neuromorphic Benchmark Suite.

Runs three realistic edge robotics & online learning workloads on the
bit-accurate NC-1000 simulator and prints hardware telemetry:
  1. Unsupervised STDP spatio-temporal pattern selectivity
  2. 3-Factor R-STDP closed-loop robotics reflex association
  3. 16-Core 2D AER Mesh multi-layer DVS event-processing pipeline
"""

from __future__ import annotations

import random

from simulator import CoreConfig, LearningConfig, NC1000Chip


def run_stdp_pattern_benchmark() -> dict:
    """Unsupervised STDP: neuron learns to prefer correlated pattern axons over noise."""
    rng = random.Random(42)
    chip = NC1000Chip(dt_ms=1.0)
    core = chip.allocate_core(
        0,
        0,
        CoreConfig(
            num_neurons=1,
            alpha_i=180,
            alpha_v=220,
            v_thresh=256,
            refractory_ticks=2,
            learning=LearningConfig(
                enabled=True,
                three_factor=False,
                trace_decay_pre=230,
                trace_decay_post=230,
                a_plus=40,
                a_minus=24,
                lr_shift=4,
            ),
        ),
    )

    # 8 pattern axons + 8 uncorrelated background noise axons
    pattern_syns = [core.add_synapse(i, 0, weight=42, delay=0, plastic=True) for i in range(8)]
    noise_syns = [core.add_synapse(8 + i, 0, weight=42, delay=0, plastic=True) for i in range(8)]

    for t in range(300):
        # Every 15 ticks, inject synchronized pattern on axons 0..7
        if t % 15 == 5:
            for i in range(8):
                chip.inject_external_spike(0, 0, axon_id=i, payload=1)
        # Random sparse noise on axons 8..15
        for i in range(8):
            if rng.random() < 0.05:
                chip.inject_external_spike(0, 0, axon_id=8 + i, payload=1)
        chip.step()

    mean_pat = sum(s.weight for s in pattern_syns) / len(pattern_syns)
    mean_noise = sum(s.weight for s in noise_syns) / len(noise_syns)
    rep = chip.report()
    return {
        "mean_pattern_weight": round(mean_pat, 2),
        "mean_noise_weight": round(mean_noise, 2),
        "weight_separation": round(mean_pat - mean_noise, 2),
        "spikes": rep.total_spikes,
        "synops": rep.total_synops,
        "energy_nj": round(rep.total_dynamic_energy_nj, 3),
    }


def run_rstdp_robotics_reflex() -> dict:
    """3-Factor R-STDP: DVS obstacle left/right -> steer right/left via closed-loop reward."""
    rng = random.Random(17)
    chip = NC1000Chip(dt_ms=1.0)
    motor_core = chip.allocate_core(
        2,
        1,
        CoreConfig(
            num_neurons=2,  # neuron 0 = steer_left, neuron 1 = steer_right
            alpha_i=160,
            alpha_v=230,
            v_thresh=320,
            refractory_ticks=4,
            learning=LearningConfig(
                enabled=True,
                three_factor=True,
                trace_decay_pre=230,
                trace_decay_post=230,
                elig_decay=230,
                a_plus=48,
                a_minus=48,
                lr_shift=4,
                w_min=10,
                w_max=127,
            ),
        ),
    )

    # Axon 0 = obstacle_on_left -> should drive neuron 1 (steer_right)
    # Axon 1 = obstacle_on_right -> should drive neuron 0 (steer_left)
    w_l2l = motor_core.add_synapse(0, 0, weight=55)
    w_l2r = motor_core.add_synapse(0, 1, weight=55)
    w_r2l = motor_core.add_synapse(1, 0, weight=55)
    w_r2r = motor_core.add_synapse(1, 1, weight=55)

    # Lateral winner-take-all inhibition via local recurrence (axons 2, 3)
    motor_core.add_route(0, 2, 1, 2)
    motor_core.add_route(1, 2, 1, 3)
    motor_core.add_synapse(2, 1, weight=-120, delay=0, plastic=False)
    motor_core.add_synapse(3, 0, weight=-120, delay=0, plastic=False)

    correct_last_20 = 0
    total_episodes = 80
    for episode in range(total_episodes):
        obs_left = (episode % 2) == 0
        axon = 0 if obs_left else 1
        target_motor = 1 if obs_left else 0

        # Clear transient trial state
        motor_core.v_mem = [0, 0]
        motor_core.i_syn = [0, 0]
        motor_core.refrac = [0, 0]
        motor_core.post_trace = [0, 0]
        motor_core.pre_trace[0] = 0
        motor_core.pre_trace[1] = 0
        chip._next_epoch_packets.clear()
        for s in (w_l2l, w_l2r, w_r2l, w_r2r):
            s.eligibility = 0

        chosen = None
        # Single-channel exploration noise guarantees strict winner-take-all separation
        exp_bias = [0, 0]
        if episode < 40:
            exp_bias[rng.choice((0, 1))] = 45
        else:
            exp_bias[rng.choice((0, 1))] = 8
        for _ in range(12):
            chip.inject_external_spike(2, 1, axon_id=axon, payload=1)
            motor_core.i_syn[0] += exp_bias[0]
            motor_core.i_syn[1] += exp_bias[1]
            spikes = chip.step()
            if spikes:
                if len(spikes) == 1:
                    chosen = spikes[0][2]
                break

        # Closed-loop dopamine/reward broadcast over NoC VC1
        if chosen is not None:
            reward = 48 if chosen == target_motor else -48
            if episode >= total_episodes - 20 and chosen == target_motor:
                correct_last_20 += 1
            chip.broadcast_reward(reward)
            chip.step()

    rep = chip.report()
    return {
        "w_left_to_steer_right (correct)": w_l2r.weight,
        "w_left_to_steer_left (wrong)": w_l2l.weight,
        "w_right_to_steer_left (correct)": w_r2l.weight,
        "w_right_to_steer_right (wrong)": w_r2r.weight,
        "final_20_trial_accuracy_pct": round(100.0 * correct_last_20 / 20.0, 1),
        "noc_packets": rep.noc_packets,
        "energy_nj": round(rep.total_dynamic_energy_nj, 3),
    }


def run_multicore_mesh_benchmark() -> dict:
    """16-Core (4x4 tile) hierarchical DVS event pipeline across the 16x8 AER mesh."""
    rng = random.Random(7)
    chip = NC1000Chip(width=16, height=8, dt_ms=1.0)

    # Allocate a 4x4 tile of cores (16 cores x 64 neurons = 1,024 neurons)
    for x in range(4):
        for y in range(4):
            core = chip.allocate_core(
                x,
                y,
                CoreConfig(
                    num_neurons=64,
                    alpha_i=200,
                    alpha_v=228,
                    v_thresh=256,
                    graded_spikes=True,
                    adapt_enabled=True,
                    adapt_increment=18,
                ),
            )
            # Connect local axons to sparse local fan-out
            for ax in range(64):
                for _ in range(6):
                    dst_n = rng.randrange(64)
                    w = rng.randint(25, 95)
                    d = rng.randint(0, 3)
                    core.add_synapse(ax, dst_n, weight=w, delay=d, plastic=False)

            # Route feedforward spikes East (x+1) and diagonal South-East across mesh
            if x < 3:
                for n in range(64):
                    core.add_route(n, x + 1, y, n)
                    if y < 3 and n % 4 == 0:
                        core.add_route(n, x + 1, y + 1, (n + 7) % 64)

    # Stream synthetic DVS camera spikes into West edge cores (x=0, y=0..3) for 200 ms
    for t in range(200):
        for y in range(4):
            for ax in range(0, 64, 4):
                if rng.random() < 0.12:
                    chip.inject_external_spike(0, y, axon_id=ax, payload=rng.randint(1, 3))
        chip.step(record_spikes=False)

    rep = chip.report()
    return {
        "allocated_cores": rep.allocated_cores,
        "total_neurons": rep.total_neurons,
        "ticks_ms": rep.ticks,
        "total_spikes": rep.total_spikes,
        "total_synops": rep.total_synops,
        "noc_packets": rep.noc_packets,
        "noc_avg_hops": round(rep.noc_avg_hops, 2),
        "dynamic_energy_uj": round(rep.total_dynamic_energy_nj / 1000.0, 3),
        "pj_per_synop": round(rep.pj_per_synop, 2),
        "mean_firing_rate_hz": round(rep.mean_firing_rate_hz, 2),
        "est_dynamic_power_mw": round(rep.estimated_dynamic_power_mw, 3),
    }


def main() -> None:
    print("=== SYNAPSE-M1 / NC-1000 Functional Hardware Benchmarks ===")
    for name, fn in [
        ("1. Unsupervised STDP Pattern Selectivity", run_stdp_pattern_benchmark),
        ("2. 3-Factor R-STDP Robotics Reflex", run_rstdp_robotics_reflex),
        ("3. 16-Core 2D AER Mesh DVS Pipeline", run_multicore_mesh_benchmark),
    ]:
        print(f"\n[{name}]")
        for k, v in fn().items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
