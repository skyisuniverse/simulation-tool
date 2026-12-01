"""2-DoF articulated bionic neck and sculpted humanoid head with curved smoked
obsidian glass visor, recessed horizontal stereo RGB vision suite, and acoustic temples.

Crown reaches exact Z = 1730.0 mm (TOTAL_HEIGHT).
"""

import math
import build123d as bd
from cad import model
from cad.build123d import mechanism_state

from geometry_utils import (
    apply_material,
    connect_revolute,
    loft_shell_stations,
    loft_stations,
)
from specs import HEAD_TOP_Z, NECK_PITCH_Z, NECK_Y, RANGES


def _head_profile(z: float) -> tuple[float, float, float, float]:
    """Smooth parametric (rx, ry_front, ry_back, y_shift) for the humanoid cranium."""
    z0, z1 = 1522.0, HEAD_TOP_Z
    t = max(0.0, min(1.0, (z - z0) / (z1 - z0)))

    if t >= 0.48:
        u = (t - 0.48) / 0.52
        s = math.sqrt(max(0.022, 1.0 - 0.978 * u * u))
        rx = 79.0 * s
        ry_f = 92.0 * s
        ry_b = 98.0 * s
        y_shift = 2.0 + 12.0 * (u ** 1.2)
    else:
        u = (0.48 - t) / 0.48
        rx = 79.0 * (1.0 - 0.50 * (u ** 1.55))
        ry_f = 92.0 * (1.0 - 0.36 * (u ** 1.45))
        ry_b = 98.0 * (1.0 - 0.56 * (u ** 1.50))
        y_shift = 2.0 - 12.0 * (u ** 1.25)

    return rx, ry_f, ry_b, y_shift


