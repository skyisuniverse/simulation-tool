"""E-RoRo 140 — All-Electric Roll-on/Roll-off (Ro-Ro) Vehicle Carrier root assembly.

Composes all six naval subsystems into one articulated, zero-emission vessel:
  - hull.py            : Hydrodynamic bulbous-bow hull, hollow 4-deck Ro-Ro garage, internal ramps
  - ev_powertrain.py   : Twin 6.5 MW steerable electric Azipods, twin bow thrusters, 48 MWh LFP
                         battery vaults, HV DC busbars, 12 MW MCS shore-charging bay, solar PV deck
  - roro_ramps.py      : 2-stage articulated stern axial ramp (main leaf + 6-finger flap),
                         stern hoisting kingposts/winches, starboard midship side ramp
  - cargo_vehicles.py  : EV semi-trucks & EV passenger cars parked across Decks 2-4 + boarding EV
  - superstructure.py  : Forward panoramic bridge with 30.4 m overhanging wings, radar mast, aft EV pods
  - deck_fittings.py   : Twin enclosed SOLAS orange lifeboats, anchors, windlasses, helideck, bulwarks

Tunable parameters (adjust in CAD viewer or edit here and run `cad run src/ev_roro_ship.py`):
  - stern_ramp_angle    : Main stern ramp deployment angle (0 deg stowed -> 98 deg loading)
  - stern_tip_angle     : Articulated 6-finger loading flap angle (-18 to +20 deg)
  - side_ramp_angle     : Starboard midship side ramp deployment angle (0 deg stowed -> 98 deg loading)
  - azipod_steer_angle  : Twin electric Azipod rudder/azimuth steering angle (-180 to +180 deg)
  - boarding_ev_advance : Boarding EV car travel forward along Main Deck 2 (0 to 30000 mm)
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state, posed

import spec as S
from cargo_vehicles import cargo_deck_vehicles, ev_car_unit
from deck_fittings import deck_fittings
from ev_powertrain import AZIPOD_MOUNT_Z, azipod_unit, powertrain_static
from hull import hull
from roro_ramps import ramp_gantry_static, side_ramp_leaf, stern_ramp_main, stern_ramp_tip
from superstructure import superstructure

M = S.M

# Live user-tunable mechanism pose parameters (default as-built = dramatic loading pose!)
STERN_RAMP_ANGLE = model.param("stern_ramp_angle", 98.0, min=0.0, max=104.0, step=1.0, unit="deg")
STERN_TIP_ANGLE = model.param("stern_tip_angle", -5.0, min=-18.0, max=20.0, step=1.0, unit="deg")
SIDE_RAMP_ANGLE = model.param("side_ramp_angle", 98.0, min=0.0, max=102.0, step=1.0, unit="deg")
AZIPOD_STEER_ANGLE = model.param("azipod_steer_angle", 0.0, min=-180.0, max=180.0, step=5.0, unit="deg")
BOARDING_EV_ADVANCE = model.param("boarding_ev_advance", 0.0, min=0.0, max=30000.0, step=500.0, unit="mm")


@model
def ev_roro_ship():
    """Complete articulated E-RoRo 140 All-Electric Roll-on/Roll-off Ship."""
    # 1. Ground structural ship group (fixed hull + static subsystems)
    hull_shape = hull().shape
    gantry_shape = ramp_gantry_static().shape
    pwr_static_shape = powertrain_static().shape
    bridge_shape = superstructure().shape
    fittings_shape = deck_fittings().shape
    fleet_shape = cargo_deck_vehicles().shape

    ship_ground = bd.Compound(
        children=[
            hull_shape,
            gantry_shape,
            pwr_static_shape,
            bridge_shape,
            fittings_shape,
            fleet_shape,
        ],
        label="ship_structure",
    )

    # 2. Articulated Ro-Ro Access Ramps (built at stowed 0 deg, wired to ship_ground)
    ramp_main = stern_ramp_main().shape
    ramp_tip = stern_ramp_tip().shape
    ramp_side = side_ramp_leaf().shape

    j_stern = bd.RevoluteJoint(
        "stern_ramp",
        ship_ground,
        axis=bd.Axis((S.STERN_RAMP_HINGE_X, 0.0, S.STERN_RAMP_HINGE_Z), (0, -1, 0)),
        angular_range=(0, 104),
    )
    bd.RigidJoint("stern_ramp", ramp_main, j_stern.location)
    j_stern.connect_to(ramp_main.joints["stern_ramp"], angle=0)

    j_tip = bd.RevoluteJoint(
        "stern_ramp_tip",
        ramp_main,
        axis=bd.Axis((S.STERN_RAMP_HINGE_X, 0.0, S.STERN_RAMP_HINGE_Z + S.STERN_RAMP_LEN), (0, -1, 0)),
        angular_range=(-18, 20),
    )
    bd.RigidJoint("stern_ramp_tip", ramp_tip, j_tip.location)
    j_tip.connect_to(ramp_tip.joints["stern_ramp_tip"], angle=0)

    j_side = bd.RevoluteJoint(
        "side_ramp",
        ship_ground,
        axis=bd.Axis((S.SIDE_RAMP_X, S.SIDE_RAMP_HINGE_Y, S.SIDE_RAMP_HINGE_Z), (1, 0, 0)),
        angular_range=(0, 102),
    )
    bd.RigidJoint("side_ramp", ramp_side, j_side.location)
    j_side.connect_to(ramp_side.joints["side_ramp"], angle=0)

    # 3. Twin Steerable Electric Azipod Thrusters (vertical steering axis at Z = AZIPOD_MOUNT_Z)
    pod_proto = azipod_unit().shape
    pod_port = bd.Pos(S.AZIPOD_X, S.AZIPOD_Y, AZIPOD_MOUNT_Z) * pod_proto
    pod_stbd = bd.Pos(S.AZIPOD_X, -S.AZIPOD_Y, AZIPOD_MOUNT_Z) * pod_proto
    pod_port.label = "azipod_port"
    pod_stbd.label = "azipod_stbd"

    j_pod_port = bd.RevoluteJoint(
        "azipod_port",
        ship_ground,
        axis=bd.Axis((S.AZIPOD_X, S.AZIPOD_Y, AZIPOD_MOUNT_Z), (0, 0, 1)),
        angular_range=(-180, 180),
    )
    bd.RigidJoint("azipod_port", pod_port, j_pod_port.location)
    j_pod_port.connect_to(pod_port.joints["azipod_port"], angle=0)

    j_pod_stbd = bd.RevoluteJoint(
        "azipod_stbd",
        ship_ground,
        axis=bd.Axis((S.AZIPOD_X, -S.AZIPOD_Y, AZIPOD_MOUNT_Z), (0, 0, 1)),
        angular_range=(-180, 180),
    )
    bd.RigidJoint("azipod_stbd", pod_stbd, j_pod_stbd.location)
    j_pod_stbd.connect_to(pod_stbd.joints["azipod_stbd"], angle=0)

    # 4. Boarding EV Passenger Car on Main Vehicle Deck 2 (rolls from stern portal forward into lane)
    ev_start_pt = (-62.5 * M, 2.8 * M, S.DECK2_Z)
    boarding_car = bd.Pos(*ev_start_pt) * ev_car_unit().shape
    boarding_car.label = "boarding_ev_car"

    j_boarding = bd.LinearJoint(
        "boarding_ev",
        ship_ground,
        axis=bd.Axis(ev_start_pt, (1, 0, 0)),
        linear_range=(0.0, 30.0 * M),
    )
    # Slide RigidJoint uses exact position with NO rotation (per build123d LinearJoint rules)
    bd.RigidJoint("boarding_ev", boarding_car, bd.Location(ev_start_pt))
    j_boarding.connect_to(boarding_car.joints["boarding_ev"], position=0.0)

    # 5. Compose root assembly and attach mechanism states + full Ro-Ro loading motion sequence
    ship = bd.Compound(
        children=[
            ship_ground,
            ramp_main,
            ramp_tip,
            ramp_side,
            pod_port,
            pod_stbd,
            boarding_car,
        ],
        label="ev_roro_ship",
    )

    mechanism_state(
        ship,
        "stowed",
        stern_ramp=0,
        stern_ramp_tip=0,
        side_ramp=0,
        azipod_port=0,
        azipod_stbd=0,
        boarding_ev=28.0 * M,
    )
    mechanism_state(
        ship,
        "loading",
        stern_ramp=98,
        stern_ramp_tip=-5,
        side_ramp=98,
        azipod_port=0,
        azipod_stbd=0,
        boarding_ev=0.0,
    )
    mechanism_state(
        ship,
        "boarding_inside",
        stern_ramp=98,
        stern_ramp_tip=-5,
        side_ramp=98,
        azipod_port=0,
        azipod_stbd=0,
        boarding_ev=28.0 * M,
    )
    mechanism_state(
        ship,
        "harbor_crab",
        stern_ramp=0,
        stern_ramp_tip=0,
        side_ramp=0,
        azipod_port=45,
        azipod_stbd=45,
        boarding_ev=28.0 * M,
    )
    mechanism_state(
        ship,
        "port_turn",
        stern_ramp=0,
        stern_ramp_tip=0,
        side_ramp=0,
        azipod_port=28,
        azipod_stbd=28,
        boarding_ev=28.0 * M,
    )

    configuration_sequence(
        ship,
        "roro_loading_cycle",
        [
            (0.0, "stowed"),
            (2.5, "boarding_inside"),
            (5.5, "loading"),
            (7.0, "loading"),
            (10.0, "boarding_inside"),
            (12.5, "stowed"),
            (14.5, "harbor_crab"),
            (16.5, "stowed"),
        ],
    )

    # Pose as-built state to live parameter values (default: dramatic deployed Ro-Ro loading pose!)
    return posed(
        ship,
        {
            "stern_ramp": STERN_RAMP_ANGLE,
            "stern_ramp_tip": STERN_TIP_ANGLE,
            "side_ramp": SIDE_RAMP_ANGLE,
            "azipod_port": AZIPOD_STEER_ANGLE,
            "azipod_stbd": AZIPOD_STEER_ANGLE,
            "boarding_ev": BOARDING_EV_ADVANCE,
        },
    )


if __name__ == "__main__":
    ev_roro_ship()
