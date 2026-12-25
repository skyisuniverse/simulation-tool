"""SpaceX Starship Block 3 (V3) with Aether-9 Deployable Positive-Energy Warp Drive.

Root articulated assembly combining:
  - SpaceX Starship Block 3 (V3, 52.1 m x 9.0 m) reusable hull, V3 leeward flaps, TPS & 6x Raptor 3
  - Aether-9 Central D-3He FRC Aneutronic Fusion Power Core, GJ Soliton Capacitors & White-Juday Deck
  - 4 Conformal Deployable Fuchs-White Axial Metric Nacelles (2 Windward TPS + 2 Leeward Stainless)
  - 8 Folding Superconducting Toroidal Metric-Ring Arcs locking into a 13.0 m 360-deg Warp Ring

Kinematics:
  - Coupling `pylon_deploy` (-260 to 0): slides all 4 conformal nacelles radially by 2,600 mm in unison
  - Coupling `ring_fold` (0 to 90 deg): folds/unfolds all 8 toroidal metric-ring arcs in unison
  - Mechanism states: `deployed`, `half_unfold`, `extended`, `stowed`
  - Configuration sequence: `warp_deploy_cycle` (8.0 s full orbital deployment and stowage cycle)
"""

import math

import build123d as bd
from cad import model
from cad.build123d import (
    animation,
    configuration_sequence,
    gear_pair,
    mechanism_state,
    posed,
    rack_and_pinion_pair,
)

import spec
from fusion_warp_core import aether9_fusion_core
from starship_v3_hull import _make_warp_bay_cage, starship_v3_hull
from toroidal_ring_arc import toroidal_arc_ccw, toroidal_arc_cw
from warp_nacelle import warp_nacelle_leeward, warp_nacelle_windward


