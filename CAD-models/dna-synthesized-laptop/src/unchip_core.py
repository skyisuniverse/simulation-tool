"""Postage-stamp 3D-Monolithic CNTFET / 64 TB NRAM Computing Core ('Unchip') and thermal/interconnect buses.

Design grounded in hardware-production-with-dna-(dna-assembled-computer).md:
  - Postage-stamp footprint (24 x 20 mm) 3D vertically stacked CNT/NRAM monolithic die
    containing 50 trillion sub-2nm CNTFETs and 64 TB unified in-memory NRAM.
  - Gold/copper macro-interposer (0.5 g metallized contact pads bridging 1-nm molecular core to macro I/O).
  - Passive diamond-like graphene thermal collector & rear thermal radiator spine (zero fans).
  - Clean planar micro-flex copper-gold interconnect harness routed at Z = 8.80 .. 9.15 mm.
"""

from __future__ import annotations

import build123d as bd
from cad import model

import spec


def _rrect(cx: float, cy: float, w: float, d: float, r: float, z0: float, z1: float) -> bd.Solid:
    face = bd.RectangleRounded(w, d, r)
    solid = bd.extrude(face, amount=z1 - z0)
    return bd.Pos(cx, cy, z0) * solid


@model
def unchip_cnt_die():
    """Postage-stamp 24 x 20 mm 4-tier 3D monolithic CNTFET / 64 TB NRAM core die."""
    cx, cy = spec.CORE_X, spec.CORE_Y

    # 4 stepped vertical DNA-origami monolithic strata (widest at interposer Z=6.2, tapering toward window Z=3.4)
    tiers = [
        (24.0, 20.0, 1.2, 5.40, 6.20),  # Tier 4 (base on interposer)
        (22.4, 18.4, 1.1, 4.70, 5.40),  # Tier 3
        (20.8, 16.8, 1.0, 4.00, 4.70),  # Tier 2
        (19.0, 15.0, 0.9, 3.40, 4.00),  # Tier 1 (visible jewel face through sapphire window)
    ]
    die = _rrect(cx, cy, *tiers[0])
    for w, d, r, z0, z1 in tiers[1:]:
        die = die + _rrect(cx, cy, w, d, r, z0, z1)

    # Fine 4x4 monolithic compute/NRAM zone grid grooves on visible underside face (Z = 3.40 .. 3.54)
    groove_cuts = []
    for gx in (-4.4, 0.0, 4.4):
        groove_cuts.append(bd.Pos(cx + gx, cy, 3.45) * bd.Box(0.28, 13.6, 0.16))
    for gy in (-3.4, 0.0, 3.4):
        groove_cuts.append(bd.Pos(cx, cy + gy, 3.45) * bd.Box(17.6, 0.28, 0.16))

    # Central molecular core micro-emblem recess on visible bottom face
    groove_cuts.append(_rrect(cx, cy, 4.2, 3.2, 0.6, 3.35, 3.55))

    die = (die - groove_cuts).solids()[0]
    die.label = "unchip_cnt_die"
    die.material = spec.mat_cnt_nram_core()
    return die


