"""Articulated audio & counterweight head strap: coaxial side arms, off-ear spatial audio pods,
overhead comfort arch, telescoping rear occipital cradle, counterweight battery pack, and knurled fit dial.
"""

import math
import build123d as bd
from bd_materials import metals, plastics, textile
from cad import model
from cad.build123d import materials

import dims

# Telescoping rail centerline coordinates (strictly parallel to +Y for smooth LinearJoint travel)
RAIL_X = 75.5
RAIL_Z = 6.0
SLEEVE_Y_START = 126.0
SLEEVE_Y_END = 168.0           # 42.0 mm straight telescoping sleeve; cleanly clears occipital cradle at compact_fit (-15 mm)
BLADE_TIP_Y_NOMINAL = 141.5    # At -15 mm compact: 126.5 (> 126); at +20 mm large: 161.5 (< 168.0)!
BLADE_W = 3.4                  # Lateral width of stainless slide blade
BLADE_H = 9.4                  # Vertical height of stainless slide blade
SLOT_CLEARANCE = 0.35          # Running clearance inside sleeve channel

# Spatial audio pod pivot coordinates (coaxial horizontal hinge beneath side arm aligned with ear)
SPEAKER_HINGE_X = 87.8
SPEAKER_HINGE_Y = dims.SPEAKER_Y
SPEAKER_HINGE_Z = -8.2

# Rear fit dial hub coordinates (at nominal extension = 15 mm)
FIT_DIAL_Y = 232.6
FIT_DIAL_Z = 12.0


