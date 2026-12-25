"""Zone 2: Dual-Bed Molecular Sieve PPU Adsorbers, Robotic Valve Manifold & CO2 Capture Skid."""

import build123d as bd
from cad import model

from lib.constants import (
    COL_CO2_PURPLE,
    COL_CRYO_SILVER,
    COL_HSI_ORANGE,
    COL_SPACEX_WHITE,
    COL_STEEL_DARK,
    COL_STEEL_MID,
    HUMANOID_VALVE_Z,
    PIPE_RACK_Z,
    Z1_DCAC_X,
    Z1_DCAC_Y,
    Z2_CO2_SKID_X,
    Z2_CO2_SKID_Y,
    Z2_MANIFOLD_Y,
    Z2_PPU_BED_A_Y,
    Z2_PPU_BED_B_Y,
    Z2_PPU_VESSEL_DIA,
    Z2_PPU_VESSEL_LEN,
    Z2_PPU_VESSEL_Z,
    Z2_PPU_X,
    Z2_REGEN_X,
    Z2_REGEN_Y,
)
from lib.primitives import (
    box_on_z,
    cryo_valve_unit,
    horizontal_vessel,
    paint_powder,
    paint_stainless,
    pipe_run,
)


def _ppu_vessel_with_saddles(cx: float, cy: float, label: str):
    """Horizontal 3.8 m x 13.5 m alumina/13X zeolite adsorber drum on concrete/steel saddles."""
    r = Z2_PPU_VESSEL_DIA / 2.0
    drum = bd.Pos(cx, cy, Z2_PPU_VESSEL_Z) * horizontal_vessel(r, Z2_PPU_VESSEL_LEN, axis="X")
    # Manway inspection hatch on West end cap
    manway = bd.Pos(cx - Z2_PPU_VESSEL_LEN / 2.0 - 180.0, cy, Z2_PPU_VESSEL_Z) * bd.Cylinder(
        480.0, 360.0
    ).rotate(bd.Axis.Y, 90.0)
    vessel = drum + manway
    vessel.label = f"{label}_vessel"
    paint_powder(vessel, COL_SPACEX_WHITE)

    # Twin saddle piers stopping cleanly below vessel bottom (Z = Z2_PPU_VESSEL_Z - r)
    saddle_h = Z2_PPU_VESSEL_Z - r + 150.0
    pier_l = box_on_z(720.0, 2900.0, saddle_h, cx - 3600.0, cy, 0.0) - (
        bd.Pos(cx, cy, Z2_PPU_VESSEL_Z) * horizontal_vessel(r + 2.0, Z2_PPU_VESSEL_LEN, axis="X")
    )
    pier_r = box_on_z(720.0, 2900.0, saddle_h, cx + 3600.0, cy, 0.0) - (
        bd.Pos(cx, cy, Z2_PPU_VESSEL_Z) * horizontal_vessel(r + 2.0, Z2_PPU_VESSEL_LEN, axis="X")
    )
    saddles = pier_l + pier_r
    saddles.label = f"{label}_saddles"
    paint_powder(saddles, COL_STEEL_DARK)
    return bd.Compound(children=[vessel, saddles], label=label)


