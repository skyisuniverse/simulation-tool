"""Root CAD assembly for the Handheld ED-XRF Analyzer & Spectrometer.

Inspired by the SPECTRO xSORT (XHH04) handheld energy-dispersive X-ray fluorescence
analyzer (230 mm L x 93 mm W x 270 mm H, ~1.64 kg target weight).

Composes all mechanical, optical, thermal, electronic, and operator-interface
subassemblies with four real moving mechanisms:
  - trigger       (RevoluteJoint, 0..15 deg): light-squeeze gloved pistol trigger
  - ical_shutter  (RevoluteJoint, 0..58 deg): automated SPECTRO iCAL safety &
                                              standardization shutter inside nose
  - filter_wheel  (RevoluteJoint, 0..300 deg): 6-position primary beam filter wheel
  - battery_slide (LinearJoint, 0..72 mm):    quick-change 14.4 V Li-ion battery pack

Includes named mechanism states ('standby', 'measuring_alloy',
'measuring_light_elements', 'battery_swap'), a 'measurement_cycle' configuration
sequence, and an 'exploded_showcase' GLB animation.
"""

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state, posed

from battery import battery_pack
from display_ui import display_ui
from housing import housing
from internals import internals
from lib.spec import (
    BATTERY_SLIDE_DIR,
    BATTERY_SLIDE_TRAVEL,
    FILTER_WHEEL_D,
    FILTER_WHEEL_OFFSET_V,
    GRIP_BASE_ORIGIN,
    NOSE_IN,
    SHUTTER_OPEN_ANGLE_DEG,
    SHUTTER_PIVOT_V,
    SHUTTER_PIVOT_W,
    SHUTTER_PLANE_U,
    TRIGGER_MAX_PULL_DEG,
    TRIGGER_PIVOT,
    TUBE_ANGLE_DEG,
    nose_point,
    nose_ray_dir,
    nose_ray_point,
)
from mechanisms import filter_wheel, ical_shutter, trigger_lever
from nose_head import nose_head
from thermal import heatsinks


