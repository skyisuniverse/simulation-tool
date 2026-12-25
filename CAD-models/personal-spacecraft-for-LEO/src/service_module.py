"""Vesper-1 Separable Orbital Service Module (Trunk), Propulsion Core, OMS Engine & Ka-Band HGA."""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model

from lib.spec import (
    COL_ALUMINUM,
    COL_BATTERY,
    COL_CARBON,
    COL_DARK_TPS,
    COL_FUEL_TANK,
    COL_GOLD_MLI,
    COL_NOZZLE,
    COL_OX_TANK,
    COL_RADIATOR,
    COL_TITANIUM,
    HGA_DISH_R,
    HGA_HINGE_Y,
    HGA_HINGE_Z,
    OMS_EXIT_R,
    OMS_EXIT_Z,
    OMS_THROAT_Z,
    POD_ANGLES_DEG,
    SM_ADAPTER_BOT_Z,
    SM_ADAPTER_R,
    SM_AFT_BULKHEAD_Z,
    SM_CYL_BOT_Z,
    SM_OUTER_R,
    SM_TOP_BULKHEAD_Z,
    SM_TOP_SKIRT_Z,
    SOLAR_ROOT_X,
    SOLAR_ROOT_Z,
)
from heat_shield import _cutaway_wedge


def _pill_tank(radius: float, cyl_len: float):
    cyl = bd.Cylinder(radius, cyl_len)
    return cyl + bd.Pos(0, 0, cyl_len / 2.0) * bd.Sphere(radius) + bd.Pos(0, 0, -cyl_len / 2.0) * bd.Sphere(radius)