def build_neck_parts() -> tuple[bd.Compound, bd.Shape]:
    """Build slender bionic neck column (Z = 1456 to 1508)."""
    parts = []

    # 1. Central dark anodized structural neck spine column + pitch hub
    neck_core = loft_stations(
        [
            {"z": 1457.0, "rx": 28.0, "ry_front": 30.0, "ry_back": 31.0, "y_shift": NECK_Y, "n": 2.2},
            {"z": 1480.0, "rx": 23.0, "ry_front": 25.5, "ry_back": 26.5, "y_shift": NECK_Y, "n": 2.2},
            {"z": 1503.0, "rx": 18.0, "ry_front": 20.0, "ry_back": 20.0, "y_shift": NECK_Y - 1.0, "n": 2.2},
        ]
    )
    # Compact pitch hub (width = 36 mm -> |X| <= 18, Z = 1508 +- 12 -> Z_max = 1520)
    pitch_hub = (
        bd.Pos(0.0, NECK_Y - 1.0, NECK_PITCH_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(12.0, 36.0)
    )
    neck_spine = neck_core + pitch_hub
    apply_material(neck_spine, "actuator_dark", "neck_column")
    parts.append(neck_spine)

    # 2. Three sleek elastomer ribbed bellows collars (clear of tendon struts at |X|=41!)
    for i, rz in enumerate((1466.0, 1477.0, 1488.0)):
        ring = loft_stations(
            [
                {"z": rz - 2.3, "rx": 31.5, "ry_front": 33.0, "ry_back": 34.0, "y_shift": NECK_Y, "n": 2.2},
                {"z": rz + 2.3, "rx": 31.5, "ry_front": 33.0, "ry_back": 34.0, "y_shift": NECK_Y, "n": 2.2},
            ]
        ) - loft_stations(
            [
                {"z": rz - 3.0, "rx": 28.8, "ry_front": 30.5, "ry_back": 31.5, "y_shift": NECK_Y, "n": 2.2},
                {"z": rz + 3.0, "rx": 28.8, "ry_front": 30.5, "ry_back": 31.5, "y_shift": NECK_Y, "n": 2.2},
            ]
        )
        apply_material(ring, "elastomer", f"neck_bellow_ring_{i + 1}")
        parts.append(ring)

    # 3. Twin brushed titanium lateral tendon struts (|X| = 40 -> >= 3.5 mm clear of rings!)
    for side, tag in ((1, "l"), (-1, "r")):
        strut = (
            bd.Pos(side * 40.5, NECK_Y + 2.0, 1480.0)
            * bd.Rot(0, side * 4.0, 0)
            * bd.Cylinder(4.6, 40.0)
        )
        apply_material(strut, "titanium_accent", f"neck_tendon_strut_{tag}")
        parts.append(strut)

    comp = bd.Compound(children=parts, label="neck")
    return comp, neck_spine


def build_head_parts() -> tuple[bd.Compound, bd.Shape]:
    """Build sleek Optimus/Figure-class head with curved smoked obsidian visor
    and recessed horizontal stereo RGB camera suite separated by a >= 4 mm air gap.
    """
    parts = []

    # 1. Inner dark obsidian cranium bulkhead (inset 12 mm inside outer skin; Z_min = 1528 clears neck pitch hub Z=1520!)
    inner_zs = [1528.0, 1558.0, 1588.0, 1618.0, 1648.0, 1678.0, 1704.0]
    inner_stations = []
    for z in inner_zs:
        rx, ry_f, ry_b, ys = _head_profile(z)
        inner_stations.append(
            {
                "z": z,
                "rx": max(15.0, rx - 12.0),
                "ry_front": max(17.0, ry_f - 12.5),
                "ry_back": max(17.0, ry_b - 12.0),
                "y_shift": ys,
                "n": 2.35,
            }
        )
    sensor_bulkhead = loft_stations(inner_stations)

    # Neck-pitch clevis ears straddling neck pitch_hub (|X| = 21..28 -> 3 mm clear of hub |X|<=18!)
    ear_l = (
        bd.Pos(24.5, NECK_Y - 1.0, NECK_PITCH_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(11.0, 7.0)
        + bd.Pos(24.5, NECK_Y - 1.0, NECK_PITCH_Z + 14.0) * bd.Box(7.0, 22.0, 26.0)
    )
    ear_r = (
        bd.Pos(-24.5, NECK_Y - 1.0, NECK_PITCH_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(11.0, 7.0)
        + bd.Pos(-24.5, NECK_Y - 1.0, NECK_PITCH_Z + 14.0) * bd.Box(7.0, 22.0, 26.0)
    )
    head_core = sensor_bulkhead + ear_l + ear_r
    apply_material(head_core, "actuator_dark", "head_sensor_bulkhead")
    parts.append(head_core)

    # 2. Curved Glossy Smoked Obsidian Glass Visor (Z = 1540..1680, front wrap -143 to -37 deg)
    # Thickness = 3.5 mm -> inner face sits ~9 mm proud of sensor_bulkhead (plenty of air for optics!)
    visor_zs = [1540.0, 1575.0, 1610.0, 1645.0, 1680.0]
    visor_stations = []
    for z in visor_zs:
        rx, ry_f, ry_b, ys = _head_profile(z)
        visor_stations.append(
            {
                "z": z,
                "rx_out": rx,
                "ry_front_out": ry_f,
                "ry_back_out": ry_b,
                "thickness": 3.5,
                "ang_start_deg": -143.0,
                "ang_end_deg": -37.0,
                "y_shift": ys,
                "n": 2.35,
                "arc_pts": 22,
            }
        )
    visor = loft_shell_stations(visor_stations)
    apply_material(visor, "visor", "head_obsidian_visor")
    parts.append(visor)

    # 3. Seamless Pearl-White Cranium Helmet Shell (rear & temples, with circular acoustic cutouts!)
    rear_zs = [1530.0, 1568.0, 1607.0, 1646.0, 1684.0]
    rear_stations = []
    for z in rear_zs:
        rx, ry_f, ry_b, ys = _head_profile(z)
        rear_stations.append(
            {
                "z": z,
                "rx_out": rx,
                "ry_front_out": ry_f,
                "ry_back_out": ry_b,
                "thickness": 7.0,
                "ang_start_deg": -33.0,
                "ang_end_deg": 213.0,
                "y_shift": ys,
                "n": 2.35,
                "arc_pts": 28,
            }
        )
    cranium_rear = loft_shell_stations(rear_stations)
    # Cut clean circular recesses on both temples so ear rings nest flush with 1 mm reveal!
    ear_cut = (
        bd.Pos(0.0, 8.0, 1612.0) * bd.Rot(0, 90, 0) * bd.Cylinder(18.2, 180.0)
    )
    cranium_rear = cranium_rear - ear_cut
    apply_material(cranium_rear, "shell_pearl", "head_cranium_shell")
    parts.append(cranium_rear)

    # Upper forehead & rounded crown cap (Z = 1685.5 to exact HEAD_TOP_Z = 1730.0)
    crown_zs = [1685.5, 1697.0, 1709.0, 1720.0, 1726.5, HEAD_TOP_Z]
    crown_stations = []
    for z in crown_zs:
        rx, ry_f, ry_b, ys = _head_profile(z)
        crown_stations.append(
            {
                "z": z,
                "rx": rx,
                "ry_front": ry_f,
                "ry_back": ry_b,
                "y_shift": ys,
                "n": 2.30,
                "pts": 28,
            }
        )
    crown_outer = loft_stations(crown_stations)
    crown_in_stations = []
    for z in [1684.0, 1696.0, 1708.0, 1716.0]:
        rx, ry_f, ry_b, ys = _head_profile(z)
        crown_in_stations.append(
            {
                "z": z,
                "rx": max(10.0, rx - 8.5),
                "ry_front": max(10.0, ry_f - 8.5),
                "ry_back": max(10.0, ry_b - 8.5),
                "y_shift": ys,
                "n": 2.30,
                "pts": 24,
            }
        )
    crown_cap = crown_outer - loft_stations(crown_in_stations)
    apply_material(crown_cap, "shell_pearl", "head_crown_cap")
    parts.append(crown_cap)

    # Lower sculpted pearl chin rim (Z = 1529.5..1537.5, smoothly aligned with lower jaw contour!)
    chin_zs = [1529.5, 1533.5, 1537.5]
    chin_stations = []
    for z in chin_zs:
        rx, ry_f, ry_b, ys = _head_profile(z)
        chin_stations.append(
            {
                "z": z,
                "rx_out": rx,
                "ry_front_out": ry_f,
                "ry_back_out": ry_b,
                "thickness": 6.2,
                "ang_start_deg": -143.0,
                "ang_end_deg": -37.0,
                "y_shift": ys,
                "n": 2.35,
                "arc_pts": 20,
            }
        )
    chin_guard = loft_shell_stations(chin_stations)
    apply_material(chin_guard, "shell_pearl", "head_chin_guard")
    parts.append(chin_guard)

    # 4. Internal Horizontal Stereo Vision Camera Suite (recessed cleanly behind visor with >= 4 mm air gap!)
    # At Z=1622: bulkhead front is at Y ≈ -77.5 mm; visor inner face at X=+-26 is at Y ≈ -83.5 mm;
    # at X=0 visor inner face is at Y ≈ -86.5 mm.
    # Place slim optics right at Y = -78.5..-80.8 (clean gap from BOTH bulkhead and visor!)
    cam_specs = [
        ("cam_left", 25.0, -75.9, 1620.0, 7.8),
        ("cam_right", -25.0, -75.9, 1620.0, 7.8),
        ("cam_center_depth", 0.0, -79.2, 1620.0, 5.2),
    ]
    for cname, cx, cy, cz, cr in cam_specs:
        bezel = (
            bd.Pos(cx, cy - 1.6, cz)
            * bd.Rot(90, 0, 0)
            * (bd.Cylinder(cr, 2.4) - bd.Cylinder(cr * 0.66, 3.2))
        )
        apply_material(bezel, "titanium_accent", f"{cname}_bezel")
        parts.append(bezel)

        lens = (
            bd.Pos(cx, cy - 1.8, cz)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(cr * 0.62, 1.8)
        )
        apply_material(lens, "optics_lens", f"{cname}_lens")
        parts.append(lens)

    # Minimalist recessed ice-cyan brow status strip (cleanly behind visor!)
    brow_led = bd.Pos(0.0, -81.0, 1640.0) * bd.Box(38.0, 1.4, 2.2)
    apply_material(brow_led, "led_cyan", "head_visor_status_led")
    parts.append(brow_led)

    # 5. Brushed Titanium Acoustic Temple / Ear-Pod Rings nested cleanly inside temple cutouts!
    for side, tag in ((1, "l"), (-1, "r")):
        ear_ring = (
            bd.Pos(side * 77.5, 8.0, 1612.0)
            * bd.Rot(0, 90, 0)
            * (bd.Cylinder(17.0, 3.5) - bd.Cylinder(11.2, 4.5))
        )
        apply_material(ear_ring, "titanium_accent", f"head_ear_ring_{tag}")
        parts.append(ear_ring)

        ear_mesh = (
            bd.Pos(side * 76.8, 8.0, 1612.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(10.6, 2.6)
        )
        apply_material(ear_mesh, "elastomer", f"head_ear_mesh_{tag}")
        parts.append(ear_mesh)

    comp = bd.Compound(children=parts, label="head")
    return comp, head_core


def build_head_neck_assembly():
    """Build articulated Neck + Head assembly with neck_pitch joint.

    Returns (assembly, neck_comp, head_comp).
    """
    neck_comp, _ = build_neck_parts()
    head_comp, _ = build_head_parts()

    connect_revolute(
        "neck_pitch",
        neck_comp,
        head_comp,
        origin=(0.0, NECK_Y - 1.0, NECK_PITCH_Z),
        direction=(1.0, 0.0, 0.0),
        angular_range=RANGES["neck_pitch"],
        angle=0.0,
    )

    asm = bd.Compound(children=[neck_comp, head_comp], label="head_neck_assembly")
    return asm, neck_comp, head_comp


@model
def head():
    asm, _, _ = build_head_neck_assembly()
    z_max = asm.bounding_box().max.Z
    assert abs(z_max - HEAD_TOP_Z) < 0.5, f"Expected crown at {HEAD_TOP_Z}, got {z_max}"
    mechanism_state(asm, "neutral", neck_pitch=0.0)
    mechanism_state(asm, "nod_down", neck_pitch=22.0)
    mechanism_state(asm, "look_up", neck_pitch=-18.0)
    return asm


if __name__ == "__main__":
    head()
