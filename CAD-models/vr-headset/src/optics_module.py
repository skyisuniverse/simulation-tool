"""Pancake optical lens stacks, micro-OLED displays, eye-tracking IR rings, and twin-rail IPD stage."""

import math
import build123d as bd
from bd_materials import glass, metals
from cad import model
from cad.build123d import materials

import dims

# Twin parallel upper steel guide rail coordinates (strictly above nose bridge & clear of bulkhead/blowers)
RAIL_Z = 26.2
RAIL_Y_REAR = -15.2
RAIL_Y_FRONT = -20.0
RAIL_R = 1.35
RAIL_HALF_LEN = 54.0


def _make_optical_lens_material():
    mat = glass.borosilicate()
    mat.pbr = mat.pbr.override(
        transmission=1.0,
        roughness=0.015,
        ior=1.56,
        clearcoat=1.0,
        clearcoat_roughness=0.01,
    )
    return mat


def _build_pancake_unit(side: str) -> bd.Compound:
    """Build one complete pancake optical lens stack + micro-OLED + IR eye-tracking ring + IPD carriage.

    Constructed at its nominal IPD world position: X = ±IPD_NOMINAL/2, Z = 0.
    """
    sx = 1.0 if side == "left" else -1.0
    cx = sx * (dims.IPD_NOMINAL / 2.0)

    # Local frame: centered at (cx, 0, 0), cylinder axis along +Y (revolve/rotate X by -90 so +Z -> +Y)
    rot_to_y = bd.Rotation(-90, 0, 0)

    # 1. Stepped matte-black anodized optical barrel (Y = -17.5 to +4.0 mm)
    # Main cylindrical body (R = 22.6 mm, Y = -17.5 to +0.5 mm)
    main_cyl = (
        bd.Pos(cx, -17.5, 0.0)
        * rot_to_y
        * bd.Cylinder(22.6, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Tapered comfort eyepiece rim (Y = +0.5 to +4.0 mm, tapering smoothly from R=22.6 to R=21.2)
    eyepiece_cone = (
        bd.Pos(cx, 0.5, 0.0)
        * rot_to_y
        * bd.Cone(22.6, 21.2, 3.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    barrel_solid = main_cyl + eyepiece_cone

    # Hollow optical bore (R = 19.2 mm through entire stack)
    bore = (
        bd.Pos(cx, -18.5, 0.0)
        * rot_to_y
        * bd.Cylinder(19.2, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Upper linear guide carriage saddle rising cleanly from top of barrel to the twin steel IPD rails
    saddle_y_mid = (RAIL_Y_REAR + RAIL_Y_FRONT) / 2.0  # -17.6 mm
    saddle_depth = (RAIL_Y_REAR - RAIL_Y_FRONT) + 4.4  # 9.2 mm -> Y = -22.2 to -13.0 (wait: keep Y >= -21.5)
    saddle = bd.Pos(cx, saddle_y_mid, 25.0) * bd.Box(14.0, 8.2, 7.6)
    saddle = saddle.fillet(1.4, saddle.edges().filter_by(bd.Axis.X))

    barrel = (barrel_solid + saddle) - bore

    # Bore twin linear bushing holes through the carriage saddle (R = 2.05 mm for bronze bushings)
    bushing_bores = []
    for ry in (RAIL_Y_FRONT, RAIL_Y_REAR):
        bushing_bores.append(
            bd.Pos(cx, ry, RAIL_Z) * bd.Rotation(0, 90, 0) * bd.Cylinder(2.05, 18.0)
        )
    barrel = barrel - bushing_bores
    barrel.label = f"optics_barrel_{side}"
    barrel.material = materials.anodized_black()
    barrel.color = dims.COL_BEZEL_BLACK

    # 2. Twin precision bronze linear guide bushings seated in the carriage saddle (ID 1.48 > rail 1.35 -> 0.13 mm running clearance)
    bushings = []
    for bname, ry in (("front", RAIL_Y_FRONT), ("rear", RAIL_Y_REAR)):
        b_out = bd.Cylinder(2.0, 14.4)
        b_in = bd.Cylinder(RAIL_R + 0.15, 15.0)
        bush = bd.Pos(cx, ry, RAIL_Z) * bd.Rotation(0, 90, 0) * (b_out - b_in)
        bush.label = f"ipd_bushing_{bname}_{side}"
        bush.material = metals.bronze()
        bush.color = "#c59657"
        bushings.append(bush)

    # 3. Rear Pancake Meniscus Eyepiece Lens (convex eye-facing dome at Y = +0.4..+3.1 mm)
    lens_cyl = (
        bd.Pos(cx, 0.2, 0.0)
        * rot_to_y
        * bd.Cylinder(18.95, 3.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    lens_sphere = bd.Pos(cx, -34.5, 0.0) * bd.Sphere(37.6)
    eyepiece_lens = lens_cyl & lens_sphere
    assert eyepiece_lens.solids(), "Eyepiece lens empty"
    eyepiece_lens.label = f"pancake_eyepiece_lens_{side}"
    eyepiece_lens.material = _make_optical_lens_material()
    eyepiece_lens.color = dims.COL_OPTICAL_GLASS

    # 4. Internal Folded Polarizing Pancake Optical Element (Y = -7.2..-5.2 mm, clear air gap behind eyepiece)
    mid_optic = (
        bd.Pos(cx, -7.2, 0.0)
        * rot_to_y
        * bd.Cylinder(18.95, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    mid_optic.label = f"pancake_mid_optic_{side}"
    mid_optic.material = _make_optical_lens_material()
    mid_optic.color = "#c4e2f5"

    # 5. High-Density 1.3" Micro-OLED Display Assembly (Y = -16.4..-14.6 mm, inside front of barrel)
    oled_w = 25.0
    oled_substrate = bd.Pos(cx, -15.7, 0.0) * bd.Box(oled_w, 1.4, oled_w)
    oled_substrate.label = f"micro_oled_substrate_{side}"
    oled_substrate.material = materials.soldermask_matte_black()
    oled_substrate.color = "#1a1f28"

    # Active emissive micro-OLED face (0.2 mm proud on +Y side toward lenses)
    oled_active = bd.Pos(cx, -14.8, 0.0) * bd.Box(22.4, 0.35, 22.4)
    oled_active.label = f"micro_oled_emitter_{side}"
    oled_active.material = _make_optical_lens_material()
    oled_active.color = dims.COL_OLED_ACTIVE

    # 6. Copper Micro-OLED Thermal Spreader Backing Plate (Y = -17.9..-16.6 mm, clean gap from substrate)
    spreader = (
        bd.Pos(cx, -17.8, 0.0)
        * rot_to_y
        * bd.Cylinder(18.4, 1.1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spreader.label = f"oled_copper_spreader_{side}"
    spreader.material = metals.copper()
    spreader.color = "#c8754a"

    # 7. Eye-Tracking IR LED Ring (8 micro-IR diodes around eyepiece perimeter at Y = +4.05 mm)
    ir_leds = []
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0 + math.pi / 8.0
        lx = cx + 20.1 * math.cos(ang)
        lz = 20.1 * math.sin(ang)
        led = (
            bd.Pos(lx, 4.02, lz)
            * rot_to_y
            * bd.Cylinder(0.65, 0.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        led.label = f"eye_track_ir_led_{side}_{i + 1}"
        led.material = materials.led_lens("red", diffused=False)
        led.color = dims.COL_IR_LED
        ir_leds.append(led)

    # Miniature IR Eye-Tracking Camera seated on lower-inner rim of eyepiece
    et_x = cx - sx * 13.8
    et_z = -14.2
    et_cam = (
        bd.Pos(et_x, 4.02, et_z)
        * rot_to_y
        * bd.Cylinder(1.3, 0.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    et_cam.label = f"eye_track_cam_{side}"
    et_cam.material = _make_optical_lens_material()
    et_cam.color = "#202b3d"

    children = [
        barrel,
        *bushings,
        eyepiece_lens,
        mid_optic,
        oled_substrate,
        oled_active,
        spreader,
        *ir_leds,
        et_cam,
    ]
    return bd.Compound(children=children, label=f"optics_module_{side}")


@model
def optics_left():
    """Left (wearer's left, +X) pancake optical module with micro-OLED & IPD carriage."""
    return _build_pancake_unit("left")


@model
def optics_right():
    """Right (wearer's right, -X) pancake optical module with micro-OLED & IPD carriage."""
    return _build_pancake_unit("right")


@model
def ipd_rail_frame():
    """Twin hardened stainless steel IPD guide rails, center lead-screw, and end-clamp brackets."""
    parts = []
    # Twin horizontal precision ground steel guide rods
    for rname, ry in (("front", RAIL_Y_FRONT), ("rear", RAIL_Y_REAR)):
        rod = (
            bd.Pos(0.0, ry, RAIL_Z)
            * bd.Rotation(0, 90, 0)
            * bd.Cylinder(RAIL_R, 2.0 * RAIL_HALF_LEN)
        )
        rod.label = f"ipd_guide_rail_{rname}"
        rod.material = metals.stainless()
        rod.color = "#cfd5dd"
        parts.append(rod)

    # Central horizontal IPD lead-screw bar running between the two steel guide rods (clears bushings at 58 mm IPD)
    lead_y = (RAIL_Y_FRONT + RAIL_Y_REAR) / 2.0
    lead_screw = (
        bd.Pos(0.0, lead_y, RAIL_Z)
        * bd.Rotation(0, 90, 0)
        * bd.Cylinder(1.0, 42.0)
    )
    lead_screw.label = "ipd_center_leadscrew"
    lead_screw.material = metals.brass()
    lead_screw.color = "#d4af5e"
    parts.append(lead_screw)

    # Left & right CNC magnesium end-clamp blocks holding both steel rails cleanly inside cavity
    for side, sx in (("left", 1.0), ("right", -1.0)):
        blk = bd.Pos(sx * (RAIL_HALF_LEN + 1.8), lead_y, RAIL_Z) * bd.Box(3.4, 9.2, 6.4)
        blk = blk.fillet(1.0, blk.edges().filter_by(bd.Axis.X))
        blk.label = f"ipd_rail_mount_{side}"
        blk.material = metals.magnesium()
        blk.color = "#606772"
        parts.append(blk)

    return bd.Compound(children=parts, label="ipd_rail_assembly")


@model
def optics_subsystem_preview():
    """Standalone preview of both pancake optical units on their twin steel IPD guide rails."""
    return bd.Compound(
        children=[
            ipd_rail_frame().shape,
            optics_left().shape,
            optics_right().shape,
        ],
        label="optics_subsystem_preview",
    )


if __name__ == "__main__":
    optics_subsystem_preview()
