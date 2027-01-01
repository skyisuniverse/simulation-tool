"""Multi-Mode Hexagonal Tile Servicing End-Effector (Toolhead).

Engineered for both intact-tile placement AND broken/cracked-tile extraction on
SpaceX Starship's heatshield:
1. 6-Axis Force/Torque Load-Cell Sensor Ring (monitors snap-on pin seating force
   and prevents overloading fragile silica ceramic tiles).
2. 3 Independent Soft-Silicone Vacuum Suction Cups (120° triad at 30°, 150°, 270°)
   for gentle, even handling of intact & replacement tiles.
3. 3 Radially-Sliding Beveled Titanium Edge-Pry / Extraction Claws (at 90°, 210°,
   330°) coupled via `gripper_claws` (`rack_and_pinion_pair`): slides into the
   4 mm thermal expansion gap to mechanically extract cracked/shattered tiles
   that cannot hold vacuum!
4. Center Pin-Inspection Optical Camera & Laser Crosshair Ring + Pneumatic
   Pin-Cleaning Air-Knife Nozzle.

Local coordinate frame:
- Origin (0, 0, 0) : Manipulator wrist-pitch pivot center.
- +Y : Tool approach normal (pointing toward Starship tile surface).
- Force/torque collar begins at Y = +38.2 mm (mating to wrist roll actuator).
- Vacuum suction cup sealing face lies exactly at Y = +95.0 mm (ARM_L3).
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model
from cad.build123d import mechanism_state, rack_and_pinion_pair

from lib.specs import (
    ARM_L3,
    CLAW_RADIAL_HOME,
    mat_alu_dark,
    mat_alu_machined,
    mat_carbon,
    mat_optic_lens,
    mat_pneumatic_blue,
    mat_safety_orange,
    mat_silicone_pad,
    mat_stainless,
    mat_titanium,
)

# Radial claw closing stroke: from R_inner = 136.0 mm (open) down to R_tip = 120.6 mm
# (0.6 mm crisp non-penetrating clearance to 120.0 mm hex tile flat!).
CLAW_CLOSE_STROKE = 14.0


def _make_single_claw(angle_deg: float, idx: int) -> bd.Compound:
    """Build one beveled titanium edge-pry extraction claw at radial azimuth `angle_deg`
    in the XZ plane (measured from +X toward +Z). Built in OPEN position (R_inner = 136.0 mm).
    """
    r_inner = CLAW_RADIAL_HOME + 2.0  # 136.0 mm inner gripping face when open

    # Build in local frame where +X is radially outward from tool axis, +Y is tool normal
    # Carriage slide block riding on radial dovetail rail (Y in [64.0, 76.0], X in [r_inner, r_inner + 26])
    carriage = bd.Pos(r_inner + 13.0, 70.0, 0.0) * bd.Box(26.0, 12.0, 22.0)

    # Forward finger arm extending alongside the tile perimeter (Y in [76.0, 117.5], thickness 2.8 mm -> fits 4 mm gap!)
    finger_blade = bd.Pos(r_inner + 1.5, 96.5, 0.0) * bd.Box(3.0, 42.0, 20.0)
    # Stiffening gusset rib on the outer side of the finger (behind tile face, Y in [76, 94])
    gusset = bd.Pos(r_inner + 8.0, 84.0, 0.0) * bd.Box(12.0, 18.0, 16.0)
    # Subtle inward gripping bevel tip right at Y in [114.5, 117.5] (does not exceed tile back at 95+24=119)
    tip_lip = bd.Pos(r_inner + 0.5, 116.0, 0.0) * bd.Box(3.8, 3.0, 18.0)

    claw_solid = carriage + finger_blade + gusset + tip_lip
    # Rotate around Y axis so +X maps to (cos(a), 0, sin(a)) in XZ plane
    # Note: Rot(0, -angle_deg, 0) maps (1, 0, 0) -> (cos(a), 0, sin(a))!
    claw_placed = bd.Rot(0, -angle_deg, 0) * claw_solid
    claw_placed.material = mat_titanium()
    claw_placed.color = "#868f9a"
    claw_placed.label = f"ee_claw_finger_{idx}"

    # Anodized safety-orange wear pad / high-vis marker on carriage back
    marker = bd.Rot(0, -angle_deg, 0) * (
        bd.Pos(r_inner + 26.2, 70.0, 0.0) * bd.Box(2.4, 10.0, 16.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    )
    marker.material = mat_safety_orange()
    marker.color = "#e05a1e"
    marker.label = f"ee_claw_marker_{idx}"

    return bd.Compound(children=[claw_placed, marker], label=f"ee_claw_{idx}")


def make_end_effector_assembly(prefix: str = "end_effector") -> bd.Compound:
    """Build the complete articulated multi-mode hex tile end-effector."""
    base_parts: list[bd.Shape] = []

    # 1. 6-Axis Force/Torque Load-Cell Sensor Ring (Y in [38.2, 54.0 mm])
    ft_ring = (
        bd.Pos(0, 46.1, 0)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(38.0, 15.8)
    )
    ft_ring.material = mat_safety_orange()
    ft_ring.color = "#e05a1e"
    ft_ring.label = "ee_force_torque_sensor"
    base_parts.append(ft_ring)

    # 2. Central Hexagonal Spider Body + 3 Claw Guide Rails (90°, 210°, 330°)
    #    + 3 Vacuum Cup Outrigger Arms (30°, 150°, 270°), spanning Y in [54.2, 74.0]
    hub = bd.Pos(0, 64.1, 0) * bd.Rot(-90, 0, 0) * bd.Cylinder(44.0, 19.8)

    claw_arms = []
    for deg in (90.0, 210.0, 330.0):
        # Radial guide beam from R=38 to R=166.5, recessed back slightly (Y in [54.2, 63.6])
        # so the sliding claw carriage (Y in [64.0, 76.0]) glides cleanly in front of it!
        arm = bd.Rot(0, -deg, 0) * (
            bd.Pos(102.25, 58.9, 0.0) * bd.Box(129.0, 9.4, 24.0)
        )
        # End-stop bumper at outer radial tip (R in [166.5, 173.5], Y in [54.2, 74.0])
        stop = bd.Rot(0, -deg, 0) * (
            bd.Pos(170.0, 64.1, 0.0) * bd.Box(7.0, 19.8, 24.0)
        )
        claw_arms.extend([arm, stop])

    vac_arms = []
    for deg in (30.0, 150.0, 270.0):
        varm = bd.Rot(0, -deg, 0) * (
            bd.Pos(56.0, 64.1, 0.0) * bd.Box(52.0, 16.0, 24.0)
        )
        vpad = bd.Rot(0, -deg, 0) * (
            bd.Pos(74.0, 64.1, 0.0) * bd.Rot(-90, 0, 0) * bd.Cylinder(21.0, 19.8)
        )
        vac_arms.extend([varm, vpad])

    spider = hub + claw_arms + vac_arms
    spider.material = mat_alu_dark()
    spider.color = "#2b313a"
    spider.label = "ee_hex_spider"
    base_parts.append(spider)

    # 3. Three Independent Soft-Silicone Vacuum Suction Cups (at 30°, 150°, 270°, R=74 mm)
    # Cup extends from Y = 74.2 mm out to EXACTLY Y = ARM_L3 (95.0 mm)!
    cup_len = ARM_L3 - 74.2  # 20.8 mm
    cup_prof = [
        (8.0, 0.0),
        (16.0, 0.0),
        (26.5, cup_len - 4.0),
        (26.5, cup_len),
        (21.0, cup_len),
        (18.0, cup_len - 6.0),
        (8.0, 5.0),
    ]
    cup_face = bd.make_face(bd.Polyline(*cup_prof, close=True))
    cup_xz = bd.Rot(90, 0, 0) * cup_face
    cup_proto = bd.revolve(cup_xz, axis=bd.Axis.Z, revolution_arc=360.0)
    assert cup_proto.volume > 0, "End-effector suction cup inverted"

    for k, deg in enumerate((30.0, 150.0, 270.0), start=1):
        rad = math.radians(deg)
        cx = 74.0 * math.cos(rad)
        cz = 74.0 * math.sin(rad)
        # Rotate cup from +Z axis to +Y axis via Rot(-90, 0, 0)
        cup = bd.Pos(cx, 74.2, cz) * bd.Rot(-90, 0, 0) * cup_proto
        cup.material = mat_silicone_pad()
        cup.color = "#232830"
        cup.label = f"ee_vac_cup_{k}"
        base_parts.append(cup)

        # Pneumatic vacuum manifold elbow collar at back of vacuum arm (Y in [46.0, 54.0])
        port = bd.Pos(cx, 50.0, cz) * bd.Rot(-90, 0, 0) * bd.Cylinder(7.5, 8.0)
        port.material = mat_pneumatic_blue()
        port.color = "#1e6bb8"
        port.label = f"ee_vac_port_{k}"
        base_parts.append(port)

    # 4. Central Pin-Alignment Laser / Optical Inspection Camera & Air-Knife Pin Cleaner
    cam_body = bd.Pos(0, 79.5, 0) * bd.Rot(-90, 0, 0) * bd.Cylinder(17.0, 10.6)
    cam_body.material = mat_alu_machined()
    cam_body.color = "#a8b2bd"
    cam_body.label = "ee_alignment_camera"
    base_parts.append(cam_body)

    cam_lens = bd.Pos(0, 86.2, 0) * bd.Rot(-90, 0, 0) * bd.Cylinder(12.0, 2.4)
    cam_lens.material = mat_optic_lens()
    cam_lens.color = "#28a8c8"
    cam_lens.label = "ee_alignment_lens"
    base_parts.append(cam_lens)

    # Compressed-air pin-cleaning air-knife nozzle offset slightly to +Z=26 mm
    nozzle = bd.Pos(0, 81.0, 26.0) * bd.Rot(-90, 0, 0) * bd.Cone(5.5, 2.5, 13.0)
    nozzle.material = mat_pneumatic_blue()
    nozzle.color = "#1e6bb8"
    nozzle.label = "ee_pin_air_nozzle"
    base_parts.append(nozzle)

    ee_base = bd.Compound(children=base_parts, label="ee_body")

    # 5. Three Coupled Radial Edge-Pry Extraction Claws (LinearJoints sliding INWARD)
    claw_assemblies = []
    claw_ratios = {}
    for k, deg in enumerate((90.0, 210.0, 330.0), start=1):
        claw = _make_single_claw(deg, k)
        rad = math.radians(deg)
        # Positive slide moves claw INWARD toward tool centerline to grip tile flats!
        inward_dir = (-math.cos(rad), 0.0, -math.sin(rad))
        slide_pt = (136.0 * math.cos(rad), 70.0, 136.0 * math.sin(rad))
        jname = f"ee_claw_{k}_slide"
        joint = bd.LinearJoint(
            jname,
            ee_base,
            axis=bd.Axis(slide_pt, inward_dir),
            linear_range=(0.0, CLAW_CLOSE_STROKE),
        )
        bd.RigidJoint(jname, claw, bd.Location(slide_pt))
        joint.connect_to(claw.joints[jname], position=0.0)
        claw_assemblies.append(claw)
        claw_ratios[jname] = CLAW_CLOSE_STROKE  # coupling value 0 -> open, 1 -> clamped!

    # Reference pinion for synchronous 3-jaw rack-and-pinion coupling (`gripper_claws` in [0, 1])
    bd.RevoluteJoint(
        "ee_claw_pinion",
        ee_base,
        axis=bd.Axis((0.0, 64.0, 0.0), (0.0, 1.0, 0.0)),
        angular_range=(-180.0, 180.0),
    )

    asm = bd.Compound(children=[ee_base, *claw_assemblies], label=prefix)
    rack_and_pinion_pair(asm, "gripper_claws", ee_claw_pinion=90.0, **claw_ratios)
    mechanism_state(asm, "open", gripper_claws=0.0)
    mechanism_state(asm, "clamped", gripper_claws=1.0)
    return asm


@model
def tile_end_effector():
    """Standalone multi-mode hexagonal tile servicing end-effector with 3 coupled pry claws."""
    asm = make_end_effector_assembly("tile_end_effector")
    return asm


if __name__ == "__main__":
    tile_end_effector()