@model
def handheld_xrf_analyzer():
    """Complete Handheld ED-XRF Analyzer & Spectrometer assembly with live kinematics."""
    # Fixed chassis and subsystems
    housing_asm = housing().shape
    nose_asm = nose_head().shape
    heatsink_asm = heatsinks().shape
    display_asm = display_ui().shape
    internals_asm = internals().shape

    # Moving mechanism subassemblies (all built at exact as-built 'standby' coords)
    trigger_asm = trigger_lever().shape
    shutter_asm = ical_shutter().shape
    wheel_asm = filter_wheel().shape
    battery_asm = battery_pack().shape

    # Group stationary chassis components so all 4 moving joints anchor cleanly to it
    chassis_fixed = bd.Compound(
        children=[housing_asm, nose_asm, heatsink_asm, display_asm, internals_asm],
        label="chassis_fixed",
    )

    # 1. Trigger RevoluteJoint (0 deg rest -> 15 deg squeezed backward into grip)
    trig_joint = bd.RevoluteJoint(
        "trigger",
        chassis_fixed,
        axis=bd.Axis(TRIGGER_PIVOT, (0.0, 1.0, 0.0)),
        angular_range=(0.0, TRIGGER_MAX_PULL_DEG),
    )
    bd.RigidJoint("trigger", trigger_asm, trig_joint.location)
    trig_joint.connect_to(trigger_asm.joints["trigger"], angle=0.0)

    # 2. Automated iCAL Calibration & Safety Shutter RevoluteJoint (0 deg closed -> 58 deg open)
    shutter_pivot = nose_point(SHUTTER_PLANE_U, SHUTTER_PIVOT_V, SHUTTER_PIVOT_W)
    shutter_joint = bd.RevoluteJoint(
        "ical_shutter",
        chassis_fixed,
        axis=bd.Axis(shutter_pivot, NOSE_IN),
        angular_range=(0.0, SHUTTER_OPEN_ANGLE_DEG),
    )
    bd.RigidJoint("ical_shutter", shutter_asm, shutter_joint.location)
    shutter_joint.connect_to(shutter_asm.joints["ical_shutter"], angle=0.0)

    # 3. 6-Position Motorized Primary Beam Filter Wheel RevoluteJoint (60 deg per filter)
    wheel_center = nose_ray_point(TUBE_ANGLE_DEG, FILTER_WHEEL_D, v=FILTER_WHEEL_OFFSET_V)
    wheel_axis_dir = nose_ray_dir(TUBE_ANGLE_DEG)
    wheel_joint = bd.RevoluteJoint(
        "filter_wheel",
        chassis_fixed,
        axis=bd.Axis(wheel_center, wheel_axis_dir),
        angular_range=(0.0, 300.0),
    )
    bd.RigidJoint("filter_wheel", wheel_asm, wheel_joint.location)
    wheel_joint.connect_to(wheel_asm.joints["filter_wheel"], angle=0.0)

    # 4. Quick-Change Li-Ion Battery Pack LinearJoint (slides down along 14-deg grip axis)
    slide_axis = bd.Axis(GRIP_BASE_ORIGIN, BATTERY_SLIDE_DIR)
    batt_joint = bd.LinearJoint(
        "battery_slide",
        chassis_fixed,
        axis=slide_axis,
        linear_range=(0.0, BATTERY_SLIDE_TRAVEL),
    )
    bd.RigidJoint("battery_slide", battery_asm, bd.Location(GRIP_BASE_ORIGIN))
    batt_joint.connect_to(battery_asm.joints["battery_slide"], position=0.0)

    assembly = bd.Compound(
        children=[chassis_fixed, trigger_asm, shutter_asm, wheel_asm, battery_asm],
        label="handheld_xrf_analyzer",
    )

    # Geometry envelope assertions against SPECTRO xSORT target envelope (230 x 93 x 270 mm)
    bb = assembly.bounding_box()
    assert abs(bb.min.Z) < 0.1, f"Battery foot must rest on Z=0, got {bb.min.Z:.2f}"
    assert 268.0 <= bb.size.Z <= 271.5, f"Height Z out of target (~270 mm): {bb.size.Z:.2f}"
    assert 91.5 <= bb.size.Y <= 94.5, f"Width Y out of target (~93 mm): {bb.size.Y:.2f}"
    assert 224.0 <= bb.size.X <= 233.0, f"Length X out of target (~230 mm): {bb.size.X:.2f}"

    # Named operational poses
    mechanism_state(
        assembly,
        "standby",
        trigger=0.0,
        ical_shutter=0.0,
        filter_wheel=0.0,
        battery_slide=0.0,
    )
    mechanism_state(
        assembly,
        "measuring_alloy",
        trigger=14.0,
        ical_shutter=SHUTTER_OPEN_ANGLE_DEG,
        filter_wheel=60.0,
        battery_slide=0.0,
    )
    mechanism_state(
        assembly,
        "measuring_light_elements",
        trigger=14.0,
        ical_shutter=SHUTTER_OPEN_ANGLE_DEG,
        filter_wheel=180.0,
        battery_slide=0.0,
    )
    mechanism_state(
        assembly,
        "battery_swap",
        trigger=0.0,
        ical_shutter=0.0,
        filter_wheel=0.0,
        battery_slide=65.0,
    )

    # Interactive mechanism motion sequence (trigger pull -> alloy scan -> light element scan -> standby)
    configuration_sequence(
        assembly,
        "measurement_cycle",
        [
            (0.0, "standby"),
            (1.0, "measuring_alloy"),
            (2.2, "measuring_alloy"),
            (3.0, "measuring_light_elements"),
            (4.2, "measuring_light_elements"),
            (5.2, "standby"),
        ],
    )

    # GLB showcase explode animation revealing the internal spectrometer architecture
    show = animation(assembly, "exploded_showcase", duration=6.0)
    show.pose(at={0.0: "standby", 2.0: "measuring_alloy", 4.5: "battery_swap", 6.0: "standby"})
    show.translation("chassis_fixed/housing_assembly/housing_left", by=(0.0, 58.0, 0.0), start=1.0, end=3.0)
    show.translation("chassis_fixed/housing_assembly/bumper_yellow_left", by=(0.0, 74.0, 0.0), start=1.0, end=3.0)
    show.translation("chassis_fixed/heatsinks/heatsink_left_asm", by=(0.0, 92.0, 0.0), start=1.0, end=3.0)
    show.translation("chassis_fixed/housing_assembly/housing_right", by=(0.0, -58.0, 0.0), start=1.0, end=3.0)
    show.translation("chassis_fixed/housing_assembly/bumper_yellow_right", by=(0.0, -74.0, 0.0), start=1.0, end=3.0)
    show.translation("chassis_fixed/heatsinks/heatsink_right_asm", by=(0.0, -92.0, 0.0), start=1.0, end=3.0)
    show.translation("chassis_fixed/nose_head", by=(48.0, 0.0, -10.0), start=1.0, end=3.0)
    show.translation("chassis_fixed/display_ui", by=(-46.0, 0.0, 44.0), start=1.0, end=3.0)

    return assembly


@model
def handheld_xrf_measuring():
    """Handheld XRF Analyzer posed in active measurement state (trigger squeezed, shutter open)."""
    return posed(handheld_xrf_analyzer(), "measuring_alloy")


if __name__ == "__main__":
    handheld_xrf_analyzer()
    handheld_xrf_measuring()
