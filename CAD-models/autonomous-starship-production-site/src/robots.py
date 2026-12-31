"""Autonomous robotics suite: humanoid technicians, 6-axis heavy welding robots,
and internal orbital boom welders for Starship ring & barrel production.

All assemblies are grounded at Z = 0.0 mm in 1:1 scale (mm).
"""

import math
import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import M
from lib.materials import apply_material


def _cyl_at(radius, height, x=0.0, y=0.0, z=0.0, mat="robot_dark", label="part"):
    """Cylinder centered in XY, resting from z to z + height."""
    s = bd.Pos(x, y, z + height / 2.0) * bd.Cylinder(radius, height)
    apply_material(s, mat)
    s.label = label
    return s


def _box_at(dx, dy, dz, x=0.0, y=0.0, z=0.0, mat="robot_white", label="part"):
    """Box centered in XY, resting from z to z + dz."""
    s = bd.Pos(x, y, z + dz / 2.0) * bd.Box(dx, dy, dz)
    apply_material(s, mat)
    s.label = label
    return s


@memo
def build_humanoid(pose: str = "working"):
    """Build an Optimus-class bipedal autonomous factory humanoid (1750 mm tall).

    Faces +Y in local coordinates, feet grounded at Z = 0.0 mm.
    Poses:
      - "standing": arms relaxed at sides
      - "working":  arms raised forward holding a precision inspection/torque tool
      - "charging": arms tucked neatly at sides for charging dock
    """
    parts = []
    leg_x = 105.0  # Hip/foot half-spacing

    for side, sx in (("left", -1.0), ("right", 1.0)):
        cx = sx * leg_x
        # Foot sole & vamp (Z: 0 -> 65)
        foot = _box_at(95.0, 235.0, 55.0, cx, 35.0, 0.0, "robot_dark", f"foot_{side}")
        toe_cap = _box_at(88.0, 75.0, 38.0, cx, 145.0, 0.0, "robot_white", f"toe_{side}")
        parts.extend([foot, toe_cap])

        # Ankle rotary actuator (Z: 60 -> 130)
        ankle = bd.Pos(cx, 0.0, 95.0) * bd.Rot(0, 90, 0) * bd.Cylinder(38.0, 76.0)
        apply_material(ankle, "robot_dark")
        ankle.label = f"ankle_{side}"
        parts.append(ankle)

        # Lower shin (Z: 130 -> 500)
        shin_core = _cyl_at(44.0, 365.0, cx, 0.0, 132.0, "robot_dark", f"shin_core_{side}")
        shin_guard = _box_at(82.0, 68.0, 310.0, cx, 32.0, 160.0, "robot_white", f"shin_guard_{side}")
        parts.extend([shin_core, shin_guard])

        # Knee rotary drum (Z: 500 -> 585)
        knee = bd.Pos(cx, 0.0, 540.0) * bd.Rot(0, 90, 0) * bd.Cylinder(48.0, 92.0)
        apply_material(knee, "robot_dark")
        knee.label = f"knee_{side}"
        parts.append(knee)

        # Upper thigh (Z: 585 -> 925)
        thigh_core = _cyl_at(54.0, 335.0, cx, 0.0, 588.0, "robot_dark", f"thigh_core_{side}")
        thigh_shell = _box_at(104.0, 128.0, 290.0, cx, 8.0, 610.0, "robot_white", f"thigh_shell_{side}")
        parts.extend([thigh_core, thigh_shell])

        # Hip joint drum (Z: 930)
        hip = bd.Pos(cx, 0.0, 965.0) * bd.Rot(0, 90, 0) * bd.Cylinder(54.0, 88.0)
        apply_material(hip, "robot_dark")
        hip.label = f"hip_{side}"
        parts.append(hip)

    # Pelvis block (Z: 925 -> 1045)
    pelvis = _box_at(260.0, 165.0, 118.0, 0.0, 0.0, 925.0, "robot_dark", "pelvis")
    pelvis_shell = _box_at(220.0, 185.0, 85.0, 0.0, 0.0, 945.0, "robot_white", "pelvis_shell")
    parts.extend([pelvis, pelvis_shell])

    # Articulated waist & abdomen column (Z: 1045 -> 1190)
    waist = _cyl_at(92.0, 145.0, 0.0, 0.0, 1045.0, "robot_dark", "waist")
    parts.append(waist)

    # Sculpted upper torso & battery core (Z: 1185 -> 1500)
    torso_core = _box_at(340.0, 210.0, 305.0, 0.0, -5.0, 1185.0, "robot_dark", "torso_core")
    chest_plate = _box_at(360.0, 130.0, 275.0, 0.0, 62.0, 1205.0, "robot_white", "chest_plate")
    back_pack = _box_at(290.0, 110.0, 260.0, 0.0, -110.0, 1210.0, "robot_white", "battery_pack")
    # Glowing cyan status bar on upper chest
    status_bar = _box_at(120.0, 18.0, 22.0, 0.0, 130.0, 1410.0, "status_cyan", "status_beacon")
    parts.extend([torso_core, chest_plate, back_pack, status_bar])

    # Neck & Sculpted Head (Z: 1490 -> 1750)
    neck = _cyl_at(46.0, 68.0, 0.0, 0.0, 1490.0, "robot_dark", "neck")
    head_base = bd.Pos(0.0, -4.0, 1625.0) * bd.Cylinder(84.0, 130.0)
    head_dome = bd.Pos(0.0, -4.0, 1690.0) * bd.Sphere(84.0)
    head_cranium = head_base + head_dome
    apply_material(head_cranium, "robot_white")
    head_cranium.label = "head_shell"
    head_visor = bd.Pos(0.0, 32.0, 1635.0) * bd.Cylinder(68.0, 108.0)
    apply_material(head_visor, "robot_visor")
    head_visor.label = "head_visor"
    parts.extend([neck, head_cranium, head_visor])

    # Arms (Left & Right)
    sh_x = 228.0
    sh_z = 1435.0
    for side, sx in (("left", -1.0), ("right", 1.0)):
        cx = sx * sh_x
        shoulder = bd.Pos(cx, 0.0, sh_z) * bd.Rot(0, 90, 0) * bd.Cylinder(52.0, 88.0)
        apply_material(shoulder, "robot_dark")
        shoulder.label = f"shoulder_{side}"
        parts.append(shoulder)

        if pose == "working":
            # Upper arm angled slightly down and forward
            u_pitch = 42.0
            f_pitch = 92.0
            # Build arm chain in local shoulder frame (origin at shoulder center, -Z down)
            u_len = 285.0
            f_len = 255.0
            u_arm = bd.Pos(0, 0, -u_len / 2.0) * bd.Cylinder(40.0, u_len)
            apply_material(u_arm, "robot_white")
            u_arm = bd.Pos(cx, 0.0, sh_z) * bd.Rot(u_pitch, 0, 0) * u_arm
            u_arm.label = f"upper_arm_{side}"

            # Elbow world position
            rad_u = math.radians(u_pitch)
            el_y = u_len * math.sin(rad_u)
            el_z = sh_z - u_len * math.cos(rad_u)
            elbow = bd.Pos(cx, el_y, el_z) * bd.Rot(0, 90, 0) * bd.Cylinder(38.0, 74.0)
            apply_material(elbow, "robot_dark")
            elbow.label = f"elbow_{side}"

            # Forearm extending forward
            f_arm = bd.Pos(0, 0, -f_len / 2.0) * bd.Cylinder(34.0, f_len)
            apply_material(f_arm, "robot_white")
            f_arm = bd.Pos(cx, el_y, el_z) * bd.Rot(f_pitch, 0, 0) * f_arm
            f_arm.label = f"forearm_{side}"

            rad_f = math.radians(f_pitch)
            wr_y = el_y + f_len * math.sin(rad_f)
            wr_z = el_z - f_len * math.cos(rad_f)

            hand_palm = bd.Pos(cx, wr_y + 48.0, wr_z) * bd.Box(42.0, 92.0, 72.0)
            apply_material(hand_palm, "robot_dark")
            hand_palm.label = f"hand_{side}"
            fingers = bd.Pos(cx, wr_y + 115.0, wr_z - 5.0) * bd.Box(38.0, 58.0, 62.0)
            apply_material(fingers, "robot_white")
            fingers.label = f"fingers_{side}"

            parts.extend([u_arm, elbow, f_arm, hand_palm, fingers])
        else:
            # Standing or charging: arms straight down beside torso
            splay = 6.0 if pose == "standing" else 2.0
            u_len = 285.0
            f_len = 255.0
            u_arm = bd.Pos(cx + sx * 12.0, 0.0, sh_z - u_len / 2.0) * bd.Rot(0, -sx * splay, 0) * bd.Cylinder(40.0, u_len)
            apply_material(u_arm, "robot_white")
            u_arm.label = f"upper_arm_{side}"

            el_x = cx + sx * 28.0
            el_z = sh_z - u_len
            elbow = bd.Pos(el_x, 0.0, el_z) * bd.Rot(0, 90, 0) * bd.Cylinder(38.0, 72.0)
            apply_material(elbow, "robot_dark")
            elbow.label = f"elbow_{side}"

            f_arm = bd.Pos(el_x + sx * 8.0, 12.0, el_z - f_len / 2.0) * bd.Cylinder(34.0, f_len)
            apply_material(f_arm, "robot_white")
            f_arm.label = f"forearm_{side}"

            hand = bd.Pos(el_x + sx * 8.0, 18.0, el_z - f_len - 55.0) * bd.Box(44.0, 75.0, 108.0)
            apply_material(hand, "robot_dark")
            hand.label = f"hand_{side}"
            parts.extend([u_arm, elbow, f_arm, hand])

    # If in working pose, add a compact laser-scanner / torque driver held between hands
    if pose == "working":
        tool_body = bd.Pos(0.0, 560.0, 1200.0) * bd.Box(380.0, 95.0, 75.0)
        apply_material(tool_body, "robot_blue")
        tool_body.label = "inspection_tablet_tool"
        tool_screen = bd.Pos(0.0, 610.0, 1200.0) * bd.Box(260.0, 12.0, 50.0)
        apply_material(tool_screen, "status_cyan")
        tool_screen.label = "tool_laser_emitter"
        parts.extend([tool_body, tool_screen])

    return bd.Compound(children=parts, label=f"humanoid_{pose}")