@model
def unchip_interposer():
    """AlN-graphene macro-interposer substrate (38 x 30 x 1.0 mm) with perimeter gold contact pads."""
    cx, cy = spec.CORE_X, spec.CORE_Y

    sub = _rrect(cx, cy, spec.INTERPOSER_W, spec.INTERPOSER_D, 2.2, spec.INTERPOSER_Z0, spec.INTERPOSER_Z1)
    sub.label = "unchip_interposer_substrate"
    sub.material = spec.mat_ceramic_interposer()

    # 24K Gold metallized macro-contact pads (underside visible through sapphire window + topside pads)
    gold_solids = []
    pad_t = 0.14

    # Underside perimeter pad ring (outside 24x20 die footprint -> |dx|>=13.5 or |dy|>=11.5)
    for i in range(7):
        px = cx - 12.0 + i * 4.0
        for sy in (-1.0, 1.0):
            py = cy + sy * 12.6
            gold_solids.append(bd.Pos(px, py, spec.INTERPOSER_Z0 - pad_t / 2.0) * bd.Box(1.8, 2.2, pad_t))
    for j in range(5):
        py = cy - 8.0 + j * 4.0
        for sx in (-1.0, 1.0):
            px = cx + sx * 16.4
            gold_solids.append(bd.Pos(px, py, spec.INTERPOSER_Z0 - pad_t / 2.0) * bd.Box(2.4, 1.8, pad_t))

    # Corner precision gold alignment fiducial rings on underside (well clear of perimeter pads)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            fx = cx + sx * 16.4
            fy = cy + sy * 12.6
            gold_solids.append(bd.Pos(fx, fy, spec.INTERPOSER_Z0 - pad_t / 2.0) * bd.Cylinder(0.95, pad_t))

    # Central glowing gold-anodized molecular inlay inside the die's underside micro-recess
    gold_solids.append(_rrect(cx, cy, 3.6, 2.6, 0.45, 3.42, 3.53))

    # Topside macro-interconnect gold bond strips along 4 edges (Z = 7.20 .. 7.36)
    # Left/right strips shifted slightly forward (Y = cy - 5.0) to clear radial graphene thermal wings (Y = cy + 6.5)!
    gold_solids.append(bd.Pos(cx - 17.2, cy - 5.0, spec.INTERPOSER_Z1 + 0.08) * bd.Box(2.0, 10.0, 0.16))
    gold_solids.append(bd.Pos(cx + 17.2, cy - 5.0, spec.INTERPOSER_Z1 + 0.08) * bd.Box(2.0, 10.0, 0.16))
    gold_solids.append(bd.Pos(cx, cy - 13.2, spec.INTERPOSER_Z1 + 0.08) * bd.Box(20.0, 2.0, 0.16))
    # Twin rear bond strips flanking the central rear graphene thermal artery (X = +-12.5, clear of X in [-8, +8])
    gold_solids.append(bd.Pos(cx - 12.5, cy + 13.2, spec.INTERPOSER_Z1 + 0.08) * bd.Box(5.6, 2.0, 0.16))
    gold_solids.append(bd.Pos(cx + 12.5, cy + 13.2, spec.INTERPOSER_Z1 + 0.08) * bd.Box(5.6, 2.0, 0.16))

    # Combine gold pads into one clean compound part
    gold_comp = bd.Compound(children=gold_solids, label="unchip_gold_contacts")
    for s in gold_comp.solids():
        s.material = spec.mat_gold_metallized()
    gold_comp.material = spec.mat_gold_metallized()

    return bd.Compound(children=[sub, gold_comp], label="unchip_interposer")


@model
def graphene_thermal_bus():
    """Passive diamond-like graphene thermal collector & rear passive thermal radiator spine.

    Conducts <15 W core heat directly to the rear spine and graphene structural ribs with zero fans.
    """
    cx, cy = spec.CORE_X, spec.CORE_Y

    # Main diamond-like graphene collector block seated flush atop the interposer (Z = 7.20 .. 8.65)
    cap = _rrect(cx, cy, 29.0, 21.0, 2.0, spec.THERMAL_CAP_Z0, 8.65)

    # Radial thermal transfer wings to Left & Right inner structural ribs (Y = cy + 6.0, X = +-14.0 .. +-38.4)
    # Clear of X_RIB_IN inner face (+-38.8) by 0.4 mm and clear of left/right flex drops (Y = cy - 5.0)!
    wing_l = bd.Pos(cx - 26.2, cy + 6.0, 8.075) * bd.Box(24.4, 7.0, 1.15)
    wing_r = bd.Pos(cx + 26.2, cy + 6.0, 8.075) * bd.Box(24.4, 7.0, 1.15)

    # Rear thermal artery passing cleanly between twin rear bond pads (X: -8.0..+8.0) and through Y_RIB_REAR gap (X: -10..+10)
    rear_bridge = bd.Pos(cx, (cy + 10.0 + 99.0) / 2.0, 7.975) * bd.Box(16.0, 99.0 - (cy + 10.0) + 1.0, 1.35)

    # Rear passive graphene thermal radiator spine (X: -140..+140, Y: 98.2..108.0, Z: 2.8..8.65)
    # Strictly inside graphene_rib_frame rear inner perimeter (Y_max = 108.8) and behind Y_RIB_REAR (Y_max = 97.2)!
    rear_spine = _rrect(0.0, 103.1, 280.0, 9.8, 2.2, 2.80, 8.65)

    bus = (cap + wing_l + wing_r + rear_bridge + rear_spine).solids()[0]
    bus.label = "graphene_thermal_bus"
    bus.material = spec.mat_graphene_thermal_bus()
    return bus


