"""Bit-accurate fixed-point NC-1000 Neurosynaptic Core simulator.

Implements the exact fixed-point equations specified in
docs/SYNAPSE-M1-Architecture-Spec.md:
- Q8.8 fixed-point signed saturating CUBA-LIF compartments
- Binary and graded spikes (8-bit payload)
- Circular axonal conduction delay ring (0..63 ticks)
- Optional adaptive threshold (spike-frequency adaptation)
- Event-driven 3-factor local plasticity (STDP / R-STDP / e-prop)
  with 12-bit LFSR stochastic rounding
- Hardware energy accounting (SynOps, compartment updates, plasticity ops)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


INT16_MIN = -32768
INT16_MAX = 32767
FIXED_ONE = 256  # Q8.8 unity scaling factor


def clip_int16(val: int) -> int:
    if val < INT16_MIN:
        return INT16_MIN
    if val > INT16_MAX:
        return INT16_MAX
    return val


def clip_int(val: int, lo: int, hi: int) -> int:
    if val < lo:
        return lo
    if val > hi:
        return hi
    return val


class LFSR12:
    """12-bit Galois LFSR matching RTL stochastic rounding hardware."""

    def __init__(self, seed: int = 0xACE) -> None:
        self.state = (seed & 0xFFF) or 0xACE

    def next_u12(self) -> int:
        lsb = self.state & 1
        self.state >>= 1
        if lsb:
            self.state ^= 0xB40  # primitive polynomial x^12 + x^11 + x^10 + x^4 + 1
        return self.state


@dataclass
class LearningConfig:
    """Microcoded 3-factor local plasticity parameters (fixed-point Q0.8)."""

    enabled: bool = False
    three_factor: bool = False  # False = 2-factor STDP, True = R-STDP / e-prop
    trace_decay_pre: int = 230  # lambda_x / 256 (~0.90)
    trace_decay_post: int = 230  # lambda_y / 256 (~0.90)
    elig_decay: int = 240  # lambda_e / 256 (~0.94)
    a_plus: int = 32  # LTP amplitude (Q8.8 scaled or raw trace increment)
    a_minus: int = 28  # LTD amplitude
    lr_shift: int = 5  # learning rate = 1 / (2 ** lr_shift)
    w_min: int = -128
    w_max: int = 127
    stochastic_rounding: bool = True


@dataclass
class CoreConfig:
    """Per-core architectural parameters (NC-1000 spec)."""

    num_neurons: int = 64  # Up to 8,192 in full ASIC core
    alpha_i: int = 205  # Synaptic current decay (205/256 ~= 0.80)
    alpha_v: int = 230  # Membrane voltage decay (230/256 ~= 0.90)
    v_thresh: int = 256  # Base firing threshold (1.0 in Q8.8)
    v_reset: int = 0  # Hard reset potential
    reset_by_subtraction: bool = True
    refractory_ticks: int = 2
    graded_spikes: bool = False
    adapt_enabled: bool = False
    alpha_a: int = 243  # Adaptive threshold decay (~0.95)
    adapt_increment: int = 32  # Threshold jump per spike
    delay_ring_size: int = 64
    learning: LearningConfig = field(default_factory=LearningConfig)
    lfsr_seed: int = 0xACE


@dataclass
class Synapse:
    """Compressed synaptic entry in core's 512 KB synaptic SRAM."""

    pre_axon: int
    post_neuron: int
    weight: int  # 8-bit signed [-128, 127]
    delay: int = 0  # Axonal delay in timesteps [0..63]
    eligibility: int = 0  # Fixed-point eligibility trace (signed int16)
    plastic: bool = True


