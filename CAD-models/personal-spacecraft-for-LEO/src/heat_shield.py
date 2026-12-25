"""Vesper-1 Blunt Ablative Heat Shield, Ti-6Al-4V Carrier & Chine Separation Ring."""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model

from lib.spec import (
    CAPSULE_MAX_R,
    CHINE_RING_BOT_Z,
    CHINE_Z,
    COL_DARK_TPS,
    COL_TITANIUM,
    HS_CAP_RIM_R,
    HS_CAP_RIM_Z,
    HS_CARRIER_TOP_Z,
    HS_THICKNESS,
    LEG_ANGLES_DEG,
    LEG_HINGE_R,
    LEG_HINGE_Z,
    POD_ANGLES_DEG,
    hs_surface_z,
)


def _pica_shield_solid():
    """Blunt spherical-segment PICA-3 ablative heat shield with concentric tile grooves."""
    r_mid = HS_CAP_RIM_R * 0.5
    z_mid = hs_surface_z(r_mid)
    r_outer = 1086.0
    z_outer = 212.0

    # Smooth outer spherical cap transitioning up to the titanium chine ring seat
    pts_outer = [
        (0.0, 0.0),
        (r_mid, z_mid),
        (HS_CAP_RIM_R, HS_CAP_RIM_Z),
    ]
    # Inner bonded interface face (68 mm ablative thickness)
    z_in_0 = HS_THICKNESS
    z_in_mid = z_mid + HS_THICKNESS * 0.92
    r_in_rim = 990.0
    z_in_rim = HS_CAP_RIM_Z + 56.0

    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.ThreePointArc(*pts_outer)
            bd.ThreePointArc(
                (HS_CAP_RIM_R, HS_CAP_RIM_Z),
                (1055.0, 184.0),
                (r_outer, z_outer),
            )
            bd.Line((r_outer, z_outer), (r_outer, z_in_rim + 22.0))
            bd.Line((r_outer, z_in_rim + 22.0), (r_in_rim, z_in_rim))
            bd.ThreePointArc(
                (r_in_rim, z_in_rim),
                (r_mid, z_in_mid),
                (0.0, z_in_0),
            )
            bd.Line((0.0, z_in_0), (0.0, 0.0))
        bd.make_face()
    shield = bd.revolve(bd.Plane.XZ * sk.face(), bd.Axis.Z, 360.0)

    # Subtle 3 mm concentric tile seam grooves on the ablative windward face
    grooves = []
    for r_ring in (260.0, 520.0, 770.0):
        zg = hs_surface_z(r_ring)
        groove_ring = (
            bd.Pos(0, 0, zg - 1.0)
            * (bd.Cylinder(r_ring + 2.5, 6.0) - bd.Cylinder(r_ring - 2.5, 8.0))
        )
        grooves.append(groove_ring)
    shield = shield - grooves
    shield.label = "pica_ablative_shield"
    shield.material = plastics.phenolic()
    shield.material.pbr = shield.material.pbr.override(roughness=0.88, metalness=0.05)
    shield.color = COL_DARK_TPS
    return shield


def _ti_carrier_solid():
    """Ti-6Al-4V honeycomb structural carrier dish bonded above PICA-3."""
    r_mid = HS_CAP_RIM_R * 0.5
    z_mid = hs_surface_z(r_mid)
    z_in_0 = HS_THICKNESS + 2.0  # 2 mm RTV silicone bond gap
    z_in_mid = z_mid + HS_THICKNESS * 0.92 + 2.0
    r_in_rim = 988.0
    z_in_rim = HS_CAP_RIM_Z + 58.0
    r_outer = 1084.0

    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.ThreePointArc(
                (0.0, z_in_0),
                (r_mid, z_in_mid),
                (r_in_rim, z_in_rim),
            )
            bd.Line((r_in_rim, z_in_rim), (r_outer, z_in_rim + 22.0))
            bd.Line((r_outer, z_in_rim + 22.0), (r_outer, HS_CARRIER_TOP_Z))
            bd.Line((r_outer, HS_CARRIER_TOP_Z), (0.0, HS_CARRIER_TOP_Z))
            bd.Line((0.0, HS_CARRIER_TOP_Z), (0.0, z_in_0))
        bd.make_face()
    carrier = bd.revolve(bd.Plane.XZ * sk.face(), bd.Axis.Z, 360.0)

    # Weight-saving scalloped pockets & radial stiffening ribs on top deck
    # (ribs rise from HS_CARRIER_TOP_Z=260 to 283 mm, 2 mm below PV floor at 285 mm)
    ribs = []
    for i in range(8):
        ang = i * 45.0
        rib = (
            bd.Rot(0, 0, ang)
            * bd.Pos(540.0, 0, HS_CARRIER_TOP_Z + 11.5)
            * bd.Box(920.0, 20.0, 23.0)
        )
        ribs.append(rib)
    hub = bd.Pos(0, 0, HS_CARRIER_TOP_Z + 11.5) * bd.Cylinder(130.0, 23.0)
    carrier = carrier + hub + ribs
    carrier.label = "ti_heatshield_carrier"
    carrier.material = metals.titanium()
    carrier.material.pbr = carrier.material.pbr.override(roughness=0.42)
    carrier.color = COL_TITANIUM
    return carrier


