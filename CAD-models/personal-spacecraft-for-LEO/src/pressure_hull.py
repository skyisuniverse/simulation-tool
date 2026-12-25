"""Vesper-1 Conical TPS Aeroshell, Al-Li 2195 Pressure Vessel, Viewports & Abort Pods."""

import math
import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model

from lib.spec import (
    CAPSULE_MAX_R,
    CHINE_Z,
    COL_ACCENT_ORANGE,
    COL_ALUMINUM,
    COL_CARBON,
    COL_DARK_TPS,
    COL_GLASS,
    COL_NOZZLE,
    COL_TITANIUM,
    COL_WHITE_TPS,
    CONE_HALF_ANGLE_DEG,
    CUPOLA_CLEAR_R,
    CUPOLA_RING_Z,
    HATCH_WIDTH_Y,
    HATCH_Z_BOT,
    HATCH_Z_TOP,
    POD_ANGLES_DEG,
    POD_CANT_DEG,
    POD_Z_BOT,
    POD_Z_TOP,
    PV_FLOOR_Z,
    PV_UPPER_DOME_Z,
    PV_WALL,
    SHOULDER_R,
    SHOULDER_Z,
    TPS_STANDOFF,
    WINDOW_R,
    WINDOW_Z,
    oml_radius,
    pv_inner_radius,
    pv_outer_radius,
)
from heat_shield import _cutaway_wedge


def _hatch_cutout_tool(margin: float = 0.0):
    """Rounded-rectangle prismatic tool piercing the +X side hull for the crew hatch."""
    w_y = HATCH_WIDTH_Y + 2 * margin
    h_z = (HATCH_Z_TOP - HATCH_Z_BOT) + 2 * margin
    z_mid = 0.5 * (HATCH_Z_BOT + HATCH_Z_TOP)
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(w_y, h_z, 85.0)
    # Plane.YZ has local X = world +Y, local Y = world +Z, normal = +X
    face_yz = bd.Plane.YZ.offset(450.0) * sk.face()
    tool = bd.Pos(0, 0, z_mid) * bd.extrude(face_yz, 900.0, dir=(1, 0, 0))
    return tool


def _viewport_cutout_tool(angle_deg: float, z_center: float, radius: float):
    """Cylindrical cutout concentric with viewport bezel (same frame!) normal to conical hull."""
    r_oml = oml_radius(z_center)
    cyl = bd.Cylinder(radius, 360.0)
    tool = (
        bd.Rot(0, 0, angle_deg)
        * bd.Pos(r_oml - 38.0, 0, z_center)
        * bd.Rot(0, 90.0 - CONE_HALF_ANGLE_DEG, 0)
        * cyl
    )
    return tool


def _build_tps_aeroshell(hatch_cut, win_port_cut, win_cockpit_cut):
    """Conical composite backshell coated in reusable white ceramic/SPAM TPS."""
    shell_t = 38.0
    r_bot_out = CAPSULE_MAX_R
    r_bot_in = CAPSULE_MAX_R - shell_t
    r_top_out = SHOULDER_R
    r_top_in = oml_radius(SHOULDER_Z - 26.0) - shell_t

    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(
                (r_bot_in, CHINE_Z),
                (r_bot_out, CHINE_Z),
                (r_top_out, SHOULDER_Z),
                (476.0, SHOULDER_Z),
                (476.0, SHOULDER_Z - 26.0),
                (r_top_in, SHOULDER_Z - 26.0),
                close=True,
            )
        bd.make_face()
    shell = bd.revolve(bd.Plane.XZ * sk.face(), bd.Axis.Z, 360.0)

    # Recessed upper RCS thruster pockets (4x at 45, 135, 225, 315 deg, Z = 2010)
    rcs_cuts = []
    for ang in POD_ANGLES_DEG:
        r_rcs = oml_radius(2010.0)
        pocket = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r_rcs - 12.0, 0, 2010.0)
            * bd.Rot(0, -CONE_HALF_ANGLE_DEG, 0)
            * bd.Box(44.0, 145.0, 95.0)
        )
        rcs_cuts.append(pocket)

    shell = shell - [hatch_cut, win_port_cut, win_cockpit_cut] - rcs_cuts
    shell.label = "tps_aeroshell"
    shell.material = plastics.ceramic() if hasattr(plastics, "ceramic") else plastics.peek()
    shell.material.pbr = shell.material.pbr.override(roughness=0.52, metalness=0.04)
    shell.color = COL_WHITE_TPS
    return shell


