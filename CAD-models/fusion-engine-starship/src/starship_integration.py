"""Starship Block 3 (V3) 9 m Aft Bay Integration with HELIOS-F3 Fusion Engine.

Demonstrates drop-in integration of the central HELIOS-F3 Direct Fusion Drive inside
the latest-generation SpaceX Starship Block 3 9,000 mm stainless steel aft bay:
- Central HELIOS-F3 Fusion Engine bolted directly to the Starship V3 thrust puck
- 3x Perimeter Sea-Level Raptor 3 landing engines (clean Block 3 monolithic layout,
  no bulky Block 1/2 shielding shrouds) at 60, 180, 300 deg (R = 3,420 mm)
- Starship Block 3 9,000 mm OD 304L stainless aft skirt with unbroken upper tank ring,
  open architectural cutaway viewing window facing the front-right camera, 18x internal
  vertical hull stringers, ring frames, conical aft propellant tank dome & thrust-puck
  structure, aft flap hinge fairing, and 3x radiator deployment bay apertures.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec
from engine_assembly import helios_f3_engine


def _make_raptor3_sl(idx: int, angle_deg: float):
    """Latest-generation Raptor 3 Sea-Level landing engine (clean monolithic silhouette)."""
    rx, ry = spec.polar_xy(spec.RAPTOR3_PITCH_R, angle_deg)
    z_bot = spec.RAPTOR3_Z_BOT       # 1,950 mm
    z_top = spec.RAPTOR3_Z_TOP       # 5,050 mm

    inner_pts = [
        (615.0, z_bot),
        (560.0, z_bot + 420.0),
        (455.0, z_bot + 860.0),
        (315.0, z_bot + 1280.0),
        (190.0, z_bot + 1600.0),
        (265.0, z_bot + 1900.0),
        (265.0, z_bot + 2200.0),
    ]
    outer_pts = [(r + 32.0, z) for r, z in reversed(inner_pts)]

    with bd.BuildPart() as bp_bell:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Spline(inner_pts)
                bd.Line(inner_pts[-1], outer_pts[0])
                bd.Spline(outer_pts)
                bd.Line(outer_pts[-1], inner_pts[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)

        for bz, br in ((z_bot + 180.0, 622.0), (z_bot + 640.0, 528.0), (z_bot + 1120.0, 392.0)):
            with bd.BuildSketch(bd.Plane.XZ):
                h_pts = [
                    (br, bz - 16.0),
                    (br + 26.0, bz - 12.0),
                    (br + 26.0, bz + 12.0),
                    (br, bz + 16.0),
                ]
                bd.Polygon(*h_pts, align=None)
            bd.revolve(axis=bd.Axis.Z)

    bell = bd.Pos(rx, ry, 0) * bp_bell.part
    bell.material = metals.stainless()
    bell.color = spec.COLOR_INCONEL
    bell.label = f"raptor3_bell_{idx}"

    z_ph0 = z_bot + 2200.0           # 4,150 mm
    with bd.BuildPart() as bp_ph:
        with bd.Locations(bd.Pos(rx, ry, z_ph0)):
            bd.Cylinder(325.0, 240.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(rx, ry, z_ph0 + 240.0)):
            bd.Cylinder(235.0, 420.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(rx, ry, z_ph0 + 660.0)):
            bd.Cylinder(170.0, z_top - (z_ph0 + 660.0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

        for side_ang in (angle_deg - 90.0, angle_deg + 90.0):
            px, py = spec.polar_xy(270.0, side_ang)
            with bd.Locations(bd.Pos(rx + px, ry + py, z_ph0 + 110.0)):
                bd.Cylinder(145.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

        for side_ang in (angle_deg - 45.0, angle_deg + 45.0):
            tx, ty = spec.polar_xy(330.0, side_ang)
            with bd.Locations(bd.Pos(rx + tx, ry + ty, z_ph0 + 220.0)):
                bd.Cylinder(42.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

    ph = bp_ph.part
    ph.material = metals.stainless()
    ph.color = spec.COLOR_TITANIUM_DARK
    ph.label = f"raptor3_powerhead_{idx}"

    return bd.Compound(children=[bell, ph], label=f"raptor3_sl_{idx}")


def _make_starship_aft_dome_and_puck():
    """Starship Block 3 conical aft thrust dome, central thrust puck & Raptor 3 mount ring."""
    r_hull_clear = spec.STARSHIP_OD / 2.0 - spec.STARSHIP_WALL - 45.0  # 4,447 mm (clears inner frames)
    r_hull_wall = spec.STARSHIP_OD / 2.0 - spec.STARSHIP_WALL          # 4,492 mm
    z_puck = spec.STARSHIP_THRUST_BULKHEAD_Z                           # 5,400 mm

    with bd.BuildPart() as bp:
        # Central Thrust Puck mating directly to Helios-F3's Z = 5,400 mm mounting flange
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (spec.MOUNT_FLANGE_R_IN, z_puck),
                (spec.MOUNT_FLANGE_R_OUT + 140.0, z_puck),
                (spec.MOUNT_FLANGE_R_OUT + 140.0, z_puck + 110.0),
                (spec.MOUNT_FLANGE_R_IN, z_puck + 110.0),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)

        # Conical aft propellant tank bulkhead flaring cleanly out to 9 m tank barrel wall (Z=6,350)
        with bd.BuildSketch(bd.Plane.XZ):
            dome_pts = [
                (spec.MOUNT_FLANGE_R_OUT + 80.0, z_puck + 70.0),
                (r_hull_wall, z_puck + 950.0),
                (r_hull_wall, z_puck + 1000.0),
                (spec.MOUNT_FLANGE_R_OUT + 80.0, z_puck + 120.0),
            ]
            bd.Polygon(*dome_pts, align=None)
        bd.revolve(axis=bd.Axis.Z)

        # 3x Perimeter Raptor 3 structural thrust-transfer brackets descending from dome to Z = 5,050
        for ang in spec.RAPTOR3_ANGLES_DEG:
            rx, ry = spec.polar_xy(spec.RAPTOR3_PITCH_R, ang)
            with bd.Locations(bd.Pos(rx, ry, spec.RAPTOR3_Z_TOP)):
                bd.Cylinder(260.0, 890.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            # Radial gusset web kept strictly inside inner ring-frame clearance (R <= 4,440 mm)
            web_len = r_hull_clear - 3440.0
            web_r_mid = (3440.0 + r_hull_clear) / 2.0
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(web_r_mid, 0, spec.RAPTOR3_Z_TOP + 430.0)):
                bd.Box(web_len, 70.0, 800.0)

    part = bp.part
    part.material = metals.stainless()
    part.color = spec.COLOR_STAINLESS
    part.label = "starship_v3_thrust_dome"
    return part


def _make_starship_aft_skirt(cutaway: bool = True):
    """9,000 mm OD Starship Block 3 304L stainless aft skirt with frames, stringers & cutaway bay."""
    r_out = spec.STARSHIP_OD / 2.0        # 4,500 mm
    r_in = r_out - spec.STARSHIP_WALL     # 4,492 mm
    z_bot = spec.STARSHIP_SKIRT_Z_BOT     # 0 mm
    z_split = 5460.0                      # Upper 360-deg tank band starts cleanly above thrust puck
    z_top = spec.STARSHIP_SKIRT_Z_TOP     # 6,400 mm

    # Open cutaway faces -70..+55 deg (right toward front-right camera); solid hull spans 55..290 deg
    arc_start = 55.0 if cutaway else 0.0
    arc_span = 235.0 if cutaway else 360.0

    with bd.BuildPart() as bp:
        # Unbroken 360-deg upper Starship tank barrel collar (Z = 5,460..6,400 mm) capping the cutaway
        with bd.BuildSketch(bd.Plane.XZ):
            top_pts = [
                (r_in, z_split),
                (r_out, z_split),
                (r_out, z_top),
                (r_in, z_top),
            ]
            bd.Polygon(*top_pts, align=None)
        bd.revolve(axis=bd.Axis.Z)

        # Lower aft engine-bay barrel skin (Z = 0..5,460 mm, cutaway when cutaway=True)
        with bd.BuildSketch(bd.Plane.XZ):
            bot_pts = [
                (r_in, z_bot),
                (r_out, z_bot),
                (r_out, z_split),
                (r_in, z_split),
            ]
            bd.Polygon(*bot_pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=arc_span)

        # 5x internal circumferential structural Z-ring frames inside the aft bay
        for fz in (120.0, 1020.0, 2150.0, 3350.0, 4400.0):
            with bd.BuildSketch(bd.Plane.XZ):
                f_pts = [
                    (r_in - 42.0, fz - 22.0),
                    (r_in + 1.0, fz - 22.0),
                    (r_in + 1.0, fz + 22.0),
                    (r_in - 42.0, fz + 22.0),
                ]
                bd.Polygon(*f_pts, align=None)
            bd.revolve(axis=bd.Axis.Z, revolution_arc=arc_span)

        # Internal vertical axial hull stringers along the solid cutaway arc
        for step in range(18):
            ang = step * (arc_span / 18.0) + (arc_span / 36.0)
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_in - 18.0, 0, z_split / 2.0)):
                bd.Box(36.0, 26.0, z_split - 80.0)

    skirt = bd.Rot(0, 0, arc_start) * bp.part

    # Carve flush radiator deployment bay apertures at 0, 120, 240 deg (Z = 1,080..3,260 mm)
    bay_cutters = []
    for ang in spec.RADIATOR_ANGLES_DEG:
        with bd.BuildPart() as bp_cut:
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_out, 0, 2170.0)):
                bd.Box(400.0, 1220.0, 2180.0)
        bay_cutters.append(bp_cut.part)

    skirt = skirt - bay_cutters
    assert skirt.solids(), "Starship aft skirt empty"
    skirt.material = metals.stainless()
    skirt.material.pbr = skirt.material.pbr.override(roughness=0.28)
    skirt.color = spec.COLOR_STAINLESS
    skirt.label = "starship_v3_aft_skirt_cutaway" if cutaway else "starship_v3_aft_skirt"

    # Twin opposing Starship Block 3 Aft Flap Hinge Mount Fairings (90 deg & 270 deg)
    flap_mounts = []
    inner_cyl = bd.Pos(0, 0, -50.0) * bd.Cylinder(
        r_out + 0.5,
        7000.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    for idx, ang in enumerate((90.0, 270.0), start=1):
        with bd.BuildPart() as bp_fm:
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_out + 180.0, 0, 2800.0)):
                bd.Box(420.0, 560.0, 4600.0)
            for kz in (1200.0, 2800.0, 4400.0):
                with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_out + 410.0, 0, kz)):
                    bd.Cylinder(135.0, 340.0)
        fm = bp_fm.part - inner_cyl
        assert fm.solids(), f"Flap mount {idx} empty"
        fm.material = plastics.cfrp()
        fm.color = spec.COLOR_CARBON_CARBON
        fm.label = f"starship_aft_flap_hinge_{idx}"
        flap_mounts.append(fm)

    return bd.Compound(children=[skirt, *flap_mounts], label="starship_v3_hull")


@model
def starship_v3_fusion_bay():
    """HELIOS-F3 Fusion Engine integrated inside Starship Block 3 9 m Aft Bay (architectural cutaway)."""
    engine = helios_f3_engine().shape
    dome = _make_starship_aft_dome_and_puck()
    hull = _make_starship_aft_skirt(cutaway=True)
    raptors = [
        _make_raptor3_sl(i, ang)
        for i, ang in enumerate(spec.RAPTOR3_ANGLES_DEG, start=1)
    ]

    assy = bd.Compound(
        children=[
            engine,
            dome,
            hull,
            bd.Compound(children=raptors, label="raptor3_landing_cluster"),
        ],
        label="starship_v3_fusion_bay",
    )
    return assy


if __name__ == "__main__":
    starship_v3_fusion_bay()
