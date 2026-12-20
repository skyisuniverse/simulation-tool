"""CNC-machined 6061-T6 aluminum exoskeleton chassis for the humanoid robot battery pack.

Features:
- Unibody structural frame with dual isolated bays (lower 14S8P cell bay, upper BMS/PDU bay)
- Internal 6 mm structural bulkhead with HV B- riser and BMS sense-bus pass-through slots
- Integral BMS PCB rear-mounting standoffs
- Left/right horizontal torso-bay slide-in guide rail tracks & aerospace weight-relief pockets
- Bottom lateral shear key datum slot
- Top latch crown with recessed carry-handle pocket, coaxial pivot journals,
  left/right locking pawl guide bores, and ePTFE breather / burst-vent port
- 36x M4 threaded perimeter cover mounting bores (18 front, 18 rear)
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

from lib.spec import (
    BMS_BAY_HEIGHT,
    BMS_BAY_Z_MAX,
    BMS_BAY_Z_MID,
    BMS_BAY_Z_MIN,
    BMS_PCB_Y_BACK,
    BOLT_X_SIDE,
    BOLT_X_TOP_BOT,
    BOLT_Z_BOT,
    BOLT_Z_SIDES,
    BOLT_Z_TOP,
    BULKHEAD_THICKNESS,
    CAVITY_HALF_W,
    CAVITY_WIDTH,
    CELL_BAY_HEIGHT,
    CELL_BAY_Z_MAX,
    CELL_BAY_Z_MIN,
    FRAME_DEPTH,
    FRAME_HALF_Y,
    GUIDE_RAIL_DEPTH,
    GUIDE_RAIL_H,
    GUIDE_RAIL_Z,
    HANDLE_PIVOT_Y,
    HANDLE_PIVOT_Z,
    HANDLE_POCKET_HALF_W,
    LATCH_CROWN_Z_MIN,
    PACK_HALF_W,
    PACK_HEIGHT,
    PACK_WIDTH,
    PAWL_SLOT_Y,
    PAWL_SLOT_Z,
    PAWL_Y,
    PAWL_Z,
)


def _perimeter_bolt_xz() -> list[tuple[float, float]]:
    """Return all 18 (x, z) cover mounting bolt locations."""
    pts: list[tuple[float, float]] = []
    for z in BOLT_Z_SIDES:
        pts.append((-BOLT_X_SIDE, z))
        pts.append((BOLT_X_SIDE, z))
    for x in BOLT_X_TOP_BOT:
        pts.append((x, BOLT_Z_BOT))
        pts.append((x, BOLT_Z_TOP))
    return pts


def build_chassis():
    """Construct the unibody 6061-T6 CNC aluminum exoskeleton frame."""
    # 1. Outer XZ profile extruded along Y (-FRAME_HALF_Y .. +FRAME_HALF_Y)
    #    Includes 6 mm bottom lead-in chamfers and 8 mm top crown shoulder chamfers
    c_bot = 6.0
    c_top = 8.0
    hw = PACK_HALF_W
    h = PACK_HEIGHT

    outer_pts = [
        (-hw + c_bot, 0.0),
        (hw - c_bot, 0.0),
        (hw, c_bot),
        (hw, h - c_top),
        (hw - c_top, h),
        (-hw + c_top, h),
        (-hw, h - c_top),
        (-hw, c_bot),
    ]
    outer_face = bd.Plane.XZ * bd.Face(bd.Wire.make_polygon(outer_pts, close=True))

    # Subtract the two main cavities and the top recessed handle pocket in 2D before extruding
    # Note: Plane.XZ has X along +X, Y along +Z, and normal along -Y.
    # Let's extrude explicitly along (0, 1, 0) from Y = -FRAME_HALF_Y.
    cell_cav = bd.Pos(0, 0, (CELL_BAY_Z_MIN + CELL_BAY_Z_MAX) / 2.0) * (
        bd.Plane.XZ * bd.RectangleRounded(CAVITY_WIDTH, CELL_BAY_HEIGHT, 3.0)
    )
    bms_cav = bd.Pos(0, 0, BMS_BAY_Z_MID) * (
        bd.Plane.XZ * bd.RectangleRounded(CAVITY_WIDTH, BMS_BAY_HEIGHT, 3.0)
    )
    # Handle pocket cuts cleanly through the top crown from LATCH_CROWN_Z_MIN to PACK_HEIGHT + 2
    pocket_h = (PACK_HEIGHT - LATCH_CROWN_Z_MIN) + 4.0
    pocket_z_mid = LATCH_CROWN_Z_MIN + pocket_h / 2.0
    handle_pocket = bd.Pos(0, 0, pocket_z_mid) * (
        bd.Plane.XZ * bd.Rectangle(2.0 * HANDLE_POCKET_HALF_W, pocket_h)
    )

    profile_2d = outer_face - cell_cav - bms_cav - handle_pocket
    frame = bd.extrude(
        bd.Pos(0, -FRAME_HALF_Y, 0) * profile_2d,
        amount=FRAME_DEPTH,
        dir=(0, 1, 0),
    )

    # 2. Add integral BMS PCB rear-mounting standoffs (4 corner tabs inside BMS bay)
    #    PCB rear face sits at Y = BMS_PCB_Y_BACK (+12.0), X in [-97, +97], Z in [306, 346].
    #    Tabs extend from side walls (+/-110) inward to +/-93, spanning Y = +12.0 .. +22.0.
    standoffs = []
    for sx in (-1.0, 1.0):
        for sz in (311.0, 341.0):
            # Tab overlaps side wall by 1 mm for clean fusion
            tab_w = 18.0  # 111 down to 93
            tab_x = sx * (CAVITY_HALF_W + 1.0 - tab_w / 2.0)
            tab = bd.Pos(tab_x, BMS_PCB_Y_BACK + 5.0, sz) * bd.Box(tab_w, 10.0, 8.0)
            standoffs.append(tab)
    frame = frame + standoffs

    # 3. Prepare all subtractive machined features and batch-cut cleanly
    cuts = []

    # 3a. Bulkhead pass-through slots (Z = 296 .. 302)
    #     Left (-X): HV B- insulated copper riser channel (X = -109.5 .. -100.5, Y = -38.5 .. -16.0)
    cuts.append(
        bd.Pos(-105.0, (-38.5 + -16.0) / 2.0, CELL_BAY_Z_MAX + BULKHEAD_THICKNESS / 2.0)
        * bd.Box(9.0, 22.5, BULKHEAD_THICKNESS + 2.0)
    )
    #     Right (+X): B+ power riser + BMS balance sense bus (X = +100.5 .. +109.5, Y = -38.5 .. +12.0)
    cuts.append(
        bd.Pos(105.0, (-38.5 + 12.0) / 2.0, CELL_BAY_Z_MAX + BULKHEAD_THICKNESS / 2.0)
        * bd.Box(9.0, 50.5, BULKHEAD_THICKNESS + 2.0)
    )

    # 3b. Horizontal torso-bay slide-in guide rail tracks on +/-X outer flanks
    for sx in (-1.0, 1.0):
        for rz in GUIDE_RAIL_Z:
            # Recessed 3 mm deep into +/-118 outer wall
            cuts.append(
                bd.Pos(sx * (PACK_HALF_W - GUIDE_RAIL_DEPTH / 2.0 + 0.5), 0.0, rz)
                * bd.Box(GUIDE_RAIL_DEPTH + 1.0, FRAME_DEPTH + 2.0, GUIDE_RAIL_H)
            )

    # 3c. Aerospace CNC weight-relief pockets on outer +/-X flanks (between bolts and rails)
    for sx in (-1.0, 1.0):
        for pz in (132.0, 204.0):
            pocket = (
                bd.Pos(sx * (PACK_HALF_W - 1.25 + 0.5), 0.0, pz)
                * bd.Box(3.5, 48.0, 46.0)
            )
            cuts.append(pocket)

    # 3d. Bottom lateral shear key datum slot (Z = 0 .. 4.0, Y = -40 .. +20)
    cuts.append(
        bd.Pos(0.0, -10.0, 1.5)
        * bd.Box(28.0, 62.0, 5.0)
    )

    # 3e. Left & right top locking pawl guide bores (X = +/-71 .. +/-119, Y in [-6.5, +6.5], Z in [361.5, 372.5])
    for sx in (-1.0, 1.0):
        slot_len = PACK_HALF_W - 71.0 + 2.0
        slot_cx = sx * (71.0 + slot_len / 2.0)
        cuts.append(
            bd.Pos(slot_cx, PAWL_Y, PAWL_Z)
            * bd.Box(slot_len, PAWL_SLOT_Y, PAWL_SLOT_Z)
        )

    # 3f. Coaxial handle pivot axle bearing bores (D = 6.4 mm, X = +/-67 .. +/-84 at Y=20, Z=367)
    for sx in (-1.0, 1.0):
        bore = (
            bd.Pos(sx * 75.5, HANDLE_PIVOT_Y, HANDLE_PIVOT_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(3.2, 18.0)
        )
        cuts.append(bore)

    # 3g. Top right pressure-equalization / thermal burst vent bore (recessed flush at X=+96, Y=+22)
    vent_port = (
        bd.Pos(96.0, 22.0, BMS_BAY_Z_MAX + 13.0)
        * bd.Cylinder(5.0, 30.0)
    )
    vent_cbore = (
        bd.Pos(96.0, 22.0, PACK_HEIGHT - 2.5)
        * bd.Cylinder(7.6, 7.0)
    )
    cuts.extend([vent_port, vent_cbore])

    # 3h. BMS PCB standoff M3 mounting holes (D = 2.6 mm, 8 mm deep along +Y from Y = +12.0)
    for sx in (-1.0, 1.0):
        for sz in (311.0, 341.0):
            cuts.append(
                bd.Pos(sx * 95.5, BMS_PCB_Y_BACK + 4.0, sz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(1.3, 9.0)
            )

    # 3i. 36x M4 perimeter cover threaded holes (D = 3.3 mm tap drill, 10 mm deep from +/-FRAME_HALF_Y)
    for bx, bz in _perimeter_bolt_xz():
        # Front (-Y) tapped hole
        cuts.append(
            bd.Pos(bx, -FRAME_HALF_Y + 4.5, bz)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(1.65, 11.0)
        )
        # Rear (+Y) tapped hole
        cuts.append(
            bd.Pos(bx, FRAME_HALF_Y - 4.5, bz)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(1.65, 11.0)
        )

    frame = frame - cuts

    # Verify geometry envelope & soundness
    assert frame.solids(), "Chassis frame Boolean resulted in empty geometry"
    bb = frame.bounding_box()
    assert abs(bb.size.X - PACK_WIDTH) < 0.05, f"Unexpected chassis X: {bb.size.X}"
    assert abs(bb.size.Y - FRAME_DEPTH) < 0.05, f"Unexpected chassis Y: {bb.size.Y}"
    assert abs(bb.size.Z - PACK_HEIGHT) < 0.05, f"Unexpected chassis Z: {bb.size.Z}"

    frame.label = "chassis_frame"
    frame.material = materials.anodized("#4A5362")
    return frame


def build_breather_vent():
    """Build the recessed stainless ePTFE IP67 pressure-equalization & burst vent plug at (96, 22)."""
    # Seated flush inside the Z=370..376 counterbore (top at Z=375.6, snag-free below 376.0)
    stem = bd.Pos(96.0, 22.0, PACK_HEIGHT - 9.0) * bd.Cylinder(4.8, 7.0)
    flange = bd.Pos(96.0, 22.0, PACK_HEIGHT - 4.3) * bd.Cylinder(7.2, 2.4)
    hex_cap = bd.Pos(96.0, 22.0, PACK_HEIGHT - 3.1) * bd.extrude(
        bd.RegularPolygon(radius=6.0, side_count=6), amount=2.4
    )
    plug = stem + flange + hex_cap
    plug.label = "breather_vent"
    plug.material = metals.stainless()

    # White porous ePTFE membrane inset flush on top of plug (Z = 375.3..375.6)
    membrane = bd.Pos(96.0, 22.0, PACK_HEIGHT - 0.55) * bd.Cylinder(3.6, 0.3)
    membrane.label = "vent_membrane"
    membrane.material = materials.ceramic("white")
    return bd.Compound(children=[plug, membrane], label="vent_assembly")


@model
def chassis():
    """Complete structural exoskeleton frame with IP67 breather/burst vent."""
    frame = build_chassis()
    vent = build_breather_vent()
    return bd.Compound(children=[frame, vent], label="chassis")


if __name__ == "__main__":
    chassis()
