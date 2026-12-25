"""Aurelia-1 Rotating Orbital Space Habitat — Root Assembly & Cutaway.

Models:
- space_habitat: Complete articulated 12-crew artificial-gravity orbital space station
  (31.7 m centrifuge ring diameter, 54.4 m solar wingspan, 34.4 m radiator span).
- space_habitat_cutaway: Full station with architectural cutaway of the centrifuge ring
  revealing all four human-scale interior quadrants (Crew Quarters, Hydroponic Greenhouse
  & Wardroom, Gym & Medical Bay, Operations Bridge & Science Lab).

Kinematics:
- ring_spin (RevoluteJoint about Z): Continuous 360-deg artificial-gravity centrifuge spin
- solar_stbd_alpha / solar_port_alpha (RevoluteJoints about X): 360-deg sun-tracking SARJ gimbals
- Mechanism states: nominal, flat_stowed, spin_90, sun_track_60, edge_on_90
- Configuration sequence: orbital_ops (12 s constant-RPM centrifuge spin + solar tracking)
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

from central_spine import central_spine
from centrifuge_ring import centrifuge_ring, centrifuge_ring_cutaway
from interior import habitat_interior
from power_thermal import radiator_assembly, solar_truss_core, solar_wing_port, solar_wing_stbd
import spec
from spokes_and_hub import spokes_and_hub

SOLAR_TILT_DEG = model.param("solar_tilt_deg", 25.0, min=-180.0, max=180.0, step=5.0, unit="deg")
RING_PHASE_DEG = model.param("ring_phase_deg", 0.0, min=-180.0, max=180.0, step=15.0, unit="deg")


def _assemble_habitat(cutaway: bool):
    """Assemble the complete station with articulated centrifuge and solar array gimbals."""
    # Stationary inertial core (zero-G spine + fixed solar truss stubs + orthogonal radiators)
    spine = central_spine().shape
    truss_core = solar_truss_core().shape
    radiators = radiator_assembly().shape
    station_core = bd.Compound(children=[spine, truss_core, radiators], label="station_core")

    # Rotating artificial-gravity centrifuge assembly (hub + 4 spokes + ring + 4-quadrant interior)
    hub_spokes = spokes_and_hub().shape
    ring = centrifuge_ring_cutaway().shape if cutaway else centrifuge_ring().shape
    interior = habitat_interior().shape
    centrifuge = bd.Compound(children=[hub_spokes, ring, interior], label="centrifuge_assembly")

    # Articulating starboard (+X) & port (-X) triple-junction solar array wings
    wing_stbd = solar_wing_stbd().shape
    wing_port = solar_wing_port().shape

    # 1. Artificial-gravity centrifuge spin joint about Z axis (at origin)
    ring_spin = bd.RevoluteJoint(
        "ring_spin",
        station_core,
        axis=bd.Axis((0.0, 0.0, 0.0), (0.0, 0.0, 1.0)),
        angular_range=(-360.0, 360.0),
    )
    bd.RigidJoint("ring_spin", centrifuge, ring_spin.location)
    ring_spin.connect_to(centrifuge.joints["ring_spin"], angle=RING_PHASE_DEG)

    # 2. Starboard (+X) Solar Array Rotary Joint (SARJ) alpha gimbal about X axis
    stbd_alpha = bd.RevoluteJoint(
        "solar_stbd_alpha",
        station_core,
        axis=bd.Axis((spec.SOLAR_STUB_END_X, 0.0, spec.SOLAR_TRUSS_Z), (1.0, 0.0, 0.0)),
        angular_range=(-180.0, 180.0),
    )
    bd.RigidJoint("solar_stbd_alpha", wing_stbd, stbd_alpha.location)
    stbd_alpha.connect_to(wing_stbd.joints["solar_stbd_alpha"], angle=SOLAR_TILT_DEG)

    # 3. Port (-X) Solar Array Rotary Joint (SARJ) alpha gimbal about X axis
    port_alpha = bd.RevoluteJoint(
        "solar_port_alpha",
        station_core,
        axis=bd.Axis((-spec.SOLAR_STUB_END_X, 0.0, spec.SOLAR_TRUSS_Z), (1.0, 0.0, 0.0)),
        angular_range=(-180.0, 180.0),
    )
    bd.RigidJoint("solar_port_alpha", wing_port, port_alpha.location)
    port_alpha.connect_to(wing_port.joints["solar_port_alpha"], angle=SOLAR_TILT_DEG)

    label = "space_habitat_cutaway" if cutaway else "space_habitat"
    station = bd.Compound(
        children=[station_core, centrifuge, wing_stbd, wing_port],
        label=label,
    )

    # Named mechanism states for live viewer posing & interference verification
    mechanism_state(
        station, "nominal",
        ring_spin=0.0, solar_stbd_alpha=25.0, solar_port_alpha=25.0,
    )
    mechanism_state(
        station, "flat_stowed",
        ring_spin=0.0, solar_stbd_alpha=0.0, solar_port_alpha=0.0,
    )
    mechanism_state(
        station, "spin_90",
        ring_spin=90.0, solar_stbd_alpha=25.0, solar_port_alpha=25.0,
    )
    mechanism_state(
        station, "sun_track_60",
        ring_spin=45.0, solar_stbd_alpha=60.0, solar_port_alpha=60.0,
    )
    mechanism_state(
        station, "edge_on_90",
        ring_spin=180.0, solar_stbd_alpha=90.0, solar_port_alpha=90.0,
    )

    # Smooth 12-second orbital operations sequence: full 360-deg constant-RPM spin + solar tracking
    station = configuration_sequence(
        station,
        "orbital_ops",
        [
            (0.0, {"ring_spin": 0.0, "solar_stbd_alpha": 25.0, "solar_port_alpha": 25.0}),
            (3.0, {"ring_spin": 90.0, "solar_stbd_alpha": 45.0, "solar_port_alpha": 45.0}),
            (6.0, {"ring_spin": 180.0, "solar_stbd_alpha": 65.0, "solar_port_alpha": 65.0}),
            (9.0, {"ring_spin": 270.0, "solar_stbd_alpha": 45.0, "solar_port_alpha": 45.0}),
            (12.0, {"ring_spin": 360.0, "solar_stbd_alpha": 25.0, "solar_port_alpha": 25.0}),
        ],
        ease="linear",
    )

    bb = station.bounding_box()
    assert bb.size.X > 54000.0, f"Unexpected station solar wingspan: {bb.size}"
    assert bb.size.Y > 34000.0, f"Unexpected station radiator span: {bb.size}"
    return station


@model
def space_habitat():
    """Complete Aurelia-1 Orbital Space Habitat (exterior pressurized assembly)."""
    return _assemble_habitat(cutaway=False)


@model
def space_habitat_cutaway():
    """Aurelia-1 Orbital Space Habitat with 330-deg ring cutaway revealing crew interiors."""
    return _assemble_habitat(cutaway=True)


if __name__ == "__main__":
    space_habitat()
    space_habitat_cutaway()
