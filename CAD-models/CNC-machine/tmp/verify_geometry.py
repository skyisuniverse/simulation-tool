"""Exact geometric verification script for PLASMA-XL 4x8 CNC Plasma Table.

Measures:
  1. Every foot baseplate rests exactly on floor Z = 0.0 mm.
  2. Water pan bottom rests flush (0.0 mm gap) on all 7 support cross-beams.
  3. All 27 sacrificial slats sit level at exact Z_BED = 860.0 mm.
  4. Rollers contact smooth rolled rail faces at 0.0 mm tangency (Y, X, Z).
  5. Exact plasma torch nozzle tip coordinates across all 5 kinematic states:
     - home: inside front-left slat corner, retracted +120 mm above bed (Z = 980.0 mm)
     - center_ready: centered over table at Z = 930.0 mm (+70 mm above bed)
     - pierce_touch: plunged + IHS floating head lifted +8 mm (Z = 868.0 mm)
     - cutting_pass: active 6 mm plate cut height (Z = 866.0 mm)
     - far_corner: inside rear-right slat corner, full plunge right to bed (Z = 860.0 mm)
  6. Torch X & Y stroke covers full 1250 x 2440 mm (4 ft x 8 ft) cutting envelope
     100% INSIDE the water pan & sacrificial slat footprint!
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, posed

from cnc_plasma_machine import plasma_xl_4x8
from lib.specs import PAN_HALF_L, PAN_HALF_W, SLAT_L, SLAT_YS, Z_BED, Z_TRAVEL


def find_part(tree, label: str):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    handle = plasma_xl_4x8()
    doc = handle.shape

    # 1. Floor contact check on all 6 foot plates
    feet = [p for p in leaves(doc) if p.label == "foot_plate"]
    assert len(feet) == 6, f"Expected 6 foot plates, got {len(feet)}"
    for i, f in enumerate(feet):
        z_min = f.bounding_box().min.Z
        assert abs(z_min) < 1e-4, f"Foot {i} floats at Z={z_min}"
    print(f"[PASS] All 6 foot_plate parts rest on floor Z = 0.000 mm")

    # 2. Water pan bottom sits flush on cross-beams
    pan_bot = find_part(doc, "water_pan_bottom")
    for idx in range(1, 8):
        cb = find_part(doc, f"cross_beam_{idx:02d}")
        d = closest_points(pan_bot, cb).distance
        assert d < 1e-3, f"water_pan_bottom gap to cross_beam_{idx:02d} = {d} mm"
    print(f"[PASS] water_pan_bottom seats flush (0.000 mm) on all 7 transverse cross-beams")

    # 3. All 27 slats level at Z_BED = 860.0 mm and seated in comb bars
    comb_c = find_part(doc, "slat_comb_center")
    for idx in range(1, 28):
        slat = find_part(doc, f"slat_{idx:02d}")
        z_max = slat.bounding_box().max.Z
        assert abs(z_max - Z_BED) < 1e-3, f"slat_{idx:02d} top Z={z_max} != {Z_BED}"
        assert closest_points(slat, comb_c).distance < 1e-3
    print(f"[PASS] All 27 sacrificial slats sit level at Z_BED = {Z_BED:.1f} mm and seat in comb bars")

    # 4. Roller tangency on smooth rolled steel guide surfaces (Y, X, Z)
    y_top_flange = [p for path, p in leaves(doc, paths=True)
                    if "y_rail_right" in path and p.label == "y_rail_top_flange"][0]
    y_brg_top = find_part(doc, "y_brg_right_top_front_out")
    y_brg_bot = find_part(doc, "y_brg_right_bot_front_out")
    y_neck_pos = [p for path, p in leaves(doc, paths=True)
                  if "y_rail_right" in path and p.label == "y_rail_neck_web_pos"][0]
    y_brg_side = find_part(doc, "y_side_brg_right_front_out")

    for name, a, b in [
        ("Y-top roller on rolled Y-rail top flange", y_brg_top, y_top_flange),
        ("Y-bot roller on rolled Y-rail underside", y_brg_bot, y_top_flange),
        ("Y-side roller on rolled Y-rail neck web", y_brg_side, y_neck_pos),
        ("X-top roller on rolled X-beam top flange", find_part(doc, "x_brg_top_left_front"), find_part(doc, "x_beam_top_plate")),
        ("X-bot roller on rolled X-beam underside", find_part(doc, "x_brg_bot_left_front"), find_part(doc, "x_beam_bot_plate")),
        ("X-thrust roller on rolled X-beam front web", find_part(doc, "x_thrust_brg_left_front"), find_part(doc, "x_beam_web_front")),
        ("Z-front roller on rolled Z-spine rail", find_part(doc, "z_brg_front_low_left"), find_part(doc, "z_spine_rail_plate")),
        ("Z-side roller on rolled Z-spine web", find_part(doc, "z_side_brg_right"), find_part(doc, "z_spine_web_right")),
    ]:
        dist = closest_points(a, b).distance
        assert dist < 1e-3, f"{name}: gap = {dist:.4f} mm"
    print(f"[PASS] All 8 representative Y/X/Z roller contacts verified at 0.000 mm on rolled steel faces")

    # 5. Kinematic torch-tip envelope across all 5 mechanism states
    state_tips = {}
    for st in ("home", "center_ready", "pierce_touch", "cutting_pass", "far_corner"):
        tree = posed(handle, st)
        nozzle = find_part(tree, "torch_nozzle_copper")
        bb = nozzle.bounding_box()
        tip_x = (bb.min.X + bb.max.X) / 2.0
        tip_y = (bb.min.Y + bb.max.Y) / 2.0
        tip_z = bb.min.Z
        state_tips[st] = (tip_x, tip_y, tip_z)
        # Verify torch stays strictly INSIDE the slat bed & water pan footprint!
        assert abs(tip_x) <= SLAT_L / 2.0, f"{st}: tip_x={tip_x} outside slats +/-{SLAT_L/2}"
        assert SLAT_YS[0] <= tip_y <= SLAT_YS[-1], f"{st}: tip_y={tip_y} outside slats {SLAT_YS[0]}..{SLAT_YS[-1]}"
        assert abs(tip_x) < PAN_HALF_W and abs(tip_y) < PAN_HALF_L
        print(f"  pose {st:14s}: torch tip = ({tip_x:+7.1f}, {tip_y:+7.1f}, {tip_z:6.1f}) mm  [clear above bed: {tip_z - Z_BED:+5.1f} mm]")

    # Verify exact Z travel & IHS floating head heights
    assert abs(state_tips["home"][2] - (Z_BED + Z_TRAVEL)) < 1e-2
    assert abs(state_tips["far_corner"][2] - Z_BED) < 1e-2
    assert abs(state_tips["pierce_touch"][2] - (Z_BED + 8.0)) < 1e-2
    # Verify full 1250 x 2440 mm (4 ft x 8 ft) cutting envelope
    span_x = state_tips["far_corner"][0] - state_tips["home"][0]
    span_y = state_tips["far_corner"][1] - state_tips["home"][1]
    assert abs(span_x - 1250.0) < 1e-2, f"X stroke {span_x} != 1250"
    assert abs(span_y - 2440.0) < 1e-2, f"Y stroke {span_y} != 2440"
    print(f"[PASS] Verified full 4x8 ft cutting envelope ({span_x:.0f} x {span_y:.0f} x {Z_TRAVEL:.0f} mm) 100% inside slat bed & water pan!")


if __name__ == "__main__":
    main()
