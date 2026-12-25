"""Vesper-1 Deployable Shock-Absorbing Landing Leg (built stowed at +X, instanced 4x)."""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

from lib.spec import (
    COL_CARBON,
    COL_DARK_TPS,
    COL_TITANIUM,
    CONE_HALF_ANGLE_DEG,
    LEG_HINGE_R,
    LEG_HINGE_Z,
    LEG_LENGTH,
)


def build_landing_leg():
    """Build one deployable carbon/titanium landing leg in its STOWED position at +X (0 deg).

    Hinge axis is at (LEG_HINGE_R, 0, LEG_HINGE_Z) along (0, +1, 0).
    Axially segmented strut -> oleo damper -> crush-core footpad with zero internal overlap
    and clean radial clearance outside the 14 deg conical TPS aeroshell.
    """
    # Root pivot knuckle (R=20, width 60 mm fits cleanly inside 76 mm chine clevis ear gap)
    knuckle = (
        bd.Pos(LEG_HINGE_R, 0, LEG_HINGE_Z)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(20.0, 60.0)
    )
    leg_frame = bd.Pos(LEG_HINGE_R, 0, LEG_HINGE_Z) * bd.Rot(0, -CONE_HALF_ANGLE_DEG, 0)

    # Outward gooseneck offset arm pushing strut centerline to X_local = +38 mm (cleanly outside hull!)
    neck = leg_frame * bd.Pos(20.0, 0, 32.0) * bd.Rot(0, 26.0, 0) * bd.Box(30.0, 54.0, 72.0)

    # Main tapered carbon-epoxy structural leg housing (Z_local = 58..408 mm)
    strut_z0, strut_z1 = 58.0, 408.0
    strut_len = strut_z1 - strut_z0
    main_strut = (
        leg_frame
        * bd.Pos(38.0, 0, 0.5 * (strut_z0 + strut_z1))
        * bd.Box(36.0, 64.0, strut_len)
    )
    fairing = (
        leg_frame
        * bd.Pos(59.0, 0, 0.5 * (strut_z0 + strut_z1))
        * bd.Box(14.0, 46.0, strut_len - 24.0)
    )

    strut_body = knuckle + neck + main_strut + fairing
    pin_bore = (
        bd.Pos(LEG_HINGE_R, 0, LEG_HINGE_Z)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(11.0, 80.0)
    )
    strut_body = strut_body - pin_bore
    strut_body.label = "leg_primary_strut"
    strut_body.material = plastics.cfrp()
    strut_body.material.pbr = strut_body.material.pbr.override(roughness=0.42, metalness=0.08)
    strut_body.color = COL_CARBON

    # Machined titanium oleo shock-damper cylinder & telescoping piston (Z_local = 410..534 mm)
    damper_cyl = (
        leg_frame
        * bd.Pos(38.0, 0, 460.0)
        * bd.Cylinder(18.0, 100.0)
    )
    piston = (
        leg_frame
        * bd.Pos(38.0, 0, 522.0)
        * bd.Cylinder(12.0, 24.0)
    )
    damper = damper_cyl + piston
    damper.label = "leg_oleo_damper"
    damper.material = metals.titanium()
    damper.material.pbr = damper.material.pbr.override(roughness=0.26)
    damper.color = COL_TITANIUM

    # Sculpted circular crush-core landing footpad starting cleanly at Z_local = 536 mm!
    # Tilted +14 deg outward at X_local = 50 so inner rim stays cleanly clear of white TPS aeroshell!
    pad_loc = leg_frame * bd.Pos(50.0, 0, LEG_LENGTH + 16.0) * bd.Rot(0, 14.0, 0)
    with bd.BuildSketch() as sk_pad:
        with bd.BuildLine():
            bd.Polyline(
                (0.0, -14.0),
                (54.0, -14.0),
                (66.0, 0.0),
                (66.0, 14.0),
                (0.0, 14.0),
                close=True,
            )
        bd.make_face()
    footpad = pad_loc * bd.revolve(bd.Plane.XZ * sk_pad.face(), bd.Axis.Z, 360.0)
    footpad.label = "leg_crush_footpad"
    footpad.material = metals.titanium()
    footpad.material.pbr = footpad.material.pbr.override(roughness=0.58)
    footpad.color = COL_DARK_TPS

    return bd.Compound(children=[strut_body, damper, footpad], label="landing_leg")


@model
def landing_leg():
    return build_landing_leg()


if __name__ == "__main__":
    landing_leg()
