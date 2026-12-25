"""Vesper-1 Personal LEO Spacecraft — Root Articulated Assembly & Interior Cutaway.

Models built by running this script:
  - vesper1_spacecraft : Full articulated spacecraft (as-built stowed launch_pad config,
                         10 joints, 2 couplings, 5 mission states, mission_profile sequence)
  - vesper1_orbit      : Same full articulated spacecraft posed in orbit_cruise (solar wings
                         deployed 7.39 m, nose cone open 110 deg exposing panoramic cupola,
                         Ka-band HGA deployed) — still fully interactive in viewer
  - vesper1_cutaway    : 110 deg quarter-cutaway inspection assembly revealing pressurized cabin,
                         reclined pilot couch, glass cockpit, sub-floor COPVs, parachute bay,
                         and Service Module propellant/thrust core
"""

import math
import build123d as bd
from cad import model
from cad.build123d import (
    configuration_sequence,
    gear_pair,
    mechanism_state,
    posed,
)

from lib.spec import (
    CONE_COS,
    CONE_SIN,
    HATCH_HINGE_R_OFFSET,
    HATCH_HINGE_Y,
    HGA_HINGE_Y,
    HGA_HINGE_Z,
    LEG_ANGLES_DEG,
    LEG_DEPLOY_DEG,
    LEG_HINGE_R,
    LEG_HINGE_Z,
    NOSE_SPLIT_Z,
    SHOULDER_R,
    SM_SEP_TRAVEL,
    SOLAR_FOLD_GAP,
    SOLAR_FOLD_Z_OFFSET,
    SOLAR_PANEL_LEN,
    SOLAR_PANEL_THK,
    SOLAR_ROOT_X,
    SOLAR_ROOT_Z,
    oml_radius,
)
from heat_shield import build_heat_shield, heat_shield
from pressure_hull import build_pressure_hull, pressure_hull
from nose_assembly import NOSE_HINGE_Y, NOSE_HINGE_Z, nose_cone, nose_cupola
from crew_hatch import crew_hatch
from cabin_interior import cabin_interior
from landing_legs import landing_leg
from service_module import build_service_module, hga_antenna, service_module
from solar_arrays import solar_inner_panel, solar_outer_panel


