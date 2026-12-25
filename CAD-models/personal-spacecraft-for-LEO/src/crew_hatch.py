"""Vesper-1 Starboard (+X) Conical Crew Entry Hatch with Integral Viewport & Hinges."""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model

from lib.spec import (
    CAPSULE_MAX_R,
    CHINE_Z,
    COL_ACCENT_ORANGE,
    COL_ALUMINUM,
    COL_DARK_TPS,
    COL_GLASS,
    COL_TITANIUM,
    COL_WHITE_TPS,
    CONE_HALF_ANGLE_DEG,
    HATCH_HINGE_R_OFFSET,
    HATCH_HINGE_Y,
    HATCH_WIDTH_Y,
    HATCH_Z_BOT,
    HATCH_Z_TOP,
    SHOULDER_R,
    SHOULDER_Z,
    WINDOW_Z,
    oml_radius,
)


def build_crew_hatch():
    """Curved starboard (+X) crew pressure hatch with 4 mm perimeter seam, window & hinges."""
    seam = 4.0
    w_y = HATCH_WIDTH_Y - 2 * seam
    h_z = (HATCH_Z_TOP - HATCH_Z_BOT) - 2 * seam
    z_mid = 0.5 * (HATCH_Z_BOT + HATCH_Z_TOP)

    # Rounded-rectangle prism defining hatch outline on +X side
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(w_y, h_z, 81.0)
    hatch_prism = bd.Pos(0, 0, z_mid) * bd.extrude(bd.Plane.YZ.offset(450.0) * sk.face(), 900.0, dir=(1, 0, 0))

    # Outer conical TPS shell slice (thickness 36 mm)
    with bd.BuildSketch() as sk_out:
        with bd.BuildLine():
            bd.Polyline(
                (CAPSULE_MAX_R - 36.0, CHINE_Z),
                (CAPSULE_MAX_R, CHINE_Z),
                (SHOULDER_R, SHOULDER_Z),
                (SHOULDER_R - 36.0, SHOULDER_Z),
                close=True,
            )
        bd.make_face()
    outer_cone = bd.revolve(bd.Plane.XZ * sk_out.face(), bd.Axis.Z, 360.0)

    # Inner aluminum pressure bulkhead slice (thickness 24 mm, offset inward by 42 mm from OML)
    with bd.BuildSketch() as sk_in:
        with bd.BuildLine():
            bd.Polyline(
                (CAPSULE_MAX_R - 66.0, CHINE_Z),
                (CAPSULE_MAX_R - 40.0, CHINE_Z),
                (SHOULDER_R - 40.0, SHOULDER_Z),
                (SHOULDER_R - 66.0, SHOULDER_Z),
                close=True,
            )
        bd.make_face()
    inner_cone = bd.revolve(bd.Plane.XZ * sk_in.face(), bd.Axis.Z, 360.0)

    # Hatch viewport cutout normal to hull at Z = WINDOW_Z
    r_win = oml_radius(WINDOW_Z)
    win_loc = (
        bd.Pos(r_win - 34.0, 0, WINDOW_Z)
        * bd.Rot(0, 90.0 - CONE_HALF_ANGLE_DEG, 0)
    )
    win_r_out = 135.0
    win_r_clear = 114.0
    win_cut = win_loc * bd.Cylinder(win_r_out + 1.5, 260.0)

    outer_door = (hatch_prism & outer_cone) - win_cut
    outer_door.label = "hatch_outer_tps"
    outer_door.material = plastics.peek()
    outer_door.material.pbr = outer_door.material.pbr.override(roughness=0.5)
    outer_door.color = COL_WHITE_TPS

    # Inner pressure frame & thermal web
    with bd.BuildSketch() as sk_in_p:
        bd.RectangleRounded(w_y - 16.0, h_z - 16.0, 74.0)
    inner_prism = bd.Pos(0, 0, z_mid) * bd.extrude(bd.Plane.YZ.offset(450.0) * sk_in_p.face(), 900.0, dir=(1, 0, 0))
    inner_bulkhead = (inner_prism & inner_cone) - win_cut
    inner_bulkhead.label = "hatch_pressure_bulkhead"
    inner_bulkhead.material = metals.aluminum()
    inner_bulkhead.material.pbr = inner_bulkhead.material.pbr.override(roughness=0.36)
    inner_bulkhead.color = COL_ALUMINUM

    # Window titanium bezel + transmissive borosilicate glass
    bezel = win_loc * (bd.Cylinder(win_r_out, 66.0) - bd.Cylinder(win_r_clear, 82.0))
    # Trim bezel outer face flush to OML + 5 mm
    with bd.BuildSketch() as sk_env:
        with bd.BuildLine():
            bd.Polyline(
                (0.0, CHINE_Z),
                (CAPSULE_MAX_R + 5.0, CHINE_Z),
                (SHOULDER_R + 5.0, SHOULDER_Z),
                (0.0, SHOULDER_Z),
                close=True,
            )
        bd.make_face()
    bezel = bezel & bd.revolve(bd.Plane.XZ * sk_env.face(), bd.Axis.Z, 360.0)
    bezel.label = "hatch_window_bezel"
    bezel.material = metals.titanium()
    bezel.material.pbr = bezel.material.pbr.override(roughness=0.3)
    bezel.color = COL_DARK_TPS

    pane = win_loc * bd.Pos(0, 0, 12.0) * bd.Cylinder(win_r_clear - 3.0, 16.0)
    pane.label = "hatch_window_glass"
    pane.material = glass.borosilicate()
    pane.material.pbr = pane.material.pbr.override(
        transmission=1.0, roughness=0.05, ior=1.47
    )
    pane.color = COL_GLASS

    # External orange latch handle near -Y lower edge of hatch
    z_lat = 1080.0
    r_lat = oml_radius(z_lat)
    latch = (
        bd.Pos(r_lat + 8.0, -210.0, z_lat)
        * bd.Rot(0, -CONE_HALF_ANGLE_DEG, 0)
        * bd.Box(24.0, 120.0, 32.0)
    )
    latch.label = "hatch_release_handle"
    latch.material = metals.aluminum()
    latch.material.pbr = latch.material.pbr.override(roughness=0.35)
    latch.color = COL_ACCENT_ORANGE

    # Dual titanium slant-axis hinge arms along +Y edge (Y = HATCH_HINGE_Y)
    hinges = []
    for idx, zh in enumerate((1040.0, 1510.0), start=1):
        rh = oml_radius(zh)
        # Bracket runs from outer hatch face (Y = +280) out to hinge pin (Y = HATCH_HINGE_Y)
        arm = (
            bd.Pos(rh + HATCH_HINGE_R_OFFSET * 0.4, 0.5 * (285.0 + HATCH_HINGE_Y), zh)
            * bd.Rot(0, -CONE_HALF_ANGLE_DEG, 0)
            * bd.Box(30.0, HATCH_HINGE_Y - 265.0, 36.0)
        )
        knuckle = (
            bd.Pos(rh + HATCH_HINGE_R_OFFSET, HATCH_HINGE_Y, zh)
            * bd.Rot(0, -CONE_HALF_ANGLE_DEG, 0)
            * bd.Cylinder(15.0, 48.0)
        )
        h = arm + knuckle
        h.label = f"hatch_hinge_arm_{idx}"
        h.material = metals.titanium()
        h.material.pbr = h.material.pbr.override(roughness=0.32)
        h.color = COL_TITANIUM
        hinges.append(h)

    return bd.Compound(
        children=[outer_door, inner_bulkhead, bezel, pane, latch, *hinges],
        label="crew_hatch",
    )


@model
def crew_hatch():
    return build_crew_hatch()


if __name__ == "__main__":
    crew_hatch()
