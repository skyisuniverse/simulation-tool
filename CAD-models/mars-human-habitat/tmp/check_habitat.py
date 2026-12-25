"""ARES-IV Martian Surface Habitat — Engineering Geometry & Human-Factors Check Script.

Run with: PYTHONPATH=src cad run tmp/check_habitat.py
"""

from __future__ import annotations

import math

import build123d as bd
from cad.build123d import closest_points, leaves

import spec
from assembly import mars_habitat


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    hab = mars_habitat().shape
    all_leaves = list(leaves(hab, paths=True))
    print(f"Total assembly leaf parts: {len(all_leaves)}")

    # 1. Verify zero inverted solids (every single solid has strictly positive volume)
    inverted = []
    for path, part in all_leaves:
        for s in part.solids():
            if s.volume <= 0:
                inverted.append(("/".join(path), s.volume))
    assert not inverted, f"Inverted solids detected: {inverted}"
    print("CHECK PASS: 0 inverted solids across all leaf parts.")

    # 2. Verify all 6 foundation footpads and deployed EVA boarding ramp rest on Martian ground Z = 0
    for i in range(1, 7):
        pad = find_part(hab, f"footpad_{i}")
        z_min = pad.bounding_box().min.Z
        assert abs(z_min - spec.Z_GROUND) < 1.0, f"footpad_{i} Z_min={z_min}"
    ramp = find_part(hab, "eva_ramp_deck")
    ramp_z_min = ramp.bounding_box().min.Z
    assert abs(ramp_z_min - spec.Z_GROUND) < 1.5, f"EVA boarding ramp toe Z_min={ramp_z_min}"
    print(f"CHECK PASS: All 6 hexapod footpads and EVA ramp toe grounded (ramp Z_min={ramp_z_min:.2f} mm).")

    # 3. Verify Level 1 & Level 2 structural deck elevations and clear headroom
    d1_wood = find_part(hab, "deck1_birch_inlay")
    d2_slab = find_part(hab, "deck2_structural_slab")
    d2_wood = find_part(hab, "deck2_birch_inlay")
    l1_floor_z = d1_wood.bounding_box().max.Z
    l1_ceil_z = d2_slab.bounding_box().min.Z
    l2_floor_z = d2_wood.bounding_box().max.Z
    l1_headroom = l1_ceil_z - l1_floor_z
    assert abs(l1_floor_z - spec.Z_DECK1_FLOOR) < 1.0
    assert abs(l1_headroom - spec.DECK1_HEADROOM) < 1.0
    assert abs(l2_floor_z - spec.Z_DECK2_FLOOR) < 1.0
    print(f"CHECK PASS: Level 1 clear headroom = {l1_headroom:.1f} mm; Level 2 floor = {l2_floor_z:.1f} mm.")

    # 4. Verify positive thermal airgap between pressure hull frames and regolith shield
    hull_shell = find_part(hab, "pressure_vessel_shell")
    hull_frames = find_part(hab, "hull_external_frames")
    regolith = find_part(hab, "regolith_carapace")
    d_hull_shield = closest_points(hull_shell, regolith).distance
    d_frame_shield = closest_points(hull_frames, regolith).distance
    assert d_hull_shield > 120.0, f"Hull-to-regolith gap too narrow: {d_hull_shield:.1f} mm"
    assert d_frame_shield > 120.0, f"Frame-to-regolith gap too narrow: {d_frame_shield:.1f} mm"
    print(
        f"CHECK PASS: Thermal standoff airgap: hull-to-regolith={d_hull_shield:.1f} mm, "
        f"frames-to-regolith={d_frame_shield:.1f} mm."
    )

    # 5. Compute water-wall SPE storm-shelter radiation water volume (liters / m^3)
    water = find_part(hab, "water_wall_bladders")
    water_m3 = water.volume / 1e9
    print(f"METRIC: Water-wall SPE radiation jacket volume = {water_m3:.2f} m^3 ({water_m3 * 1000:.0f} L).")

    # 6. Compute total solar photovoltaic active cell surface area (m^2)
    pv_p = find_part(hab, "solar_wing_port_pv_cells")
    pv_s = find_part(hab, "solar_wing_starboard_pv_cells")
    # Each tile is 11 mm thick -> active top face area ~ volume / 11 mm
    pv_area_m2 = ((pv_p.volume + pv_s.volume) / 11.0) / 1e6
    print(f"METRIC: Active photovoltaic cell area = {pv_area_m2:.2f} m^2.")

    # 7. Compute internal pressurized habitable volume (m^3) from analytical inner envelope
    r_in = spec.R_HULL_IN / 1000.0
    h_cyl = (spec.Z_HULL_CYL_TOP - spec.Z_HULL_CYL_BOT) / 1000.0
    h_dome = (spec.Z_HULL_DOME_TOP - spec.Z_HULL_CYL_TOP - 150.0) / 1000.0
    h_dish = (spec.Z_HULL_CYL_BOT - spec.Z_HULL_BOT - 140.0) / 1000.0
    vol_core_m3 = math.pi * r_in**2 * h_cyl + (2.0 / 3.0) * math.pi * r_in**2 * (h_dome + h_dish)
    vol_airlock_m3 = math.pi * (spec.R_AIRLOCK_IN / 1000.0) ** 2 * ((spec.X_AIRLOCK_END - spec.X_AIRLOCK_START) / 1000.0)
    vol_dock_m3 = math.pi * (spec.R_DOCK_IN / 1000.0) ** 2 * (abs(spec.X_DOCK_END - spec.X_DOCK_START) / 1000.0)
    total_press_m3 = vol_core_m3 + vol_airlock_m3 + vol_dock_m3
    print(
        f"METRIC: Pressurized volume = {total_press_m3:.1f} m^3 "
        f"(core {vol_core_m3:.1f} + airlock {vol_airlock_m3:.1f} + dock {vol_dock_m3:.1f}; "
        f"{total_press_m3 / 4.0:.1f} m^3/crew for 4 crew)."
    )

    bb = hab.bounding_box()
    print(
        f"METRIC: Overall envelope = {bb.size.X/1000:.2f} m (X) x {bb.size.Y/1000:.2f} m (Y) x {bb.size.Z/1000:.2f} m (Z)."
    )


if __name__ == "__main__":
    main()