@model
def vesper1_spacecraft():
    """Full articulated Vesper-1 spacecraft with mission states and sequences."""
    # Fixed root link: Crew Module core (heat shield + hull + cupola + cabin interior)
    cm_core = bd.Compound(
        children=[
            heat_shield().shape,
            pressure_hull().shape,
            nose_cupola().shape,
            cabin_interior().shape,
        ],
        label="crew_module_core",
    )

    # 1. Hinged Aerodynamic Nose Cone (+Y shoulder hinge, opens 110 deg)
    nc = nose_cone().shape
    nc_axis = bd.Axis((0.0, NOSE_HINGE_Y, NOSE_HINGE_Z), (-1.0, 0.0, 0.0))
    j_nose = bd.RevoluteJoint("nose_cone_hinge", cm_core, axis=nc_axis, angular_range=(0.0, 115.0))
    bd.RigidJoint("nose_cone_hinge", nc, j_nose.location)
    j_nose.connect_to(nc.joints["nose_cone_hinge"], angle=0.0)

    # 2. Starboard (+X) Crew Entry Hatch (slanted +Y edge hinge, opens 95 deg outward)
    hatch = crew_hatch().shape
    zh_mid = 1275.0
    rh_mid = oml_radius(zh_mid) + HATCH_HINGE_R_OFFSET
    hatch_axis = bd.Axis((rh_mid, HATCH_HINGE_Y, zh_mid), (-CONE_SIN, 0.0, CONE_COS))
    j_hatch = bd.RevoluteJoint("crew_hatch_hinge", cm_core, axis=hatch_axis, angular_range=(0.0, 100.0))
    bd.RigidJoint("crew_hatch_hinge", hatch, j_hatch.location)
    j_hatch.connect_to(hatch.joints["crew_hatch_hinge"], angle=0.0)

    # 3. Four Deployable Landing Legs (0, 90, 180, 270 deg; coupled via landing_legs)
    leg_proto = landing_leg().shape
    legs = []
    for idx, ang in enumerate(LEG_ANGLES_DEG, start=1):
        rad = math.radians(ang)
        leg_i = bd.Rot(0, 0, ang) * leg_proto
        leg_i.label = f"landing_leg_{idx}"
        # Hinge point rotated to azimuth ang; axis tangent (+Y rotated by ang = (-sin, cos, 0))
        hx = LEG_HINGE_R * math.cos(rad)
        hy = LEG_HINGE_R * math.sin(rad)
        ax_dir = (-math.sin(rad), math.cos(rad), 0.0)
        j_name = f"leg_{idx}"
        j_leg = bd.RevoluteJoint(
            j_name,
            cm_core,
            axis=bd.Axis((hx, hy, LEG_HINGE_Z), ax_dir),
            angular_range=(0.0, LEG_DEPLOY_DEG + 3.0),
        )
        bd.RigidJoint(j_name, leg_i, j_leg.location)
        j_leg.connect_to(leg_i.joints[j_name], angle=0.0)
        legs.append(leg_i)

    # 4. Separable Service Module Core (LinearJoint along -Z for reentry separation!)
    sm_core = service_module().shape
    sep_axis = bd.Axis((0.0, 0.0, 0.0), (0.0, 0.0, -1.0))
    j_sep = bd.LinearJoint("sm_separation", cm_core, axis=sep_axis, linear_range=(0.0, SM_SEP_TRAVEL))
    bd.RigidJoint("sm_separation", sm_core, bd.Location(sep_axis.position))
    j_sep.connect_to(sm_core.joints["sm_separation"], position=0.0)

    # 5. Deployable Ka-Band High-Gain Dish Antenna (mounted on SM +Y flank)
    hga = hga_antenna().shape
    hga_axis = bd.Axis((0.0, HGA_HINGE_Y, HGA_HINGE_Z), (1.0, 0.0, 0.0))
    j_hga = bd.RevoluteJoint("hga_deploy", sm_core, axis=hga_axis, angular_range=(0.0, 85.0))
    bd.RigidJoint("hga_deploy", hga, j_hga.location)
    j_hga.connect_to(hga.joints["hga_deploy"], angle=0.0)

    # 6. Deployable 2-Panel Accordion Solar Wings (Starboard +X and Port -X, mounted on SM)
    inner_proto = solar_inner_panel().shape
    outer_proto = solar_outer_panel().shape
    z_fold = SOLAR_ROOT_Z - 64.0 - SOLAR_PANEL_LEN - SOLAR_FOLD_Z_OFFSET
    x_fold = SOLAR_ROOT_X + SOLAR_PANEL_THK * 0.5 + SOLAR_FOLD_GAP * 0.5

    # Starboard (+X) wing
    stbd_inner = bd.Location() * inner_proto
    stbd_inner.label = "solar_inner_stbd"
    j_sr_stbd = bd.RevoluteJoint(
        "solar_root_stbd",
        sm_core,
        axis=bd.Axis((SOLAR_ROOT_X, 0.0, SOLAR_ROOT_Z), (0.0, -1.0, 0.0)),
        angular_range=(0.0, 95.0),
    )
    bd.RigidJoint("solar_root_stbd", stbd_inner, j_sr_stbd.location)
    j_sr_stbd.connect_to(stbd_inner.joints["solar_root_stbd"], angle=0.0)

    stbd_outer = bd.Location() * outer_proto
    stbd_outer.label = "solar_outer_stbd"
    j_sf_stbd = bd.RevoluteJoint(
        "solar_fold_stbd",
        stbd_inner,
        axis=bd.Axis((x_fold, 0.0, z_fold), (0.0, 1.0, 0.0)),
        angular_range=(0.0, 182.0),
    )
    bd.RigidJoint("solar_fold_stbd", stbd_outer, j_sf_stbd.location)
    j_sf_stbd.connect_to(stbd_outer.joints["solar_fold_stbd"], angle=0.0)

    # Port (-X) wing (rotated 180 deg around Z)
    port_inner = bd.Rot(0, 0, 180.0) * inner_proto
    port_inner.label = "solar_inner_port"
    j_sr_port = bd.RevoluteJoint(
        "solar_root_port",
        sm_core,
        axis=bd.Axis((-SOLAR_ROOT_X, 0.0, SOLAR_ROOT_Z), (0.0, 1.0, 0.0)),
        angular_range=(0.0, 95.0),
    )
    bd.RigidJoint("solar_root_port", port_inner, j_sr_port.location)
    j_sr_port.connect_to(port_inner.joints["solar_root_port"], angle=0.0)

    port_outer = bd.Rot(0, 0, 180.0) * outer_proto
    port_outer.label = "solar_outer_port"
    j_sf_port = bd.RevoluteJoint(
        "solar_fold_port",
        port_inner,
        axis=bd.Axis((-x_fold, 0.0, z_fold), (0.0, -1.0, 0.0)),
        angular_range=(0.0, 182.0),
    )
    bd.RigidJoint("solar_fold_port", port_outer, j_sf_port.location)
    j_sf_port.connect_to(port_outer.joints["solar_fold_port"], angle=0.0)

    # Compose top-level spacecraft assembly
    assy = bd.Compound(
        children=[
            cm_core,
            nc,
            hatch,
            *legs,
            sm_core,
            hga,
            stbd_inner,
            stbd_outer,
            port_inner,
            port_outer,
        ],
        label="vesper1_spacecraft",
    )

    # Couplings: synchronize all 4 landing legs and both accordion solar wings
    gear_pair(assy, "landing_legs", leg_1=1.0, leg_2=1.0, leg_3=1.0, leg_4=1.0)
    gear_pair(
        assy,
        "solar_wings_deploy",
        solar_root_stbd=90.0,
        solar_root_port=90.0,
        solar_fold_stbd=180.0,
        solar_fold_port=180.0,
    )

    # Named Mission Mechanism States
    mechanism_state(assy, "launch_pad")
    mechanism_state(assy, "boarding", crew_hatch_hinge=95.0)
    mechanism_state(
        assy,
        "orbit_cruise",
        nose_cone_hinge=110.0,
        solar_wings_deploy=1.0,
        hga_deploy=75.0,
    )
    mechanism_state(assy, "reentry", sm_separation=SM_SEP_TRAVEL)
    mechanism_state(
        assy,
        "touchdown",
        sm_separation=SM_SEP_TRAVEL,
        landing_legs=LEG_DEPLOY_DEG,
    )

    # Full End-to-End Orbital Mission Sequence (playable live in CAD Viewer!)
    configuration_sequence(
        assy,
        "mission_profile",
        [
            (0.0, "launch_pad"),
            (2.0, "boarding"),
            (4.0, "launch_pad"),
            (7.0, "orbit_cruise"),
            (9.5, "orbit_cruise"),
            (12.0, "reentry"),
            (14.0, "touchdown"),
            (16.0, "touchdown"),
        ],
    )

    return assy