def _build_dorsal_raceway():
    """Aerodynamic dark composite dorsal umbilical/cable raceway spine along +Y."""
    # Spans Z = 910 (cleanly above +Y stowed landing leg!) to Z = 2225 (below nose cone hinge)
    z0, z1 = 910.0, 2225.0
    # Build as a lofted aerodynamic fairing blister centered on +Y (90 deg)
    pts = []
    for z in (z0, z0 + 120.0, z1 - 120.0, z1):
        rz = oml_radius(z)
        h = 18.0 if z in (z0, z1) else 42.0
        w = 45.0 if z in (z0, z1) else 72.0
        with bd.BuildSketch() as sk:
            with bd.BuildLine():
                bd.Polyline(
                    (-w, rz - 18.0),
                    (-w * 0.72, rz + h),
                    (w * 0.72, rz + h),
                    (w, rz - 18.0),
                    close=True,
                )
            bd.make_face()
        pts.append(bd.Pos(0, 0, z) * sk.face())
    spine = bd.loft(pts, ruled=True)
    # Trim inner overlap against exact extended OML cone (+1 mm gap) so zero interference!
    with bd.BuildSketch() as sk_c:
        with bd.BuildLine():
            bd.Polyline(
                (0.0, CHINE_Z - 10.0),
                (oml_radius(CHINE_Z - 10.0) + 1.0, CHINE_Z - 10.0),
                (oml_radius(SHOULDER_Z + 10.0) + 1.0, SHOULDER_Z + 10.0),
                (0.0, SHOULDER_Z + 10.0),
                close=True,
            )
        bd.make_face()
    oml_solid = bd.revolve(bd.Plane.XZ * sk_c.face(), bd.Axis.Z, 360.0)
    spine = spine - oml_solid
    spine.label = "dorsal_umbilical_raceway"
    spine.material = plastics.cfrp()
    spine.material.pbr = spine.material.pbr.override(roughness=0.45, metalness=0.1)
    spine.color = COL_CARBON
    return spine


def _build_pressure_vessel(hatch_cut, win_port_cut, win_cockpit_cut):
    """Al-Li 2195 machined pressure hull with circumferential stiffening ribs and tunnel collar."""
    r_bot_out = pv_outer_radius(PV_FLOOR_Z)
    r_bot_in = pv_inner_radius(PV_FLOOR_Z)
    r_up_out = pv_outer_radius(PV_UPPER_DOME_Z)
    r_up_in = pv_inner_radius(PV_UPPER_DOME_Z)
    r_cup_in = CUPOLA_CLEAR_R
    r_cup_out = CUPOLA_CLEAR_R + 28.0

    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(
                (0.0, PV_FLOOR_Z),
                (r_bot_out, PV_FLOOR_Z),
                (r_up_out, PV_UPPER_DOME_Z),
                (r_cup_out, CUPOLA_RING_Z - 26.0),
                (r_cup_out, CUPOLA_RING_Z),
                (r_cup_in, CUPOLA_RING_Z),
                (r_cup_in, CUPOLA_RING_Z - 32.0),
                (r_up_in, PV_UPPER_DOME_Z - 12.0),
                (r_bot_in, PV_FLOOR_Z + 22.0),
                (0.0, PV_FLOOR_Z + 22.0),
                close=True,
            )
        bd.make_face()
    pv = bd.revolve(bd.Plane.XZ * sk.face(), bd.Axis.Z, 360.0)

    # External circumferential structural stiffening rings inside the 32 mm gap (R_pv_out to R_shell_in)
    rings = []
    for zr in (560.0, 920.0, 1280.0, 1640.0, 1910.0):
        ro = pv_outer_radius(zr)
        ring = (
            bd.Pos(0, 0, zr)
            * (bd.Cylinder(ro + 22.0, 26.0) - bd.Cylinder(ro - 4.0, 34.0))
        )
        rings.append(ring)

    # Hatch pressure frame collar bridging from PV to aeroshell around the +X opening
    hatch_outer = _hatch_cutout_tool(margin=26.0)
    hatch_inner = _hatch_cutout_tool(margin=0.0)
    with bd.BuildSketch() as sk_env:
        with bd.BuildLine():
            bd.Polyline(
                (pv_inner_radius(CHINE_Z), CHINE_Z),
                (oml_radius(CHINE_Z) - 42.0, CHINE_Z),
                (oml_radius(SHOULDER_Z) - 42.0, SHOULDER_Z),
                (pv_inner_radius(SHOULDER_Z), SHOULDER_Z),
                close=True,
            )
        bd.make_face()
    annulus = bd.revolve(bd.Plane.XZ * sk_env.face(), bd.Axis.Z, 360.0)
    hatch_collar = (hatch_outer - hatch_inner) & annulus

    pv = (pv + rings + hatch_collar) - [hatch_cut, win_port_cut, win_cockpit_cut]
    pv.label = "pressure_vessel"
    pv.material = metals.aluminum()
    pv.material.pbr = pv.material.pbr.override(roughness=0.36)
    pv.color = COL_ALUMINUM
    return pv


