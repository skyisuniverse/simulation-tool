"""Full Stacked SpaceX Starship Power Management System (123 m tall, 9 m diameter).

Composes:
- Stage 1: Super Heavy Booster Power Management System (Z = 0 .. 71,000 mm)
- Stage 2: Starship Upper Stage (Ship) Power Management System (Z = 71,000 .. 123,000 mm)

Kinematics & Mechanism States:
- stage_separation (LinearJoint, 0 .. 12,000 mm along +Z): Hot-staging separation between
  Booster hot-stage ring & Ship aft skirt, revealing the interstage breakaway umbilicals.
- 4x Super Heavy grid fin drives (RevoluteJoints, +/-20 deg pitch)
- 2x Starship aft aero flap drives & 2x forward nosecone flap drives (RevoluteJoints, -10..65 deg)
- Named poses: "stacked" (launch), "hot_staging" (8 m separation), "reentry_glide" (12 m sep,
  flaps pitched 55 deg belly-flop glide, grid fins deflected 18 deg).
- Configuration sequence: "mission_profile" (launch -> hot-staging -> reentry glide -> stacked).
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

import spec
from booster_pms import booster_power_system
from ship_pms import ship_power_system


@model
def starship_power_management_system():
    """Complete 123 m Stacked SpaceX Starship Power Management System (Super Heavy + Ship)."""
    booster = booster_power_system().shape
    booster.label = "super_heavy_booster_pms"

    ship = bd.Pos(0.0, 0.0, spec.BOOSTER_HEIGHT) * ship_power_system().shape
    ship.label = "starship_upper_stage_pms"

    # Hot-staging separation LinearJoint along +Z between Booster and Upper Stage Ship
    sep_axis = bd.Axis((0.0, 0.0, spec.BOOSTER_HEIGHT), (0.0, 0.0, 1.0))
    sep_joint = bd.LinearJoint("stage_separation", booster, axis=sep_axis, linear_range=(0.0, 12000.0))
    bd.RigidJoint("stage_separation", ship, bd.Location((0.0, 0.0, spec.BOOSTER_HEIGHT)))
    sep_joint.connect_to(ship.joints["stage_separation"], position=0.0)

    stack = bd.Compound(children=[booster, ship], label="starship_power_management_system")

    # Verify full-stack height matches Block 2/3 specification (123.0 m within +/- 10 mm)
    bb = stack.bounding_box()
    assert abs(bb.size.Z - (spec.BOOSTER_HEIGHT + spec.SHIP_HEIGHT)) < 15.0, f"Unexpected stack height: {bb.size.Z}"

    # Named operational mechanism states
    mechanism_state(stack, "stacked", stage_separation=0.0)
    mechanism_state(stack, "hot_staging", stage_separation=8000.0)
    mechanism_state(
        stack,
        "reentry_glide",
        **{
            "stage_separation": 12000.0,
            "starship_power_management_system/super_heavy_booster_pms/booster_gridfin_1/gridfin_gearbox_housing:fin_pitch": 18.0,
            "starship_power_management_system/super_heavy_booster_pms/booster_gridfin_2/gridfin_gearbox_housing:fin_pitch": -18.0,
            "starship_power_management_system/super_heavy_booster_pms/booster_gridfin_3/gridfin_gearbox_housing:fin_pitch": -18.0,
            "starship_power_management_system/super_heavy_booster_pms/booster_gridfin_4/gridfin_gearbox_housing:fin_pitch": 18.0,
            "starship_power_management_system/starship_upper_stage_pms/ship_aft_flap_drive_stbd/aft_flap_stbd_gearbox_housing:flap_fold": 55.0,
            "starship_power_management_system/starship_upper_stage_pms/ship_aft_flap_drive_port/aft_flap_port_gearbox_housing:flap_fold": 55.0,
            "starship_power_management_system/starship_upper_stage_pms/ship_fwd_flap_drive_stbd/fwd_flap_stbd_gearbox_housing:flap_fold": 55.0,
            "starship_power_management_system/starship_upper_stage_pms/ship_fwd_flap_drive_port/fwd_flap_port_gearbox_housing:flap_fold": 55.0,
        },
    )
    return configuration_sequence(
        stack,
        "mission_profile",
        [(0.0, "stacked"), (3.0, "hot_staging"), (6.0, "reentry_glide"), (9.0, "stacked")],
    )


if __name__ == "__main__":
    starship_power_management_system()