@memo
def build_welding_robot_6axis(pedestal_h: float = 900.0, reach_angle_deg: float = 22.0, forearm_deg: float = -12.0):
    """Build a heavy 6-axis industrial laser-hybrid welding robot (reach ~3.2 m).

    Base grounded at Z = 0.0 mm; welding arm extends along +X.
    """
    parts = []

    # Anchor steel baseplate & tapered pedestal
    base_plate = _box_at(1250.0, 1250.0, 80.0, 0.0, 0.0, 0.0, "structural_steel", "base_plate")
    pedestal = _cyl_at(480.0, pedestal_h - 80.0, 0.0, 0.0, 80.0, "structural_steel", "pedestal_column")
    pedestal_flange = _cyl_at(540.0, 70.0, 0.0, 0.0, pedestal_h - 70.0, "robot_dark", "pedestal_flange")
    parts.extend([base_plate, pedestal, pedestal_flange])

    # J1 Rotating Turret
    z_j1 = pedestal_h
    turret_base = _cyl_at(460.0, 340.0, 0.0, 0.0, z_j1, "robot_orange", "j1_turret_drum")
    turret_ears = _box_at(680.0, 520.0, 420.0, 80.0, 0.0, z_j1 + 260.0, "robot_orange", "j1_shoulder_yoke")
    counterweight = _cyl_at(210.0, 620.0, -340.0, 0.0, z_j1 + 260.0, "robot_dark", "counterweight_cylinder")
    parts.extend([turret_base, turret_ears, counterweight])

    # J2 Shoulder axis center
    j2_x = 240.0
    j2_z = z_j1 + 580.0
    j2_drum = bd.Pos(j2_x, 0.0, j2_z) * bd.Rot(90, 0, 0) * bd.Cylinder(220.0, 640.0)
    apply_material(j2_drum, "robot_dark")
    j2_drum.label = "j2_shoulder_motor"
    parts.append(j2_drum)

    # Lower arm boom (1550 mm long, pitched forward by reach_angle_deg from vertical)
    l1 = 1550.0
    a1 = math.radians(reach_angle_deg)
    arm1 = bd.Pos(0.0, 0.0, l1 / 2.0) * bd.Box(280.0, 320.0, l1)
    apply_material(arm1, "robot_orange")
    arm1 = bd.Pos(j2_x, 0.0, j2_z) * bd.Rot(0, reach_angle_deg, 0) * arm1
    arm1.label = "lower_arm_boom"
    parts.append(arm1)

    # J3 Elbow axis center
    j3_x = j2_x + l1 * math.sin(a1)
    j3_z = j2_z + l1 * math.cos(a1)
    j3_drum = bd.Pos(j3_x, 0.0, j3_z) * bd.Rot(90, 0, 0) * bd.Cylinder(195.0, 520.0)
    apply_material(j3_drum, "robot_dark")
    j3_drum.label = "j3_elbow_motor"
    # Wire-feed weld spool mounted atop J3 housing
    wire_spool = bd.Pos(j3_x - 240.0, 0.0, j3_z + 290.0) * bd.Rot(90, 0, 0) * bd.Cylinder(210.0, 140.0)
    apply_material(wire_spool, "steel_304l_coil")
    wire_spool.label = "weld_wire_spool"
    parts.extend([j3_drum, wire_spool])

    # Forearm boom extending forward (+X, pitched by forearm_deg from horizontal)
    l2 = 1600.0
    a2 = math.radians(forearm_deg)
    arm2 = bd.Pos(l2 / 2.0, 0.0, 0.0) * bd.Rot(0, 90, 0) * bd.Cylinder(135.0, l2)
    apply_material(arm2, "robot_orange")
    arm2 = bd.Pos(j3_x, 0.0, j3_z) * bd.Rot(0, -forearm_deg, 0) * arm2
    arm2.label = "forearm_boom"
    parts.append(arm2)

    # Wrist (J4/J5/J6) & Laser-Hybrid Welding Head
    wr_x = j3_x + l2 * math.cos(a2)
    wr_z = j3_z + l2 * math.sin(a2)
    wrist = bd.Pos(wr_x, 0.0, wr_z) * bd.Rot(0, 90, 0) * bd.Cylinder(115.0, 260.0)
    apply_material(wrist, "robot_dark")
    wrist.label = "j5_wrist_assembly"

    # Laser optics box & copper welding nozzle
    laser_head = bd.Pos(wr_x + 250.0, 0.0, wr_z + 40.0) * bd.Box(290.0, 180.0, 210.0)
    apply_material(laser_head, "robot_blue")
    laser_head.label = "laser_hybrid_head"

    seam_tracker = bd.Pos(wr_x + 260.0, 0.0, wr_z + 175.0) * bd.Box(160.0, 110.0, 70.0)
    apply_material(seam_tracker, "status_cyan")
    seam_tracker.label = "optical_seam_tracker"

    torch_nozzle = bd.Pos(wr_x + 480.0, 0.0, wr_z - 15.0) * bd.Rot(0, 90, 0) * bd.Cone(68.0, 24.0, 220.0)
    apply_material(torch_nozzle, "raptor_copper")
    torch_nozzle.label = "weld_torch_nozzle"

    weld_tip = bd.Pos(wr_x + 615.0, 0.0, wr_z - 15.0) * bd.Sphere(36.0)
    apply_material(weld_tip, "weld_arc")
    weld_tip.label = "weld_focal_point"

    parts.extend([wrist, laser_head, seam_tracker, torch_nozzle, weld_tip])
    return bd.Compound(children=parts, label="welding_robot_6axis")