def _build_viewport(name: str, angle_deg: float, z_center: float, r_outer: float):
    """Flush conical-hull titanium window bezel + transmissive borosilicate glass pane."""
    r_oml = oml_radius(z_center)
    r_glass = r_outer - 22.0

    # Local frame: cylinder Z axis points outward normal to the conical hull
    frame_loc = (
        bd.Rot(0, 0, angle_deg)
        * bd.Pos(r_oml - 38.0, 0, z_center)
        * bd.Rot(0, 90.0 - CONE_HALF_ANGLE_DEG, 0)
    )
    bezel = frame_loc * (
        bd.Cylinder(r_outer, 74.0) - bd.Cylinder(r_glass, 90.0)
    )
    # Trim bezel outer protrusion flush to OML + 5 mm lip
    with bd.BuildSketch() as sk_trim:
        with bd.BuildLine():
            bd.Polyline(
                (0.0, CHINE_Z),
                (CAPSULE_MAX_R + 5.0, CHINE_Z),
                (SHOULDER_R + 5.0, SHOULDER_Z),
                (0.0, SHOULDER_Z),
                close=True,
            )
        bd.make_face()
    oml_env = bd.revolve(bd.Plane.XZ * sk_trim.face(), bd.Axis.Z, 360.0)
    bezel = bezel & oml_env
    bezel.label = f"{name}_bezel"
    bezel.material = metals.titanium()
    bezel.material.pbr = bezel.material.pbr.override(roughness=0.3)
    bezel.color = COL_DARK_TPS

    # Borosilicate pane inset with 3 mm radial clearance so it never mottles against bezel
    pane = frame_loc * bd.Pos(0, 0, 14.0) * bd.Cylinder(r_glass - 3.0, 16.0)
    pane.label = f"{name}_glass"
    pane.material = glass.borosilicate()
    pane.material.pbr = pane.material.pbr.override(
        transmission=1.0, roughness=0.05, ior=1.47
    )
    pane.color = COL_GLASS
    return [bezel, pane]