@dataclass
class CoreEnergyStats:
    """Hardware energy and activity counters for one core."""

    synops: int = 0
    compartment_updates: int = 0
    spikes_emitted: int = 0
    plasticity_updates: int = 0
    active_ticks: int = 0
    idle_ticks: int = 0

    # 12 nm FinFET energy model (pJ) from SYNAPSE-M1 spec
    PJ_PER_SYNOP: float = 12.0
    PJ_PER_COMPARTMENT: float = 3.5
    PJ_PER_PLASTICITY: float = 18.0
    PJ_PER_SPIKE_ENCODE: float = 8.0

    @property
    def dynamic_energy_pj(self) -> float:
        return (
            self.synops * self.PJ_PER_SYNOP
            + self.compartment_updates * self.PJ_PER_COMPARTMENT
            + self.plasticity_updates * self.PJ_PER_PLASTICITY
            + self.spikes_emitted * self.PJ_PER_SPIKE_ENCODE
        )


class NeuroCore:
    """Single NC-1000 GALS Neurosynaptic Core."""

    MAX_COMPARTMENTS = 8192

    def __init__(
        self,
        core_x: int,
        core_y: int,
        config: Optional[CoreConfig] = None,
    ) -> None:
        self.core_x = core_x
        self.core_y = core_y
        self.cfg = config or CoreConfig()
        if not (1 <= self.cfg.num_neurons <= self.MAX_COMPARTMENTS):
            raise ValueError(f"num_neurons must be in 1..{self.MAX_COMPARTMENTS}")

        n = self.cfg.num_neurons
        self.i_syn: List[int] = [0] * n
        self.v_mem: List[int] = [0] * n
        self.i_bias: List[int] = [0] * n
        self.adapt: List[int] = [0] * n
        self.refrac: List[int] = [0] * n
        self.post_trace: List[int] = [0] * n

        # Delay ring: slot -> {neuron_id: accumulated_weighted_current}
        self._delay_ring: List[Dict[int, int]] = [
            {} for _ in range(self.cfg.delay_ring_size)
        ]

        # Compressed axon fan-out table: pre_axon -> list[Synapse]
        self.axon_synapses: Dict[int, List[Synapse]] = {}
        # Reverse index for post-triggered LTP: post_neuron -> list[Synapse]
        self._post_synapses: Dict[int, List[Synapse]] = {}
        # Pre-synaptic traces indexed by axon_id
        self.pre_trace: Dict[int, int] = {}

        # Outgoing routing table: local_neuron_id -> list[(dst_x, dst_y, dst_axon_id)]
        self.outgoing_routes: Dict[int, List[Tuple[int, int, int]]] = {}

        # Ingress spike queue for current epoch: list[(axon_id, payload)]
        self._ingress_fifo: List[Tuple[int, int]] = []
        self._pending_modulator: int = 0
        self._has_modulator: bool = False

        self.lfsr = LFSR12(self.cfg.lfsr_seed ^ ((core_x << 4) | core_y))
        self.stats = CoreEnergyStats()
        self.tick_index: int = 0

    def add_synapse(
        self,
        pre_axon: int,
        post_neuron: int,
        weight: int,
        delay: int = 0,
        plastic: bool = True,
    ) -> Synapse:
        if not (0 <= post_neuron < self.cfg.num_neurons):
            raise ValueError(f"post_neuron {post_neuron} out of range")
        if not (0 <= delay < self.cfg.delay_ring_size):
            raise ValueError(f"delay {delay} out of range 0..{self.cfg.delay_ring_size - 1}")
        w = clip_int(int(weight), self.cfg.learning.w_min, self.cfg.learning.w_max)
        syn = Synapse(
            pre_axon=pre_axon,
            post_neuron=post_neuron,
            weight=w,
            delay=delay,
            plastic=plastic,
        )
        self.axon_synapses.setdefault(pre_axon, []).append(syn)
        self._post_synapses.setdefault(post_neuron, []).append(syn)
        self.pre_trace.setdefault(pre_axon, 0)
        return syn

    def add_route(self, local_neuron: int, dst_x: int, dst_y: int, dst_axon: int) -> None:
        if not (0 <= local_neuron < self.cfg.num_neurons):
            raise ValueError(f"local_neuron {local_neuron} out of range")
        self.outgoing_routes.setdefault(local_neuron, []).append((dst_x, dst_y, dst_axon))

    def set_bias(self, neuron_id: int, bias_q8_8: int) -> None:
        self.i_bias[neuron_id] = clip_int16(int(bias_q8_8))

    def enqueue_spike(self, axon_id: int, payload: int = 1) -> None:
        self._ingress_fifo.append((axon_id, clip_int(int(payload), 1, 255)))

    def deliver_modulator(self, reward_q0: int) -> None:
        """Receive third-factor global/regional neuromodulator broadcast M[t]."""
        self._pending_modulator = clip_int(int(reward_q0), -128, 127)
        self._has_modulator = True

    def _apply_stochastic_delta(self, scaled_delta: int, shift: int) -> int:
        """Divide scaled_delta by (1 << shift) using LFSR stochastic rounding."""
        if shift <= 0:
            return scaled_delta
        sign = -1 if scaled_delta < 0 else 1
        mag = abs(scaled_delta)
        whole = mag >> shift
        rem = mag & ((1 << shift) - 1)
        if self.cfg.learning.stochastic_rounding and rem > 0:
            # Compare remainder against uniform LFSR threshold scaled to shift bits
            rnd = self.lfsr.next_u12() & ((1 << shift) - 1)
            if rnd < rem:
                whole += 1
        return sign * whole

    def _has_activity(self) -> bool:
        ring_slot = self.tick_index % self.cfg.delay_ring_size
        if self._ingress_fifo or self._delay_ring[ring_slot] or self._has_modulator:
            return True
        if any(b != 0 for b in self.i_bias):
            return True
        if any(v != 0 or i != 0 or r != 0 or a != 0 for v, i, r, a in zip(
            self.v_mem, self.i_syn, self.refrac, self.adapt
        )):
            return True
        if self.cfg.learning.enabled and (
            any(x != 0 for x in self.pre_trace.values())
            or any(y != 0 for y in self.post_trace)
        ):
            return True
        return False

    def step(self) -> List[Tuple[int, int]]:
        """Execute one discrete barrier-synchronized timestep.

        Returns list of (local_neuron_id, spike_payload) emitted this tick.
        """
        t = self.tick_index
        ring_len = self.cfg.delay_ring_size
        slot = t % ring_len
        lcfg = self.cfg.learning

        if not self._has_activity():
            self.stats.idle_ticks += 1
            self.tick_index += 1
            return []

        self.stats.active_ticks += 1

        # 1. Decay pre-synaptic & post-synaptic traces (if learning enabled)
        if lcfg.enabled:
            for ax in list(self.pre_trace.keys()):
                self.pre_trace[ax] = (self.pre_trace[ax] * lcfg.trace_decay_pre) >> 8
            for j in range(self.cfg.num_neurons):
                self.post_trace[j] = (self.post_trace[j] * lcfg.trace_decay_post) >> 8
                if lcfg.three_factor:
                    for syn in self._post_synapses.get(j, ()):
                        if syn.eligibility != 0:
                            syn.eligibility = (syn.eligibility * lcfg.elig_decay) >> 8

        # 2. Drain AER Ingress FIFO -> Synaptic SRAM fetch -> Delay Ring accumulation
        pre_spiked_axons: List[int] = []
        while self._ingress_fifo:
            axon_id, payload = self._ingress_fifo.pop(0)
            pre_spiked_axons.append(axon_id)
            if lcfg.enabled:
                self.pre_trace[axon_id] = clip_int16(self.pre_trace.get(axon_id, 0) + lcfg.a_plus)

            fanout = self.axon_synapses.get(axon_id)
            if not fanout:
                continue

            for syn in fanout:
                self.stats.synops += 1
                target_slot = (t + syn.delay) % ring_len
                # Weight is signed int8; scale by payload (graded or binary=1).
                # Note: weight of 1 with payload 1 contributes 4 in Q8.8 (1/64 threshold unit)
                # or direct integer weighted current; we use direct weight * payload for clarity
                # so threshold=256 requires sum(w*payload) >= 256.
                weighted_in = syn.weight * payload
                bucket = self._delay_ring[target_slot]
                bucket[syn.post_neuron] = bucket.get(syn.post_neuron, 0) + weighted_in

                # Pre-triggered LTD (post spiked recently -> negative STDP window)
                if lcfg.enabled and syn.plastic:
                    y_post = self.post_trace[syn.post_neuron]
                    if y_post > 0:
                        self.stats.plasticity_updates += 1
                        if lcfg.three_factor:
                            syn.eligibility = clip_int16(syn.eligibility - y_post)
                        else:
                            dw = self._apply_stochastic_delta(-y_post, lcfg.lr_shift)
                            syn.weight = clip_int(syn.weight + dw, lcfg.w_min, lcfg.w_max)

        # 3. Compartment State Sweep (CUBA-LIF + Adaptive Threshold)
        arrivals = self._delay_ring[slot]
        self._delay_ring[slot] = {}

        emitted: List[Tuple[int, int]] = []
        alpha_i = self.cfg.alpha_i
        alpha_v = self.cfg.alpha_v

        for j in range(self.cfg.num_neurons):
            self.stats.compartment_updates += 1
            inj = arrivals.get(j, 0)

            # Synaptic current decay + injection + bias
            # Using arithmetic floor-like shift toward zero for signed decay
            decayed_i = int((self.i_syn[j] * alpha_i) / 256)
            new_i = clip_int16(decayed_i + inj + self.i_bias[j])
            self.i_syn[j] = new_i

            # Adaptive threshold decay
            if self.cfg.adapt_enabled:
                self.adapt[j] = (self.adapt[j] * self.cfg.alpha_a) >> 8
            thresh = self.cfg.v_thresh + (self.adapt[j] if self.cfg.adapt_enabled else 0)

            # Refractory gating
            if self.refrac[j] > 0:
                self.v_mem[j] = self.cfg.v_reset
                self.refrac[j] -= 1
                continue

            # Membrane integration
            decayed_v = int((self.v_mem[j] * alpha_v) / 256)
            v_next = clip_int16(decayed_v + new_i)

            if v_next >= thresh:
                # Spike!
                if self.cfg.graded_spikes:
                    payload = clip_int(1 + ((v_next - thresh) >> 4), 1, 255)
                else:
                    payload = 1
                emitted.append((j, payload))
                self.stats.spikes_emitted += 1

                if self.cfg.reset_by_subtraction:
                    self.v_mem[j] = clip_int16(v_next - thresh)
                else:
                    self.v_mem[j] = self.cfg.v_reset
                self.refrac[j] = self.cfg.refractory_ticks

                if self.cfg.adapt_enabled:
                    self.adapt[j] = clip_int16(self.adapt[j] + self.cfg.adapt_increment)

                # Post-triggered LTP (pre spiked recently -> positive STDP window)
                if lcfg.enabled:
                    self.post_trace[j] = clip_int16(self.post_trace[j] + lcfg.a_minus)
                    for syn in self._post_synapses.get(j, ()):
                        if not syn.plastic:
                            continue
                        x_pre = self.pre_trace.get(syn.pre_axon, 0)
                        if x_pre > 0:
                            self.stats.plasticity_updates += 1
                            if lcfg.three_factor:
                                syn.eligibility = clip_int16(syn.eligibility + x_pre)
                            else:
                                dw = self._apply_stochastic_delta(x_pre, lcfg.lr_shift)
                                syn.weight = clip_int(syn.weight + dw, lcfg.w_min, lcfg.w_max)
            else:
                self.v_mem[j] = v_next

        # 4. Third-factor neuromodulator weight update (R-STDP / e-prop)
        if lcfg.enabled and lcfg.three_factor and self._has_modulator:
            m = self._pending_modulator
            if m != 0:
                for syn_list in self.axon_synapses.values():
                    for syn in syn_list:
                        if syn.plastic and syn.eligibility != 0:
                            self.stats.plasticity_updates += 1
                            # Scale M * e_ij
                            scaled = (m * syn.eligibility) >> 4
                            dw = self._apply_stochastic_delta(scaled, lcfg.lr_shift)
                            syn.weight = clip_int(syn.weight + dw, lcfg.w_min, lcfg.w_max)
            self._has_modulator = False
            self._pending_modulator = 0

        self.tick_index += 1
        return emitted
