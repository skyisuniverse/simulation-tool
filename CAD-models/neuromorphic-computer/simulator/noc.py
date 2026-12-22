"""2D Mesh XY Dimension-Order Routing AER Network-on-Chip (NoC) simulator.

Matches the 32-bit AER flit specification in docs/SYNAPSE-M1-Architecture-Spec.md:
  [31:30] vc_type   (0=Spike, 1=Modulator, 2=Barrier, 3=Config)
  [29]    mcast     (0=Unicast, 1=Multicast)
  [28:25] dst_x     (0..15)
  [24:22] dst_y     (0..7)
  [21:9]  axon_id   (0..8191)
  [8:1]   payload   (0..255)
  [0]     epoch_bit (0 or 1)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Dict, List, Tuple


class VirtualChannel(IntEnum):
    SPIKE = 0
    MODULATOR = 1
    BARRIER = 2
    CONFIG = 3


@dataclass(frozen=True)
class AERPacket:
    """Bit-accurate 32-bit NC-1000 AER NoC flit."""

    dst_x: int
    dst_y: int
    axon_id: int
    payload: int = 1
    vc_type: VirtualChannel = VirtualChannel.SPIKE
    mcast: bool = False
    epoch_bit: int = 0

    def pack(self) -> int:
        if not (0 <= self.dst_x <= 15):
            raise ValueError(f"dst_x out of 4-bit range: {self.dst_x}")
        if not (0 <= self.dst_y <= 7):
            raise ValueError(f"dst_y out of 3-bit range: {self.dst_y}")
        if not (0 <= self.axon_id <= 8191):
            raise ValueError(f"axon_id out of 13-bit range: {self.axon_id}")
        if not (0 <= self.payload <= 255):
            raise ValueError(f"payload out of 8-bit range: {self.payload}")
        word = (
            ((int(self.vc_type) & 0x3) << 30)
            | ((1 if self.mcast else 0) << 29)
            | ((self.dst_x & 0xF) << 25)
            | ((self.dst_y & 0x7) << 22)
            | ((self.axon_id & 0x1FFF) << 9)
            | ((self.payload & 0xFF) << 1)
            | (self.epoch_bit & 0x1)
        )
        return word

    @classmethod
    def unpack(cls, word: int) -> "AERPacket":
        return cls(
            vc_type=VirtualChannel((word >> 30) & 0x3),
            mcast=bool((word >> 29) & 0x1),
            dst_x=(word >> 25) & 0xF,
            dst_y=(word >> 22) & 0x7,
            axon_id=(word >> 9) & 0x1FFF,
            payload=(word >> 1) & 0xFF,
            epoch_bit=word & 0x1,
        )


@dataclass
class NoCStats:
    """Router traffic, hop latency, and link energy counters."""

    packets_routed: int = 0
    total_hops: int = 0
    max_hops: int = 0
    vc_counts: Dict[int, int] = field(default_factory=lambda: {0: 0, 1: 0, 2: 0, 3: 0})
    link_traversals: Dict[Tuple[Tuple[int, int], Tuple[int, int]], int] = field(
        default_factory=dict
    )

    PJ_PER_HOP: float = 2.5  # 12 nm 32-bit local mesh link + 5-port router hop
    NS_PER_HOP: float = 2.5  # 1 cycle @ 400 MHz per hop

    @property
    def total_energy_pj(self) -> float:
        # Local injection + traversal hops
        return (self.total_hops + self.packets_routed) * self.PJ_PER_HOP

    @property
    def avg_hops(self) -> float:
        return self.total_hops / self.packets_routed if self.packets_routed else 0.0


class MeshNoC:
    """16 x 8 2D Mesh AER Network-on-Chip using deadlock-free XY DOR."""

    def __init__(self, width: int = 16, height: int = 8) -> None:
        if not (1 <= width <= 16 and 1 <= height <= 8):
            raise ValueError("Mesh dimensions must fit within 16x8 NC-1000 address space")
        self.width = width
        self.height = height
        self.stats = NoCStats()

    def compute_xy_path(
        self, src: Tuple[int, int], dst: Tuple[int, int]
    ) -> List[Tuple[int, int]]:
        """Deterministic XY Dimension-Order Routing path (guaranteed deadlock-free)."""
        sx, sy = src
        dx, dy = dst
        if not (0 <= sx < self.width and 0 <= sy < self.height):
            raise ValueError(f"Source {src} out of mesh bounds")
        if not (0 <= dx < self.width and 0 <= dy < self.height):
            raise ValueError(f"Destination {dst} out of mesh bounds")

        path = [(sx, sy)]
        cx, cy = sx, sy
        # Traverse X dimension first
        while cx != dx:
            cx += 1 if dx > cx else -1
            path.append((cx, cy))
        # Then traverse Y dimension
        while cy != dy:
            cy += 1 if dy > cy else -1
            path.append((cx, cy))
        return path

    def route_packet(
        self, src: Tuple[int, int], packet: AERPacket
    ) -> List[Tuple[int, int]]:
        """Validate bit-packing, compute XY path, and update NoC energy/link telemetry."""
        # Enforce bit-exact 32-bit serialization round-trip
        encoded = packet.pack()
        decoded = AERPacket.unpack(encoded)
        path = self.compute_xy_path(src, (decoded.dst_x, decoded.dst_y))
        hops = len(path) - 1

        self.stats.packets_routed += 1
        self.stats.total_hops += hops
        if hops > self.stats.max_hops:
            self.stats.max_hops = hops
        self.stats.vc_counts[int(decoded.vc_type)] = (
            self.stats.vc_counts.get(int(decoded.vc_type), 0) + 1
        )
        for a, b in zip(path, path[1:]):
            self.stats.link_traversals[(a, b)] = (
                self.stats.link_traversals.get((a, b), 0) + 1
            )
        return path
