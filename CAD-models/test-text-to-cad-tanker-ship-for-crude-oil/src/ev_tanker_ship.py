"""M/T VOLTAIRE — Battery-Electric Crude Oil Tanker Ship (1:100 scale, 160 m LOA x 28 m Beam).

Root assembly combining:
  - MARPOL double-hull with bulbous bow, forecastle, bilge keels, and 10 segregated crude oil cargo tanks
  - Zero-emission EV powertrain: below-deck structural battery vault, HV propulsion inverter room,
    12 on-deck swappable 20-ft marine battery containers behind an explosion-proof cofferdam firewall,
    twin Megawatt Shore-Charging (MCS) kiosks, twin electric bow thrusters, and twin articulated Azipods
  - Crude oil cargo transfer system: 4 main crude pipelines, vapor recovery & fire foam mains,
    10 electric deepwell cargo pumps, P/V vent risers, midships manifolds with drip trays,
    elevated catwalk, inert gas vent mast, and twin articulated hose-handling cranes
  - Modern aerodynamic aft superstructure: 4-tier accommodation, cantilevered full-beam bridge wings,
    zero-exhaust EV thermal-cooling fin tower, solar PV roof array, articulated X-band radar,
    and stern SOLAS free-fall lifeboat
  - Complete deck fittings, mooring winches, windlasses, wave breakwater, fire foam monitors, and railings
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

from cargo_system import cargo_system_static, crane_boom, crane_pedestal, crane_turret
from deck_fittings import deck_fittings
from ev_powertrain import azipod_pod, azipod_propeller, ev_powertrain_static
from hull import hull
from spec import (
    AZIPOD_PROP_X_OFF,
    X_AZIPOD,
    X_CRANE_PED,
    Y_AZIPOD,
    Y_CRANE_PED,
    Z_AZIPOD_POD_CTR,
    Z_CRANE_BOOM_PIVOT,
    Z_CRANE_SLEW,
)
from superstructure import radar_scanner, superstructure_static


@model
def ev_tanker_ship():
    """Complete articulated EV Crude Oil Tanker Ship assembly."""
    # Fixed ship sub-assemblies
    hull_asm = hull().shape
    ev_static = ev_powertrain_static().shape
    cargo_static = cargo_system_static().shape
    super_static = superstructure_static().shape
    fittings_asm = deck_fittings().shape

    # Reusable articulated mechanism prototypes
    pod_proto = azipod_pod().shape
    prop_proto = azipod_propeller().shape
    ped_proto = crane_pedestal().shape
    tur_proto = crane_turret().shape
    boom_proto = crane_boom().shape
    radar_part = radar_scanner().shape

    # ------------------------------------------------------------------
    # 1. Twin Articulated Electric Azipod Thrusters (360-deg azimuth + prop spin)
    # ------------------------------------------------------------------
    azipod_children = []
    for side, sname in ((1, "port"), (-1, "stbd")):
        py = side * Y_AZIPOD
        loc = bd.Pos(X_AZIPOD, py, 0.0)
        pod = loc * pod_proto
        pod.label = f"azipod_pod_{sname}"
        prop = loc * prop_proto
        prop.label = f"azipod_prop_{sname}"

        steer_name = f"azipod_{sname}_steer"
        j_steer = bd.RevoluteJoint(
            steer_name,
            hull_asm,
            axis=bd.Axis((X_AZIPOD, py, Z_AZIPOD_POD_CTR), (0, 0, 1)),
            angular_range=(-180, 180),
        )
        bd.RigidJoint(steer_name, pod, j_steer.location)
        j_steer.connect_to(pod.joints[steer_name], angle=0)

        spin_name = f"prop_{sname}_spin"
        j_spin = bd.RevoluteJoint(
            spin_name,
            pod,
            axis=bd.Axis((X_AZIPOD + AZIPOD_PROP_X_OFF, py, Z_AZIPOD_POD_CTR), (1, 0, 0)),
            angular_range=(-360, 360),
        )
        bd.RigidJoint(spin_name, prop, j_spin.location)
        j_spin.connect_to(prop.joints[spin_name], angle=0)

        azipod_children.extend([pod, prop])

    # ------------------------------------------------------------------
    # 2. Twin Articulated Midships Hose-Handling Cranes (Slew + Luff)
    # ------------------------------------------------------------------
    crane_children = []
    for side, sname in ((1, "port"), (-1, "stbd")):
        cy = side * Y_CRANE_PED
        loc = bd.Pos(X_CRANE_PED, cy, 0.0)
        ped = loc * ped_proto
        ped.label = f"crane_pedestal_{sname}"
        tur = loc * tur_proto
        tur.label = f"crane_turret_{sname}"
        boom = loc * boom_proto
        boom.label = f"crane_boom_{sname}"

        slew_name = f"crane_{sname}_slew"
        j_slew = bd.RevoluteJoint(
            slew_name,
            ped,
            axis=bd.Axis((X_CRANE_PED, cy, Z_CRANE_SLEW), (0, 0, 1)),
            angular_range=(-150, 150),
        )
        bd.RigidJoint(slew_name, tur, j_slew.location)
        j_slew.connect_to(tur.joints[slew_name], angle=0)

        luff_name = f"crane_{sname}_luff"
        j_luff = bd.RevoluteJoint(
            luff_name,
            tur,
            axis=bd.Axis((X_CRANE_PED - 9.5, cy, Z_CRANE_BOOM_PIVOT), (0, 1, 0)),
            angular_range=(0, 62),
        )
        bd.RigidJoint(luff_name, boom, j_luff.location)
        j_luff.connect_to(boom.joints[luff_name], angle=0)

        crane_children.extend([ped, tur, boom])

    # ------------------------------------------------------------------
    # 3. Articulated X-Band Marine Radar Scanner on Bridge Mast
    # ------------------------------------------------------------------
    j_radar = bd.RevoluteJoint(
        "radar_spin",
        super_static,
        axis=bd.Axis((-566.0, 0.0, 342.5), (0, 0, 1)),
        angular_range=(-360, 360),
    )
    bd.RigidJoint("radar_spin", radar_part, j_radar.location)
    j_radar.connect_to(radar_part.joints["radar_spin"], angle=0)

    # Assemble root vessel compound (all joints connected prior to Compound creation)
    vessel = bd.Compound(
        children=[
            hull_asm,
            ev_static,
            cargo_static,
            super_static,
            fittings_asm,
            *azipod_children,
            *crane_children,
            radar_part,
        ],
        label="ev_tanker_ship",
    )

    # Verify principal naval dimensions (1:100 scale: 1600 mm LOA x ~285 mm Beam across bridge wings)
    bb = vessel.bounding_box()
    assert abs((bb.max.X - bb.min.X) - 1600.0) < 3.0, f"Unexpected vessel LOA: {bb.size.X}"
    assert 280.0 <= bb.size.Y <= 290.0, f"Unexpected vessel beam: {bb.size.Y}"
    assert 350.0 <= bb.size.Z <= 368.0, f"Unexpected vessel height: {bb.size.Z}"

    # Named operational mechanism states
    mechanism_state(
        vessel,
        "underway",
        azipod_port_steer=0,
        azipod_stbd_steer=0,
        prop_port_spin=0,
        prop_stbd_spin=0,
        crane_port_slew=0,
        crane_port_luff=0,
        crane_stbd_slew=0,
        crane_stbd_luff=0,
        radar_spin=0,
    )
    mechanism_state(
        vessel,
        "port_berthing",
        azipod_port_steer=-65,
        azipod_stbd_steer=-65,
        prop_port_spin=120,
        prop_stbd_spin=-120,
        radar_spin=90,
    )
    mechanism_state(
        vessel,
        "cargo_transfer_port",
        crane_port_slew=-110,
        crane_port_luff=36,
        crane_stbd_slew=0,
        crane_stbd_luff=0,
        radar_spin=180,
    )
    mechanism_state(
        vessel,
        "cargo_transfer_stbd",
        crane_port_slew=0,
        crane_port_luff=0,
        crane_stbd_slew=110,
        crane_stbd_luff=36,
        radar_spin=270,
    )
    mechanism_state(
        vessel,
        "dual_manifold_ops",
        azipod_port_steer=35,
        azipod_stbd_steer=-35,
        crane_port_slew=-105,
        crane_port_luff=34,
        crane_stbd_slew=105,
        crane_stbd_luff=34,
        radar_spin=45,
    )

    # Operational showcase sequence (underway -> berthing -> port & stbd crude transfer -> underway)
    configuration_sequence(
        vessel,
        "voyage_and_transfer",
        [
            (0.0, "underway"),
            (2.5, "port_berthing"),
            (5.5, "cargo_transfer_port"),
            (8.0, "cargo_transfer_stbd"),
            (10.0, "underway"),
        ],
    )
    return vessel


if __name__ == "__main__":
    ev_tanker_ship()