@model
def ppu_adsorbers():
    """Complete Zone 2: Twin Molecular Sieve Beds, Humanoid Valve Manifold, TSA Heater & CO2 Skid."""
    bed_a = _ppu_vessel_with_saddles(Z2_PPU_X, Z2_PPU_BED_A_Y, "ppu_mol_sieve_bed_a")
    bed_b = _ppu_vessel_with_saddles(Z2_PPU_X, Z2_PPU_BED_B_Y, "ppu_mol_sieve_bed_b")

    # Humanoid-Ergonomic PPU Switching Valve Manifold along Y = Z2_MANIFOLD_Y
    # All 6 quick-swap pneumatic LRU actuators & backup D-ring handwheels sit at Z = 1150 mm!
    manifold_parts = []
    frame_base = box_on_z(11200.0, 900.0, 240.0, Z2_PPU_X, Z2_MANIFOLD_Y, 0.0)
    frame_base.label = "ppu_manifold_skid"
    paint_powder(frame_base, COL_STEEL_DARK)
    manifold_parts.append(frame_base)

    valve_xs = [-18000.0, -16200.0, -14400.0, -12600.0, -10800.0, -9000.0]
    spool_edges = [Z2_PPU_X - 5300.0]
    for vx in valve_xs:
        spool_edges.extend([vx - 254.0, vx + 254.0])
    spool_edges.append(Z2_PPU_X + 5300.0)
    for s_i in range(0, len(spool_edges), 2):
        manifold_parts.append(
            pipe_run(
                [(spool_edges[s_i], Z2_MANIFOLD_Y, HUMANOID_VALVE_Z), (spool_edges[s_i + 1], Z2_MANIFOLD_Y, HUMANOID_VALVE_Z)],
                radius=135.0,
                label=f"ppu_header_spool_{s_i // 2 + 1}",
                color_hex=COL_CRYO_SILVER,
            )
        )

    for i, vx in enumerate(valve_xs):
        # Support stanchion under each valve
        stanch = box_on_z(180.0, 220.0, HUMANOID_VALVE_Z - 135.0 - 240.0, vx, Z2_MANIFOLD_Y, 240.0)
        stanch.label = f"ppu_valve_stanchion_{i + 1}"
        paint_powder(stanch, COL_STEEL_MID)
        manifold_parts.append(stanch)

        # Quick-release pneumatic LRU actuator dome mounted on top of valve (clear above valve body R=130)
        lru_top = box_on_z(340.0, 340.0, 420.0, vx, Z2_MANIFOLD_Y, HUMANOID_VALVE_Z + 135.0)
        lru_top.label = f"ppu_actuator_lru_{i + 1}"
        paint_powder(lru_top, COL_HSI_ORANGE)
        manifold_parts.append(lru_top)

        # Extended-stem manual override handwheel facing South (-Y) toward central robot highway
        v_unit = cryo_valve_unit(vx, Z2_MANIFOLD_Y, z_pipe=HUMANOID_VALVE_Z, facing="-Y", label=f"ppu_valve_xv20{i + 1}")
        manifold_parts.append(v_unit)

    manifold = bd.Compound(children=manifold_parts, label="ppu_robotic_valve_manifold")

    # Electric TSA Regeneration Heater (0.85 MW)
    regen_base = box_on_z(7200.0, 2200.0, 500.0, Z2_REGEN_X, Z2_REGEN_Y, 0.0)
    regen_drum = bd.Pos(Z2_REGEN_X, Z2_REGEN_Y, 1850.0) * horizontal_vessel(850.0, 6800.0, axis="X")
    regen_panel = box_on_z(1200.0, 800.0, 1900.0, Z2_REGEN_X - 3000.0, Z2_REGEN_Y - 1100.0, 500.0)
    regen = regen_base + regen_drum + regen_panel
    regen.label = "tsa_electric_regen_heater"
    paint_powder(regen, "#C85A32")

    # CO2 Slip-Stream Capture & Compression Skid (3.35 TPD export to companion Sabatier LCH4 unit)
    co2_skid_base = box_on_z(3800.0, 3600.0, 360.0, Z2_CO2_SKID_X, Z2_CO2_SKID_Y, 0.0)
    co2_scrubber = bd.Pos(Z2_CO2_SKID_X - 950.0, Z2_CO2_SKID_Y, 360.0 + 2100.0) * bd.Cylinder(620.0, 4200.0)
    co2_comp_box = box_on_z(1650.0, 1800.0, 2100.0, Z2_CO2_SKID_X + 750.0, Z2_CO2_SKID_Y, 360.0)
    co2_skid = co2_skid_base + co2_scrubber + co2_comp_box
    co2_skid.label = "co2_sabatier_export_skid"
    paint_powder(co2_skid, COL_CO2_PURPLE)

    # Overhead feed line from Zone 1 DCAC top into PPU Bed A & Bed B inlet headers
    dcac_to_ppu = pipe_run(
        [
            (Z1_DCAC_X + 1550.0, Z1_DCAC_Y, 6400.0),
            (Z2_PPU_X - 3000.0, Z1_DCAC_Y, 6400.0),
            (Z2_PPU_X - 3000.0, Z2_PPU_BED_B_Y, 6400.0),
            (Z2_PPU_X - 3000.0, Z2_PPU_BED_B_Y, Z2_PPU_VESSEL_Z + Z2_PPU_VESSEL_DIA / 2.0),
        ],
        radius=320.0,
        label="dcac_to_ppu_feed_pipe",
        color_hex=COL_CRYO_SILVER,
    )

    # Purified dry CO2-free air line leaving PPU East toward Zone 3 Cold Box
    ppu_to_coldbox = pipe_run(
        [
            (Z2_PPU_X + 3000.0, Z2_PPU_BED_A_Y, Z2_PPU_VESSEL_Z + Z2_PPU_VESSEL_DIA / 2.0),
            (Z2_PPU_X + 3000.0, Z2_PPU_BED_A_Y, PIPE_RACK_Z + 900.0),
            (-1425.0, Z2_PPU_BED_A_Y, PIPE_RACK_Z + 900.0),
            (-1425.0, 16500.0, PIPE_RACK_Z + 900.0),
        ],
        radius=300.0,
        label="ppu_to_coldbox_clean_air",
        color_hex="#64B5F6",
    )

    return bd.Compound(
        children=[bed_a, bed_b, manifold, regen, co2_skid, dcac_to_ppu, ppu_to_coldbox],
        label="zone2_ppu_adsorbers",
    )


if __name__ == "__main__":
    ppu_adsorbers()
