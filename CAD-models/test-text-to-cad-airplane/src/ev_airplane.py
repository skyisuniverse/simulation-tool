"""Aether EV-4 — 4-Seat All-Electric Composite Touring Aircraft (Root Assembly).

Composes all aerodynamic, interior, structural EV battery, twin axial-flux
propulsion, and retractable tricycle landing gear subsystems with articulated
kinematic joints, coupled flight controls, named flight/ground poses, and a
takeoff-to-cruise configuration sequence.
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, gear_pair, mechanism_state

import battery
import canopy
import empennage
import fuselage
import interior
import landing_gear
import propulsion
import spec
import wing


def _attach_revolute(parent, child, name: str, origin, direction, angular_range, angle: float = 0.0):
    """Connect child to parent via a RevoluteJoint at (origin, direction) keeping child where built."""
    joint = bd.RevoluteJoint(name, parent, axis=bd.Axis(origin, direction), angular_range=angular_range)
    bd.RigidJoint(name, child, joint.location)
    joint.connect_to(child.joints[name], angle=angle)
    return joint


@model
def ev_airplane():
    # Static airframe ground link (fuselage, panoramic canopy, 4-seat cabin, EV battery pack,
    # fixed wing structure, T-tail fixed structure, and twin electric motor nacelles)
    airframe = bd.Compound(
        children=[
            fuselage.fuselage().shape,
            canopy.canopy().shape,
            interior.interior().shape,
            battery.battery_pack().shape,
            wing.wing_structure().shape,
            empennage.empennage_structure().shape,
            propulsion.nacelles().shape,
        ],
        label="airframe",
    )

    # Articulated moving sub-assemblies
    p_prop = propulsion.propeller_port().shape
    s_prop = propulsion.propeller_stbd().shape

    p_flap = wing.flap_port().shape
    s_flap = wing.flap_stbd().shape
    p_ail = wing.aileron_port().shape
    s_ail = wing.aileron_stbd().shape

    rud = empennage.rudder().shape
    elev = empennage.elevator().shape

    n_gear = landing_gear.nose_gear().shape
    mp_gear = landing_gear.main_gear_port().shape
    ms_gear = landing_gear.main_gear_stbd().shape

    # 1. Counter-rotating 5-blade electric propellers
    _attach_revolute(
        airframe, p_prop, "prop_port",
        (spec.PROP_HUB_X, spec.NACELLE_Y, spec.NACELLE_Z), (1.0, 0.0, 0.0),
        angular_range=(-3600.0, 3600.0),
    )
    _attach_revolute(
        airframe, s_prop, "prop_stbd",
        (spec.PROP_HUB_X, -spec.NACELLE_Y, spec.NACELLE_Z), (1.0, 0.0, 0.0),
        angular_range=(-3600.0, 3600.0),
    )

    # 2. Wing control surfaces (flaps & differential ailerons)
    wing_axes = wing.control_surface_hinge_axes()
    _attach_revolute(airframe, p_flap, "flap_port", *wing_axes["flap_port"], angular_range=(0.0, 35.0))
    _attach_revolute(airframe, s_flap, "flap_stbd", *wing_axes["flap_stbd"], angular_range=(0.0, 35.0))
    _attach_revolute(airframe, p_ail, "aileron_port", *wing_axes["aileron_port"], angular_range=(-20.0, 20.0))
    _attach_revolute(airframe, s_ail, "aileron_stbd", *wing_axes["aileron_stbd"], angular_range=(-20.0, 20.0))

    # 3. T-tail control surfaces (rudder & elevator)
    tail_axes = empennage.tail_hinge_axes()
    _attach_revolute(airframe, rud, "rudder", *tail_axes["rudder"], angular_range=(-25.0, 25.0))
    _attach_revolute(airframe, elev, "elevator", *tail_axes["elevator"], angular_range=(-20.0, 22.0))

    # 4. Retractable tricycle landing gear
    gear_axes = landing_gear.landing_gear_hinge_axes()
    _attach_revolute(airframe, n_gear, "nose_gear", *gear_axes["nose_gear"], angular_range=(0.0, 88.0))
    _attach_revolute(airframe, mp_gear, "main_gear_port", *gear_axes["main_gear_port"], angular_range=(-83.0, 0.0))
    _attach_revolute(airframe, ms_gear, "main_gear_stbd", *gear_axes["main_gear_stbd"], angular_range=(0.0, 83.0))

    aircraft = bd.Compound(
        children=[
            airframe,
            p_prop, s_prop,
            p_flap, s_flap, p_ail, s_ail,
            rud, elev,
            n_gear, mp_gear, ms_gear,
        ],
        label="ev_airplane",
    )

    # Couplings for natural viewer controls
    gear_pair(aircraft, "propellers", prop_port=1.0, prop_stbd=-1.0)
    gear_pair(aircraft, "flaps", flap_port=1.0, flap_stbd=1.0)
    gear_pair(aircraft, "roll", aileron_port=1.0, aileron_stbd=-1.0)
    gear_pair(aircraft, "gear_retract", nose_gear=88.0, main_gear_port=-83.0, main_gear_stbd=83.0)

    # Named flight & ground mechanism states
    mechanism_state(aircraft, "parked")
    mechanism_state(aircraft, "takeoff", gear_retract=0.0, flaps=18.0, elevator=-10.0, propellers=36.0)
    mechanism_state(aircraft, "cruise", gear_retract=1.0, flaps=0.0, roll=0.0, elevator=0.0, rudder=0.0, propellers=180.0)
    mechanism_state(aircraft, "bank_right", gear_retract=1.0, flaps=0.0, roll=16.0, rudder=-10.0, elevator=-4.0, propellers=270.0)
    mechanism_state(aircraft, "landing", gear_retract=0.0, flaps=30.0, elevator=-12.0, propellers=90.0)

    # Smooth animated takeoff -> gear retraction -> cruise -> bank sequence
    configuration_sequence(
        aircraft,
        "takeoff_climb",
        [
            (0.0, {"gear_retract": 0.0, "flaps": 18.0, "elevator": -10.0, "roll": 0.0, "rudder": 0.0, "propellers": 0.0}),
            (2.2, {"gear_retract": 1.0, "flaps": 8.0,  "elevator": -4.0,  "roll": 0.0, "rudder": 0.0, "propellers": 360.0}),
            (3.6, {"gear_retract": 1.0, "flaps": 0.0,  "elevator": 0.0,   "roll": 16.0, "rudder": -10.0, "propellers": 600.0}),
            (5.5, {"gear_retract": 1.0, "flaps": 0.0,  "elevator": 0.0,   "roll": 0.0, "rudder": 0.0, "propellers": 900.0}),
        ],
    )

    return aircraft


if __name__ == "__main__":
    ev_airplane()