def _build_sm_outer_shell(cutaway: bool = False):
    """Composite cylindrical Service Module trunk, launch adapter skirt & mounting lugs."""
    r_out = SM_OUTER_R
    r_in = SM_OUTER_R - 42.0  # 1,106 mm (20 mm radial clearance around 1,086 mm heat shield!)

    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(
                (r_in, SM_TOP_SKIRT_Z),
                (r_out, SM_TOP_SKIRT_Z),
                (r_out, SM_CYL_BOT_Z),
                (SM_ADAPTER_R + 34.0, SM_ADAPTER_BOT_Z + 37.0),
                (SM_ADAPTER_R - 10.0, SM_ADAPTER_BOT_Z + 37.0),
                (r_in, SM_CYL_BOT_Z),
                close=True,
            )
        bd.make_face()
    trunk = bd.revolve(bd.Plane.XZ * sk.face(), bd.Axis.Z, 360.0)

    # 4x Separation clamp-band latch blocks inside upper rim (45, 135, 225, 315 deg)
    latches = []
    for ang in POD_ANGLES_DEG:
        latch = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r_in + 10.0, 0, SM_TOP_SKIRT_Z - 32.0)
            * bd.Box(42.0, 86.0, 56.0)
        )
        latches.append(latch)

    # 2x Solar Array Drive Assembly (SADA) mounting housings on +X and -X (clean gap to yoke!)
    sada_housings = []
    for x_sign in (-1.0, 1.0):
        boss = bd.Pos(x_sign * (r_out + 8.0), 0, SOLAR_ROOT_Z) * bd.Box(36.0, 136.0, 116.0)
        ears = [
            bd.Pos(x_sign * (SOLAR_ROOT_X - 10.0), ys * 50.0, SOLAR_ROOT_Z) * bd.Box(50.0, 20.0, 56.0)
            for ys in (-1.0, 1.0)
        ]
        sada_housings.append(boss + ears)

    # 1x HGA hinge bracket on +Y flank (clean 4+ mm gap to HGA boom knuckle!)
    hga_boss = bd.Pos(0, r_out + 8.0, HGA_HINGE_Z) * bd.Box(110.0, 32.0, 64.0)
    hga_ears = [
        bd.Pos(xs * 38.0, HGA_HINGE_Y - 8.0, HGA_HINGE_Z) * bd.Box(18.0, 44.0, 46.0)
        for xs in (-1.0, 1.0)
    ]

    trunk = trunk + latches + sada_housings + [hga_boss] + hga_ears

    if cutaway:
        cutter = _cutaway_wedge(z_min=SM_ADAPTER_BOT_Z - 20.0, z_max=SM_TOP_SKIRT_Z + 20.0, r_max=1350.0)
        trunk = trunk - cutter

    trunk.label = "sm_composite_trunk"
    trunk.material = plastics.cfrp()
    trunk.material.pbr = trunk.material.pbr.override(roughness=0.45, metalness=0.08)
    trunk.color = COL_CARBON

    # Machined aluminum launch-vehicle payload adapter clamp ring at bottom (Z = -1850..-1812)
    adapter_ring = (
        bd.Pos(0, 0, SM_ADAPTER_BOT_Z + 18.0)
        * (bd.Cylinder(SM_ADAPTER_R + 22.0, 36.0) - bd.Cylinder(SM_ADAPTER_R - 42.0, 44.0))
    )
    if cutaway:
        adapter_ring = adapter_ring - _cutaway_wedge(
            z_min=SM_ADAPTER_BOT_Z - 20.0, z_max=SM_ADAPTER_BOT_Z + 60.0, r_max=1100.0
        )
    adapter_ring.label = "launch_adapter_ring"
    adapter_ring.material = metals.aluminum()
    adapter_ring.material.pbr = adapter_ring.material.pbr.override(roughness=0.3)
    adapter_ring.color = COL_ALUMINUM

    # Curved white AZ-93 body-mounted thermal radiator panels (+Y and -Y flanks)
    radiators = []
    rad_specs = [
        ("sm_radiator_dorsal", 90.0, -1480.0, -430.0),   # Stops below HGA hinge on +Y
        ("sm_radiator_ventral", 270.0, -1480.0, -160.0), # Full-height panel on -Y
    ]
    for rname, center_ang, z0, z1 in rad_specs:
        # Build 76 deg cylindrical arc shell at R = 1150..1160 mm (2 mm proud of SM skin)
        half_span = 38.0
        a0 = math.radians(center_ang - half_span)
        a1 = math.radians(center_ang + half_span)
        am = math.radians(center_ang)
        r_ri, r_ro = r_out + 1.0, r_out + 11.0
        with bd.BuildSketch() as sk_r:
            with bd.BuildLine():
                bd.ThreePointArc(
                    (r_ro * math.cos(a0), r_ro * math.sin(a0)),
                    (r_ro * math.cos(am), r_ro * math.sin(am)),
                    (r_ro * math.cos(a1), r_ro * math.sin(a1)),
                )
                bd.Line((r_ro * math.cos(a1), r_ro * math.sin(a1)), (r_ri * math.cos(a1), r_ri * math.sin(a1)))
                bd.ThreePointArc(
                    (r_ri * math.cos(a1), r_ri * math.sin(a1)),
                    (r_ri * math.cos(am), r_ri * math.sin(am)),
                    (r_ri * math.cos(a0), r_ri * math.sin(a0)),
                )
                bd.Line((r_ri * math.cos(a0), r_ri * math.sin(a0)), (r_ro * math.cos(a0), r_ro * math.sin(a0)))
            bd.make_face()
        panel = bd.extrude(bd.Pos(0, 0, z0) * sk_r.face(), z1 - z0, dir=(0, 0, 1))
        if cutaway:
            panel = panel - _cutaway_wedge(z_min=z0 - 10.0, z_max=z1 + 10.0, r_max=1300.0)
        if panel.solids():
            panel.label = rname
            panel.material = metals.aluminum()
            panel.material.pbr = panel.material.pbr.override(roughness=0.25, metalness=0.15)
            panel.color = COL_RADIATOR
            radiators.append(panel)

    return [trunk, adapter_ring, *radiators]