def _build_side_arm(side: str) -> bd.Compound:
    """Build one sculpted side arm (satin titanium outer shell, inner soft pad, hinge barrel & telescoping sleeve)."""
    sx = 1.0 if side == "left" else -1.0
    hy = dims.TEMPLE_HINGE_Y
    hz = dims.TEMPLE_HINGE_Z

    # 1. Coaxial Temple Hinge Barrel seated cleanly outside chassis boss (X = ±83.85 to ±89.6 -> 0.35 mm axial clearance)
    rot_x = bd.Rotation(0, 90, 0) if sx > 0 else bd.Rotation(0, -90, 0)
    hinge_barrel = (
        bd.Pos(sx * 83.85, hy, hz)
        * rot_x
        * bd.Cylinder(9.2, 5.75, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 2. Curved Front-to-Mid Structural Side Arm sweeping from temple hinge around ear to start of straight sleeve
    # Path centerlines (X, Y, Z): starts at ±87.2 so inner edge (83.9) clears chassis boss (83.5) cleanly
    arm_pts = [
        bd.Vector(sx * 87.2, hy + 2.0, hz),
        bd.Vector(sx * 89.2, 62.0, 2.5),
        bd.Vector(sx * 88.2, 104.0, 4.0),
        bd.Vector(sx * 75.5, SLEEVE_Y_START + 2.0, RAIL_Z),
    ]
    arm_path = bd.Spline(
        *arm_pts,
        tangents=[(0, 1, 0), (0, 1, 0)],
    )
    p0 = arm_pts[0]
    sec_plane = bd.Plane(origin=p0, x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    arm_profile = sec_plane * bd.RectangleRounded(6.6, 19.6, 2.6)
    curved_arm = bd.sweep(arm_profile, arm_path)
    assert curved_arm.solids(), f"Side arm {side} sweep empty"

    # 3. Straight Rear Telescoping Sleeve (Y = SLEEVE_Y_START to SLEEVE_Y_END, strictly parallel to +Y)
    sleeve_len = SLEEVE_Y_END - SLEEVE_Y_START
    sleeve_plane = bd.Plane(
        origin=(sx * RAIL_X, SLEEVE_Y_START, RAIL_Z),
        x_dir=(1, 0, 0),
        z_dir=(0, 1, 0),
    )
    sleeve_outer = bd.extrude(sleeve_plane * bd.RectangleRounded(7.4, 18.2, 2.8), sleeve_len)

    # 4. Sleek integrated speaker clevis mount tab hanging cleanly underneath the mid-arm at Y = SPEAKER_Y
    spk_tab = bd.Pos(sx * SPEAKER_HINGE_X, SPEAKER_HINGE_Y, -5.0) * bd.Box(4.8, 11.0, 12.0)
    spk_tab = spk_tab.fillet(2.2, spk_tab.edges().filter_by(bd.Axis.X))

    arm_shell = hinge_barrel + curved_arm + sleeve_outer + spk_tab

    # Cut coaxial temple pivot bore (R = 3.25 mm > 3.0 mm chassis pin), rear telescoping rail channel, & speaker bore
    pivot_bore = (
        bd.Pos(sx * 82.0, hy, hz)
        * rot_x
        * bd.Cylinder(3.25, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    slot_w = BLADE_W + 2.0 * SLOT_CLEARANCE
    slot_h = BLADE_H + 2.0 * SLOT_CLEARANCE
    rail_slot = bd.Pos(sx * RAIL_X, SLEEVE_Y_START + sleeve_len / 2.0 + 1.0, RAIL_Z) * bd.Box(
        slot_w, sleeve_len + 2.0, slot_h
    )
    spk_bore = (
        bd.Pos(sx * SPEAKER_HINGE_X, SPEAKER_HINGE_Y, SPEAKER_HINGE_Z)
        * bd.Rotation(0, 90, 0)
        * bd.Cylinder(1.8, 10.0)
    )

    arm_shell = arm_shell - [pivot_bore, rail_slot, spk_bore]
    arm_shell.label = f"strap_side_arm_{side}"
    arm_shell.material = materials.bead_blasted()
    arm_shell.color = dims.COL_STRAP_OUTER

    # 5. Decorative Anodized Outer Hinge Medallion Cap sealing outer face of temple joint (0.15 mm clear of arm)
    cap = (
        bd.Pos(sx * 90.65, hy, hz)
        * rot_x
        * bd.Cylinder(7.6, 1.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    cap = cap.chamfer(0.4, None, cap.edges().filter_by(bd.GeomType.CIRCLE))
    cap.label = f"temple_hinge_cap_{side}"
    cap.material = materials.anodized("silver")
    cap.color = dims.COL_TITANIUM_DARK

    # 6. Soft inner temple comfort pad bonded inside the front-to-mid arm (strictly clear of arm inner wall)
    pad_pts = [
        bd.Vector(sx * 81.8, 36.0, 2.2),
        bd.Vector(sx * 83.6, 68.0, 2.8),
        bd.Vector(sx * 82.8, 100.0, 3.8),
    ]
    pad_path = bd.Spline(*pad_pts, tangents=[(0, 1, 0), (0, 1, 0)])
    pad_plane = bd.Plane(origin=pad_pts[0], x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    pad = bd.sweep(pad_plane * bd.RectangleRounded(2.2, 15.0, 0.9), pad_path)
    pad = pad - arm_shell
    assert pad.solids(), f"Side arm pad {side} empty"
    pad.label = f"strap_arm_pad_{side}"
    pad.material = textile.felt()
    pad.color = dims.COL_STRAP_PAD

    return bd.Compound(children=[arm_shell, cap, pad], label=f"side_arm_group_{side}")


def _build_overhead_arch() -> bd.Compound:
    """Ergonomic overhead comfort arch connecting left & right side arms over the crown of the head."""
    ay = dims.CROWN_ARCH_Y
    top_z = dims.CROWN_ARCH_TOP_Z

    # Anchor cleanly just above top edges of left & right side arms at X = ±88.5, Z = +14.65
    arch_pts = [
        bd.Vector(88.5, ay, 14.65),
        bd.Vector(82.0, ay + 1.0, 62.0),
        bd.Vector(52.0, ay + 2.0, 104.0),
        bd.Vector(0.0, ay + 2.5, top_z),
        bd.Vector(-52.0, ay + 2.0, 104.0),
        bd.Vector(-82.0, ay + 1.0, 62.0),
        bd.Vector(-88.5, ay, 14.65),
    ]
    arch_path = bd.Spline(*arch_pts)
    t0 = arch_path.tangent_at(0.0)
    p0_plane = bd.Plane(origin=arch_pts[0], x_dir=bd.Vector(0, 1, 0).cross(t0).normalized(), z_dir=t0)
    arch_shell = bd.sweep(p0_plane * bd.RectangleRounded(4.4, dims.CROWN_ARCH_WIDTH, 1.8), arch_path)
    assert arch_shell.solids(), "Overhead arch sweep empty"
    arch_shell.label = "overhead_arch_band"
    arch_shell.material = textile.woven()
    arch_shell.color = dims.COL_LIGHT_SEAL

    # Plush inner crown comfort cushion nestled cleanly underneath the top span of the arch
    pad_pts = [
        bd.Vector(64.0, ay + 1.6, 84.0),
        bd.Vector(38.0, ay + 2.2, 105.0),
        bd.Vector(0.0, ay + 2.5, top_z - 5.6),
        bd.Vector(-38.0, ay + 2.2, 105.0),
        bd.Vector(-64.0, ay + 1.6, 84.0),
    ]
    pad_path = bd.Spline(*pad_pts)
    tp0 = pad_path.tangent_at(0.0)
    pad_plane = bd.Plane(origin=pad_pts[0], x_dir=bd.Vector(0, 1, 0).cross(tp0).normalized(), z_dir=tp0)
    arch_pad = bd.sweep(pad_plane * bd.RectangleRounded(5.6, dims.CROWN_ARCH_WIDTH - 3.0, 2.4), pad_path)
    arch_pad = arch_pad - arch_shell
    assert arch_pad.solids(), "Overhead arch pad sweep empty"
    arch_pad.label = "overhead_crown_pad"
    arch_pad.material = textile.felt()
    arch_pad.color = dims.COL_CUSHION

    # Sleek anodized titanium anchor clasps seated cleanly above each side arm (Z = 14.6..17.6)
    clasps = []
    for side, sx in (("left", 1.0), ("right", -1.0)):
        clasp = bd.Pos(sx * 88.5, ay, 16.1) * bd.Box(6.8, dims.CROWN_ARCH_WIDTH + 2.8, 3.0)
        clasp = clasp.fillet(1.2, clasp.edges().filter_by(bd.Axis.Z))
        clasp = clasp - arch_shell
        clasp.label = f"overhead_anchor_clasp_{side}"
        clasp.material = materials.anodized("silver")
        clasp.color = dims.COL_TITANIUM_DARK
        clasps.append(clasp)

    return bd.Compound(children=[arch_shell, arch_pad, *clasps], label="overhead_comfort_arch")


@model
def strap_arms_assembly():
    """Complete rigid tilting strap frame: left/right side arms, temple barrels, pads, and overhead arch."""
    return bd.Compound(
        children=[
            _build_side_arm("left"),
            _build_side_arm("right"),
            _build_overhead_arch(),
        ],
        label="strap_arms_frame",
    )


def _build_speaker_pod(side: str) -> bd.Compound:
    """Off-ear directional spatial audio speaker pod pivoted cleanly beside the side arm."""
    sx = 1.0 if side == "left" else -1.0
    hx = sx * SPEAKER_HINGE_X
    hy = SPEAKER_HINGE_Y
    hz = SPEAKER_HINGE_Z

    # Offset cleanly outward (X = ±93.4) so stalk clears both side arm (91.5) and clevis tab (90.2) across ±18°
    px = sx * 93.4
    stalk_pin = (
        bd.Pos(sx * 86.0, hy, hz)
        * (bd.Rotation(0, 90, 0) if sx > 0 else bd.Rotation(0, -90, 0))
        * bd.Cylinder(1.55, 7.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    stalk_arm = bd.Pos(px, hy, hz - 8.2) * bd.Box(3.4, 7.6, 16.5)
    stalk_arm = stalk_arm.fillet(1.3, stalk_arm.edges().filter_by(bd.Axis.X))

    # Pill-shaped acoustic speaker chamber positioned near ear canal (Z = -24.5, Y = +104)
    cz = hz - 16.5
    capsule = bd.Pos(px, hy, cz) * bd.Box(6.6, 26.0, 15.0)
    capsule = capsule.fillet(6.2, capsule.edges().filter_by(bd.Axis.X))
    capsule = capsule.chamfer(1.0, None, capsule.edges().filter_by(bd.Axis.X, reverse=True))

    housing = stalk_pin + stalk_arm + capsule
    # Acoustic driver recess on medial (ear-facing) side
    driver_recess = bd.Pos(px - sx * 2.7, hy, cz) * bd.Box(2.2, 19.0, 9.6)
    driver_recess = driver_recess.fillet(4.2, driver_recess.edges().filter_by(bd.Axis.X))
    housing = housing - driver_recess
    housing.label = f"speaker_housing_{side}"
    housing.material = materials.bead_blasted()
    housing.color = dims.COL_STRAP_OUTER

    # Dark acoustic driver mesh grille seated cleanly inside ear-facing recess
    grille = bd.Pos(px - sx * 2.5, hy, cz) * bd.Box(1.2, 18.2, 8.8)
    grille = grille.fillet(3.8, grille.edges().filter_by(bd.Axis.X))
    grille.label = f"speaker_grille_{side}"
    grille.material = textile.woven()
    grille.color = dims.COL_VENT_DARK

    # Brushed accent badge ring seated cleanly proud of outer face of speaker capsule (0.05 mm clear)
    badge = bd.Pos(px + sx * 3.75, hy, cz) * bd.Box(0.7, 13.0, 5.0)
    badge = badge.fillet(2.1, badge.edges().filter_by(bd.Axis.X))
    badge.label = f"speaker_accent_{side}"
    badge.material = materials.anodized("silver")
    badge.color = dims.COL_TITANIUM_DARK

    return bd.Compound(children=[housing, grille, badge], label=f"spatial_audio_pod_{side}")


@model
def speaker_pod_left():
    """Left (wearer's left, +X) off-ear spatial audio pod."""
    return _build_speaker_pod("left")


@model
def speaker_pod_right():
    """Right (wearer's right, -X) off-ear spatial audio pod."""
    return _build_speaker_pod("right")


@model
def rear_cradle_assembly():
    """Telescoping stainless rails, sculpted occipital support cradle, plush rear pad & counterweight battery pack."""
    parts = []

    # 1. Sculpted Curved Occipital Cradle Shell sweeping around the back of the head (Y ~ 185 -> 219 mm)
    cradle_stations = [
        # (x, y, z, radial_thick, height)
        (RAIL_X, 185.0, RAIL_Z, 6.2, 16.0),
        (68.0, 200.0, 8.0, 6.6, 22.0),
        (42.0, 213.0, 10.5, 7.2, 33.0),
        (0.0, 218.5, 12.0, 7.6, 44.0),
        (-42.0, 213.0, 10.5, 7.2, 33.0),
        (-68.0, 200.0, 8.0, 6.6, 22.0),
        (-RAIL_X, 185.0, RAIL_Z, 6.2, 16.0),
    ]
    spine_pts = [bd.Vector(x, y, z) for (x, y, z, _, _) in cradle_stations]
    spine = bd.Spline(*spine_pts)

    cradle_sections = []
    for idx, (x, y, z, thk, h) in enumerate(cradle_stations):
        u = idx / (len(cradle_stations) - 1)
        tan = spine.tangent_at(u).normalized()
        out_dir = bd.Vector(0, 0, 1).cross(tan).normalized()
        sec_pl = bd.Plane(origin=(x, y, z), x_dir=out_dir, z_dir=tan)
        cradle_sections.append(sec_pl * bd.RectangleRounded(thk, h, 2.6))

    cradle_shell = bd.loft(cradle_sections)
    assert cradle_shell.solids(), "Rear occipital cradle loft empty"
    cradle_shell.label = "occipital_cradle_shell"
    cradle_shell.material = materials.bead_blasted()
    cradle_shell.color = dims.COL_STRAP_OUTER

    # 2. Twin Brushed-Stainless Telescoping Slide Rails trimmed cleanly flush against occipital cradle
    rail_len = 186.0 - BLADE_TIP_Y_NOMINAL
    for side, sx in (("left", 1.0), ("right", -1.0)):
        rail = bd.Pos(sx * RAIL_X, BLADE_TIP_Y_NOMINAL + rail_len / 2.0, RAIL_Z) * bd.Box(
            BLADE_W, rail_len, BLADE_H
        )
        rail = rail.fillet(0.8, rail.edges().filter_by(bd.Axis.Y)) - cradle_shell
        rail.label = f"telescoping_rail_{side}"
        rail.material = metals.stainless()
        rail.color = "#cfd5dd"
        parts.append(rail)

    parts.append(cradle_shell)

    # 3. Plush Contoured Rear Occipital Memory-Foam Pad nestled cleanly on the inner face of the cradle
    pad_stations = [
        (54.0, 197.0, 8.8, 7.5, 22.0),
        (33.0, 205.5, 10.8, 8.5, 31.0),
        (0.0, 208.5, 12.0, 9.0, 39.0),
        (-33.0, 205.5, 10.8, 8.5, 31.0),
        (-54.0, 197.0, 8.8, 7.5, 22.0),
    ]
    pad_spine = bd.Spline(*[bd.Vector(x, y, z) for (x, y, z, _, _) in pad_stations])
    pad_sections = []
    for idx, (x, y, z, thk, h) in enumerate(pad_stations):
        u = idx / (len(pad_stations) - 1)
        tan = pad_spine.tangent_at(u).normalized()
        out_dir = bd.Vector(0, 0, 1).cross(tan).normalized()
        sec_pl = bd.Plane(origin=(x, y, z), x_dir=out_dir, z_dir=tan)
        pad_sections.append(sec_pl * bd.RectangleRounded(thk, h, 3.2))

    rear_pad = bd.loft(pad_sections) - cradle_shell
    assert rear_pad.solids(), "Rear occipital pad loft empty"
    rear_pad.label = "occipital_cushion_pad"
    rear_pad.material = textile.felt()
    rear_pad.color = dims.COL_CUSHION
    parts.append(rear_pad)

    # 4. Sculpted Counterweight Battery Pack Housing mounted cleanly on the outer rear of the cradle
    bat_stations = [
        (40.0, 221.6, 10.8, 7.2, 27.0),
        (20.0, 227.0, 11.6, 8.4, 34.0),
        (0.0, 228.6, 12.0, 8.6, 36.5),
        (-20.0, 227.0, 11.6, 8.4, 34.0),
        (-40.0, 221.6, 10.8, 7.2, 27.0),
    ]
    bat_spine = bd.Spline(*[bd.Vector(x, y, z) for (x, y, z, _, _) in bat_stations])
    bat_sections = []
    for idx, (x, y, z, thk, h) in enumerate(bat_stations):
        u = idx / (len(bat_stations) - 1)
        tan = bat_spine.tangent_at(u).normalized()
        out_dir = bd.Vector(0, 0, 1).cross(tan).normalized()
        sec_pl = bd.Plane(origin=(x, y, z), x_dir=out_dir, z_dir=tan)
        bat_sections.append(sec_pl * bd.RectangleRounded(thk, h, 3.0))

    battery_housing = bd.loft(bat_sections) - cradle_shell
    # Cut central dial boss recess + rear USB-C charge port slot + 4 LED window pockets
    dial_pocket = (
        bd.Pos(0.0, FIT_DIAL_Y - 1.5, FIT_DIAL_Z)
        * bd.Rotation(-90, 0, 0)
        * bd.Cylinder(dims.FIT_DIAL_R + 0.8, 6.0)
    )
    charge_slot = bd.Pos(0.0, 228.6, -5.5) * bd.Box(9.0, 3.4, 4.0)
    charge_slot = charge_slot.fillet(1.2, charge_slot.edges().filter_by(bd.Axis.Z))
    led_cuts = [bd.Pos(-7.5 + i * 5.0, 232.0, 26.8) * bd.Box(2.8, 3.0, 1.6) for i in range(4)]
    battery_housing = battery_housing - [dial_pocket, charge_slot, *led_cuts]
    assert battery_housing.solids(), "Rear battery pack housing empty"
    battery_housing.label = "counterweight_battery_pack"
    battery_housing.material = materials.anodized_black()
    battery_housing.color = dims.COL_BATTERY_SHELL
    parts.append(battery_housing)

    # 5. Four Subtle Cool-Cyan Battery Charge Indicator LEDs seated inside pockets on battery shoulder
    for i in range(4):
        lx = -7.5 + i * 5.0
        led = bd.Pos(lx, 232.2, 26.8) * bd.Box(2.3, 0.8, 1.1)
        led.label = f"battery_charge_led_{i + 1}"
        led.material = materials.led_lens("cyan", diffused=True)
        led.color = dims.COL_LED_ACCENT
        parts.append(led)

    return bd.Compound(children=parts, label="rear_cradle_assembly")


@model
def fit_dial_part():
    """Machined knurled titanium rear fit-adjustment dial (rotates about +Y at rear hub)."""
    r = dims.FIT_DIAL_R
    h = dims.FIT_DIAL_H
    body = bd.Cylinder(r, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    body = body.chamfer(0.8, None, body.edges().filter_by(bd.GeomType.CIRCLE))

    # 32 crisp tactile radial knurling flutes
    cuts = []
    for i in range(32):
        ang = 2.0 * math.pi * i / 32.0
        gx = (r + 0.15) * math.cos(ang)
        gy = (r + 0.15) * math.sin(ang)
        cuts.append(
            bd.Pos(gx, gy, 0.7)
            * bd.Cylinder(0.42, h - 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    # Recessed center cap pocket
    center_cut = bd.Pos(0, 0, h - 1.4) * bd.Cylinder(r * 0.56, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    dial = body - (cuts + [center_cut])

    # Rotate so local +Z points along +Y (rearward) and place at rear battery hub
    loc = bd.Pos(0.0, FIT_DIAL_Y, FIT_DIAL_Z) * bd.Rotation(-90, 0, 0)
    dial = loc * dial
    dial.label = "rear_fit_dial"
    dial.material = materials.anodized("silver")
    dial.color = "#d6dbe2"

    # Dark anodized center emblem cap seated cleanly inside pocket
    cap = loc * bd.Pos(0, 0, h - 1.25) * bd.Cylinder(
        r * 0.53, 1.1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cap.label = "rear_fit_dial_cap"
    cap.material = materials.anodized_black()
    cap.color = dims.COL_BEZEL_BLACK

    return bd.Compound(children=[dial, cap], label="rear_fit_dial_group")


@model
def head_strap_preview():
    """Standalone preview of the complete articulated head strap, audio pods, and rear counterweight."""
    return bd.Compound(
        children=[
            strap_arms_assembly().shape,
            speaker_pod_left().shape,
            speaker_pod_right().shape,
            rear_cradle_assembly().shape,
            fit_dial_part().shape,
        ],
        label="head_strap_preview",
    )


if __name__ == "__main__":
    head_strap_preview()