@memo
def build_orbital_boom_welder(mast_height: float = 8400.0, boom_z: float = 3660.0, boom_radius: float = 4150.0):
    """Internal column-and-boom orbital welding machine that sits inside a 9 m Starship barrel.

    Reaches out radially on two opposing sides to perform dual-sided internal
    circumferential seam welds and phased-array ultrasonic (PAUT) NDT inspection.
    """
    parts = []
    # Heavy floor turntable base (grounded at Z = 0)
    base = _cyl_at(1400.0, 420.0, 0.0, 0.0, 0.0, "structural_steel", "orbital_base")
    slew_ring = _cyl_at(1150.0, 260.0, 0.0, 0.0, 420.0, "robot_yellow", "slew_ring")
    parts.extend([base, slew_ring])

    # Central precision vertical mast
    mast = _box_at(780.0, 780.0, mast_height - 680.0, 0.0, 0.0, 680.0, "robot_blue", "vertical_mast")
    mast_cap = _box_at(920.0, 920.0, 220.0, 0.0, 0.0, mast_height - 220.0, "robot_dark", "mast_drive_cap")
    parts.extend([mast, mast_cap])

    # Vertical lift carriage at boom_z
    carriage = _box_at(1240.0, 1240.0, 960.0, 0.0, 0.0, boom_z - 480.0, "robot_yellow", "lift_carriage")
    parts.append(carriage)

    # Dual opposing radial booms spanning inside the 9 m barrel (along +X and -X)
    boom_span = 2.0 * (boom_radius - 380.0)
    boom_beam = _box_at(boom_span, 340.0, 380.0, 0.0, 0.0, boom_z - 190.0, "robot_orange", "radial_weld_boom")
    parts.append(boom_beam)

    for side, sx in (("pos_x", 1.0), ("neg_x", -1.0)):
        tip_x = sx * (boom_radius - 220.0)
        head = _box_at(380.0, 340.0, 340.0, tip_x, 0.0, boom_z - 170.0, "robot_dark", f"internal_weld_head_{side}")
        nozzle = bd.Pos(sx * (boom_radius - 5.0), 0.0, boom_z) * bd.Rot(0, sx * 90, 0) * bd.Cone(55.0, 22.0, 160.0)
        apply_material(nozzle, "raptor_copper")
        nozzle.label = f"internal_nozzle_{side}"
        arc = bd.Pos(sx * (boom_radius + 95.0), 0.0, boom_z) * bd.Sphere(38.0)
        apply_material(arc, "weld_arc")
        arc.label = f"internal_arc_{side}"
        parts.extend([head, nozzle, arc])

    return bd.Compound(children=parts, label="orbital_boom_welder")