def _chine_separation_ring():
    """Machined titanium perimeter chine ring with SM clamp lugs and leg hinge clevises."""
    r_in = 1088.0
    r_out = CAPSULE_MAX_R
    z_bot = CHINE_RING_BOT_Z
    z_top = CHINE_Z

    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(
                (r_in, z_bot + 8.0),
                (r_out - 12.0, z_bot),
                (r_out, z_bot + 10.0),
                (r_out, z_top),
                (r_in, z_top),
                close=True,
            )
        bd.make_face()
    ring = bd.revolve(bd.Plane.XZ * sk.face(), bd.Axis.Z, 360.0)

    # 4x SM separation clamp-band lug bosses at 45, 135, 225, 315 deg
    lugs = []
    for ang in POD_ANGLES_DEG:
        lug = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r_out - 24.0, 0, z_bot + 24.0)
            * bd.Box(44.0, 90.0, 44.0)
        )
        lugs.append(lug)

    # 4x Landing leg hinge clevis brackets at 0, 90, 180, 270 deg (strictly Z <= 289.5, clear of TPS!)
    clevises = []
    for ang in LEG_ANGLES_DEG:
        # Base pad stays strictly within chine height (Z = 228..288) and R <= 1154 (6 mm clear of leg knuckle)
        base_pad = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r_out - 8.0, 0, 258.0)
            * bd.Box(24.0, 128.0, 58.0)
        )
        ears = []
        for y_sign in (-1.0, 1.0):
            ear = (
                bd.Rot(0, 0, ang)
                * bd.Pos(LEG_HINGE_R - 12.0, y_sign * 48.0, LEG_HINGE_Z - 4.0)
                * bd.Box(56.0, 20.0, 42.0)
            )
            ears.append(ear)
        pin_bore = (
            bd.Rot(0, 0, ang)
            * bd.Pos(LEG_HINGE_R, 0, LEG_HINGE_Z)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(11.0, 140.0)
        )
        clevis = (base_pad + ears) - pin_bore
        clevises.append(clevis)

    ring = ring + lugs + clevises
    ring.label = "chine_separation_ring"
    ring.material = metals.titanium()
    ring.material.pbr = ring.material.pbr.override(roughness=0.32)
    ring.color = COL_TITANIUM
    return ring


def build_heat_shield(cutaway: bool = False):
    """Build the complete heat shield assembly; optional cutaway sector for inspection."""
    parts = [_pica_shield_solid(), _ti_carrier_solid(), _chine_separation_ring()]
    if cutaway:
        # Cut a clean 110 deg sector (-95 deg to +15 deg) from outer shell/carrier
        cutter = _cutaway_wedge(z_min=-50.0, z_max=350.0, r_max=1350.0)
        cut_parts = []
        for p in parts:
            lbl, mat, col = p.label, p.material, p.color
            cp = p - cutter
            cp.label, cp.material, cp.color = lbl, mat, col
            cut_parts.append(cp)
        parts = cut_parts
    return bd.Compound(children=parts, label="heat_shield")


def _cutaway_wedge(z_min: float, z_max: float, r_max: float):
    """Wedge spanning azimuth -95 deg to +15 deg (reveals +X/-Y cabin quadrant)."""
    a0 = math.radians(-95.0)
    a1 = math.radians(15.0)
    am = 0.5 * (a0 + a1)
    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Line((0.0, 0.0), (r_max * math.cos(a0), r_max * math.sin(a0)))
            bd.ThreePointArc(
                (r_max * math.cos(a0), r_max * math.sin(a0)),
                (r_max * math.cos(am), r_max * math.sin(am)),
                (r_max * math.cos(a1), r_max * math.sin(a1)),
            )
            bd.Line((r_max * math.cos(a1), r_max * math.sin(a1)), (0.0, 0.0))
        bd.make_face()
    return bd.extrude(bd.Pos(0, 0, z_min) * sk.face(), z_max - z_min, dir=(0, 0, 1))


@model
def heat_shield():
    hs = build_heat_shield(cutaway=False)
    bb = hs.bounding_box()
    assert abs(bb.min.Z) < 1.0, f"Heat shield apex expected at Z=0, got {bb.min.Z}"
    return hs


if __name__ == "__main__":
    heat_shield()
