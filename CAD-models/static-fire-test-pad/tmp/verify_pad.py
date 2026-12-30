"""Geometric verification & interface clearance check for the Starship Universal Static Fire Test Pad."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, overlap_volume

from lib import dimensions as D
from static_fire_pad import (
    main_stand_closeup,
    pad_starship_ship_test,
    pad_super_heavy_test,
    static_fire_pad,
)


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def check_pad():
    print("=== 1. Inspecting base static_fire_pad ===")
    pad = static_fire_pad().shape
    bb = pad.bounding_box()
    print(f"Pad envelope: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")
    assert abs(bb.size.X - 66000.0) < 1.0, bb.size
    assert abs(bb.size.Y - 58000.0) < 1.0, bb.size

    # Verify mount legs rest flush on concrete plinths (Z = 400 mm)
    legs = find_part(pad, "mount_legs_substructure")
    plinth1 = find_part(pad, "mount_leg_plinth_1")
    d_leg_plinth = closest_points(legs, plinth1).distance
    print(f"Mount legs <-> Plinth 1 distance: {d_leg_plinth:.4f} mm")
    assert d_leg_plinth < 0.05, f"Mount legs floating over plinth: {d_leg_plinth}"

    # Verify Main Flame Deflector sits flush on trench floor (Z = -6500) and clears trench walls
    deflector = find_part(pad, "main_deflector_steel_structure")
    foundation = find_part(pad, "pad_concrete_foundation")
    def_bb = deflector.bounding_box()
    print(f"Main deflector bounds: X=[{def_bb.min.X:.1f}, {def_bb.max.X:.1f}], Z=[{def_bb.min.Z:.1f}, {def_bb.max.Z:.1f}]")
    assert abs(def_bb.min.Z - D.MAIN_TRENCH_FLOOR_Z) < 1.0
    assert def_bb.max.X < D.MAIN_TRENCH_HALF_W - 200.0
    assert def_bb.min.X > -D.MAIN_TRENCH_HALF_W + 200.0
    ov_def_fnd = overlap_volume(deflector.solids()[0], foundation.solids()[0])
    print(f"Main deflector <-> Foundation overlap: {ov_def_fnd:.4f} mm^3")
    assert ov_def_fnd < 1.0

    # Verify Mount Ring Bore clearance & elevation
    liner = find_part(pad, "mount_bore_blast_liner")
    liner_bb = liner.bounding_box()
    assert abs(liner_bb.min.Z - D.MOUNT_RING_Z_BOT) < 1.0
    assert abs(liner_bb.max.Z - D.MOUNT_RING_Z_TOP) < 1.0
    print(f"Mount Ring Z=[{liner_bb.min.Z:.1f}, {liner_bb.max.Z:.1f}] mm OK")

    # Verify Umbilical Tower access bridge connects Main Mount Catwalk to Tower
    bridge = find_part(pad, "tower_access_bridge_deck")
    catwalk = find_part(pad, "mount_service_catwalk")
    d_bridge = closest_points(bridge, catwalk).distance
    print(f"Tower access bridge <-> Main catwalk distance: {d_bridge:.4f} mm")
    assert d_bridge < 1.0

    # Verify Dedicated Vertical Raptor Bay engine clears thrust deck & deflector
    bay_raptor = find_part(pad, "bay_raptor_test_article")
    r_bb = bay_raptor.bounding_box()
    print(f"Raptor Bay Engine bounds: X=[{r_bb.min.X:.1f}, {r_bb.max.X:.1f}], Z=[{r_bb.min.Z:.1f}, {r_bb.max.Z:.1f}]")
    assert abs((r_bb.min.X + r_bb.max.X) / 2.0 - D.RAPTOR_BAY_X) < 1.0
    raptor_gantry = find_part(pad, "raptor_stand_gantry_structure")
    ov_rap = overlap_volume(bay_raptor.solids()[0], raptor_gantry.solids()[0])
    print(f"Bay Raptor <-> Thrust deck gantry overlap: {ov_rap:.4f} mm^3")
    assert ov_rap < 1.0

    print("\n=== 2. Inspecting Super Heavy 33-Engine Static Fire Configuration ===")
    sh = pad_super_heavy_test().shape
    booster_hull = find_part(sh, "booster_stainless_hull")
    sh_engines = [p for p in leaves(sh) if p.label and p.label.startswith("booster_raptor_")]
    print(f"Booster engine count: {len(sh_engines)}")
    assert len(sh_engines) == 33, f"Expected 33 Raptor engines, found {len(sh_engines)}"

    # Check Booster rests flush on Clamp 01 anvil (Z=12,850) with zero overlap
    clamp1 = find_part(sh, "clamp_arm_01")
    d_b_clamp = closest_points(booster_hull, clamp1).distance
    ov_b_clamp = overlap_volume(booster_hull.solids()[0], clamp1.solids()[0])
    print(f"Booster hull <-> Clamp 01: dist={d_b_clamp:.4f} mm, overlap={ov_b_clamp:.4f} mm^3")
    assert d_b_clamp < 0.1
    assert ov_b_clamp < 1.0

    # Check Booster QD receptacle <-> BQD Swing Arm alignment & clearance
    bqd_arm = find_part(sh, "bqd_swing_arm")
    bqd_rec = find_part(sh, "booster_qd_receptacle")
    d_bqd = closest_points(bqd_arm, bqd_rec).distance
    ov_bqd = overlap_volume(bqd_arm.solids()[0], bqd_rec.solids()[0])
    print(f"BQD Swing Arm <-> Booster QD port: dist={d_bqd:.1f} mm, overlap={ov_bqd:.4f} mm^3")
    assert d_bqd < 250.0 and ov_bqd < 1.0

    # Check outer Raptor engine clears bore liner
    sh_liner = find_part(sh, "mount_bore_blast_liner")
    outer_raptor = find_part(sh, "booster_raptor_outer_14")
    d_eng_bore = closest_points(outer_raptor, sh_liner).distance
    print(f"Booster outer Raptor <-> Bore liner clearance: {d_eng_bore:.1f} mm")
    assert d_eng_bore > 150.0

    print("\n=== 3. Inspecting Starship Upper Stage (Ship) 6-Engine Configuration ===")
    sp = pad_starship_ship_test().shape
    ship_hull = find_part(sp, "ship_stainless_hull")
    adapter_barrel = find_part(sp, "ship_adapter_barrel")
    load_cells = find_part(sp, "ship_thrust_load_cells")
    rvac_shrouds = find_part(sp, "rvac_exhaust_blast_shrouds")

    # Ship rests flush on adapter load cells with zero overlap
    d_s_lc = closest_points(ship_hull, load_cells).distance
    ov_s_lc = overlap_volume(ship_hull.solids()[0], load_cells.solids()[0])
    print(f"Ship hull <-> Adapter load cells: dist={d_s_lc:.4f} mm, overlap={ov_s_lc:.4f} mm^3")
    assert d_s_lc < 0.1 and ov_s_lc < 1.0

    # Adapter locks cleanly into main clamp 01
    sp_clamp1 = find_part(sp, "clamp_arm_01")
    d_ad_cl = closest_points(adapter_barrel, sp_clamp1).distance
    ov_ad_cl = overlap_volume(adapter_barrel.solids()[0], sp_clamp1.solids()[0])
    print(f"Ship Adapter <-> Main Clamp 01: dist={d_ad_cl:.4f} mm, overlap={ov_ad_cl:.4f} mm^3")
    assert d_ad_cl < 0.1 and ov_ad_cl < 1.0

    # RVac engine bells clear the curved RVac blast shrouds
    rvac1 = find_part(sp, "ship_raptor_vac_1")
    d_rvac_shroud = closest_points(rvac1, rvac_shrouds).distance
    ov_rvac_shroud = overlap_volume(rvac1.solids()[0], rvac_shrouds.solids()[0])
    print(f"Ship RVac 1 <-> RVac Blast Shroud: dist={d_rvac_shroud:.1f} mm, overlap={ov_rvac_shroud:.4f} mm^3")
    assert d_rvac_shroud > 80.0 and ov_rvac_shroud < 1.0

    # SQD Swing Arm mated cleanly to Ship QD receptacle
    sqd_arm = find_part(sp, "sqd_swing_arm")
    sqd_rec = find_part(sp, "ship_qd_receptacle")
    d_sqd = closest_points(sqd_arm, sqd_rec).distance
    ov_sqd = overlap_volume(sqd_arm.solids()[0], sqd_rec.solids()[0])
    print(f"SQD Swing Arm <-> Ship QD port: dist={d_sqd:.1f} mm, overlap={ov_sqd:.4f} mm^3")
    assert d_sqd < 250.0 and ov_sqd < 1.0

    # Verify cross-subsystem clearances (deluge riser vs legs/foundation, cryo risers vs Raptor gantry, bunker vs lightning tower)
    deluge_hdr = find_part(pad, "deluge_high_pressure_headers")
    ov_del_legs = overlap_volume(deluge_hdr.solids()[0], legs.solids()[0])
    ov_del_fnd = overlap_volume(deluge_hdr.solids()[0], foundation.solids()[0])
    print(f"Deluge headers <-> Mount legs overlap: {ov_del_legs:.4f} mm^3 | <-> Foundation: {ov_del_fnd:.4f} mm^3")
    assert ov_del_legs < 1.0 and ov_del_fnd < 1.0

    lox_pipe = find_part(pad, "lox_cryo_transfer_piping")
    lch4_pipe = find_part(pad, "lch4_cryo_transfer_piping")
    ov_lox_rap = overlap_volume(lox_pipe.solids()[0], raptor_gantry.solids()[0])
    ov_ch4_rap = overlap_volume(lch4_pipe.solids()[0], raptor_gantry.solids()[0])
    print(f"Cryo risers <-> Raptor gantry overlap: LOX={ov_lox_rap:.4f}, LCH4={ov_ch4_rap:.4f} mm^3")
    assert ov_lox_rap < 1.0 and ov_ch4_rap < 1.0

    bunker = find_part(pad, "daq_telemetry_bunker")
    lt4 = find_part(pad, "lightning_tower_4")
    d_bunk_lt = closest_points(bunker, lt4).distance
    print(f"DAQ Bunker <-> Lightning Tower 4 clearance: {d_bunk_lt:.1f} mm")
    assert d_bunk_lt > 500.0

    # Verify zero inverted (negative volume) solids across static_fire_pad
    neg_solids = []
    for path, leaf in leaves(pad, paths=True):
        for s in leaf.solids():
            if s.volume <= 0:
                neg_solids.append((path, s.volume))
    print(f"Negative-volume solids in static_fire_pad: {len(neg_solids)}")
    assert not neg_solids, f"Inverted solids found: {neg_solids}"

    print("\nALL GEOMETRIC & INTERFACE VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    check_pad()
