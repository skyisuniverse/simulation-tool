"""Station 7 & 6: Starship Block 3 Thrust-Puck Adapter, Cryo QD Risers & Shadow Shield.

Mates directly to the SpaceX Starship Block 3 9 m aft thrust dome (Z = 5,400 mm)
and channels axial fusion thrust loads into the central thrust structure while
shielding Starship's propellant tanks and crew cabin from Bremsstrahlung X-rays
and secondary D-D neutrons.
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec


def _make_mount_flange():
    """Machined Ti-6Al-4V upper Starship thrust-puck mating flange (Z = 5320..5400)."""
    h = spec.Z_MOUNT_TOP - spec.Z_MOUNT_FLANGE_BOT
    with bd.BuildPart() as bp:
        # Primary annular mounting ring with stepped inner locating lip
        with bd.BuildSketch(bd.Plane.XZ) as sk:
            pts = [
                (spec.MOUNT_FLANGE_R_IN, spec.Z_MOUNT_FLANGE_BOT),
                (spec.MOUNT_FLANGE_R_OUT, spec.Z_MOUNT_FLANGE_BOT),
                (spec.MOUNT_FLANGE_R_OUT, spec.Z_MOUNT_TOP - 10.0),
                (spec.MOUNT_FLANGE_R_OUT - 10.0, spec.Z_MOUNT_TOP),
                (spec.MOUNT_FLANGE_R_IN + 55.0, spec.Z_MOUNT_TOP),
                (spec.MOUNT_FLANGE_R_IN + 55.0, spec.Z_MOUNT_TOP - 22.0),
                (spec.MOUNT_FLANGE_R_IN, spec.Z_MOUNT_TOP - 22.0),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)

        # 6x outer alignment shear-pin lugs around perimeter
        with bd.Locations(
            [
                bd.Rot(0, 0, ang) * bd.Pos(spec.MOUNT_FLANGE_R_OUT + 15.0, 0, spec.Z_MOUNT_FLANGE_BOT)
                for ang in (0.0, 60.0, 120.0, 180.0, 240.0, 300.0)
            ]
        ):
            bd.Box(
                90.0,
                140.0,
                h - 10.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 36x M36 Starship thrust-puck mounting bolt holes
        with bd.Locations(bd.Pos(0, 0, spec.Z_MOUNT_FLANGE_BOT + h / 2.0)):
            with bd.PolarLocations(spec.MOUNT_BOLT_CIRCLE_R, spec.MOUNT_BOLT_COUNT):
                bd.Cylinder(
                    spec.MOUNT_BOLT_HOLE_D / 2.0,
                    h + 20.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
                    mode=bd.Mode.SUBTRACT,
                )

        # 6x precision shear-pin bores in alignment lugs
        with bd.Locations(
            [
                bd.Pos(*spec.polar_xy(spec.MOUNT_FLANGE_R_OUT + 28.0, ang), spec.Z_MOUNT_FLANGE_BOT + h / 2.0)
                for ang in (0.0, 60.0, 120.0, 180.0, 240.0, 300.0)
            ]
        ):
            bd.Cylinder(22.0, h + 20.0, mode=bd.Mode.SUBTRACT)

    part = bp.part
    part.material = metals.titanium()
    part.color = spec.COLOR_TITANIUM
    part.label = "starship_mount_flange"
    return part


def _make_conical_thrust_skirt():
    """Conical Ti-6Al-4V load-transfer skirt with 12x integral radial shear gussets."""
    z0 = spec.Z_TRANSITION_TOP
    z1 = spec.Z_MOUNT_FLANGE_BOT
    r_bot_in, r_bot_out = 1385.0, 1455.0
    r_top_in, r_top_out = 1625.0, 1695.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (r_bot_in, z0),
                (r_bot_out, z0),
                (r_top_out, z1),
                (r_top_in, z1),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)

        # 12x radial shear gusset ribs bridging conical wall to flange & transition ring
        for idx in range(12):
            ang = idx * 30.0
            with bd.BuildSketch(bd.Plane.XZ.rotated((0, 0, ang))):
                gusset_pts = [
                    (r_bot_out - 12.0, z0),
                    (spec.TRANSITION_RING_R_OUT - 35.0, z0),
                    (spec.MOUNT_FLANGE_R_OUT - 55.0, z1),
                    (r_top_out - 12.0, z1),
                ]
                bd.Polygon(*gusset_pts, align=None)
            bd.extrude(amount=18.0, both=True)

    part = bp.part
    part.material = metals.titanium()
    part.color = spec.COLOR_TITANIUM_DARK
    part.label = "conical_thrust_skirt"
    return part


def _make_transition_ring():
    """Heavy Ti-6Al-4V transition ring connecting conical skirt to 6 axial load columns."""
    z0 = spec.Z_TRANSITION_BOT
    z1 = spec.Z_TRANSITION_TOP
    h = z1 - z0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (spec.TRANSITION_RING_R_IN, z0),
                (spec.TRANSITION_RING_R_OUT, z0),
                (spec.TRANSITION_RING_R_OUT, z1),
                (spec.TRANSITION_RING_R_IN, z1),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)

        # 6x circular thickened socket pads centered over the primary axial load columns
        for ang in spec.COLUMN_ANGLES_DEG:
            cx, cy = spec.polar_xy(spec.COLUMN_PITCH_R, ang)
            with bd.Locations(bd.Pos(cx, cy, z0)):
                bd.Cylinder(
                    spec.COLUMN_OD / 2.0 + 38.0,
                    h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )

        # 24x perimeter tie-bolt bores between column sockets
        for idx in range(24):
            ang = idx * 15.0 + 7.5
            bx, by = spec.polar_xy(spec.TRANSITION_RING_R_OUT - 48.0, ang)
            with bd.Locations(bd.Pos(bx, by, z0 + h / 2.0)):
                bd.Cylinder(13.0, h + 10.0, mode=bd.Mode.SUBTRACT)

    part = bp.part
    part.material = metals.titanium()
    part.color = spec.COLOR_TITANIUM
    part.label = "thrust_transition_ring"
    return part


def _make_shadow_shield():
    """3-layer radiation shadow shield: Ti backing + B4C/LiH moderator + Tungsten attenuator."""
    parts = []

    # Layer 1 (Forward): Titanium structural backing & thermal isolator (Z = 4620..4700)
    with bd.BuildPart() as bp_ti:
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (spec.SHIELD_CORE_BORE_R, spec.Z_SHIELD_TI_BOT),
                (spec.SHIELD_TI_R - 20.0, spec.Z_SHIELD_TI_BOT),
                (spec.SHIELD_TI_R, spec.Z_SHIELD_TOP),
                (spec.SHIELD_CORE_BORE_R, spec.Z_SHIELD_TOP),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)
    ti_plate = bp_ti.part
    ti_plate.material = metals.titanium()
    ti_plate.color = spec.COLOR_TITANIUM
    ti_plate.label = "shield_ti_backing"
    parts.append(ti_plate)

    # Layer 2 (Middle): Boron-Carbide / LiH neutron moderator disc (Z = 4440..4620)
    with bd.BuildPart() as bp_mod:
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (spec.SHIELD_CORE_BORE_R, spec.Z_SHIELD_MOD_BOT),
                (spec.SHIELD_MOD_R - 30.0, spec.Z_SHIELD_MOD_BOT),
                (spec.SHIELD_MOD_R, spec.Z_SHIELD_TI_BOT),
                (spec.SHIELD_CORE_BORE_R, spec.Z_SHIELD_TI_BOT),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)
    mod_disc = bp_mod.part
    mod_disc.material = plastics.cfrp()
    mod_disc.color = spec.COLOR_NEUTRON_MOD
    mod_disc.label = "shield_neutron_moderator"
    parts.append(mod_disc)

    # Layer 3 (Aft): Tungsten-alloy gamma/Bremsstrahlung attenuator (Z = 4340..4440)
    with bd.BuildPart() as bp_w:
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (spec.SHIELD_CORE_BORE_R, spec.Z_SHIELD_W_BOT),
                (spec.SHIELD_W_R - 22.0, spec.Z_SHIELD_W_BOT),
                (spec.SHIELD_W_R, spec.Z_SHIELD_MOD_BOT),
                (spec.SHIELD_CORE_BORE_R, spec.Z_SHIELD_MOD_BOT),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)
    w_plate = bp_w.part
    w_plate.material = metals.tool_steel()
    w_plate.color = spec.COLOR_TUNGSTEN
    w_plate.label = "shield_tungsten_attenuator"
    parts.append(w_plate)

    # Central stepped radiation-labyrinth conduit core (Z = 4340..4760)
    with bd.BuildPart() as bp_core:
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (135.0, spec.Z_SHIELD_W_BOT),
                (spec.SHIELD_CORE_BORE_R, spec.Z_SHIELD_W_BOT),
                (spec.SHIELD_CORE_BORE_R, spec.Z_SHIELD_TOP),
                (310.0, spec.Z_SHIELD_TOP),
                (310.0, spec.Z_TRANSITION_TOP),
                (135.0, spec.Z_TRANSITION_TOP),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)
    core_plug = bp_core.part
    core_plug.material = metals.stainless()
    core_plug.color = spec.COLOR_INCONEL
    core_plug.label = "shield_central_feedthrough"
    parts.append(core_plug)

    return bd.Compound(children=parts, label="shadow_shield")


def _make_propellant_qd_manifolds():
    """3x Starship bulkhead cryogenic D2/H2 & He-3 Quick-Disconnect (QD) feed risers."""
    risers = []
    z_base = spec.Z_SHIELD_TOP       # 4,700 mm (direct seat on Ti shield top face)
    z_top = spec.Z_MOUNT_TOP         # 5,400 mm (flush with Starship interface plane)
    h = z_top - z_base

    for idx, ang in enumerate(spec.BRAYTON_ANGLES_DEG, start=1):
        # Main D2/H2 cryogenic propellant feed riser + bellows + QD coupler at R = 820 mm
        mx, my = spec.polar_xy(820.0, ang)
        # Parallel He-3 fusion fuel micro-feed line offset tangentially by +15 deg
        hx, hy = spec.polar_xy(820.0, ang + 14.0)

        with bd.BuildPart() as bp:
            # Base manifold flange seated on Ti shield top
            with bd.Locations(bd.Pos(mx, my, z_base)):
                bd.Cylinder(105.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                bd.Cylinder(58.0, h - 55.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            # 3x cryogenic expansion bellows collars along main riser
            for bz in (z_base + 210.0, z_base + 340.0, z_base + 470.0):
                with bd.Locations(bd.Pos(mx, my, bz)):
                    bd.Cylinder(76.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            # Upper Starship QD coupler head (Z = 5345..5400)
            with bd.Locations(bd.Pos(mx, my, z_top - 55.0)):
                bd.Cylinder(112.0, 55.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

            # Parallel He-3 cryogenic fuel feed line & upper coupler
            with bd.Locations(bd.Pos(hx, hy, z_base)):
                bd.Cylinder(62.0, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                bd.Cylinder(32.0, h - 45.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            with bd.Locations(bd.Pos(hx, hy, z_top - 45.0)):
                bd.Cylinder(66.0, 45.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

            # Horizontal tie-bridge linking main & He-3 risers near mid-height
            rad_a = math.radians(ang + 7.0)
            mid_x, mid_y = 820.0 * math.cos(rad_a), 820.0 * math.sin(rad_a)
            with bd.Locations(bd.Pos(mid_x, mid_y, z_base + 340.0) * bd.Rot(0, 0, ang + 7.0)):
                bd.Box(55.0, 210.0, 42.0)

        riser = bp.part
        riser.material = metals.stainless()
        riser.color = spec.COLOR_STAINLESS
        riser.label = f"propellant_qd_riser_{idx}"
        risers.append(riser)

    return bd.Compound(children=risers, label="propellant_qd_manifolds")


@model
def thrust_interface():
    """Complete Station 6-7 Starship Block 3 Thrust-Puck Adapter & Shadow Shield."""
    flange = _make_mount_flange()
    skirt = _make_conical_thrust_skirt()
    ring = _make_transition_ring()
    shield = _make_shadow_shield()
    manifolds = _make_propellant_qd_manifolds()

    assy = bd.Compound(
        children=[flange, skirt, ring, shield, manifolds],
        label="thrust_interface",
    )
    bb = assy.bounding_box()
    assert abs(bb.max.Z - spec.Z_MOUNT_TOP) < 1e-3, bb
    assert abs(bb.min.Z - spec.Z_SHIELD_W_BOT) < 1e-3, bb
    return assy


if __name__ == "__main__":
    thrust_interface()