def _build_sm_internal_core():
    """Central thrust tube, gold MLI bulkhead, shear webs, 4x propellant tanks & batteries."""
    parts = []
    # Upper gold Kapton MLI thermal bulkhead (Z = -86..-65 mm, 65 mm below heat shield apex)
    top_deck = bd.Pos(0, 0, SM_TOP_BULKHEAD_Z - 10.0) * bd.Cylinder(1100.0, 20.0)
    top_deck.label = "sm_mli_thermal_bulkhead"
    top_deck.material = metals.gold()
    top_deck.material.pbr = top_deck.material.pbr.override(roughness=0.32, metalness=0.9)
    top_deck.color = COL_GOLD_MLI
    parts.append(top_deck)

    # Central composite thrust tube + aft thrust bulkhead + 4x radial shear webs
    tube_h = (SM_TOP_BULKHEAD_Z - 22.0) - SM_AFT_BULKHEAD_Z
    tube_zc = 0.5 * ((SM_TOP_BULKHEAD_Z - 22.0) + SM_AFT_BULKHEAD_Z)
    thrust_tube = bd.Pos(0, 0, tube_zc) * (bd.Cylinder(285.0, tube_h) - bd.Cylinder(258.0, tube_h + 10.0))

    aft_deck = bd.Pos(0, 0, SM_AFT_BULKHEAD_Z - 14.0) * (
        bd.Cylinder(1100.0, 28.0) - bd.Cylinder(258.0, 40.0)
    )
    webs = []
    for ang in (0.0, 90.0, 180.0, 270.0):
        web = (
            bd.Rot(0, 0, ang)
            * bd.Pos(692.0, 0, tube_zc)
            * bd.Box(812.0, 18.0, tube_h - 10.0)
        )
        # Weight-saving circular lightening holes in each shear web
        holes = [
            bd.Rot(0, 0, ang) * bd.Pos(692.0, 0, zh) * bd.Rot(90, 0, 0) * bd.Cylinder(155.0, 40.0)
            for zh in (-420.0, -820.0, -1220.0)
        ]
        webs.append(web - holes)

    core_struct = thrust_tube + aft_deck + webs
    core_struct.label = "sm_thrust_structure"
    core_struct.material = metals.aluminum()
    core_struct.material.pbr = core_struct.material.pbr.override(roughness=0.38)
    core_struct.color = COL_ALUMINUM
    parts.append(core_struct)

    # 2x Large 92% HTP Oxidizer COPV Tanks (45 deg and 225 deg)
    for idx, ang in enumerate((45.0, 225.0), start=1):
        ox = bd.Rot(0, 0, ang) * bd.Pos(695.0, 0, -820.0) * _pill_tank(245.0, 550.0)
        ox.label = f"htp_oxidizer_tank_{idx}"
        ox.material = plastics.cfrp()
        ox.material.pbr = ox.material.pbr.override(roughness=0.34)
        ox.color = COL_OX_TANK
        parts.append(ox)

    # 2x RP-1 Fuel Tanks (135 deg and 315 deg) + Helium Pressurant Spheres above + Batteries below
    for idx, ang in enumerate((135.0, 315.0), start=1):
        fuel = bd.Rot(0, 0, ang) * bd.Pos(695.0, 0, -810.0) * _pill_tank(190.0, 450.0)
        fuel.label = f"rp1_fuel_tank_{idx}"
        fuel.material = plastics.cfrp()
        fuel.material.pbr = fuel.material.pbr.override(roughness=0.35)
        fuel.color = COL_FUEL_TANK
        parts.append(fuel)

        he_sphere = bd.Rot(0, 0, ang) * bd.Pos(695.0, 0, -245.0) * bd.Sphere(128.0)
        he_sphere.label = f"helium_pressurant_tank_{idx}"
        he_sphere.material = metals.titanium()
        he_sphere.material.pbr = he_sphere.material.pbr.override(roughness=0.28)
        he_sphere.color = COL_TITANIUM
        parts.append(he_sphere)

        batt = bd.Rot(0, 0, ang) * bd.Pos(695.0, 0, -1415.0) * bd.Box(310.0, 240.0, 220.0)
        batt.label = f"sm_battery_bank_{idx}"
        batt.material = metals.aluminum()
        batt.material.pbr = batt.material.pbr.override(roughness=0.42)
        batt.color = COL_BATTERY
        parts.append(batt)

    return parts


