"""Engineering geometry & physics verification suite for Starship V3 Electromagnetic Landing Pad.

Validates:
1. Exact CAD bounding envelopes and critical air-gap / mating clearances across landing poses
2. First-principles electromagnetic levitation & vertical LIM/LSM arrestor force closure
3. 100% off-grid Solar PV + 4x Tesla Megablock (80 MWh) + 200 MW pulsed-power energy closure
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import closest_points, leaves, posed

from landing_pad_site import electromagnetic_starship_landing_pad
from lib.specs import (
    ARREST_STROKE_MM,
    BASE_COLLAR_AREA_M2,
    BASE_COLLAR_INNER_R,
    BASE_COLLAR_OUTER_R,
    DESIGN_LANDING_MASS_KG,
    EMERGENCY_CAPTURE_VEL_MS,
    FLAME_DUCT_RADIUS,
    HTS_COIL_FIELD_GAP_T,
    MEGABLOCK_COUNT,
    MEGABLOCK_ENERGY_MWH,
    MEGABLOCK_POWER_MW,
    NOMINAL_CAPTURE_VEL_MS,
    PAD_DECK_ELEVATION,
    PYLON_ACTIVE_HEIGHT,
    PYLON_ANGLES_DEG,
    PYLON_STATOR_FACE_R_ENGAGED,
    PYLON_STATOR_WIDTH,
    REACTION_BAND_HEIGHT,
    REACTION_BAND_OUTER_R,
    SOLAR_FULL_FIELD_MW_DC,
    STARSHIP_DIAMETER,
    VAULT_COUNT,
    VAULT_ENERGY_MJ_EACH,
    VAULT_POWER_MW_EACH,
    Z_CLEARANCE_APPROACH,
    Z_CLEARANCE_CRADLED,
    Z_CLEARANCE_HOVER,
)


def find_part_by_suffix(tree, suffix: tuple[str, ...]):
    matches = [part for path, part in leaves(tree, paths=True) if path[-len(suffix):] == suffix]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part ending with {suffix}, found {len(matches)}")
    return matches[0]


def verify_geometry():
    print("=== 1. GEOMETRY & CLEARANCE VERIFICATION ===")
    handle = electromagnetic_starship_landing_pad()

    # Check hovered (as-built) pose clearances
    hover_tree = handle.shape
    ring = find_part_by_suffix(hover_tree, ("vehicle_maglev_interface", "base_hts_reaction_ring"))
    tile1 = find_part_by_suffix(hover_tree, ("ceramic_rf_deck_cap", "ceramic_deck_tile_01"))

    hover_z_gap = ring.bounding_box().min.Z - tile1.bounding_box().max.Z
    print(f"  Hover vertical gap above ceramic deck : {hover_z_gap:.1f} mm (spec ~{Z_CLEARANCE_HOVER:.0f} mm)")
    assert abs(hover_z_gap - (Z_CLEARANCE_HOVER + 4.0)) < 2.0

    # Radial air gap between vehicle reaction band (R=4,620) and engaged LIM stator face (R=4,850)
    radial_air_gap_spec = PYLON_STATOR_FACE_R_ENGAGED - REACTION_BAND_OUTER_R
    # Check actual 3D minimum distance across all 5 active ceramic shields of pylon 1 vs reaction slats
    pylon1_faces = [
        p for path, p in leaves(hover_tree, paths=True)
        if "lim_stator_pylon_1" in path and "stator_ceramic_shield_" in path[-1]
    ]
    slats = [p for path, p in leaves(hover_tree, paths=True) if "reaction_slat_" in path[-1]]
    min_stator_dist = min(
        closest_points(pf, s).distance for pf in pylon1_faces for s in slats
    )
    print(f"  LIM stator-to-reaction-band air gap   : {min_stator_dist:.1f} mm (centerline {radial_air_gap_spec:.1f} mm, slat corner 219.0 mm)")
    assert 215.0 <= min_stator_dist <= 245.0

    # Check cradled_landed pose: vehicle load pad sits cleanly 4 mm above cradle load seat!
    cradled_tree = posed(handle, "cradled_landed")
    load_pad1 = find_part_by_suffix(cradled_tree, ("vehicle_maglev_interface", "cradle_load_pad_1"))
    cradle_seat1 = find_part_by_suffix(cradled_tree, ("hold_down_cradle_1", "cradle_load_seat"))
    cradle_gap = load_pad1.bounding_box().min.Z - cradle_seat1.bounding_box().max.Z
    print(f"  Cradled load-pad to cradle-seat gap   : {cradle_gap:.1f} mm (zero-shock flush mating)")
    assert 0.0 <= cradle_gap <= 10.0

    # Check aft flap corridor clearance at cradled_landed pose (worst-case lowest elevation!)
    aft_port = find_part_by_suffix(cradled_tree, ("starship_v3_vehicle", "aft_flap_port"))
    aft_stbd = find_part_by_suffix(cradled_tree, ("starship_v3_vehicle", "aft_flap_stbd"))
    pylon_parts = [p for path, p in leaves(cradled_tree, paths=True) if "lim_stator_pylon_" in "/".join(path)]
    min_flap_pylon_gap = min(
        min(closest_points(aft_port, pp).distance, closest_points(aft_stbd, pp).distance)
        for pp in pylon_parts
    )
    print(f"  Min aft-flap to LIM-pylon clearance   : {min_flap_pylon_gap:.1f} mm (>1,000 mm corridor)")
    assert min_flap_pylon_gap > 1_000.0

    # Check approach pose altitude
    approach_tree = posed(handle, "approach")
    ring_app = find_part_by_suffix(approach_tree, ("vehicle_maglev_interface", "base_hts_reaction_ring"))
    app_z = ring_app.bounding_box().min.Z - PAD_DECK_ELEVATION
    print(f"  Approach capture-gate clearance       : {app_z:.1f} mm (spec {Z_CLEARANCE_APPROACH:.0f} mm)")
    assert abs(app_z - Z_CLEARANCE_APPROACH) < 2.0

    # Check central flame duct bore clears Raptor 3 exhaust core (7.4 m duct vs 7.3 m collar ID)
    print(f"  Flame duct ID vs Base collar ID       : {2*FLAME_DUCT_RADIUS/1000:.2f} m vs {2*BASE_COLLAR_INNER_R/1000:.2f} m")
    assert FLAME_DUCT_RADIUS >= BASE_COLLAR_INNER_R
    print("  [PASS] All CAD geometric clearances verified!\n")


def verify_physics_and_energy():
    print("=== 2. ELECTROMAGNETIC PHYSICS & ENERGY CLOSURE ===")
    mu0 = 4.0 * math.pi * 1e-7
    g = 9.81
    m = DESIGN_LANDING_MASS_KG

    # Gravity & arrest forces
    f_weight = m * g  # N
    stroke_m = ARREST_STROKE_MM / 1000.0
    a_nom = (NOMINAL_CAPTURE_VEL_MS**2) / (2.0 * stroke_m)
    a_emerg = (EMERGENCY_CAPTURE_VEL_MS**2) / (2.0 * stroke_m)
    f_arrest_nom = m * (g + a_nom)
    f_arrest_emerg = m * (g + a_emerg)

    # Vertical LIM/LSM active interaction area (8 pylons x 1.85 m width x 5.4 m vehicle reaction band)
    area_lim = len(PYLON_ANGLES_DEG) * (PYLON_STATOR_WIDTH / 1000.0) * (REACTION_BAND_HEIGHT / 1000.0)
    req_shear_kpa = (f_arrest_emerg / area_lim) / 1000.0

    # Annular HTS levitation bed magnetic pressure at hover
    p_mag_pa = (HTS_COIL_FIELD_GAP_T**2) / (2.0 * mu0)
    f_hts_coupled = 0.35 * p_mag_pa * BASE_COLLAR_AREA_M2  # 35% effective flux coupling across air gap

    # Mechanical energy & electrical pulse energy
    e_mech_mj = (0.5 * m * NOMINAL_CAPTURE_VEL_MS**2 + m * g * stroke_m) / 1e6
    p_mech_peak_mw = (f_arrest_emerg * EMERGENCY_CAPTURE_VEL_MS) / 1e6
    total_vault_mw = VAULT_COUNT * VAULT_POWER_MW_EACH
    total_vault_mj = VAULT_COUNT * VAULT_ENERGY_MJ_EACH

    # Off-grid Tesla Megablock & Solar PV autonomy
    bess_mwh = MEGABLOCK_COUNT * MEGABLOCK_ENERGY_MWH
    bess_mw = MEGABLOCK_COUNT * MEGABLOCK_POWER_MW
    daily_load_mwh = 20.0  # 0.75 MW continuous cryoplant+site (18 MWh) + 4 landings/day (1.6-2.0 MWh)
    autonomy_days = (bess_mwh * 0.80) / daily_load_mwh  # At 80% usable DoD
    winter_pv_mwh_day = SOLAR_FULL_FIELD_MW_DC * 3.8 * 0.80  # 3.8 winter PSH x 80% combined PV+BESS RTE
    recharge_sec = (total_vault_mj / 3_600.0) / bess_mw * 3_600.0  # Full 1,600 MJ recharge time from BESS

    print(f"  Design landing mass                   : {m/1000:.1f} t (weight = {f_weight/1e6:.2f} MN)")
    print(f"  Nominal arrest (10 m/s over 10 m)     : {a_nom/g:.2f} g -> F_avg = {f_arrest_nom/1e6:.2f} MN")
    print(f"  Emergency arrest (12 m/s over 10 m)   : {a_emerg/g:.2f} g -> F_avg = {f_arrest_emerg/1e6:.2f} MN")
    print(f"  Active LIM stator area (8x1.85x5.4m)  : {area_lim:.1f} m^2 -> required shear = {req_shear_kpa:.1f} kPa (EMALS class <= 150 kPa)")
    print(f"  HTS base collar area                  : {BASE_COLLAR_AREA_M2:.1f} m^2 @ {HTS_COIL_FIELD_GAP_T:.2f} T -> P_mag = {p_mag_pa/1e6:.2f} MPa")
    print(f"  Coupled HTS repulsive lift (35% eff)  : {f_hts_coupled/1e6:.2f} MN ({f_hts_coupled/f_weight:.2f}x vehicle weight)")
    print(f"  Mechanical arrest work                : {e_mech_mj:.1f} MJ (peak mech power = {p_mech_peak_mw:.1f} MW)")
    print(f"  Pulsed-power ring rating (8 vaults)   : {total_vault_mw:.0f} MW peak / {total_vault_mj:.0f} MJ usable")
    print(f"  Tesla Megablock BESS (4x 20 MWh)      : {bess_mwh:.0f} MWh AC / {bess_mw:.1f} MW continuous ({autonomy_days:.1f} days zero-sun autonomy)")
    print(f"  Pulse bank 0-100% recharge from BESS  : {recharge_sec:.1f} seconds")
    print(f"  Off-grid Solar PV ({SOLAR_FULL_FIELD_MW_DC:.0f} MW_DC winter)  : {winter_pv_mwh_day:.1f} MWh/day net vs {daily_load_mwh:.1f} MWh/day demand")

    assert req_shear_kpa < 100.0
    assert f_hts_coupled > 1.5 * f_weight
    assert total_vault_mw > 2.0 * p_mech_peak_mw
    assert autonomy_days >= 3.0
    assert winter_pv_mwh_day > 1.2 * daily_load_mwh
    print("  [PASS] All electromagnetic, structural, and off-grid energy budgets close with margin!")


if __name__ == "__main__":
    verify_geometry()
    verify_physics_and_energy()
