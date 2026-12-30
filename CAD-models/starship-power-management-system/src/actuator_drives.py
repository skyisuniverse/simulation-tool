"""Electromechanical Actuation Systems for Starship & Super Heavy:
- grid_fin_drive: Super Heavy 800V dual-motor planetary grid fin actuator + titanium waffle grid fin
  (with live RevoluteJoint articulation +/-20 deg).
- aft_flap_drive: Starship Upper Stage aft aero flap dual-motor drive + swept flap blade
  (with live RevoluteJoint articulation -10..70 deg).
- fwd_flap_drive: Starship Upper Stage compact forward nosecone flap drive + swept flap blade
  (with live RevoluteJoint articulation -10..70 deg).
- etvc_raptor_pod: Raptor 3 Sea-Level engine with twin orthogonal 800V Electromechanical
  Thrust Vector Control (ETVC) linear actuators & local SiC dual-axis inverter.

Coordinate conventions:
- grid_fin_drive, aft_flap_drive, fwd_flap_drive:
    Bottom mounting feet rest on Z = 0.
    X = 0 corresponds to the outer hull skin radius (R_OUTER);
    internal drive hardware sits at X < 0 (inside vehicle), aerodynamic surface projects toward +X.
- etvc_raptor_pod:
    Thrust-puck mounting flange sits at Z = 0, nozzle bell extends downward to Z = -2150 mm,
    ETVC actuator & SiC inverter pack sits above the gimbal collar cleanly inside Z = -850..0 mm.
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import mechanism_state

import spec


def _rbox(lx: float, ly: float, lz: float, r: float = 18.0) -> bd.Solid:
    return bd.extrude(bd.RectangleRounded(lx, ly, r), lz)


# ===========================================================================
# 1. Super Heavy Grid Fin Electromechanical Actuator + Titanium Waffle Fin
# ===========================================================================
def build_grid_fin_drive(label: str = "grid_fin_drive", include_joint: bool = True) -> bd.Compound:
    """Build Super Heavy grid fin 800V dual-motor planetary drive + articulated waffle grid fin."""
    axis_z = 1150.0
    shaft_r = 120.0
    bore_r = 135.0      # 15 mm clean radial clearance around rotating shaft

    # --- Fixed internal drive structure (X = -1420..+40, Z = 0..1920) ---
    # Structural mounting base frame resting flush on Z = 0
    base_plate = bd.Pos(-820.0, 0.0, 0.0) * _rbox(1160.0, 1580.0, 65.0, 28.0)
    # Twin vertical cradle stanchions supporting the gearbox (Z = 65..1150, Y = +/-350)
    stanchion_front = bd.Pos(-360.0, 0.0, 65.0) * bd.Box(
        180.0, 700.0, axis_z - 65.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    stanchion_rear = bd.Pos(-1220.0, 0.0, 65.0) * bd.Box(
        180.0, 700.0, axis_z - 65.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Central planetary gearbox housing barrel (X = -1260..-340, R = 360 mm)
    gearbox = (
        bd.Pos(-1260.0, 0.0, axis_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(360.0, 920.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Side gear-transfer housing connecting gearbox to dual motors (flush to Y = +/-385)
    gear_transfer = bd.Pos(-820.0, 0.0, 780.0) * bd.Box(
        420.0, 770.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Hollow through-hull structural bearing collar (X = -340..+40, R_out = 250, R_in = 135)
    collar_outer = (
        bd.Pos(-340.0, 0.0, axis_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(250.0, 380.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    collar_flange = (
        bd.Pos(-40.0, 0.0, axis_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(320.0, 80.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    bore_cut = (
        bd.Pos(-360.0, 0.0, axis_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(bore_r, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    drive_housing = (
        base_plate + stanchion_front + stanchion_rear + gearbox + gear_transfer + collar_outer + collar_flange
    ) - bore_cut
    drive_housing.label = "gridfin_gearbox_housing"
    drive_housing.material = metals.aluminum()
    drive_housing.color = spec.COLOR_ACTUATOR_BODY

    # Twin 800V PM Traction Motors (mounted at Y = +/-575, Z = 870, R = 190 -> inner tangent Y = +/-385)
    motors = []
    endbells = []
    for idx, sy in enumerate((-1, 1)):
        stator = (
            bd.Pos(-1110.0, sy * 575.0, 870.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(190.0, 580.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Motor mount saddle connecting cleanly to base plate (Z = 65..870)
        saddle = bd.Pos(-820.0, sy * 575.0, 65.0) * bd.Box(
            420.0, 220.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        motor_body = stator + saddle
        motor_body.label = f"gridfin_motor_800v_{idx + 1}"
        motor_body.material = metals.aluminum()
        motor_body.color = spec.COLOR_MOTOR_STATOR
        motors.append(motor_body)

        bell = (
            bd.Pos(-1190.0, sy * 575.0, 870.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(165.0, 80.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        bell.label = f"gridfin_motor_endbell_{idx + 1}"
        bell.material = metals.copper()
        bell.color = spec.COLOR_MOTOR_COPPER
        endbells.append(bell)

    # Integrated SiC Dual-Inverter & Regen Brake Chopper Bank atop Gearbox (Z = 1520..1920)
    inverter = bd.Pos(-820.0, 0.0, 1520.0) * _rbox(760.0, 680.0, 340.0, 22.0)
    # Cooling fins atop inverter
    for i in range(-6, 7):
        inverter = inverter + (
            bd.Pos(-820.0 + i * 54.0, 0.0, 1860.0)
            * bd.Box(20.0, 620.0, 48.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    inverter.label = "gridfin_sic_inverter"
    inverter.material = metals.aluminum()
    inverter.color = spec.COLOR_LV_HOUSING

    # HV Orange Inverter Power Entry Shroud on inner end (-X face of inverter, X = -1200..-1280)
    hv_entry = bd.Pos(-1240.0, 0.0, 1590.0) * bd.Box(
        80.0, 340.0, 190.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hv_entry.label = "gridfin_hv_input"
    hv_entry.material = plastics.peek()
    hv_entry.color = spec.COLOR_HV_ORANGE

    # --- Rotating Titanium Torsion Shaft + Iconic Waffle Lattice Grid Fin (X = -320..+2820) ---
    # Shaft runs from X = -310 (clear inside hollow bore R=135, shaft R=120) out to X = +460
    shaft = (
        bd.Pos(-310.0, 0.0, axis_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(shaft_r, 770.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Root tapered yoke transitioning shaft into fin frame (X = +260..+560)
    yoke = bd.Pos(410.0, 0.0, axis_z) * bd.Box(
        300.0, 640.0, 290.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )

    # Outer titanium perimeter frame of the waffle grid fin (X = +540..+2800, Y = -1020..+1020, depth Z = 320)
    fin_span_x = 2260.0
    fin_width_y = 2040.0
    fin_depth_z = 320.0
    fin_x0 = 540.0
    fin_cx = fin_x0 + fin_span_x / 2.0
    wall_t = 55.0

    outer_box = bd.Pos(fin_cx, 0.0, axis_z) * bd.Box(
        fin_span_x, fin_width_y, fin_depth_z, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    inner_cut = bd.Pos(fin_cx, 0.0, axis_z) * bd.Box(
        fin_span_x - 2 * wall_t,
        fin_width_y - 2 * wall_t,
        fin_depth_z + 20.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
    )
    fin_frame = outer_box - inner_cut

    # Internal waffle lattice vanes (clean orthogonal + diagonal grid trimmed strictly to inner box)
    vane_t = 28.0
    vanes_raw = []
    # Longitudinal spanwise ribs (along X)
    for vy in (-640.0, -320.0, 0.0, 320.0, 640.0):
        vanes_raw.append(
            bd.Pos(fin_cx, vy, axis_z)
            * bd.Box(fin_span_x - wall_t, vane_t, fin_depth_z - 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
    # Transverse chordwise ribs (along Y)
    for vx in (900.0, 1280.0, 1660.0, 2040.0, 2420.0):
        vanes_raw.append(
            bd.Pos(vx, 0.0, axis_z)
            * bd.Box(vane_t, fin_width_y - wall_t, fin_depth_z - 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )

    fin_solid = shaft + yoke + fin_frame
    for v in vanes_raw:
        fin_solid = fin_solid + v
    fin_solid.label = "titanium_grid_fin"
    fin_solid.material = metals.titanium()
    fin_solid.color = spec.COLOR_TITANIUM

    if include_joint:
        joint = bd.RevoluteJoint(
            "fin_pitch",
            drive_housing,
            axis=bd.Axis((0.0, 0.0, axis_z), (1.0, 0.0, 0.0)),
            angular_range=(-20.0, 20.0),
        )
        bd.RigidJoint("fin_pitch", fin_solid, joint.location)
        joint.connect_to(fin_solid.joints["fin_pitch"], angle=0.0)

    comp = bd.Compound(
        children=[drive_housing, *motors, *endbells, inverter, hv_entry, fin_solid],
        label=label,
    )
    if include_joint:
        mechanism_state(comp, "neutral", fin_pitch=0.0)
        mechanism_state(comp, "deflect_pos", fin_pitch=18.0)
        mechanism_state(comp, "deflect_neg", fin_pitch=-18.0)
    return comp


@model
def grid_fin_drive():
    """Standalone Super Heavy Grid Fin Electromechanical Drive document."""
    return build_grid_fin_drive("grid_fin_drive", include_joint=True)


# ===========================================================================
# 2. Starship Upper Stage Electromechanical Flap Drives (Aft & Forward)
# ===========================================================================
def build_flap_drive(
    label: str,
    scale: float = 1.0,
    flap_height: float = 7600.0,
    flap_span: float = 3200.0,
    flap_z_offset: float = -1600.0,
    hinge_offset_x: float = 180.0,
    side: str = "stbd",
    include_joint: bool = True,
) -> bd.Compound:
    """Build dual-motor 800V aero flap drive + swept stainless/TPS aerodynamic flap.

    X = 0 is the outer hull radius; drive sits inside at X < 0 (stbd) or X > 0 (port) on Z = 0;
    aerodynamic flap extends along +X (stbd) or -X (port) with windward black TPS on -Y.
    Positive flap_fold always folds the flap backward toward leeward +Y.
    """
    sx = 1.0 if side == "stbd" else -1.0
    hinge_x = sx * hinge_offset_x
    # --- Internal dual-motor drive pedestal (X = -1180..-120 for stbd, mirrored for port) ---
    base_len = 1040.0 * scale
    base_wid = 1060.0 * scale
    base_h = 60.0 * scale
    drive_cx = -sx * (base_len / 2.0 + 130.0 * scale)

    base = bd.Pos(drive_cx, 0.0, 0.0) * _rbox(base_len, base_wid, base_h, 24.0 * scale)

    # Vertical gearbox tower connecting dual motors to hinge shaft drive
    gearbox_h = 1120.0 * scale
    gearbox_cx = drive_cx + sx * 120.0 * scale
    gearbox = bd.Pos(gearbox_cx, 0.0, base_h) * _rbox(
        520.0 * scale, 580.0 * scale, gearbox_h, 26.0 * scale
    )

    # Upper & lower hinge clevis arms with rounded cylindrical knuckles centered at (hinge_x, 0)
    clevis_t = 110.0 * scale
    clevis_z_bot = base_h + 120.0 * scale
    clevis_z_top = base_h + gearbox_h - 120.0 * scale - clevis_t
    knuckle_r = 135.0 * scale
    clevis_len = abs(hinge_x - gearbox_cx)
    clevis_cx = (gearbox_cx + hinge_x) / 2.0

    arm_bot = (
        bd.Pos(clevis_cx, 0.0, clevis_z_bot)
        * bd.Box(clevis_len, 2.0 * knuckle_r, clevis_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(hinge_x, 0.0, clevis_z_bot)
        * bd.Cylinder(knuckle_r, clevis_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    arm_top = (
        bd.Pos(clevis_cx, 0.0, clevis_z_top)
        * bd.Box(clevis_len, 2.0 * knuckle_r, clevis_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(hinge_x, 0.0, clevis_z_top)
        * bd.Cylinder(knuckle_r, clevis_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Hinge pin bores through clevis arms (R = 95*scale; rotating hinge shaft R = 82*scale -> 13 mm clear)
    pin_bore = (
        bd.Pos(hinge_x, 0.0, clevis_z_bot - 20.0)
        * bd.Cylinder(95.0 * scale, gearbox_h + 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    housing = (base + gearbox + arm_bot + arm_top) - pin_bore
    housing.label = f"{label}_gearbox_housing"
    housing.material = metals.aluminum()
    housing.color = spec.COLOR_ACTUATOR_BODY

    # Dual 800V PM Traction Motors mounted horizontally on inner side of gearbox
    motors = []
    endbells = []
    m_r = 185.0 * scale
    m_len = 520.0 * scale
    # Inner face of gearbox is at gearbox_cx - sx * 260*scale
    m_in_face = gearbox_cx - sx * 260.0 * scale
    m_x_min = (m_in_face - m_len) if side == "stbd" else m_in_face
    eb_x_min = (m_x_min - 70.0 * scale) if side == "stbd" else (m_x_min + m_len)
    for idx, sy in enumerate((-1, 1)):
        mz = base_h + 420.0 * scale
        my = sy * 290.0 * scale
        stator = (
            bd.Pos(m_x_min, my, mz)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(m_r, m_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        foot = bd.Pos(m_x_min + m_len / 2.0, my, base_h) * bd.Box(
            m_len * 0.75, m_r * 1.1, mz - base_h - m_r * 0.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        m = stator + foot
        m.label = f"{label}_motor_800v_{idx + 1}"
        m.material = metals.aluminum()
        m.color = spec.COLOR_MOTOR_STATOR
        motors.append(m)

        eb = (
            bd.Pos(eb_x_min, my, mz)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(m_r * 0.85, 70.0 * scale, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        eb.label = f"{label}_motor_endbell_{idx + 1}"
        eb.material = metals.copper()
        eb.color = spec.COLOR_MOTOR_COPPER
        endbells.append(eb)

    # Integrated SiC Dual Inverter & Brake Chopper atop gearbox
    inv_z = base_h + gearbox_h + 5.0
    inv_cx = drive_cx + sx * 40.0 * scale
    inverter = bd.Pos(inv_cx, 0.0, inv_z) * _rbox(
        680.0 * scale, 600.0 * scale, 290.0 * scale, 20.0 * scale
    )
    inverter.label = f"{label}_sic_inverter"
    inverter.material = metals.aluminum()
    inverter.color = spec.COLOR_LV_HOUSING

    hv_port = bd.Pos(inv_cx - sx * (340.0 * scale + 36.0 * scale), 0.0, inv_z + 65.0 * scale) * bd.Box(
        72.0 * scale, 280.0 * scale, 160.0 * scale, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hv_port.label = f"{label}_hv_800v_port"
    hv_port.material = plastics.peek()
    hv_port.color = spec.COLOR_HV_ORANGE

    # --- Articulated Swept Aerodynamic Flap Blade (hinged about Z at X = hinge_x) ---
    shaft_z0 = clevis_z_bot - 60.0 * scale
    shaft_len = (clevis_z_top + clevis_t + 60.0 * scale) - shaft_z0
    hinge_shaft = (
        bd.Pos(hinge_x, 0.0, shaft_z0)
        * bd.Cylinder(82.0 * scale, shaft_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    flap_t = 240.0 * scale
    z0 = flap_z_offset
    z1 = flap_z_offset + flap_height
    x_root = hinge_x + sx * 170.0 * scale
    pts_xz = [
        (x_root, z0),
        (x_root + sx * flap_span, z0 + flap_height * 0.14),
        (x_root + sx * flap_span * 0.72, z0 + flap_height * 0.80),
        (x_root, z1),
    ]
    if side == "port":
        pts_xz = list(reversed(pts_xz))
    poly_face = bd.Plane.XZ * bd.Polygon(*pts_xz)
    flap_body = bd.extrude(poly_face, flap_t / 2.0, both=True)

    mid_z0 = clevis_z_bot + clevis_t + 25.0 * scale
    mid_h = (clevis_z_top - 25.0 * scale) - mid_z0
    root_bridge = bd.Pos((hinge_x + x_root) / 2.0, 0.0, mid_z0) * bd.Box(
        abs(x_root - hinge_x) + 40.0 * scale, 180.0 * scale, mid_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    flap_blade = hinge_shaft + root_bridge + flap_body
    flap_blade.label = f"{label}_flap_blade"
    flap_blade.material = metals.stainless()
    flap_blade.color = spec.COLOR_HULL_STEEL

    # Windward (-Y) Black TPS heatshield tile facing bonded flush onto flap (-Y face)
    tps_pts = [
        (x_root + sx * 40.0, z0 + 60.0),
        (x_root + sx * (flap_span - 50.0), z0 + flap_height * 0.14 + 40.0),
        (x_root + sx * (flap_span * 0.72 - 50.0), z0 + flap_height * 0.80 - 40.0),
        (x_root + sx * 40.0, z1 - 60.0),
    ]
    if side == "port":
        tps_pts = list(reversed(tps_pts))
    tps_face = bd.Plane.XZ.offset(flap_t / 2.0) * bd.Polygon(*tps_pts)
    tps_skin = bd.extrude(tps_face, 28.0 * scale)
    tps_skin.label = f"{label}_windward_tps"
    tps_skin.material = plastics.phenolic()
    tps_skin.color = spec.COLOR_TPS_TILE

    flap_rotor = bd.Compound(children=[flap_blade, tps_skin], label=f"{label}_flap_assembly")

    if include_joint:
        joint = bd.RevoluteJoint(
            "flap_fold",
            housing,
            axis=bd.Axis((hinge_x, 0.0, 0.0), (0.0, 0.0, sx)),
            angular_range=(-10.0, 65.0),
        )
        bd.RigidJoint("flap_fold", flap_rotor, joint.location)
        joint.connect_to(flap_rotor.joints["flap_fold"], angle=0.0)

    comp = bd.Compound(
        children=[housing, *motors, *endbells, inverter, hv_port, flap_rotor],
        label=label,
    )
    if include_joint:
        mechanism_state(comp, "streamlined", flap_fold=0.0)
        mechanism_state(comp, "belly_flop_glide", flap_fold=55.0)
    return comp


@model
def aft_flap_drive():
    """Starship Upper Stage Starboard Aft Aero Flap 800V Electromechanical Drive + Swept Flap."""
    return build_flap_drive(
        "aft_flap_stbd",
        scale=1.0,
        flap_height=8200.0,
        flap_span=3400.0,
        flap_z_offset=-2000.0,
        side="stbd",
        include_joint=True,
    )


@model
def aft_flap_drive_port():
    """Starship Upper Stage Port Aft Aero Flap 800V Electromechanical Drive + Swept Flap."""
    return build_flap_drive(
        "aft_flap_port",
        scale=1.0,
        flap_height=8200.0,
        flap_span=3400.0,
        flap_z_offset=-2000.0,
        side="port",
        include_joint=True,
    )


@model
def fwd_flap_drive():
    """Starship Upper Stage Starboard Forward Nosecone Flap 800V Drive + Swept Flap."""
    return build_flap_drive(
        "fwd_flap_stbd",
        scale=0.65,
        flap_height=4600.0,
        flap_span=2050.0,
        flap_z_offset=-500.0,
        hinge_offset_x=340.0,
        side="stbd",
        include_joint=True,
    )


@model
def fwd_flap_drive_port():
    """Starship Upper Stage Port Forward Nosecone Flap 800V Drive + Swept Flap."""
    return build_flap_drive(
        "fwd_flap_port",
        scale=0.65,
        flap_height=4600.0,
        flap_span=2050.0,
        flap_z_offset=-500.0,
        hinge_offset_x=340.0,
        side="port",
        include_joint=True,
    )


# ===========================================================================
# 3. Raptor 3 Engine + Dual-Axis 800V ETVC Electromechanical Gimbal Pod
# ===========================================================================
@model
def etvc_raptor_pod():
    """Raptor 3 Sea-Level Engine with twin orthogonal 800V ETVC linear actuators & SiC driver.

    Mounting flange sits at Z = 0; nozzle bell exit sits at Z = -2150 mm.
    """
    # Gimbal dome & thrust-puck mount collar (Z = -260..0)
    gimbal_mount = bd.Pos(0.0, 0.0, -260.0) * bd.Cylinder(
        260.0, 260.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Raptor 3 compact powerhead + turbopump assembly (Z = -840..-260)
    powerhead = bd.Pos(0.0, 0.0, -840.0) * bd.Cylinder(
        340.0, 580.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Regenerative-cooled nozzle bell (Z = -2150..-840, throat R=250 -> exit R=640 mm, D=1280 mm)
    bell = bd.Pos(0.0, 0.0, -2150.0) * bd.Cone(
        640.0, 250.0, 1310.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Radial gimbal actuator clevis lugs & controller mount pad fused onto powerhead (flush contact, zero overlap)
    engine = gimbal_mount + powerhead + bell
    for ang in (0.0, 90.0):
        # Lower clevis arm meeting actuator rod bottom (R = 310..398, flush with rod at 430-32=398)
        lug_bot = bd.Rot(0, 0, ang) * bd.Pos(354.0, 0.0, -770.0) * bd.Box(
            88.0, 76.0, 80.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        # Upper stabilizer lug meeting actuator barrel side (R = 340..372, Z = -360..-260)
        lug_top = bd.Rot(0, 0, ang) * bd.Pos(350.0, 0.0, -310.0) * bd.Box(
            44.0, 80.0, 80.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        engine = engine + lug_bot + lug_top
    # SiC controller mount pad at 225 deg (reaches cleanly out to R = 340)
    engine.label = "raptor3_engine"
    engine.material = metals.stainless()
    engine.color = spec.COLOR_ENGINE_BELL

    # Twin orthogonal 800V Electromechanical Linear Gimbal Actuators (pitch at 0 deg, yaw at 90 deg)
    actuators = []
    for idx, ang in enumerate((0.0, 90.0)):
        act_cyl = bd.Cylinder(58.0, 480.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        act_rod = bd.Pos(0.0, 0.0, -260.0) * bd.Cylinder(
            32.0, 260.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        mot = bd.Pos(92.0, 0.0, 60.0) * bd.Cylinder(
            48.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        ema = bd.Rot(0, 0, ang) * bd.Pos(430.0, 0.0, -560.0) * (act_cyl + act_rod + mot)
        ema.label = f"etvc_linear_actuator_{idx + 1}"
        ema.material = metals.aluminum()
        ema.color = spec.COLOR_HV_ORANGE
        actuators.append(ema)

    # Local Dual-Axis SiC ETVC Motor Controller Box mounted flush against powerhead R = 340 at 225 deg
    ctrl = bd.Rot(0, 0, 225.0) * bd.Pos(430.0, 0.0, -480.0) * bd.Box(
        180.0, 240.0, 310.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    ctrl.label = "etvc_sic_controller"
    ctrl.material = metals.aluminum()
    ctrl.color = spec.COLOR_LV_HOUSING

    return bd.Compound(children=[engine, *actuators, ctrl], label="etvc_raptor_pod")


if __name__ == "__main__":
    grid_fin_drive()
    aft_flap_drive()
    aft_flap_drive_port()
    fwd_flap_drive()
    fwd_flap_drive_port()
    etvc_raptor_pod()