def _attach_warp_ring_and_nacelles(base: bd.Compound, root_label: str) -> bd.Compound:
    """Attach the 4 radial conformal nacelles and 8 folding toroidal arcs to `base` with joints."""
    nac_wind_proto = warp_nacelle_windward().shape
    nac_lee_proto = warp_nacelle_leeward().shape
    arc_ccw_proto = toroidal_arc_ccw().shape
    arc_cw_proto = toroidal_arc_cw().shape

    children = [base]
    pylon_ratios = {}
    arc_ratios = {}

    r_ring = spec.RING_CENTER_RADIUS
    half_h = spec.RING_HUB_HALF_ANGLE_DEG
    x_piv_local = r_ring * math.cos(math.radians(half_h))
    y_piv_local = r_ring * math.sin(math.radians(half_h))
    zm = spec.Z_BAY_MID

    # Virtual reference pinion on base to synchronize all 4 radial deployment rails via rack_and_pinion_pair
    bd.RevoluteJoint(
        "pylon_sync",
        base,
        axis=bd.Axis((0.0, 0.0, zm), (0.0, 0.0, 1.0)),
        angular_range=(-spec.DEPLOY_STROKE / 10.0, 0.0),  # -260 to 0 deg -> 10 mm/deg = -2,600 to 0 mm
    )

    for q_idx, ang_deg in enumerate(spec.NACELLE_ANGLES_DEG, start=1):
        rad = math.radians(ang_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        tx, ty = -math.sin(rad), math.cos(rad)  # CCW unit tangent

        # Windward (+Y) bays are Q1 (45 deg) and Q2 (135 deg); Leeward (-Y) bays are Q3 (225) and Q4 (315)
        is_windward = ang_deg < 180.0
        proto_nac = nac_wind_proto if is_windward else nac_lee_proto

        nac = bd.Rot(0, 0, ang_deg) * proto_nac
        nac.label = f"warp_nacelle_q{q_idx}"

        # Stage 1: Radial LinearJoint (-2,600 mm stowed to 0 mm deployed as built)
        slide_name = f"pylon_q{q_idx}"
        slide_axis = bd.Axis((0.0, 0.0, zm), (ux, uy, 0.0))
        lj = bd.LinearJoint(
            slide_name,
            base,
            axis=slide_axis,
            linear_range=(-spec.DEPLOY_STROKE, 0.0),
        )
        bd.RigidJoint(slide_name, nac, bd.Location(slide_axis.position))
        lj.connect_to(nac.joints[slide_name], position=0.0)
        pylon_ratios[slide_name] = 10.0  # 10 mm per unit of pylon_deploy (-260 -> -2,600 mm stowed)

        # Stage 2: Dual Radial RevoluteJoints (0 deg deployed horizontal -> +90 deg stowed vertical)
        # By right-hand rule around +u_r: +90 deg folds CCW arc UP (+Z) and CW arc DOWN (-Z)!
        for side, sgn, proto_arc in (
            ("ccw", 1.0, arc_ccw_proto),
            ("cw", -1.0, arc_cw_proto),
        ):
            arc = bd.Rot(0, 0, ang_deg) * proto_arc
            arc.label = f"toroidal_arc_q{q_idx}_{side}"

            px = x_piv_local * ux + (sgn * y_piv_local) * tx
            py = x_piv_local * uy + (sgn * y_piv_local) * ty
            hinge_name = f"arc_q{q_idx}_{side}"
            hinge_axis = bd.Axis((px, py, zm), (ux, uy, 0.0))
            rj = bd.RevoluteJoint(
                hinge_name,
                nac,
                axis=hinge_axis,
                angular_range=(0.0, 90.0),
            )
            bd.RigidJoint(hinge_name, arc, rj.location)
            rj.connect_to(arc.joints[hinge_name], angle=0.0)
            arc_ratios[hinge_name] = 1.0

            children.append(arc)

        children.append(nac)

    assembly = bd.Compound(children=children, label=root_label)

    # Synchronized mechanism couplings (2 master sliders in the CAD viewer!)
    rack_and_pinion_pair(assembly, "pylon_deploy", pylon_sync=1.0, **pylon_ratios)
    gear_pair(assembly, "ring_fold", **arc_ratios)

    # Named operational poses
    mechanism_state(assembly, "deployed", pylon_deploy=0.0, ring_fold=0.0)
    mechanism_state(assembly, "half_unfold", pylon_deploy=0.0, ring_fold=45.0)
    mechanism_state(assembly, "extended", pylon_deploy=0.0, ring_fold=90.0)
    mechanism_state(assembly, "stowed", pylon_deploy=-spec.DEPLOY_STROKE / 10.0, ring_fold=90.0)

    # Full orbital deployment & stowage sequence (played live in CAD viewer & exported GLB)
    configuration_sequence(
        assembly,
        "warp_deploy_cycle",
        [
            (0.0, "stowed"),
            (2.2, "extended"),
            (4.2, "deployed"),
            (5.6, "deployed"),
            (7.0, "extended"),
            (8.5, "stowed"),
        ],
    )

    return assembly


@model
def starship_v3_warp_drive():
    """Complete articulated SpaceX Starship Block 3 (V3) with Aether-9 Warp Drive (deployed as built)."""
    hull = starship_v3_hull().shape
    core = aether9_fusion_core().shape
    base = bd.Compound(children=[hull, core], label="starship_v3_base")
    assembly = _attach_warp_ring_and_nacelles(base, root_label="starship_v3_warp_drive")

    # Add a showcase GLB animation driving the full deployment sequence cleanly
    show = animation(assembly, "orbital_deploy_showcase", duration=8.5)
    show.pose(
        at={
            0.0: "stowed",
            2.2: "extended",
            4.2: "deployed",
            5.8: "deployed",
            7.2: "extended",
            8.5: "stowed",
        }
    )

    bb = assembly.bounding_box()
    assert abs(bb.size.Z - (spec.SHIP_HEIGHT + spec.TPS_THICKNESS)) < 25.0, bb.size
    return assembly


@model
def starship_v3_warp_stowed():
    """SpaceX Starship Block 3 (V3) Warp Drive posed in flush 9.0 m Launch & Reentry Stowed state."""
    return posed(starship_v3_warp_drive(), "stowed")


@model
def aether9_warp_bay_cutaway():
    """Isolated Aether-9 Warp-Drive Integration Bay (cage + fusion core + deployed ring & nacelles)."""
    cage = _make_warp_bay_cage()
    core = aether9_fusion_core().shape
    base = bd.Compound(children=[cage, core], label="aether9_bay_base")
    return _attach_warp_ring_and_nacelles(base, root_label="aether9_warp_bay_cutaway")


if __name__ == "__main__":
    starship_v3_warp_drive()
    starship_v3_warp_stowed()
    aether9_warp_bay_cutaway()