def _build_abort_pod(index: int, angle_deg: float):
    """Aerodynamic launch-abort / retro-assist thruster pod with twin canted nozzles."""
    # Construct pod along +X at angle=0, then rotate about Z to angle_deg
    z0, z1 = POD_Z_BOT, POD_Z_TOP
    sections = []
    # Profile stations: (z, radial protrusion outside OML, half-width in Y)
    stations = [
        (z0, 148.0, 118.0),
        (z0 + 180.0, 152.0, 122.0),
        (z0 + 480.0, 118.0, 102.0),
        (z1 - 120.0, 52.0, 62.0),
        (z1, 8.0, 26.0),
    ]
    for z, prot, hw in stations:
        ro = oml_radius(z)
        with bd.BuildSketch() as sk:
            with bd.BuildLine():
                bd.Polyline(
                    (ro - 26.0, -hw),
                    (ro + prot * 0.55, -hw * 0.92),
                    (ro + prot, -hw * 0.45),
                    (ro + prot, hw * 0.45),
                    (ro + prot * 0.55, hw * 0.92),
                    (ro - 26.0, hw),
                    close=True,
                )
            bd.make_face()
        sections.append(bd.Pos(0, 0, z) * sk.face())
    nacelle = bd.loft(sections, ruled=True)

    # Trim inner intersection with exact extended OML cone (+1 mm gap) so zero interference!
    with bd.BuildSketch() as sk_c:
        with bd.BuildLine():
            bd.Polyline(
                (0.0, CHINE_Z - 10.0),
                (oml_radius(CHINE_Z - 10.0) + 1.0, CHINE_Z - 10.0),
                (oml_radius(SHOULDER_Z + 10.0) + 1.0, SHOULDER_Z + 10.0),
                (0.0, SHOULDER_Z + 10.0),
                close=True,
            )
        bd.make_face()
    oml_solid = bd.revolve(bd.Plane.XZ * sk_c.face(), bd.Axis.Z, 360.0)
    nacelle = nacelle - oml_solid

    # Carve twin nozzle exhaust pockets from bottom of nacelle
    r_noz_base = oml_radius(z0) + 74.0
    nozzle_cuts = []
    nozzle_solids = []
    for y_off in (-52.0, 52.0):
        # Nozzle axis canted POD_CANT_DEG outward from -Z
        n_loc = bd.Pos(r_noz_base, y_off, z0 + 10.0) * bd.Rot(0, -POD_CANT_DEG, 0)
        nozzle_cuts.append(n_loc * bd.Pos(0, 0, 20.0) * bd.Cylinder(44.0, 140.0))

        # Hollow bell nozzle pointing down (-Z in n_loc)
        with bd.BuildSketch() as sk_n:
            with bd.BuildLine():
                bd.Polyline(
                    (16.0, 42.0),
                    (22.0, 42.0),
                    (40.0, -78.0),
                    (33.0, -78.0),
                    close=True,
                )
            bd.make_face()
        bell = n_loc * bd.revolve(bd.Plane.XZ * sk_n.face(), bd.Axis.Z, 360.0)
        nozzle_solids.append(bell)

    nacelle = nacelle - nozzle_cuts
    nacelle = bd.Rot(0, 0, angle_deg) * nacelle
    nacelle.label = f"abort_pod_{index}"
    nacelle.material = plastics.cfrp()
    nacelle.material.pbr = nacelle.material.pbr.override(roughness=0.44, metalness=0.08)
    nacelle.color = COL_CARBON

    nozzles_placed = []
    for j, b in enumerate(nozzle_solids, start=1):
        nb = bd.Rot(0, 0, angle_deg) * b
        nb.label = f"abort_nozzle_{index}_{j}"
        nb.material = metals.titanium()
        nb.material.pbr = nb.material.pbr.override(roughness=0.35, metalness=0.85)
        nb.color = COL_NOZZLE
        nozzles_placed.append(nb)

    return [nacelle, *nozzles_placed]