@model
def interconnect_harness():
    """Copper-gold micro-flex interconnect ribbons bridging the Unchip to I/O, display & BMS.

    Routed cleanly on the dedicated Z = 8.85 .. 9.15 mm routing plane above batteries (8.50)
    and structural ribs (8.70), and below keyboard/trackpad (9.60), with short vertical drops
    strictly inside the Unchip bay and I/O bays.
    """
    cx, cy = spec.CORE_X, spec.CORE_Y
    rz0, rz1 = 8.85, 9.15
    rt = rz1 - rz0
    rmid = (rz0 + rz1) / 2.0

    ribbons = []

    # 1. Left I/O Flex Ribbon (from Unchip left pad X=-17.2, Y=cy-5.0 out to Left I/O module X=-152.0)
    io_y = cy - 5.0
    drop_z0 = 7.39  # 0.03 mm cleanly above top gold bond strips (Z_top = 7.36)
    l_horiz = bd.Pos((-17.2 - 152.0) / 2.0, io_y, rmid) * bd.Box(152.0 - 17.2 + 2.0, 8.0, rt)
    l_drop_core = bd.Pos(-17.2, io_y, (drop_z0 + rz0) / 2.0) * bd.Box(1.8, 8.0, rz0 - drop_z0 + 0.05)
    l_drop_io = bd.Pos(-151.0, io_y, (8.60 + rz0) / 2.0) * bd.Box(2.0, 8.0, rz0 - 8.60 + 0.05)
    r_left = (l_horiz + l_drop_core + l_drop_io).solids()[0]
    r_left.label = "flex_ribbon_left_io"
    r_left.material = spec.mat_copper_interconnect()
    ribbons.append(r_left)

    # 2. Right I/O Flex Ribbon (from Unchip right pad X=+17.2, Y=cy-5.0 out to Right I/O module X=+152.0)
    r_horiz = bd.Pos((17.2 + 152.0) / 2.0, io_y, rmid) * bd.Box(152.0 - 17.2 + 2.0, 8.0, rt)
    r_drop_core = bd.Pos(17.2, io_y, (drop_z0 + rz0) / 2.0) * bd.Box(1.8, 8.0, rz0 - drop_z0 + 0.05)
    r_drop_io = bd.Pos(151.0, io_y, (8.60 + rz0) / 2.0) * bd.Box(2.0, 8.0, rz0 - 8.60 + 0.05)
    r_right = (r_horiz + r_drop_core + r_drop_io).solids()[0]
    r_right.label = "flex_ribbon_right_io"
    r_right.material = spec.mat_copper_interconnect()
    ribbons.append(r_right)

    # 3. Front BMS / Trackpad / Keyboard Data Bus (from Unchip front pad Y=53.8 forward to Y=-10.0)
    #    Crossbar sits at Y=-10.0 directly beneath the solid aluminum bridge between keyboard (-6) & trackpad (-14),
    #    so no copper peeks through the trackpad gap!
    bms_y = -10.0
    f_horiz = bd.Pos(cx, (53.8 + bms_y) / 2.0, rmid) * bd.Box(14.0, 53.8 - bms_y + 2.0, rt)
    f_drop_core = bd.Pos(cx, 53.8, (drop_z0 + rz0) / 2.0) * bd.Box(14.0, 1.8, rz0 - drop_z0 + 0.05)
    f_bms_bar = bd.Pos(cx, bms_y, rmid) * bd.Box(160.0, 4.0, rt)
    r_front = (f_horiz + f_drop_core + f_bms_bar).solids()[0]
    r_front.label = "flex_ribbon_bms_hid"
    r_front.material = spec.mat_copper_interconnect()
    ribbons.append(r_front)

    # 4. Rear Optical Display Bridge Ribbon (from twin rear pads X=+-12.5, Y=80.2 back toward hinge spine Y=108.0)
    for side, sx in (("left", -1.0), ("right", 1.0)):
        bx = sx * 12.5
        b_horiz = bd.Pos(bx, (80.2 + 108.0) / 2.0, rmid) * bd.Box(4.4, 108.0 - 80.2 + 1.0, rt)
        b_drop = bd.Pos(bx, 80.2, (drop_z0 + rz0) / 2.0) * bd.Box(4.4, 1.8, rz0 - drop_z0 + 0.05)
        r_disp = (b_horiz + b_drop).solids()[0]
        r_disp.label = f"flex_ribbon_display_{side}"
        r_disp.material = spec.mat_copper_interconnect()
        ribbons.append(r_disp)

    return bd.Compound(children=ribbons, label="interconnect_harness")


@model
def unchip_core_assembly():
    """Complete postage-stamp 3D CNT/NRAM Unchip computing core & passive thermal/interconnect system."""
    return bd.Compound(
        children=[
            unchip_cnt_die().shape,
            unchip_interposer().shape,
            graphene_thermal_bus().shape,
            interconnect_harness().shape,
        ],
        label="unchip_core_assembly",
    )


if __name__ == "__main__":
    unchip_core_assembly()