def _build_oms_engine():
    """12 kN HTP/RP-1 vacuum OMS engine: catalyst chamber, TVC actuators & niobium bell."""
    # Thrust chamber & injector dome tucked inside central thrust tube (Z = -1610..-1290)
    chamber = bd.Pos(0, 0, -1450.0) * bd.Cylinder(132.0, 280.0)
    head_dome = bd.Pos(0, 0, -1310.0) * bd.Sphere(132.0)
    gimbal_post = bd.Pos(0, 0, -1140.0) * bd.Cylinder(48.0, 120.0)
    engine_head = chamber + head_dome + gimbal_post
    engine_head.label = "oms_catalyst_chamber"
    engine_head.material = metals.titanium()
    engine_head.material.pbr = engine_head.material.pbr.override(roughness=0.32)
    engine_head.color = COL_TITANIUM

    # Smooth parabolic radiatively-cooled C-103 niobium vacuum nozzle bell (starts cleanly below chamber!)
    outer_bell = [
        (88.0, -1592.0),
        (78.0, OMS_THROAT_Z),
        (165.0, -1740.0),
        (258.0, -1950.0),
        (OMS_EXIT_R, OMS_EXIT_Z),
    ]
    wall = 12.0
    inner_bell = [(r - wall, z) for r, z in outer_bell]

    with bd.BuildSketch() as sk_bell:
        with bd.BuildLine():
            bd.Spline(outer_bell)
            bd.Line(outer_bell[-1], inner_bell[-1])
            bd.Spline(list(reversed(inner_bell)))
            bd.Line(inner_bell[0], outer_bell[0])
        bd.make_face()
    nozzle = bd.revolve(bd.Plane.XZ * sk_bell.face(), bd.Axis.Z, 360.0)

    # External thermal stiffening hoops on the bell
    for r_ring, z_ring in ((222.0, -1860.0), (295.0, -2060.0), (OMS_EXIT_R + 4.0, OMS_EXIT_Z + 10.0)):
        hoop = bd.Pos(0, 0, z_ring) * (bd.Cylinder(r_ring + 8.0, 16.0) - bd.Cylinder(r_ring - 10.0, 22.0))
        nozzle = nozzle + hoop

    nozzle.label = "oms_niobium_nozzle"
    nozzle.material = metals.titanium()
    nozzle.material.pbr = nozzle.material.pbr.override(roughness=0.38, metalness=0.88)
    nozzle.color = COL_NOZZLE

    return [engine_head, nozzle]


def _build_sm_rcs_quads(cutaway: bool = False):
    """4x External SM catalytic HTP RCS thruster quads at 45, 135, 225, 315 deg."""
    parts = []
    for idx, ang in enumerate(POD_ANGLES_DEG, start=1):
        if cutaway and abs(ang - 315.0) < 1.0:
            continue
        loc = bd.Rot(0, 0, ang) * bd.Pos(SM_OUTER_R + 30.0, 0, -1480.0)
        housing = loc * bd.Box(56.0, 118.0, 118.0)
        # 4 miniature attitude thruster cones (+Z, -Z, +Y, -Y)
        n_up = loc * bd.Pos(12.0, 0, 74.0) * bd.Cone(20.0, 10.0, 34.0)
        n_dn = loc * bd.Pos(12.0, 0, -74.0) * bd.Rot(180, 0, 0) * bd.Cone(20.0, 10.0, 34.0)
        n_l = loc * bd.Pos(12.0, 74.0, 0) * bd.Rot(-90, 0, 0) * bd.Cone(20.0, 10.0, 34.0)
        n_r = loc * bd.Pos(12.0, -74.0, 0) * bd.Rot(90, 0, 0) * bd.Cone(20.0, 10.0, 34.0)
        quad = housing + n_up + n_dn + n_l + n_r
        quad.label = f"sm_rcs_quad_{idx}"
        quad.material = metals.titanium()
        quad.material.pbr = quad.material.pbr.override(roughness=0.34)
        quad.color = COL_DARK_TPS
        parts.append(quad)
    return parts