def _build_rcs_clusters():
    """4x recessed reentry RCS thruster quad plates near the upper shoulder."""
    parts = []
    for i, ang in enumerate(POD_ANGLES_DEG, start=1):
        r_rcs = oml_radius(2010.0)
        loc = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r_rcs - 22.0, 0, 2010.0)
            * bd.Rot(0, -CONE_HALF_ANGLE_DEG, 0)
        )
        plate = loc * bd.Box(22.0, 136.0, 86.0)
        # Carve 3 small conical thruster bores in the plate
        bores = []
        for dy, dz in ((-38.0, 0.0), (38.0, 0.0), (0.0, 22.0)):
            bores.append(
                loc * bd.Pos(4.0, dy, dz) * bd.Rot(0, 90, 0) * bd.Cylinder(13.0, 32.0)
            )
        plate = plate - bores
        plate.label = f"cm_rcs_cluster_{i}"
        plate.material = metals.titanium()
        plate.material.pbr = plate.material.pbr.override(roughness=0.35)
        plate.color = COL_DARK_TPS
        parts.append(plate)
    return parts


def _build_accent_stripe():
    """High-visibility aerospace recovery stripe band near upper shoulder."""
    z0, z1 = 1860.0, 1915.0
    r0, r1 = oml_radius(z0), oml_radius(z1)
    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(
                (r0 + 0.5, z0),
                (r0 + 2.5, z0),
                (r1 + 2.5, z1),
                (r1 + 0.5, z1),
                close=True,
            )
        bd.make_face()
    stripe = bd.revolve(bd.Plane.XZ * sk.face(), bd.Axis.Z, 360.0)
    # Trim out where dorsal raceway sits (+Y)
    raceway_clear = bd.Pos(0, oml_radius(1885.0), 1885.0) * bd.Box(160.0, 200.0, 90.0)
    stripe = stripe - raceway_clear
    stripe.label = "recovery_accent_band"
    stripe.material = plastics.peek()
    stripe.material.pbr = stripe.material.pbr.override(roughness=0.45)
    stripe.color = COL_ACCENT_ORANGE
    return stripe


def build_pressure_hull(cutaway: bool = False):
    """Build Crew Module aeroshell, pressure vessel, viewports, abort pods & RCS."""
    hatch_cut = _hatch_cutout_tool(margin=0.0)
    win_port_cut = _viewport_cutout_tool(180.0, WINDOW_Z, WINDOW_R + 1.5)
    win_cockpit_cut = _viewport_cutout_tool(270.0, WINDOW_Z + 60.0, WINDOW_R - 10.0 + 1.5)

    aeroshell = _build_tps_aeroshell(hatch_cut, win_port_cut, win_cockpit_cut)
    pv = _build_pressure_vessel(hatch_cut, win_port_cut, win_cockpit_cut)
    raceway = _build_dorsal_raceway()
    stripe = _build_accent_stripe()
    port_win = _build_viewport("port_viewport", 180.0, WINDOW_Z, WINDOW_R)
    cockpit_win = _build_viewport("cockpit_viewport", 270.0, WINDOW_Z + 60.0, WINDOW_R - 10.0)
    rcs = _build_rcs_clusters()

    pods = []
    for idx, ang in enumerate(POD_ANGLES_DEG, start=1):
        # Skip the pod at 315 deg (-45 deg) in cutaway mode so the cabin opening is unobstructed!
        if cutaway and abs(ang - 315.0) < 1.0:
            continue
        pods.extend(_build_abort_pod(idx, ang))

    if cutaway:
        cutter = _cutaway_wedge(z_min=260.0, z_max=2320.0, r_max=1450.0)
        trimmed = []
        # Cut away aeroshell, pressure vessel, and stripe in the -95..+15 deg sector
        for p in [aeroshell, pv, stripe]:
            lbl, mat, col = p.label, p.material, p.color
            cp = p - cutter
            cp.label, cp.material, cp.color = lbl, mat, col
            trimmed.append(cp)
        # Omit cockpit viewport (sits at 270 deg right on the cutaway boundary) and 315 deg RCS
        rcs = [r for r in rcs if r.label != "cm_rcs_cluster_4"]
        children = [*trimmed, raceway, *port_win, *pods, *rcs]
    else:
        children = [aeroshell, pv, raceway, stripe, *port_win, *cockpit_win, *pods, *rcs]

    return bd.Compound(children=children, label="crew_module_hull")


@model
def pressure_hull():
    return build_pressure_hull(cutaway=False)


if __name__ == "__main__":
    pressure_hull()
