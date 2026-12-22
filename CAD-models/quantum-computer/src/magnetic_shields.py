"""Retractable Mu-Metal Magnetic & Thermal Shield Clamshell Doors (right and left).

Both doors are built in their closed (0 deg) world position wrapping around the
borosilicate vacuum cylinder (R = 82 mm) with 6.5 mm radial air clearance.
The root assembly connects them via symmetric RevoluteJoints at (+/-72.83, +65.58).
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import spec


def _cyl_sector_shell(r_in: float, r_out: float, phi0_deg: float, phi1_deg: float, z0: float, height: float):
    """Build a clean cylindrical arc sector solid from polar angle phi0_deg to phi1_deg (CCW)."""
    p0_in = spec.polar_xy(r_in, phi0_deg)
    p1_in = spec.polar_xy(r_in, phi1_deg)
    p0_out = spec.polar_xy(r_out, phi0_deg)
    p1_out = spec.polar_xy(r_out, phi1_deg)
    mid_phi = 0.5 * (phi0_deg + phi1_deg)
    pm_in = spec.polar_xy(r_in, mid_phi)
    pm_out = spec.polar_xy(r_out, mid_phi)

    outer_arc = bd.ThreePointArc(p0_out, pm_out, p1_out)
    inner_arc = bd.ThreePointArc(p1_in, pm_in, p0_in)
    e1 = bd.Line(p1_out, p1_in)
    e0 = bd.Line(p0_in, p0_out)
    wire = bd.Wire([outer_arc, e1, inner_arc, e0])
    face = bd.Face(wire)
    return bd.Pos(0, 0, z0) * bd.extrude(face, height, dir=(0, 0, 1))


def _build_shield_door(side: str):
    is_right = side == "right"
    if is_right:
        phi0 = spec.SHIELD_RIGHT_PHI0  # -86.0 (front edge)
        phi1 = spec.SHIELD_RIGHT_PHI1  # +30.0 (rear edge)
        front_phi = phi0
        rear_phi = phi1
        hx = spec.SHIELD_HINGE_X
    else:
        phi0 = 180.0 - spec.SHIELD_RIGHT_PHI1  # +150.0 (rear edge)
        phi1 = 180.0 - spec.SHIELD_RIGHT_PHI0  # +266.0 (front edge)
        front_phi = phi1
        rear_phi = phi0
        hx = -spec.SHIELD_HINGE_X
    hy = spec.SHIELD_HINGE_Y

    z0 = spec.SHIELD_Z0  # 142.0
    z1 = spec.SHIELD_Z1  # 368.0
    h = spec.SHIELD_H    # 226.0

    # 1. Outer architectural anodized aluminum curved clamshell (R = 91.8 .. 96.0)
    outer = _cyl_sector_shell(spec.SHIELD_OUTER_R0, spec.SHIELD_OUTER_R1, phi0, phi1, z0, h)

    # Machined horizontal accent reveal grooves near top & bottom of outer shell
    grooves = []
    for gz in (z0 + 10.0, z1 - 12.5):
        grooves.append(
            bd.Pos(0, 0, gz)
            * (
                bd.Cylinder(spec.SHIELD_OUTER_R1 + 1.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                - bd.Cylinder(spec.SHIELD_OUTER_R1 - 1.2, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        )
    outer = outer - grooves

    # 5 vertical architectural exterior flutes / ribs along the curve (Z = 156 .. 354)
    ribs = []
    for k in range(5):
        f_phi = phi0 + 18.0 + k * 20.0
        rib = _cyl_sector_shell(
            spec.SHIELD_OUTER_R1 - 0.2, spec.SHIELD_OUTER_R1 + 1.4, f_phi - 1.2, f_phi + 1.2, z0 + 16.0, h - 32.0
        )
        ribs.append(rib)
    for r in ribs:
        outer = outer + r

    # Integrated top & bottom machined hinge lug arms connecting rear edge to hinge knuckle
    rx, ry = spec.polar_xy((spec.SHIELD_OUTER_R0 + spec.SHIELD_OUTER_R1) / 2.0, rear_phi)
    dx, dy = hx - rx, hy - ry
    lug_len = math.hypot(dx, dy)
    lug_ang = math.degrees(math.atan2(dy, dx))
    mx, my = (rx + hx) / 2.0, (ry + hy) / 2.0

    for kz0 in (z0, z1 - 12.0):
        arm = (
            bd.Pos(mx, my, kz0)
            * bd.Rot(0, 0, lug_ang)
            * bd.Box(lug_len, 8.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        knuckle = bd.Pos(hx, hy, kz0) * bd.Cylinder(
            spec.SHIELD_KNUCKLE_R, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        outer = outer + arm + knuckle

    # Bore clean vertical pivot holes through top & bottom knuckles (R = 3.65 > pin R = 3.4)
    bore = bd.Pos(hx, hy, z0 - 1.0) * bd.Cylinder(
        spec.SHIELD_BORE_R, h + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    outer = outer - bore
    outer.label = f"shield_outer_{side}"
    outer.material = materials.anodized(spec.COL_CHASSIS_DARK)

    # 2. Inner high-permeability Mu-Metal magnetic shielding liner (R = 88.5 .. 91.2, 0.6 mm air gap)
    liner = _cyl_sector_shell(
        spec.SHIELD_LINER_R0, spec.SHIELD_LINER_R1, phi0 + 1.2, phi1 - 1.2, z0 + 3.0, h - 6.0
    )
    liner.label = f"shield_mumetal_liner_{side}"
    liner.material = metals.stainless()
    liner.material.pbr = liner.material.pbr.override(roughness=0.28)
    liner.color = spec.COL_MU_METAL

    # 3. 4 thermal/magnetic PTFE standoff spacers bridging outer shell (91.8) & mu-metal liner (91.2)
    spacers = []
    for sp_z in (z0 + 26.0, z1 - 26.0):
        for sp_phi in (phi0 + 20.0, phi1 - 20.0):
            sp = _cyl_sector_shell(
                spec.SHIELD_LINER_R1, spec.SHIELD_OUTER_R0, sp_phi - 1.5, sp_phi + 1.5, sp_z - 4.0, 8.0
            )
            spacers.append(sp)
    sp_grp = spacers[0]
    for s in spacers[1:]:
        sp_grp = sp_grp + s
    sp_grp.label = f"shield_spacers_{side}"
    sp_grp.material = plastics.ptfe()

    # 4. Brushed gold/brass vertical leading-edge grip & optical-slit trim bar
    if is_right:
        t_phi0, t_phi1 = front_phi - 1.3, front_phi - 0.1
    else:
        t_phi0, t_phi1 = front_phi + 0.1, front_phi + 1.3
    trim = _cyl_sector_shell(
        spec.SHIELD_OUTER_R0 + 0.2, spec.SHIELD_OUTER_R1 + 0.6, t_phi0, t_phi1, z0 + 2.0, h - 4.0
    )
    trim.label = f"shield_front_trim_{side}"
    trim.material = metals.brass()
    trim.color = spec.COL_GOLD_PLATE

    return bd.Compound(children=[outer, liner, sp_grp, trim], label=f"shield_door_{side}")


@model
def shield_door_right():
    return _build_shield_door("right")


@model
def shield_door_left():
    return _build_shield_door("left")


if __name__ == "__main__":
    shield_door_right()
    shield_door_left()