def build_hga_antenna():
    """Deployable 530 mm Ka-band High-Gain parabolic dish (built STOWED on +Y flank).

    Hinge axis at (0, HGA_HINGE_Y, HGA_HINGE_Z) along (+1, 0, 0).
    Rotating +75 deg swings boom & dish outward (+Y) and upward (+Z) cleanly.
    """
    # Hinge knuckle fitting inside SM +Y HGA ears (width 48 mm)
    knuckle = (
        bd.Pos(0, HGA_HINGE_Y, HGA_HINGE_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(18.0, 48.0)
    )
    # Boom arm dropping down from hinge to dish hub at (0, HGA_HINGE_Y + 42, HGA_HINGE_Z - 320)
    boom = (
        bd.Pos(0, HGA_HINGE_Y + 20.0, HGA_HINGE_Z - 160.0)
        * bd.Rot(-7.5, 0, 0)
        * bd.Cylinder(16.0, 325.0)
    )
    arm_assy = knuckle + boom
    arm_assy.label = "hga_deploy_boom"
    arm_assy.material = plastics.cfrp()
    arm_assy.material.pbr = arm_assy.material.pbr.override(roughness=0.4)
    arm_assy.color = COL_CARBON

    # Parabolic reflector dish facing +Y when stowed
    dish_loc = bd.Pos(0, HGA_HINGE_Y + 46.0, HGA_HINGE_Z - 320.0) * bd.Rot(-90, 0, 0)
    r = HGA_DISH_R
    depth = 72.0
    t = 12.0
    with bd.BuildSketch() as sk_d:
        with bd.BuildLine():
            bd.ThreePointArc((0.0, 0.0), (r * 0.55, depth * 0.30), (r, depth))
            bd.Line((r, depth), (r, depth - t))
            bd.ThreePointArc((r, depth - t), (r * 0.55, depth * 0.30 - t), (0.0, -t))
            bd.Line((0.0, -t), (0.0, 0.0))
        bd.make_face()
    dish = dish_loc * bd.revolve(bd.Plane.XZ * sk_d.face(), bd.Axis.Z, 360.0)
    dish.label = "hga_ka_dish"
    dish.material = metals.aluminum()
    dish.material.pbr = dish.material.pbr.override(roughness=0.28)
    dish.color = COL_RADIATOR

    # Central feed horn starting cleanly 1 mm above dish front surface (zero overlap!)
    feed_stem = dish_loc * bd.Pos(0, 0, 73.0) * bd.Cylinder(14.0, 142.0)
    feed_horn = dish_loc * bd.Pos(0, 0, 146.0) * bd.Cone(34.0, 18.0, 42.0)
    feed = feed_stem + feed_horn
    feed.label = "hga_feed_horn"
    feed.material = metals.gold()
    feed.material.pbr = feed.material.pbr.override(roughness=0.3, metalness=0.9)
    feed.color = COL_GOLD_MLI

    return bd.Compound(children=[arm_assy, dish, feed], label="hga_antenna")


def build_service_module(cutaway: bool = False):
    """Build full Service Module structural/propulsion assembly (excluding articulated wings/HGA)."""
    children = [
        *_build_sm_outer_shell(cutaway=cutaway),
        *_build_sm_internal_core(),
        *_build_oms_engine(),
        *_build_sm_rcs_quads(cutaway=cutaway),
    ]
    return bd.Compound(children=children, label="service_module_core")


@model
def service_module():
    return build_service_module(cutaway=False)


@model
def hga_antenna():
    return build_hga_antenna()


if __name__ == "__main__":
    service_module()
    hga_antenna()
