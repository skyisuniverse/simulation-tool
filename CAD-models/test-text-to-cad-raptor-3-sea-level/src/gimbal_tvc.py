"""SpaceX Starship Sea-Level Raptor 3 Gimbal Thrust Mount & Dual Electromechanical TVC Actuators.

Builds the upper vehicle thrust-puck interface (Z = 2830..3100 mm), 2-DOF Cardan Universal
Gimbal Ring (centered at Z = 2875 mm, +/-15 deg pitch & yaw), forged engine thrust-takeout saddle
(seated at Z = 2740 mm on lox_turbopump_volute), and two high-thrust electromechanical TVC linear
actuators mounted orthogonally at +135 deg ('pitch') and -135 deg ('yaw').

Each part is built directly in its exact neutral world coordinates so the root assembly can
wire native build123d RevoluteJoint / LinearJoint kinematics at zero initial offset.
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

import specs


def _actuator_world_plane(side: str) -> bd.Plane:
    """Return right-handed world Plane at P_upper with x_dir=et, y_dir=er, z_dir=ez0?

    Note: in specs.tvc_local_basis, et x ez0 = +er, so (et, -er, ez0) is right-handed:
      x_dir = et, y_dir = -er, z_dir = ez0  (check: et x (-er) = -(et x (et x ez0)) = +ez0!).
    """
    p_up, et, er, ez0, _ = specs.tvc_local_basis(side)
    return bd.Plane(
        origin=bd.Vector(*p_up),
        x_dir=bd.Vector(*et),
        z_dir=bd.Vector(*ez0),
    )


def build_thrust_puck_adapter() -> bd.Part:
    """Vehicle-side Starship thrust-puck flange, upper Cardan yoke forks, and TVC outrigger arms."""
    z_top = specs.Z_THRUST_PUCK_TOP   # 3100.0
    z_flange_bot = 3036.0             # 64 mm thick forged flange (94 mm above bellows top Z=2942)
    z_g = specs.Z_GIMBAL_CENTER       # 2875.0
    r_in = specs.THRUST_PUCK_R_IN     # 148.0
    r_out = 320.0                     # Leaves 40 mm clear of CH4 inlet even at -15 deg yaw

    # Main stepped forged mounting ring (Z = 3036..3076) + raised inner stiffening collar (3076..3096)
    flange = (
        bd.Pos(0, 0, z_flange_bot)
        * bd.Cylinder(r_out, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    upper_lip = (
        bd.Pos(0, 0, 3076.0)
        * bd.Cylinder(254.0, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # 16 proud perimeter M24 thrust-puck mounting bolt bosses rising to exact Z = 3100.0 mm
    bolts = []
    for i in range(16):
        ang = 2.0 * math.pi * i / 16.0
        bx, by = 290.0 * math.cos(ang), 290.0 * math.sin(ang)
        bolts.append(
            bd.Pos(bx, by, 3076.0)
            * bd.Cylinder(15.0, z_top - 3076.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Twin downward Cardan yoke forks on +Y and -Y (|Y| in [216, 258], X in [-46, +46])
    # Leave 4 mm radial clearance outside gimbal_cardan_ring (R_out = 212 mm)
    yoke_parts = []
    yoke_holes = []
    for sy in (-1.0, 1.0):
        yc = sy * 237.0
        leg_h = z_flange_bot - z_g + 12.0
        leg = bd.Pos(0.0, yc, z_g + leg_h / 2.0) * bd.Box(92.0, 42.0, leg_h)
        eye = bd.Pos(0.0, yc, z_g) * bd.Rot(90, 0, 0) * bd.Cylinder(48.0, 42.0)
        # Gusset blending fork smoothly into flange ring
        gusset = bd.Pos(0.0, sy * 252.0, z_flange_bot - 22.0) * bd.Box(72.0, 56.0, 46.0)
        yoke_parts.extend([leg, eye, gusset])
        # Precision bore R = 30.4 mm (0.4 mm running clearance on R = 30.0 mm Cardan Y-trunnion pin)
        yoke_holes.append(bd.Pos(0.0, yc, z_g) * bd.Rot(90, 0, 0) * bd.Cylinder(specs.CARDAN_PIN_R + 0.4, 56.0))

    # Two sculpted radial outrigger arms + twin-ear upper TVC clevises at +135 deg & -135 deg
    tvc_arms = []
    tvc_holes = []
    for side in ("pitch", "yaw"):
        az_deg = specs.TVC_AZIMUTH_DEG[side]
        r_up = specs.TVC_UPPER_R  # 465.0 mm
        z_up = specs.TVC_UPPER_Z  # 2975.0 mm

        # Radial forged outrigger beam from R = 275 out to R = 485 at Z = 3036..3076
        arm_len = (r_up + 22.0) - 275.0
        arm_beam = (
            bd.Pos(275.0 + arm_len / 2.0, 0.0, 3056.0)
            * bd.Box(arm_len, 126.0, 40.0)
        )
        # Raised top structural web spine along the outrigger (Z = 3076..3096)
        arm_spine = (
            bd.Pos(275.0 + arm_len / 2.0, 0.0, 3086.0)
            * bd.Box(arm_len - 18.0, 42.0, 20.0)
        )
        # Tapered lower gusset spine under the outrigger
        with bd.BuildPart() as gbp:
            with bd.BuildSketch(bd.Plane.XZ):
                bd.Polygon(
                    (280.0, 3042.0),
                    (r_up + 18.0, 3042.0),
                    (r_up + 18.0, z_up + 22.0),
                    (385.0, z_up + 22.0),
                    (280.0, 3010.0),
                    align=None,
                )
            bd.extrude(amount=62.0, both=True)
        arm_gusset = gbp.part

        # Twin clevis ears straddling the upper TVC yoke block along local Y (which rotates to et!)
        # Ear gap = 86 mm (3 mm per side around 80 mm yoke block), ear thickness = 18 mm each
        ear_gap = 86.0
        ear_t = 18.0
        ear_r = 32.0
        ears = []
        for ey in (-1.0, 1.0):
            yc_e = ey * (ear_gap / 2.0 + ear_t / 2.0)
            drop_h = (3042.0 - z_up)
            drop = bd.Pos(r_up, yc_e, z_up + drop_h / 2.0) * bd.Box(2.0 * ear_r, ear_t, drop_h)
            tip = bd.Pos(r_up, yc_e, z_up) * bd.Rot(90, 0, 0) * bd.Cylinder(ear_r, ear_t)
            ears.extend([drop, tip])

        # Assemble arm in +X frame, cut clean clear pocket between ears, then rotate to az_deg
        arm_solid = arm_beam + [arm_spine, arm_gusset] + ears
        pocket = bd.Pos(r_up, 0.0, z_up) * bd.Box(120.0, ear_gap, 110.0)
        pin_bore = bd.Pos(r_up, 0.0, z_up) * bd.Rot(90, 0, 0) * bd.Cylinder(16.4, ear_gap + 2.0 * ear_t + 16.0)
        arm_solid = arm_solid - [pocket, pin_bore]

        tvc_arms.append(bd.Rot(0, 0, az_deg) * arm_solid)

    center_bore = bd.Pos(0, 0, z_flange_bot - 10.0) * bd.Cylinder(
        r_in, (z_top - z_flange_bot) + 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    adapter = (flange + [upper_lip] + bolts + yoke_parts + tvc_arms) - ([center_bore] + yoke_holes + tvc_holes)
    assert adapter.volume > 1e6, f"thrust_puck_adapter invalid volume: {adapter.volume}"
    adapter.label = "thrust_puck_adapter"
    specs.apply_look(adapter, specs.mat_titanium_forged)
    return adapter


def build_gimbal_cardan_ring() -> bd.Part:
    """Machined Ti-6Al-4V 2-DOF Cardan universal gimbal ring centered at Z = 2875.0 mm.

    - Y-axis trunnion pins (gimbal_yaw) mate into thrust_puck_adapter upper forks (|Y| in [216, 258]).
    - X-axis trunnion pins (gimbal_pitch) mate into engine_thrust_saddle lower forks (|X| in [216, 258]).
    """
    z_g = specs.Z_GIMBAL_CENTER  # 2875.0
    r_in = specs.CARDAN_R_IN     # 152.0 (clears LOX bellows R=104 at +/-15 deg)
    r_out = specs.CARDAN_R_OUT   # 212.0
    h = 82.0                     # Z in [2834, 2916]
    ch = 6.0

    # Revolved chamfered titanium ring
    pts = [
        (r_in + ch, z_g - h / 2.0),
        (r_out - ch, z_g - h / 2.0),
        (r_out, z_g - h / 2.0 + ch),
        (r_out, z_g + h / 2.0 - ch),
        (r_out - ch, z_g + h / 2.0),
        (r_in + ch, z_g + h / 2.0),
        (r_in, z_g + h / 2.0 - ch),
        (r_in, z_g - h / 2.0 + ch),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    ring = bp.part

    # 4 orthogonal precision trunnion pins (R = 30.0 mm) + outer retaining caps strictly outside |258|
    # Pins extend from R=204 out to 264; retaining cap sits at [261, 270] (3 mm clear of fork outer face 258)
    pins = []
    pin_r = specs.CARDAN_PIN_R  # 30.0 mm
    for sx in (-1.0, 1.0):
        p = bd.Pos(sx * 234.0, 0.0, z_g) * bd.Rot(0, 90, 0) * bd.Cylinder(pin_r, 60.0)
        cap = bd.Pos(sx * 265.5, 0.0, z_g) * bd.Rot(0, 90, 0) * bd.Cylinder(38.0, 9.0)
        pins.extend([p, cap])
    for sy in (-1.0, 1.0):
        p = bd.Pos(0.0, sy * 234.0, z_g) * bd.Rot(90, 0, 0) * bd.Cylinder(pin_r, 60.0)
        cap = bd.Pos(0.0, sy * 265.5, z_g) * bd.Rot(90, 0, 0) * bd.Cylinder(38.0, 9.0)
        pins.extend([p, cap])

    cardan = ring + pins
    assert cardan.volume > 1e6, f"gimbal_cardan_ring invalid volume: {cardan.volume}"
    cardan.label = "gimbal_cardan_ring"
    specs.apply_look(cardan, specs.mat_titanium_forged)
    return cardan


def build_engine_thrust_saddle() -> bd.Part:
    """Forged Ti-6Al-4V engine thrust-takeout saddle (Z = 2740..2923 mm).

    Seats flush on lox_turbopump_volute's flat horizontal shelf at Z = 2740.0 mm (R in [132, 192])
    and rises on +X and -X into twin bearing eyes engaging gimbal_cardan_ring's X-trunnions.
    """
    z_seat = 2740.0
    z_g = specs.Z_GIMBAL_CENTER  # 2875.0
    r_in = 132.0                 # 17 mm clear of lox_inlet_duct flange (R=115)
    r_out = 192.0
    ring_h = 26.0                # Z in [2740, 2766] (16+ mm clear below Cardan Ring at +/-15 deg pitch!)

    base_ring = (
        bd.Pos(0, 0, z_seat)
        * (
            bd.Cylinder(r_out, ring_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(r_in, ring_h + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    )

    # 12 perimeter mounting bolt heads around the thrust load ring
    bolts = []
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        # Skip bolt positions covered by the +X/-X thrust legs
        if abs(math.cos(ang)) > 0.85:
            continue
        bx, by = 162.0 * math.cos(ang), 162.0 * math.sin(ang)
        bolts.append(
            bd.Pos(bx, by, z_seat + ring_h)
            * bd.Cylinder(8.0, 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Two sculpted forged A-frame legs rising on +X and -X to bearing eyes at ( +/-237, 0, 2875 )
    legs = []
    bores = []
    for sx in (-1.0, 1.0):
        # Swept cranked leg profile in XZ plane, extruded +-44 mm in Y (88 mm wide)
        with bd.BuildPart() as lbp:
            with bd.BuildSketch(bd.Plane.XZ):
                bd.Polygon(
                    (sx * 145.0, z_seat),
                    (sx * 192.0, z_seat),
                    (sx * 258.0, z_seat + 48.0),
                    (sx * 258.0, z_g),
                    (sx * 216.0, z_g),
                    (sx * 216.0, z_seat + 64.0),
                    (sx * 145.0, z_seat + ring_h),
                    align=None,
                )
            bd.extrude(amount=44.0, both=True)
        leg = lbp.part

        # Rounded bearing eye centered on X-trunnion at (sx * 237, 0, 2875)
        eye = bd.Pos(sx * 237.0, 0.0, z_g) * bd.Rot(0, 90, 0) * bd.Cylinder(48.0, 42.0)
        legs.extend([leg, eye])
        bores.append(bd.Pos(sx * 237.0, 0.0, z_g) * bd.Rot(0, 90, 0) * bd.Cylinder(specs.CARDAN_PIN_R + 0.4, 58.0))

    # Inner bore trim to guarantee zero intrusion inside R = 132.0
    in_trim = bd.Pos(0, 0, z_seat - 10.0) * bd.Cylinder(
        r_in, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Trim cleanly below Z = z_seat
    bot_trim = bd.Pos(0, 0, z_seat - 20.0) * bd.Cylinder(
        300.0, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    saddle = (base_ring + bolts + legs) - (bores + [in_trim, bot_trim])
    assert saddle.volume > 5e5, f"engine_thrust_saddle invalid volume: {saddle.volume}"
    saddle.label = "engine_thrust_saddle"
    specs.apply_look(saddle, specs.mat_titanium_forged)
    return saddle


def build_tvc_actuator_parts(side: str) -> tuple[bd.Part, bd.Part, bd.Part]:
    """Build the 3 kinematic parts of one Starship electromechanical TVC actuator in neutral world frame.

    Returns:
        (yoke, cylinder, rod) where:
          - yoke     : Upper Cardan gimbal block pivoting on thrust_puck_adapter about axis et
          - cylinder : Electromechanical ball-screw housing + parallel brushless servo motor,
                       pivoting on yoke about axis er
          - rod      : Chrome-plated piston rod + spherical Heim rod-end eye sliding along axis ez0,
                       seated squarely around tvc_lower_clevis's titanium pin at P_lower
    """
    _, _, _, _, L0 = specs.tvc_local_basis(side)
    pl = _actuator_world_plane(side)

    # Local plane coordinates:
    #   origin = P_upper
    #   local X = et (horizontal tangential axis -> swivel_a)
    #   local Y = -er (in radial-Z plane pointing OUTWARD from engine core! Check:
    #                  at az=+135 deg, ez0 has negative radial component & negative Z;
    #                  et = (-sin, cos, 0); er = et x ez0 points INWARD toward engine!
    #                  So local +Y = -er points OUTWARD away from the engine core!)
    #   local Z = ez0 (from P_upper straight down to P_lower, length L0)

    # 1. Upper TVC Gimbal Yoke Block (width 76 mm along local X inside 86 mm clevis gap -> 5 mm/side!)
    yoke_core = pl * bd.Box(76.0, 52.0, 52.0)
    # Coaxial swivel_a pins along local X (R = 16.0 inside 16.4 mm bore, total span 128 mm)
    pin_a = pl * bd.Rot(0, 90, 0) * bd.Cylinder(16.0, 128.0)
    # Cross-bore along local Y (axis er) for cylinder's swivel_b trunnion pin (R = 14.4 mm)
    bore_b = pl * bd.Rot(90, 0, 0) * bd.Cylinder(14.4, 80.0)
    yoke = (yoke_core + pin_a) - bore_b
    yoke.label = f"tvc_{side}_yoke"
    specs.apply_look(yoke, specs.mat_titanium_forged)

    # 2. Electromechanical Ball-Screw Cylinder Barrel + Parallel Brushless Servo Motor Pod
    barrel_r = specs.TVC_CYLINDER_R  # 44.0 mm
    barrel_start_z = 56.0
    barrel_len = 540.0               # Runs from local Z = 56 to Z = 596 mm

    # Upper fork straddling yoke block along local Y (gap 60 mm -> 4 mm/side outside 52 mm yoke!)
    fork_gap = 60.0
    fork_t = 14.0
    ears = []
    for sy in (-1.0, 1.0):
        yc = sy * (fork_gap / 2.0 + fork_t / 2.0)
        tip = pl * bd.Pos(0.0, yc, 0.0) * bd.Rot(90, 0, 0) * bd.Cylinder(26.0, fork_t)
        arm = pl * bd.Pos(0.0, yc, barrel_start_z / 2.0) * bd.Box(50.0, fork_t, barrel_start_z)
        ears.extend([tip, arm])
    # Swivel_b trunnion pin spanning fork ears along local Y (R = 14.0 inside 14.4 mm bore -> 0.4 mm clear!)
    pin_b = pl * bd.Rot(90, 0, 0) * bd.Cylinder(14.0, fork_gap + 2.0 * fork_t + 6.0)

    # Head block transitioning from fork to cylindrical ball-screw housing
    head_block = pl * bd.Pos(0.0, 0.0, barrel_start_z + 16.0) * bd.Cylinder(barrel_r + 4.0, 32.0)

    # Main tubular ball-screw barrel (local Z = 56 .. 596)
    barrel = pl * bd.Pos(0.0, 0.0, barrel_start_z) * bd.Cylinder(
        barrel_r, barrel_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Machined thermal cooling & stiffening rings along the barrel
    barrel_rings = [
        pl * bd.Pos(0.0, 0.0, barrel_start_z + 90.0 + i * 70.0) * bd.Cylinder(barrel_r + 5.5, 14.0)
        for i in range(6)
    ]

    # Lower wiper-seal gland collar at barrel exit (Z = 584..608)
    gland = pl * bd.Pos(0.0, 0.0, barrel_start_z + barrel_len - 12.0) * bd.Cylinder(
        barrel_r - 4.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Parallel high-torque brushless electric servo motor pod mounted on local +Y (OUTWARD side!)
    motor_y = barrel_r + 36.0  # 80.0 mm outward from barrel axis (completely clear of engine!)
    motor_z0 = barrel_start_z + 20.0
    motor_len = 250.0
    gearbox = pl * bd.Pos(0.0, motor_y / 2.0, motor_z0 + 22.0) * bd.Box(68.0, motor_y + 22.0, 56.0)
    motor_body = pl * bd.Pos(0.0, motor_y, motor_z0 + 42.0) * bd.Cylinder(
        33.0, motor_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    motor_cap = pl * bd.Pos(0.0, motor_y, motor_z0 + 42.0 + motor_len) * bd.Sphere(32.0)
    # Cooling fins on motor housing
    motor_fins = [
        pl * bd.Pos(0.0, motor_y, motor_z0 + 75.0 + i * 32.0) * bd.Cylinder(37.5, 7.0)
        for i in range(6)
    ]

    # Hollow internal piston rod bore (R = 25.5 mm -> 2.5 mm radial clearance around R = 23.0 mm rod!)
    rod_bore = pl * bd.Pos(0.0, 0.0, barrel_start_z + 40.0) * bd.Cylinder(
        specs.TVC_ROD_R + 2.5, barrel_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    cylinder = (
        barrel
        + ears
        + [pin_b, head_block, gland, gearbox, motor_body, motor_cap]
        + barrel_rings
        + motor_fins
    ) - rod_bore
    assert cylinder.volume > 1e6, f"tvc_{side}_cylinder invalid volume: {cylinder.volume}"
    cylinder.label = f"tvc_{side}_cylinder"
    specs.apply_look(cylinder, specs.mat_actuator_dark)

    # 3. Hardened Chrome Ball-Screw Piston Rod + Spherical Heim Rod-End Bearing Eye
    # Shaft runs from Z = 290 (deep inside hollow barrel) down to Z = L0 - 30
    rod_start = 290.0
    rod_end = L0 - 28.0
    shaft = pl * bd.Pos(0.0, 0.0, rod_start) * bd.Cylinder(
        specs.TVC_ROD_R, rod_end - rod_start, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Threaded jam-nut collar strictly above the lower clevis ears (L0 - 78 -> clear at +/-15 deg!)
    jam_nut = pl * bd.Pos(0.0, 0.0, L0 - 78.0) * bd.Cylinder(specs.TVC_ROD_R + 6.5, 22.0)

    # Spherical Heim rod-end bearing eye centered at exact local Z = L0 (= P_lower!)
    # Width along local X (et) = 34.0 mm inside 52.0 mm lower clevis ear gap (9 mm/side -> clears +/-15 deg!)
    eye_w = 34.0
    eye_r = 32.0
    eye_outer = pl * bd.Pos(0.0, 0.0, L0) * bd.Rot(0, 90, 0) * bd.Cylinder(eye_r, eye_w)
    # Narrow waisted neck (R = 20 mm -> 40 mm wide inside 52 mm clevis gap -> 6 mm/side clear!)
    eye_neck = pl * bd.Pos(0.0, 0.0, L0 - 32.0) * bd.Cylinder(20.0, 22.0)

    # Double-flared spherical bearing bore along local X (et) around R = 18.0 mm lower clevis pin:
    # Center bore R = 19.2 mm (+1.2 mm clearance), flaring outward to R = 23.5 mm at both eye faces
    # so the clevis pin can swivel +/-15 deg in ANY direction with ZERO overlap!
    bore_center = pl * bd.Pos(0.0, 0.0, L0) * bd.Rot(0, 90, 0) * bd.Cylinder(specs.TVC_CLEVIS_PIN_R + 1.2, eye_w + 6.0)
    flare_pos = (
        pl * bd.Pos(4.0, 0.0, L0) * bd.Rot(0, 90, 0)
        * bd.Cone(specs.TVC_CLEVIS_PIN_R + 1.2, specs.TVC_CLEVIS_PIN_R + 6.0, eye_w / 2.0,
                  align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    flare_neg = (
        pl * bd.Pos(-4.0, 0.0, L0) * bd.Rot(0, -90, 0)
        * bd.Cone(specs.TVC_CLEVIS_PIN_R + 1.2, specs.TVC_CLEVIS_PIN_R + 6.0, eye_w / 2.0,
                  align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    rod = (shaft + [jam_nut, eye_outer, eye_neck]) - [bore_center, flare_pos, flare_neg]
    assert rod.volume > 1e5, f"tvc_{side}_rod invalid volume: {rod.volume}"
    rod.label = f"tvc_{side}_rod"
    specs.apply_look(rod, specs.mat_chrome_rod)

    return yoke, cylinder, rod


@model
def gimbal_tvc():
    """Standalone Starship Gimbal Thrust Mount + Dual Electromechanical TVC Actuators (neutral)."""
    adapter = build_thrust_puck_adapter()
    cardan = build_gimbal_cardan_ring()
    saddle = build_engine_thrust_saddle()
    p_yoke, p_cyl, p_rod = build_tvc_actuator_parts("pitch")
    y_yoke, y_cyl, y_rod = build_tvc_actuator_parts("yaw")

    bb = adapter.bounding_box()
    assert abs(bb.max.Z - specs.Z_THRUST_PUCK_TOP) < 0.1, f"Thrust puck top mismatch: {bb.max.Z}"

    return bd.Compound(
        children=[
            adapter,
            cardan,
            saddle,
            bd.Compound(children=[p_yoke, p_cyl, p_rod], label="tvc_pitch"),
            bd.Compound(children=[y_yoke, y_cyl, y_rod], label="tvc_yaw"),
        ],
        label="gimbal_tvc",
    )


if __name__ == "__main__":
    gimbal_tvc()