@model
def humanoid_robot():
    """Standalone Optimus-class autonomous factory humanoid robot (1.75 m tall)."""
    return build_humanoid("working")


@model
def welding_robot_6axis():
    """Standalone 6-axis heavy industrial laser-hybrid welding robot."""
    return build_welding_robot_6axis()


@model
def robotics_fleet_showcase():
    """Side-by-side showcase of the autonomous Starship factory robotics fleet."""
    floor = _box_at(16.5 * M, 7.5 * M, 0.25 * M, 0.0, 0.0, -0.25 * M, "factory_floor", "calibration_floor")

    h_work = bd.Pos(-6.2 * M, -0.8 * M, 0.0) * build_humanoid("working")
    h_work.label = "humanoid_working"

    h_stand = bd.Pos(-4.4 * M, -0.8 * M, 0.0) * build_humanoid("standing")
    h_stand.label = "humanoid_standing"

    w_bot = bd.Pos(-1.6 * M, 0.0, 0.0) * build_welding_robot_6axis()
    w_bot.label = "welding_robot"

    o_bot = bd.Pos(4.9 * M, 0.0, 0.0) * build_orbital_boom_welder(mast_height=5600.0, boom_z=2800.0, boom_radius=2400.0)
    o_bot.label = "orbital_boom_welder"

    return bd.Compound(children=[floor, h_work, h_stand, w_bot, o_bot], label="robotics_fleet_showcase")


if __name__ == "__main__":
    humanoid_robot()
    welding_robot_6axis()
    robotics_fleet_showcase()
