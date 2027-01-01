"""Coaxial Shrouded Ducted-Fan Propulsion Nacelle for the Starship TPS Drone.

Features:
- Aerodynamic bellmouth carbon-fiber safety shroud (Ø430 mm bore / Ø484 mm OD)
  preventing propeller contact with Starship's ceramic tiles or mounting pins.
- 4 radial airfoil stator struts supporting a central motor nacelle.
- Dual coaxial brushless outrunner motors (upper & lower) with ventilated bells
  and visible copper stator coils.
- Counter-rotating 3-blade swept carbon propellers (upper CW, lower CCW).
- CNC-machined inboard tilt-trunnion boss & safety rim accent stripe.

Local frame:
- Origin (0, 0, 0) at center of duct & tilt-axis intersection.
- +Z : Thrust / intake axis (inward airflow from +Z to -Z).
- -X : Inboard side where the tilt-drive trunnion connects to the airframe boom.
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import mass

from lib.specs import (
    DUCT_HEIGHT,
    DUCT_INNER_R,
    DUCT_OUTER_R,
    mat_alu_dark,
    mat_alu_machined,
    mat_carbon,
    mat_copper_winding,
    mat_safety_orange,
    mat_titanium,
)


def _make_propeller_rotor(blade_r: float, hub_r: float, handedness: int, label: str) -> bd.Shape:
    """Build a 3-blade swept carbon-fiber propeller centered at Z=0, hub Z in [-6, +6]."""
    hub = bd.Cylinder(hub_r, 12.0)
    if handedness > 0:
        spinner = bd.Pos(0, 0, 6.0) * bd.Cone(
            hub_r * 0.85,
            3.5,
            12.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    else:
        spinner = bd.Pos(0, 0, -6.0) * bd.Cone(
            3.5,
            hub_r * 0.85,
            10.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
        )
    rotor = hub + spinner

    blades = []
    pitch_sign = 1.0 if handedness > 0 else -1.0
    for b in range(3):
        az = b * 120.0
        stations = [
            (hub_r - 3.0, 20.0, 5.4, 22.0 * pitch_sign, 0.0),
            (blade_r * 0.36, 32.0, 4.6, 18.0 * pitch_sign, 5.0 * pitch_sign),
            (blade_r * 0.74, 28.0, 3.4, 12.0 * pitch_sign, 8.0 * pitch_sign),
            (blade_r, 14.0, 2.0, 7.0 * pitch_sign, 2.0 * pitch_sign),
        ]
        faces = []
        for rx, chord, thick, pitch_deg, sweep_y in stations:
            e_face = (
                bd.Pos(rx, sweep_y, 0.0)
                * bd.Rot(pitch_deg, 0, 0)
                * bd.Rot(0, 90, 0)
                * bd.Ellipse(thick / 2.0, chord / 2.0)
            )
            faces.append(e_face)
        blade_solid = bd.loft(faces, ruled=True)
        blades.append(bd.Rot(0, 0, az) * blade_solid)

    rotor = rotor + blades
    rotor.material = mat_carbon()
    rotor.color = "#23272e"
    rotor.label = label
    return rotor


def make_thruster_nacelle_parts(inboard_sign: int = -1, prefix: str = "nacelle") -> list[bd.Shape]:
    """Build all parts of one coaxial shrouded thruster nacelle with zero overlap.

    inboard_sign = -1 places the tilt trunnion on the -X face (for +X starboard pods).
    inboard_sign = +1 places the tilt trunnion on the +X face (for -X port pods).
    """
    half_h = DUCT_HEIGHT / 2.0  # 68.0 mm
    r_in = DUCT_INNER_R         # 215.0 mm
    r_out = DUCT_OUTER_R        # 242.0 mm

    # 1. Aerodynamic bellmouth duct shroud (2D profile in XY mapped to XZ, revolved about Z)
    prof_pts = [
        (r_in + 10.0, half_h),
        (r_out - 2.0, half_h - 4.0),
        (r_out, half_h - 14.0),
        (r_out, -half_h + 18.0),
        (r_out - 8.0, -half_h),
        (r_in + 4.0, -half_h),
        (r_in, -half_h + 16.0),
        (r_in, half_h - 20.0),
        (r_in + 3.0, half_h - 8.0),
    ]
    prof_face = bd.make_face(bd.Polyline(*prof_pts, close=True))
    prof_face = bd.fillet(prof_face.vertices(), 2.8)
    prof_xz = bd.Rot(90, 0, 0) * prof_face
    shroud = bd.revolve(prof_xz, axis=bd.Axis.Z, revolution_arc=360.0)
    assert shroud.volume > 1e6, f"Unexpected shroud volume: {shroud.volume}"
    shroud.material = mat_carbon()
    shroud.color = "#282c34"
    shroud.label = f"{prefix}_shroud"
    mass(shroud, 950.0)  # hollow foam-core carbon-fiber bellmouth duct shroud

    # 2. High-visibility safety warning band hugging outer shroud upper wall (Z in [38, 50])
    band_outer = bd.Cylinder(r_out + 2.2, 12.0)
    band_inner = bd.Cylinder(r_out + 0.15, 13.0)
    band = bd.Pos(0, 0, half_h - 24.0) * (band_outer - band_inner)
    band.material = mat_safety_orange()
    band.color = "#e05a1e"
    band.label = f"{prefix}_safety_ring"

    # 3. Central coaxial motor housing & 4 streamlined stator struts (Z in [-21, +21])
    hub_outer_r = 45.0
    hub_body = bd.Cylinder(hub_outer_r, 42.0)
    hub_flange = bd.Cylinder(hub_outer_r + 5.0, 12.0)
    core = hub_body + hub_flange

    struts = []
    for k in range(4):
        ang = 45.0 + 90.0 * k
        s_box = bd.Pos(hub_outer_r - 4.0, 0, 0) * bd.Box(
            r_in - hub_outer_r + 8.0,
            10.0,
            22.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
        )
        s_box = s_box.chamfer(2.8, None, s_box.edges().filter_by(bd.Axis.X))
        struts.append(bd.Rot(0, 0, ang) * s_box)

    # Trim outer strut tips concentrically inside shroud bore (0.15 mm clearance)
    stator_spider = (core + struts) & bd.Cylinder(r_in - 0.15, DUCT_HEIGHT)
    stator_spider.material = mat_alu_machined()
    stator_spider.color = "#aeb6bf"
    stator_spider.label = f"{prefix}_stator_frame"

    # 4. Upper & lower brushless outrunner motors (clean Z stack, zero overlap)
    motors = []
    for name_tag, z_sign in (("upper", 1), ("lower", -1)):
        # Copper winding ring: |Z| in [21.2, 31.0]
        coil = bd.Pos(0, 0, z_sign * 26.1) * (
            bd.Cylinder(36.0, 9.8) - bd.Cylinder(22.0, 10.2)
        )
        coil.material = mat_copper_winding()
        coil.color = "#c87533"
        coil.label = f"{prefix}_{name_tag}_stator_coil"
        motors.append(coil)

        # Ventilated titanium outrunner motor bell: |Z| in [31.3, 44.5]
        bell = bd.Cylinder(40.5, 13.2)
        vent_cuts = []
        for v in range(8):
            va = v * 45.0
            vent_cuts.append(
                bd.Rot(0, 0, va)
                * bd.Pos(35.0, 0, 0)
                * bd.Box(14.0, 6.5, 7.0)
            )
        bell = bd.Pos(0, 0, z_sign * 37.9) * (bell - vent_cuts)
        bell.material = mat_titanium()
        bell.color = "#6e757d"
        bell.label = f"{prefix}_{name_tag}_motor_bell"
        motors.append(bell)

    # 5. Counter-rotating 3-blade carbon propellers (hub |Z| in [45.0, 57.0])
    prop_r = r_in - 7.0
    upper_prop = bd.Pos(0, 0, 51.0) * _make_propeller_rotor(
        prop_r, 23.0, handedness=1, label=f"{prefix}_prop_upper"
    )
    lower_prop = bd.Pos(0, 0, -51.0) * _make_propeller_rotor(
        prop_r, 23.0, handedness=-1, label=f"{prefix}_prop_lower"
    )

    # 6. Inboard CNC Tilt-Trunnion Boss (conforms concentrically outside shroud)
    trunnion_pad = bd.Pos(inboard_sign * (r_out - 4.0), 0, 0) * bd.Box(
        22.0,
        74.0,
        66.0,
        align=(
            bd.Align.MIN if inboard_sign > 0 else bd.Align.MAX,
            bd.Align.CENTER,
            bd.Align.CENTER,
        ),
    )
    trunnion_collar = (
        bd.Pos(inboard_sign * (r_out + 16.0), 0, 0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            26.0,
            24.0,
            align=(
                bd.Align.CENTER,
                bd.Align.CENTER,
                bd.Align.MIN if inboard_sign > 0 else bd.Align.MAX,
            ),
        )
    )
    axle_bore = (
        bd.Pos(inboard_sign * (r_out + 18.0), 0, 0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(13.0, 56.0)
    )
    # Subtract shroud outer envelope (+0.15 mm) so pad hugs outer shroud with zero overlap
    shroud_keepout = bd.Cylinder(r_out + 0.15, DUCT_HEIGHT + 10.0)
    trunnion = (trunnion_pad + trunnion_collar) - [axle_bore, shroud_keepout]
    trunnion.material = mat_alu_dark()
    trunnion.color = "#2e343d"
    trunnion.label = f"{prefix}_tilt_trunnion"

    return [shroud, band, stator_spider, *motors, upper_prop, lower_prop, trunnion]


@model
def thruster_nacelle():
    """Standalone starboard coaxial shrouded ducted-fan propulsion nacelle."""
    parts = make_thruster_nacelle_parts(inboard_sign=-1, prefix="nacelle")
    asm = bd.Compound(children=parts, label="thruster_nacelle")
    bb = asm.bounding_box()
    assert bb.size.Y > 470.0 and bb.size.Y < 500.0, f"Unexpected shroud OD: {bb.size.Y}"
    return asm


if __name__ == "__main__":
    thruster_nacelle()
