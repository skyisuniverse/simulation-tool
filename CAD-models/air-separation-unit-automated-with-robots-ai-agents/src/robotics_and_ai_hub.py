"""Zones 6 & 7: Humanoid Robotics Hub ('Bot-Bay') & Air-Gapped AI Cortex / SIL-3 Safety Bunker."""

import build123d as bd
from bd_materials import glass
from cad import model

from lib.constants import (
    COL_AI_CYAN,
    COL_CONCRETE_DARK,
    COL_CRYO_SILVER,
    COL_HSI_ORANGE,
    COL_SAFETY_LANE,
    COL_SIL3_RED,
    COL_SPACEX_WHITE,
    COL_STEEL_DARK,
    COL_STEEL_MID,
    Z6_BOTBAY_X,
    Z6_BOTBAY_Y,
    Z7_CORTEX_X,
    Z7_CORTEX_Y,
)
from lib.primitives import box_on_z, cyl_on_z, paint_powder


@model
def robotics_and_ai_hub():
    """Zone 6 Humanoid Bot-Bay + Zone 7 Air-Gapped AI Compute & SIL-3 Hardware Safety Bunker."""
    parts = []

    # =========================================================================
    # ZONE 6: HUMANOID BOT-BAY (Charging Docks, VLM Spares, Tool Crib, Thermal-Soak Airlock)
    # =========================================================================
    bx, by = Z6_BOTBAY_X - 1000.0, Z6_BOTBAY_Y  # X = -7500, Y = -17500 -> X in [-14900, -100]
    bw, bd_len, bh = 14800.0, 14600.0, 5600.0
    floor_h = 220.0

    # Raised climate-controlled floor slab with gentle entry apron on North portal (+Y)
    floor = box_on_z(bw, bd_len, floor_h, bx, by, 0.0)
    apron = box_on_z(9200.0, 1600.0, 110.0, bx, by + bd_len / 2.0 + 800.0, 0.0)
    floor_all = floor + apron
    floor_all.label = "bot_bay_floor_slab"
    paint_powder(floor_all, COL_CONCRETE_DARK, finish="matte")
    parts.append(floor_all)

    # Open-portal industrial shelter: South, West, East walls + cantilevered North portal header + clear skylight roof!
    wt = 280.0
    w_s = box_on_z(bw, wt, bh, bx, by - bd_len / 2.0 + wt / 2.0, floor_h)
    w_w = box_on_z(wt, bd_len - wt, bh, bx - bw / 2.0 + wt / 2.0, by + wt / 2.0, floor_h)
    w_e = box_on_z(wt, bd_len - wt, bh, bx + bw / 2.0 - wt / 2.0, by + wt / 2.0, floor_h)
    # North portal flanking piers leaving a 9.2 m wide unobstructed robot deployment doorway
    pier_nw = box_on_z(2500.0, wt, bh, bx - bw / 2.0 + 1250.0, by + bd_len / 2.0 - wt / 2.0, floor_h)
    pier_ne = box_on_z(2500.0, wt, bh, bx + bw / 2.0 - 1250.0, by + bd_len / 2.0 - wt / 2.0, floor_h)
    lintel_n = box_on_z(bw - 5000.0, wt, 1200.0, bx, by + bd_len / 2.0 - wt / 2.0, floor_h + bh - 1200.0)
    # Perimeter roof frame leaving huge center translucent skylight so internals are visible from above!
    r_n = box_on_z(bw + 400.0, 2200.0, 320.0, bx, by + bd_len / 2.0 - 900.0, floor_h + bh)
    r_s = box_on_z(bw + 400.0, 2200.0, 320.0, bx, by - bd_len / 2.0 + 900.0, floor_h + bh)
    r_w = box_on_z(2200.0, bd_len - 4000.0, 320.0, bx - bw / 2.0 + 900.0, by, floor_h + bh)
    r_e = box_on_z(2200.0, bd_len - 4000.0, 320.0, bx + bw / 2.0 - 900.0, by, floor_h + bh)

    shelter = w_s + w_w + w_e + pier_nw + pier_ne + lintel_n + r_n + r_s + r_w + r_e
    shelter.label = "bot_bay_shelter_structure"
    paint_powder(shelter, COL_SPACEX_WHITE)
    parts.append(shelter)

    # Skylight glazing (gap from frame edges to avoid coplanar rendering flicker)
    skylight = box_on_z(bw - 4440.0, bd_len - 4440.0, 40.0, bx, by, floor_h + bh + 140.0)
    skylight.label = "bot_bay_skylight"
    skylight.material = glass.borosilicate()
    skylight.color = "#C5E1EC"
    parts.append(skylight)

    # Interior Equipment 1: 4 Inductive Charging & Hot-Swap Battery Docks along West wall
    docks = None
    for i in range(4):
        dy = (by + 4000.0) - i * 3000.0
        stall = box_on_z(1100.0, 1600.0, 2300.0, bx - bw / 2.0 + 950.0, dy, floor_h)
        docks = stall if docks is None else (docks + stall)
    docks.label = "humanoid_charging_and_hotswap_docks"
    paint_powder(docks, COL_AI_CYAN)
    parts.append(docks)

    # Interior Equipment 2: Automated Vertical Lift Module (VLM) Spares Tower (South-East corner)
    vlm = box_on_z(4400.0, 2600.0, 4800.0, bx + 4200.0, by - 4800.0, floor_h)
    vlm.label = "automated_vlm_spares_tower"
    paint_powder(vlm, COL_HSI_ORANGE)
    parts.append(vlm)

    # Interior Equipment 3: Cryo-Tool Crib & PFPE Calibration Bench (South-Center)
    crib = box_on_z(4600.0, 1800.0, 1250.0, bx - 1200.0, by - 5200.0, floor_h)
    crib.label = "cryo_tool_crib_and_pfpe_bench"
    paint_powder(crib, COL_STEEL_MID)
    parts.append(crib)

    # Interior Equipment 4: Thermal-Soak & Dry-N2 Frost Decontamination Tunnel (East side near portal)
    decon = box_on_z(3200.0, 4400.0, 2800.0, bx + 4800.0, by + 2600.0, floor_h)
    decon.label = "thermal_soak_frost_airlock"
    paint_powder(decon, COL_CRYO_SILVER)
    parts.append(decon)

    # =========================================================================
    # ZONE 7: AIR-GAPPED AI CORTEX & IEC 61511 SIL-3 SAFETY BUNKER
    # =========================================================================
    cx, cy = Z7_CORTEX_X - 400.0, Z7_CORTEX_Y  # X = +4800, Y = -17500 -> X in [1400, 8200]
    cw, cd, ch = 6800.0, 14600.0, 4400.0

    # Reinforced concrete blast-rated bunker plinth
    c_plinth = box_on_z(cw + 400.0, cd + 400.0, 320.0, cx, cy, 0.0)
    c_plinth.label = "cortex_bunker_plinth"
    paint_powder(c_plinth, COL_CONCRETE_DARK, finish="matte")
    parts.append(c_plinth)

    # South Compartment: Local Air-Gapped Multi-Agent AI Compute Cluster (Redundant Liquid-Cooled GPU Racks)
    ai_wing = box_on_z(cw, 8200.0, ch - 320.0, cx, cy - 3200.0, 320.0)
    ai_wing.label = "ai_multi_agent_compute_wing"
    paint_powder(ai_wing, COL_STEEL_DARK)
    ai_band = box_on_z(cw + 80.0, 8160.0, 320.0, cx, cy - 3220.0, ch)
    ai_band.label = "ai_compute_status_accent"
    paint_powder(ai_band, COL_AI_CYAN, finish="gloss")
    parts.extend([ai_wing, ai_band])

    # Physical Fire/Air-Gap Bulkhead Partition between AI Wing and SIL-3 Hardware Safety Wing (600 mm concrete wall)
    firewall = box_on_z(cw + 200.0, 600.0, ch + 350.0, cx, cy + 1200.0, 320.0)
    firewall.label = "physical_air_gap_firewall"
    paint_powder(firewall, COL_SAFETY_LANE)
    parts.append(firewall)

    # North Compartment: Hardwired IEC 61511 SIL-3 Triple-Modular-Redundant (TMR) Safety PLC Vault
    sil3_wing = box_on_z(cw, 5800.0, ch - 360.0, cx, cy + 4400.0, 320.0)
    sil3_wing.label = "sil3_tmr_safety_plc_vault"
    paint_powder(sil3_wing, COL_SPACEX_WHITE)
    sil3_band = box_on_z(cw + 80.0, 5760.0, 360.0, cx, cy + 4420.0, ch - 40.0)
    sil3_band.label = "sil3_safety_hazard_band"
    paint_powder(sil3_band, COL_SIL3_RED, finish="gloss")
    parts.extend([sil3_wing, sil3_band])

    # Roof Comms Radome (Starlink backhaul + Private 5G/UWB Fleet Mesh) & Redundant Chiller HVAC units
    radome_mast = cyl_on_z(180.0, 1400.0, cx, cy - 2800.0, 320.0 + ch)
    radome_dish = bd.Pos(cx, cy - 2800.0, 320.0 + ch + 1750.0) * bd.Sphere(680.0)
    comms = radome_mast + radome_dish
    comms.label = "starlink_and_uwb_mesh_radome"
    paint_powder(comms, COL_SPACEX_WHITE, finish="gloss")

    hvac1 = box_on_z(2200.0, 1800.0, 1200.0, cx - 1600.0, cy - 5500.0, 320.0 + ch)
    hvac2 = box_on_z(2200.0, 1800.0, 1200.0, cx + 1600.0, cy - 5500.0, 320.0 + ch)
    hvac = hvac1 + hvac2
    hvac.label = "ai_cluster_redundant_hvac"
    paint_powder(hvac, COL_CRYO_SILVER)
    parts.extend([comms, hvac])

    return bd.Compound(children=parts, label="zones6_7_robotics_and_ai_hub")


if __name__ == "__main__":
    robotics_and_ai_hub()
