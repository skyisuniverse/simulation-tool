"""Root assembly for the EV-140 "VoltCarrier" Battery-Electric Geared Bulk Carrier.

Composes all six naval-architecture subsystems into one articulated 140 m CAD assembly:
  - hull:           Monolithic lofted double-hull with bulbous bow, 4 hopper dry-bulk holds,
                    welded corrugated transverse bulkheads, recessed battery bay & bow tunnels
  - cargo_system:   4 stiffened hatch coamings & 8 articulated end-folding hatch cover leaves
  - deck_cranes:    3 all-electric 35-tonne pedestal cranes with slew, luff & plumb-level grabs
  - ev_powertrain:  24 x 20-ft swappable MW LFP battery containers (~38 MWh), cell-guide gantry,
                    HV safety-orange DC busbars, port/stbd MCS shore-power cabinets, twin
                    360-deg pulling Azipods, and twin electric bow thruster impellers
  - superstructure: 5-tier stepped accommodation, forward-raked full-beam bridge, zero-funnel
                    EV thermal management cooling tower, solar PV roof arrays, radar mast,
                    and stern SOLAS free-fall lifeboat
  - deck_fittings:  Forecastle breakwater, twin electric anchor windlasses, stockless Hall
                    anchors, foremast, HV deck cable trays, aft mooring gear & safety guardrails

Run with:
  cad run src/ev_bulker.py
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state

from cargo_system import cargo_system
from cranes import deck_cranes
from deck_fittings import deck_fittings
from ev_powertrain import ev_powertrain
from hull import hull
from superstructure import superstructure


@model
def ev_bulker() -> bd.Compound:
    """Complete EV-140 Battery-Electric Geared Bulk Carrier assembly with full kinematics."""
    hull_s = hull().shape
    cargo_s = cargo_system().shape
    cranes_s = deck_cranes().shape
    ev_s = ev_powertrain().shape
    super_s = superstructure().shape
    fittings_s = deck_fittings().shape

    ship = bd.Compound(
        children=[hull_s, cargo_s, cranes_s, ev_s, super_s, fittings_s],
        label="ev_bulker",
    )

    # Named mechanism poses offered directly in the CAD Viewer
    mechanism_state(
        ship,
        "sea_transit",
        hold_1_hatch=0.0,
        hold_2_hatch=0.0,
        hold_3_hatch=0.0,
        hold_4_hatch=0.0,
        crane_1_slew=0.0,
        crane_2_slew=0.0,
        crane_3_slew=0.0,
        crane_1_luff=0.0,
        crane_2_luff=0.0,
        crane_3_luff=0.0,
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
    )

    mechanism_state(
        ship,
        "port_berthing",
        hold_1_hatch=0.0,
        hold_2_hatch=0.0,
        hold_3_hatch=0.0,
        hold_4_hatch=0.0,
        crane_1_slew=0.0,
        crane_2_slew=0.0,
        crane_3_slew=0.0,
        crane_1_luff=0.0,
        crane_2_luff=0.0,
        crane_3_luff=0.0,
        azipod_port_steer=75.0,
        azipod_stbd_steer=75.0,
    )

    mechanism_state(
        ship,
        "cargo_loading",
        hold_1_hatch=1.0,
        hold_2_hatch=1.0,
        hold_3_hatch=1.0,
        hold_4_hatch=1.0,
        crane_1_slew=-62.0,
        crane_2_slew=-75.0,
        crane_3_slew=-55.0,
        crane_1_luff=14.0,
        crane_2_luff=18.0,
        crane_3_luff=10.0,
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
    )

    mechanism_state(
        ship,
        "holds_open_inspection",
        hold_1_hatch=1.0,
        hold_2_hatch=1.0,
        hold_3_hatch=1.0,
        hold_4_hatch=1.0,
        crane_1_slew=85.0,
        crane_2_slew=85.0,
        crane_3_slew=85.0,
        crane_1_luff=20.0,
        crane_2_luff=20.0,
        crane_3_luff=20.0,
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
    )

    # Viewer motion sequence: dock with Azipods -> open all 4 bulk holds & swing cranes -> stow
    configuration_sequence(
        ship,
        "port_operations",
        [
            (0.0, "sea_transit"),
            (2.5, "port_berthing"),
            (5.5, "cargo_loading"),
            (7.5, "cargo_loading"),
            (10.0, "sea_transit"),
        ],
    )

    # GLB Showcase animation: cargo operations + vertical rapid port battery-container swap!
    show = animation(ship, "battery_swap_showcase", duration=10.0)
    show.pose(
        at={
            0.0: "sea_transit",
            2.5: "port_berthing",
            5.5: "cargo_loading",
            8.0: "cargo_loading",
            10.0: "sea_transit",
        }
    )
    show.translation(
        "ev_powertrain/ev_fixed_systems/swappable_battery_bay/battery_t2_r1_c1",
        by=(0.0, 0.0, 7_500.0),
        start=2.5,
        end=4.5,
    )
    show.translation(
        "ev_powertrain/ev_fixed_systems/swappable_battery_bay/battery_t2_r2_c1",
        by=(0.0, 0.0, 7_500.0),
        start=3.2,
        end=5.2,
    )
    show.translation(
        "ev_powertrain/ev_fixed_systems/swappable_battery_bay/battery_t2_r1_c1",
        by=(0.0, 0.0, -7_500.0),
        start=6.8,
        end=8.8,
    )
    show.translation(
        "ev_powertrain/ev_fixed_systems/swappable_battery_bay/battery_t2_r2_c1",
        by=(0.0, 0.0, -7_500.0),
        start=7.5,
        end=9.5,
    )

    # Verify principal overall ship bounds (140 m LOA x ~25 m max bridge span x ~40 m mast height)
    bb = ship.bounding_box()
    assert 139_500.0 <= bb.size.X <= 140_500.0, f"LOA out of spec: {bb.size.X}"
    assert 24_000.0 <= bb.size.Y <= 25_600.0, f"Beam/wings out of spec: {bb.size.Y}"
    assert 38_000.0 <= bb.size.Z <= 42_000.0, f"Air draft out of spec: {bb.size.Z}"
    return ship


if __name__ == "__main__":
    ev_bulker()