@model
def vesper1_orbit():
    """Vesper-1 posed in LEO orbit_cruise (cupola open, 7.39 m solar wings & HGA deployed)."""
    return posed(vesper1_spacecraft(), "orbit_cruise")


@model
def vesper1_cutaway():
    """110 deg quarter-cutaway inspection model exposing cabin interior and SM propellant core."""
    hs_cut = build_heat_shield(cutaway=True)
    hull_cut = build_pressure_hull(cutaway=True)
    cupola = nose_cupola().shape
    interior = cabin_interior().shape
    sm_cut = build_service_module(cutaway=True)

    # Pose nose cone open 110 deg on cutaway so cupola shines unobstructed!
    piv = bd.Pos(0.0, NOSE_HINGE_Y, NOSE_HINGE_Z)
    nc_open = piv * bd.Rot(-110.0, 0, 0) * piv.inverse() * nose_cone().shape
    nc_open.label = "nose_cone_open"

    # Place port & dorsal/ventral stowed landing legs (omit +X leg on cutaway opening)
    leg_proto = landing_leg().shape
    legs_cut = []
    for idx, ang in ((2, 90.0), (3, 180.0)):
        lg = bd.Rot(0, 0, ang) * leg_proto
        lg.label = f"landing_leg_{idx}"
        legs_cut.append(lg)

    # Deploy port (-X) solar wing horizontally out of the way so cutaway interior is clear!
    p_in_piv = bd.Pos(-SOLAR_ROOT_X, 0.0, SOLAR_ROOT_Z)
    port_in_dep = p_in_piv * bd.Rot(0, 90.0, 0) * p_in_piv.inverse() * (bd.Rot(0, 0, 180.0) * solar_inner_panel().shape)
    port_in_dep.label = "solar_inner_port_deployed"

    z_fold = SOLAR_ROOT_Z - 64.0 - SOLAR_PANEL_LEN - SOLAR_FOLD_Z_OFFSET
    x_fold = SOLAR_ROOT_X + SOLAR_PANEL_THK * 0.5 + SOLAR_FOLD_GAP * 0.5
    p_fold_piv = bd.Pos(-x_fold, 0.0, z_fold)
    port_out_raw = bd.Rot(0, 0, 180.0) * solar_outer_panel().shape
    port_out_unfold = p_fold_piv * bd.Rot(0, -180.0, 0) * p_fold_piv.inverse() * port_out_raw
    port_out_dep = p_in_piv * bd.Rot(0, 90.0, 0) * p_in_piv.inverse() * port_out_unfold
    port_out_dep.label = "solar_outer_port_deployed"

    # Deploy Ka-band HGA on +Y
    hga_piv = bd.Pos(0.0, HGA_HINGE_Y, HGA_HINGE_Z)
    hga_dep = hga_piv * bd.Rot(75.0, 0, 0) * hga_piv.inverse() * hga_antenna().shape
    hga_dep.label = "hga_antenna_deployed"

    return bd.Compound(
        children=[
            hs_cut,
            hull_cut,
            cupola,
            nc_open,
            interior,
            *legs_cut,
            sm_cut,
            hga_dep,
            port_in_dep,
            port_out_dep,
        ],
        label="vesper1_cutaway",
    )


if __name__ == "__main__":
    vesper1_spacecraft()
    vesper1_orbit()
    vesper1_cutaway()
