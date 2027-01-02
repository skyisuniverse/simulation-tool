"""Sculpted CNC titanium/aluminum unibody visor chassis, vents, buttons, and hinge yokes."""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import dims
import lib_shapes
from front_glass import front_glass_assembly

# Rear rim neodymium docking magnet positions (x, z) — all on the solid titanium rim outside cavity
DOCK_MAGNET_COORDS = [
    (0.0, 38.0),      # top brow center
    (73.5, 16.0),     # left upper flank
    (-73.5, 16.0),    # right upper flank
    (61.0, -29.0),    # left lower cheek
    (-61.0, -29.0),   # right lower cheek
]


def _knurled_wheel(radius: float, height: float, grooves: int = 24, groove_r: float = 0.35) -> bd.Solid:
    """Create a precision machined knurled dial cylinder centered in XY, Z in [0, height]."""
    body = bd.Cylinder(
        radius,
        height,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Chamfer top and bottom rim cleanly
    body = body.chamfer(0.45, None, body.edges().filter_by(bd.GeomType.CIRCLE))
    # Subtract radial flutes around outer perimeter
    cuts = []
    for i in range(grooves):
        ang = 2.0 * math.pi * i / grooves
        gx = (radius + groove_r * 0.25) * math.cos(ang)
        gy = (radius + groove_r * 0.25) * math.sin(ang)
        cuts.append(
            bd.Pos(gx, gy, 0.4)
            * bd.Cylinder(
                groove_r,
                height - 0.8,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    return body - cuts


def _build_top_vent_cutouts() -> list[bd.Solid]:
    """9 stadium-shaped thermal exhaust vent slots milled along the top brow of the unibody."""
    slots = []
    for i in range(-4, 5):
        x = i * 6.8
        y_mid = dims.visor_front_y(x, 38.0, radius=dims.R_GLASS_OUTER) + 17.0
        # Pill slot oriented fore-aft
        slot = bd.Pos(x, y_mid, 38.5) * bd.Box(3.0, 10.5, 14.0)
        slot = slot.fillet(1.4, slot.edges().filter_by(bd.Axis.Z))
        slots.append(slot)
    return slots


def _build_bottom_intake_cutouts() -> list[bd.Solid]:
    """Symmetric bottom cheek thermal intake slots drawing cool air up across optics & SoC."""
    slots = []
    for sx in (-1.0, 1.0):
        for idx in range(4):
            x = sx * (27.0 + idx * 7.2)
            # Skip right under the IPD wheel on the right side (-X)
            if sx < 0 and abs(x - dims.IPD_WHEEL_POS[0]) < 8.5:
                continue
            y_mid = dims.visor_front_y(x, -36.0, radius=dims.R_GLASS_OUTER) + 16.0
            slot = bd.Pos(x, y_mid, -38.0) * bd.Box(3.4, 9.5, 12.0)
            slot = slot.fillet(1.5, slot.edges().filter_by(bd.Axis.Z))
            slots.append(slot)
    return slots


def _build_temple_hinge_yoke(side: str) -> bd.Solid:
    """Machined titanium dual-ear hinge clevis welded cleanly onto the outer rear flank of the chassis."""
    sx = 1.0 if side == "left" else -1.0
    hx = sx * dims.TEMPLE_HINGE_X
    hy = dims.TEMPLE_HINGE_Y
    hz = dims.TEMPLE_HINGE_Z

    # Root flange merges smoothly into the outer visor chassis flank (~X = ±78..±82)
    # Two horizontal clevis ears above and below the head-strap arm tongue (tongue height = 10 mm)
    ear_gap = 10.6          # 0.3 mm clearance top and bottom around 10 mm strap hinge tongue
    ear_thick = 4.2
    ear_r = 6.2
    flange_x_inner = sx * 76.5

    ears = []
    for sz in (-1.0, 1.0):
        ez = hz + sz * (ear_gap / 2.0 + ear_thick / 2.0)
        # Round barrel ear at hinge axis + bridging rib inward to visor flank
        cyl = bd.Pos(hx, hy, ez) * bd.Cylinder(ear_r, ear_thick)
        rib_len = abs(hx - flange_x_inner)
        rib_cx = (hx + flange_x_inner) / 2.0
        rib = bd.Pos(rib_cx, hy - 3.5, ez) * bd.Box(rib_len + 2.0, 13.0, ear_thick)
        ears.append(cyl + rib)

    # Vertical root saddle bridging the two ears cleanly against the visor outer wall
    saddle_h = ear_gap + 2.0 * ear_thick
    saddle = bd.Pos(sx * 77.2, hy - 5.5, hz) * bd.Box(7.5, 16.0, saddle_h)
    yoke = ears[0] + ears[1] + saddle

    # Drill coaxial vertical hinge pin bore (Wait: strap_tilt rotates about X axis! Let's check!)
    # IMPORTANT: strap_tilt axis is horizontal along X: Axis((0, TEMPLE_HINGE_Y, TEMPLE_HINGE_Z), (1, 0, 0))!
    # So the hinge clevis ears should sit fore-aft or inner/outer along X!
    # Let's build a TRUE horizontal-X coaxial clevis:
    # A clean cylindrical titanium boss protruding outward along +X/-X from the chassis flank,
    # with an inner collar seated on the chassis and a cylindrical pivot journal extending out!
    return yoke


def _build_coaxial_temple_boss(side: str) -> bd.Solid:
    """Precision cylindrical titanium hinge housing along the horizontal X pivot axis."""
    sx = 1.0 if side == "left" else -1.0
    hy = dims.TEMPLE_HINGE_Y
    hz = dims.TEMPLE_HINGE_Z
    # Seated cleanly on the outer chassis flank from X = ±76.8 out to X = ±83.5 mm
    boss_len = 6.7
    boss_x_start = sx * 76.8

    rot_x = bd.Rotation(0, 90, 0) if sx > 0 else bd.Rotation(0, -90, 0)
    outer_cyl = (
        bd.Pos(boss_x_start, hy, hz)
        * rot_x
        * bd.Cylinder(9.2, boss_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Forward fairing blend rib reaching into curved chassis flank
    fairing = bd.Pos(sx * 79.0, hy - 7.0, hz) * bd.Box(5.6, 15.0, 17.0)
    fairing = fairing.fillet(2.2, fairing.edges().filter_by(bd.Axis.X))

    return outer_cyl + fairing


@model
def visor_frame_body():
    """CNC-machined titanium unibody visor frame with vents, port recesses, and coaxial temple bosses."""
    # 1. Outer double-curved organic visor enclosure
    outer_loft = lib_shapes.sculpted_chassis_blank(inset_mid=0.0, front_taper=1.1, rear_taper=0.7)
    front_bound = lib_shapes.toroidal_solid_from_front(r_outer=dims.R_GLASS_OUTER - 0.15, y_back=45.0)
    rear_cyl = lib_shapes.rear_wrap_cylinder(radius=dims.CHASSIS_REAR_WRAP_R, center_y=dims.CHASSIS_REAR_WRAP_CY)

    outer_body = (outer_loft & front_bound) - rear_cyl
    assert outer_body.solids(), "Outer visor chassis body is empty"

    # 2. Hollow interior cavity + front glass rebate pocket
    # Front glass cutout: inset 3.10 mm from front through internal glass ledge
    glass_pocket_prism = lib_shapes.silhouette_prism(inset=3.10, y_start=-58.0, y_end=-2.0)
    glass_pocket_depth = lib_shapes.toroidal_dome_shell(dims.R_GLASS_OUTER + 4.0, dims.R_GLASS_INNER - 0.15)
    glass_cut = glass_pocket_prism & glass_pocket_depth

    # Main interior cavity: inset 4.2 mm from behind the glass ledge all the way through rear opening
    inner_cavity_loft = lib_shapes.sculpted_chassis_blank(inset_mid=4.2, front_taper=0.6, rear_taper=0.4)
    inner_front_bound = lib_shapes.toroidal_solid_from_front(r_outer=dims.R_GLASS_INNER + 0.3, y_back=45.0)
    inner_cavity = inner_cavity_loft & inner_front_bound

    chassis = outer_body - [glass_cut, inner_cavity]

    # 3. Integrate left & right coaxial temple hinge bosses seamlessly into the unibody
    boss_l = _build_coaxial_temple_boss("left")
    boss_r = _build_coaxial_temple_boss("right")
    # Keep bosses cleanly outside the inner cavity so they don't poke inside
    boss_l = boss_l - inner_cavity
    boss_r = boss_r - inner_cavity
    chassis = chassis + boss_l + boss_r

    # 4. Mill thermal exhaust (top) & intake (bottom) vent slots + control recesses + USB-C port pocket
    cutouts = _build_top_vent_cutouts() + _build_bottom_intake_cutouts()

    # Crown dial collar recess on top-right brow (clears full crown head + stem)
    cx, cy, cz = dims.CROWN_POS
    cutouts.append(bd.Pos(cx, cy, cz - 1.8) * bd.Cylinder(dims.CROWN_R + 0.65, 10.0))

    # Action button recess on top-left brow (clears full button body through roof)
    ax, ay, az = dims.ACTION_BTN_POS
    btn_recess = bd.Pos(ax, ay, az - 1.2) * bd.Box(12.8, 6.2, 10.0)
    btn_recess = btn_recess.fillet(2.6, btn_recess.edges().filter_by(bd.Axis.Z))
    cutouts.append(btn_recess)

    # Bottom IPD thumbwheel recess on underside of right cheek (clears full wheel + stem)
    ix, iy, iz = dims.IPD_WHEEL_POS
    cutouts.append(bd.Pos(ix, iy, iz + 1.4) * bd.Cylinder(dims.IPD_WHEEL_R + 0.65, 10.0))

    # USB-C power/data port slot on lower-left flank (X ~ +79, Y ~ -3, Z ~ -12)
    usbc_cut = bd.Pos(81.0, -3.0, -12.0) * bd.Box(12.0, 9.4, 3.6)
    usbc_cut = usbc_cut.fillet(1.4, usbc_cut.edges().filter_by(bd.Axis.X))
    cutouts.append(usbc_cut)

    # Coaxial stainless pivot shaft bores on left & right temple bosses (radius 3.25 mm)
    for sx in (-1.0, 1.0):
        rot_x = bd.Rotation(0, 90, 0) if sx > 0 else bd.Rotation(0, -90, 0)
        cutouts.append(
            bd.Pos(sx * 77.0, dims.TEMPLE_HINGE_Y, dims.TEMPLE_HINGE_Z)
            * rot_x
            * bd.Cylinder(3.25, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Flush docking magnet counterbore pockets on the rear titanium rim
    for (mx, mz) in DOCK_MAGNET_COORDS:
        my = dims.chassis_rear_y(mx) - 0.8
        cutouts.append(bd.Pos(mx, my, mz) * bd.Rotation(90, 0, 0) * bd.Cylinder(2.0, 3.0))

    chassis = chassis - cutouts
    assert chassis.solids(), "Final chassis solid is empty after cutouts"

    chassis.label = "visor_unibody_frame"
    chassis.material = materials.bead_blasted()
    chassis.color = dims.COL_TITANIUM
    return chassis


@model
def optical_bulkhead():
    """Rear internal optical baffle with stadium slots allowing 58-72 mm IPD barrel travel."""
    # Thin dark graphite bulkhead curved along the rear chassis wrap, recessed 2.2 mm inside rear rim
    rear_outer = lib_shapes.rear_wrap_cylinder(
        radius=dims.CHASSIS_REAR_WRAP_R + 3.8,
        center_y=dims.CHASSIS_REAR_WRAP_CY,
    )
    rear_inner = lib_shapes.rear_wrap_cylinder(
        radius=dims.CHASSIS_REAR_WRAP_R + 2.2,
        center_y=dims.CHASSIS_REAR_WRAP_CY,
    )
    bulkhead_shell = rear_outer - rear_inner
    cavity_prism = lib_shapes.silhouette_prism(inset=4.35, y_start=-30.0, y_end=26.0)
    plate = bulkhead_shell & cavity_prism

    # Stadium slots for left & right pancake optical barrels (barrel R=23.0 -> slot R=23.7, width extra 9 mm for IPD travel)
    slot_cuts = []
    for sx in (-1.0, 1.0):
        # IPD center ranges from 29 to 36 -> midpoint 32.5, half-travel 3.5 mm
        # Stadium length = 2*23.7 + 7.5 = 54.9 mm, height = 47.4 mm
        slot = bd.Pos(sx * 32.5, 0.0, 0.0) * bd.Box(55.4, 50.0, 47.4)
        slot = slot.fillet(23.5, slot.edges().filter_by(bd.Axis.Y))
        slot_cuts.append(slot)

    plate = plate - slot_cuts
    assert plate.solids(), "Optical bulkhead is empty"
    plate.label = "optical_bulkhead"
    plate.material = materials.anodized_black()
    plate.color = dims.COL_BEZEL_BLACK
    return plate


@model
def crown_dial_part():
    """Machined knurled titanium Digital Crown / immersion dial (built at world pose)."""
    cx, cy, cz = dims.CROWN_POS
    dial = _knurled_wheel(dims.CROWN_R, dims.CROWN_H, grooves=24, groove_r=0.35)
    # Subtle concave dimple on top cap for tactile feel
    dimple = bd.Pos(0, 0, dims.CROWN_H + 5.6) * bd.Sphere(6.4)
    dial = dial - dimple
    # Internal stem shaft
    stem = bd.Cylinder(2.4, 3.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    dial = dial + stem
    dial = bd.Pos(cx, cy, cz - 1.5) * dial
    dial.label = "digital_crown"
    dial.material = materials.anodized("silver")
    dial.color = "#dce0e6"
    return dial


@model
def ipd_wheel_part():
    """Bottom-right knurled IPD adjustment thumbwheel (built at world pose)."""
    ix, iy, iz = dims.IPD_WHEEL_POS
    wheel = _knurled_wheel(dims.IPD_WHEEL_R, dims.IPD_WHEEL_H, grooves=20, groove_r=0.32)
    stem = bd.Pos(0, 0, dims.IPD_WHEEL_H) * bd.Cylinder(
        2.2, 4.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    wheel = bd.Pos(ix, iy, iz - dims.IPD_WHEEL_H + 1.4) * (wheel + stem)
    wheel.label = "ipd_thumbwheel"
    wheel.material = materials.anodized("silver")
    wheel.color = dims.COL_TITANIUM_DARK
    return wheel


@model
def visor_chassis_hardware():
    """Static external hardware seated on the visor chassis: action button, USB-C port, vent mesh, docking magnets."""
    parts = []

    # 1. Top-left tactile Action / Capture button
    ax, ay, az = dims.ACTION_BTN_POS
    btn = bd.Box(11.8, 5.2, 3.2)
    btn = btn.fillet(2.2, btn.edges().filter_by(bd.Axis.Z))
    btn = btn.chamfer(0.35, None, btn.edges().filter_by(bd.Axis.Z, reverse=True))
    btn = bd.Pos(ax, ay, az - 0.6) * btn
    btn.label = "action_button"
    btn.material = materials.anodized("silver")
    btn.color = "#dce0e6"
    parts.append(btn)

    # 2. USB-C / Magnetic power port surround & center tongue on left flank
    usbc_bezel_out = bd.Box(2.4, 9.0, 3.2)
    usbc_bezel_out = usbc_bezel_out.fillet(1.2, usbc_bezel_out.edges().filter_by(bd.Axis.X))
    usbc_bezel_in = bd.Box(3.0, 7.6, 2.0)
    usbc_bezel_in = usbc_bezel_in.fillet(0.8, usbc_bezel_in.edges().filter_by(bd.Axis.X))
    usbc_bezel = bd.Pos(78.6, -3.0, -12.0) * (usbc_bezel_out - usbc_bezel_in)
    usbc_bezel.label = "usbc_port_bezel"
    usbc_bezel.material = metals.stainless()
    usbc_bezel.color = dims.COL_TITANIUM_DARK
    parts.append(usbc_bezel)

    usbc_tongue = bd.Pos(77.4, -3.0, -12.0) * bd.Box(2.8, 6.2, 0.7)
    usbc_tongue.label = "usbc_tongue"
    usbc_tongue.material = plastics.pe()
    usbc_tongue.color = dims.COL_VENT_DARK
    parts.append(usbc_tongue)

    # 3. Five flush neodymium docking magnets seated cleanly inside rear titanium rim counterbores
    for idx, (mx, mz) in enumerate(DOCK_MAGNET_COORDS):
        my = dims.chassis_rear_y(mx) - 1.12
        mag = bd.Pos(mx, my, mz) * bd.Rotation(90, 0, 0) * bd.Cylinder(1.4, 0.65)
        mag.label = f"dock_magnet_{idx + 1}"
        mag.material = metals.stainless()
        mag.color = "#9aa2ad"
        parts.append(mag)

    # 4. Left & right stainless coaxial temple pivot axle pins (extend cleanly into strap hinge barrels)
    for side, sx in (("left", 1.0), ("right", -1.0)):
        rot_x = bd.Rotation(0, 90, 0) if sx > 0 else bd.Rotation(0, -90, 0)
        pin = (
            bd.Pos(sx * 79.0, dims.TEMPLE_HINGE_Y, dims.TEMPLE_HINGE_Z)
            * rot_x
            * bd.Cylinder(3.0, 9.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pin.label = f"temple_pivot_pin_{side}"
        pin.material = metals.stainless()
        pin.color = "#adb5bf"
        parts.append(pin)

    return bd.Compound(children=parts, label="chassis_hardware")


@model
def visor_chassis_preview():
    """Standalone preview combining the unibody chassis, front glass, bulkhead, and controls."""
    return bd.Compound(
        children=[
            visor_frame_body().shape,
            optical_bulkhead().shape,
            crown_dial_part().shape,
            ipd_wheel_part().shape,
            visor_chassis_hardware().shape,
            front_glass_assembly().shape,
        ],
        label="visor_chassis_preview",
    )


if __name__ == "__main__":
    visor_chassis_preview()
