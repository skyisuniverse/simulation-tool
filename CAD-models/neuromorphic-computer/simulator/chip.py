"""NC-1000 Multi-Core Neuromorphic Chip orchestrator.

Coordinates allocated NeuroCores across the 16x8 2D AER Mesh NoC using
barrier-synchronized discrete epochs (with alternating epoch_bit) and
computes full chip-level energy, power, latency, and firing-rate metrics.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .core import CoreConfig, NeuroCore
from .noc import AERPacket, MeshNoC, VirtualChannel


@dataclass
class SimulationReport:
    """Aggregated hardware metrics over a simulation run."""

    ticks: int
    dt_ms: float
    allocated_cores: int
    total_neurons: int
    total_synops: int
    total_spikes: int
    total_plasticity_ops: int
    noc_packets: int
    noc_total_hops: int
    noc_avg_hops: float
    core_dynamic_energy_nj: float
    noc_energy_nj: float
    total_dynamic_energy_nj: float
    estimated_dynamic_power_mw: float
    estimated_total_chip_power_mw: float
    pj_per_synop: float
    mean_firing_rate_hz: float
    spike_log: List[Tuple[int, int, int, int, int]] = field(default_factory=list)


class NC1000Chip:
    """Multi-core NC-1000 digital event-driven neuromorphic processor."""

    STATIC_LEAKAGE_MW = 180.0  # 12 nm FinFET full-chip static leakage @ 60C
    RV32_AND_PERIPH_MW = 140.0  # 2x RV32IMC + PLL + QSPI standby/active baseline

    def __init__(self, width: int = 16, height: int = 8, dt_ms: float = 1.0) -> None:
        self.noc = MeshNoC(width=width, height=height)
        self.dt_ms = dt_ms
        self.cores: Dict[Tuple[int, int], NeuroCore] = {}
        self.tick: int = 0
        self.epoch_bit: int = 0
        # Next-epoch delivered packets buffered per barrier epoch
        self._next_epoch_packets: List[Tuple[Tuple[int, int], AERPacket]] = []
        self.spike_history: List[Tuple[int, int, int, int, int]] = []  # (t, cx, cy, nid, payload)

    def allocate_core(
        self, x: int, y: int, config: Optional[CoreConfig] = None
    ) -> NeuroCore:
        if not (0 <= x < self.noc.width and 0 <= y < self.noc.height):
            raise ValueError(f"Core coordinates ({x}, {y}) out of mesh bounds")
        if (x, y) in self.cores:
            raise ValueError(f"Core ({x}, {y}) already allocated")
        core = NeuroCore(x, y, config=config)
        self.cores[(x, y)] = core
        return core

    def inject_external_spike(
        self, dst_x: int, dst_y: int, axon_id: int, payload: int = 1, src: Tuple[int, int] = (0, 0)
    ) -> None:
        """Inject a sensor/host spike packet (e.g., from DVS edge router) into current epoch."""
        if (dst_x, dst_y) not in self.cores:
            raise KeyError(f"Target core ({dst_x}, {dst_y}) is not allocated")
        pkt = AERPacket(
            dst_x=dst_x,
            dst_y=dst_y,
            axon_id=axon_id,
            payload=payload,
            vc_type=VirtualChannel.SPIKE,
            epoch_bit=self.epoch_bit,
        )
        self.noc.route_packet(src, pkt)
        self.cores[(dst_x, dst_y)].enqueue_spike(axon_id, payload)

    def broadcast_reward(self, reward: int, src: Tuple[int, int] = (0, 0)) -> None:
        """Broadcast third-factor neuromodulator M[t] across all allocated cores via VC1."""
        for (cx, cy), core in self.cores.items():
            pkt = AERPacket(
                dst_x=cx,
                dst_y=cy,
                axon_id=0,
                payload=reward & 0xFF,
                vc_type=VirtualChannel.MODULATOR,
                mcast=True,
                epoch_bit=self.epoch_bit,
            )
            self.noc.route_packet(src, pkt)
            core.deliver_modulator(reward)

    def step(self, record_spikes: bool = True) -> List[Tuple[int, int, int, int]]:
        """Execute one global barrier-synchronized timestep across all allocated cores.

        Returns list of (core_x, core_y, neuron_id, payload) emitted on this tick.
        """
        # 1. Deliver packets queued from previous barrier epoch
        next_bit = 1 - self.epoch_bit
        for src, pkt in self._next_epoch_packets:
            self.noc.route_packet(src, pkt)
            dst_core = self.cores.get((pkt.dst_x, pkt.dst_y))
            if dst_core is not None:
                dst_core.enqueue_spike(pkt.axon_id, pkt.payload)
        self._next_epoch_packets.clear()

        # 2. Run all cores concurrently within this barrier epoch
        tick_spikes: List[Tuple[int, int, int, int]] = []
        for (cx, cy), core in sorted(self.cores.items()):
            emitted = core.step()
            for nid, payload in emitted:
                tick_spikes.append((cx, cy, nid, payload))
                if record_spikes:
                    self.spike_history.append((self.tick, cx, cy, nid, payload))
                # Queue outgoing AER packets tagged with next epoch parity
                for dst_x, dst_y, dst_axon in core.outgoing_routes.get(nid, ()):
                    pkt = AERPacket(
                        dst_x=dst_x,
                        dst_y=dst_y,
                        axon_id=dst_axon,
                        payload=payload,
                        vc_type=VirtualChannel.SPIKE,
                        epoch_bit=next_bit,
                    )
                    self._next_epoch_packets.append(((cx, cy), pkt))

        # 3. Barrier synchronization complete: flip epoch parity
        self.epoch_bit = next_bit
        self.tick += 1
        return tick_spikes

    def run(self, ticks: int, record_spikes: bool = True) -> SimulationReport:
        for _ in range(ticks):
            self.step(record_spikes=record_spikes)
        return self.report()

    def report(self) -> SimulationReport:
        total_neurons = sum(c.cfg.num_neurons for c in self.cores.values())
        total_synops = sum(c.stats.synops for c in self.cores.values())
        total_spikes = sum(c.stats.spikes_emitted for c in self.cores.values())
        total_plast = sum(c.stats.plasticity_updates for c in self.cores.values())
        core_dyn_pj = sum(c.stats.dynamic_energy_pj for c in self.cores.values())
        noc_pj = self.noc.stats.total_energy_pj
        total_dyn_pj = core_dyn_pj + noc_pj

        sim_time_s = (self.tick * self.dt_ms) / 1000.0
        # Energy in J = pJ * 1e-12; Power in mW = (J / s) * 1e3 = pJ * 1e-9 / s
        dyn_power_mw = (total_dyn_pj * 1e-9 / sim_time_s) if sim_time_s > 0 else 0.0
        # Scale leakage proportionally if simulating a partial subset of chip, plus report full-chip estimate
        full_chip_power_mw = dyn_power_mw + self.STATIC_LEAKAGE_MW + self.RV32_AND_PERIPH_MW
        pj_per_synop = (total_dyn_pj / total_synops) if total_synops > 0 else 0.0
        mean_rate_hz = (
            total_spikes / (total_neurons * sim_time_s)
            if total_neurons > 0 and sim_time_s > 0
            else 0.0
        )

        return SimulationReport(
            ticks=self.tick,
            dt_ms=self.dt_ms,
            allocated_cores=len(self.cores),
            total_neurons=total_neurons,
            total_synops=total_synops,
            total_spikes=total_spikes,
            total_plasticity_ops=total_plast,
            noc_packets=self.noc.stats.packets_routed,
            noc_total_hops=self.noc.stats.total_hops,
            noc_avg_hops=self.noc.stats.avg_hops,
            core_dynamic_energy_nj=core_dyn_pj / 1000.0,
            noc_energy_nj=noc_pj / 1000.0,
            total_dynamic_energy_nj=total_dyn_pj / 1000.0,
            estimated_dynamic_power_mw=dyn_power_mw,
            estimated_total_chip_power_mw=full_chip_power_mw,
            pj_per_synop=pj_per_synop,
            mean_firing_rate_hz=mean_rate_hz,
            spike_log=list(self.spike_history),
        )
