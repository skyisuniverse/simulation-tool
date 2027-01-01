"""Hero Contextual Scene: SHSD-01 "TileHawk" Drone Servicing SpaceX Starship's Heatshield.

Shows the articulated servicing drone perched solidly against a curved 9-meter
Starship 304L stainless-steel barrel section:
- All 4 compliant vacuum suction cups seat squarely on 4 intact neighboring hex tiles
  conforming to Starship's R = 4500 mm curvature.
- All 4 coaxial shrouded propulsion pods vector thrust at -18° to hold aerodynamic
  wall-pressing preload.
- Directly inside the open central hex tile cavity, Starship's white ceramic-fiber
  thermal blanket and 3 welded stainless mounting pins are exposed.
- The 5-DOF manipulator arm holds a fresh replacement hexagonal ceramic tile in its
  3-cup vacuum platen + 3 titanium edge-pry claws, aligned 65 mm in front of the
  3 mounting pins ready to press and snap it home!
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import posed

from drone_assembly import starship_tps_drone
from lib.specs import ARM_SHOULDER_Z, HULL_WALL_Y, TILE_THICK, solve_arm_ik
from starship_hull_section import starship_hull_section
from tile import starship_hex_tile


@model
def drone_on_starship_hull():
    """Complete operational servicing scene: perched drone installing a replacement hex tile."""
    # Place arm at mid-insertion hover: end-effector suction platen at Y = 650 mm,
    # holding a fresh 24 mm ceramic tile (Y in [650.5, 674.5]) cleanly aligned 75 mm
    # in front of Starship's 3 exposed mounting pins at (0, +750..764, +50)!
    y_platen = HULL_WALL_Y - 90.0  # 650.0 mm
    s1, s2, s3 = solve_arm_ik(y_platen, ARM_SHOULDER_Z, 0.0)

    drone_posed = posed(
        starship_tps_drone(),
        {
            "thrust_tilt": 0.0,       # -18 deg wall-pressing preload
            "perch_deploy": 0.0,      # all 4 suction cups anchored on intact hex tiles
            "tile_shuttle": 0.0,
            "arm_yaw": 0.0,
            "arm_shoulder": s1,
            "arm_elbow": s2,
            "arm_wrist_pitch": s3,
            "arm_wrist_roll": 0.0,
            "gripper_claws": 1.0,     # 3 titanium claws gripping replacement tile edges!
        },
    )
    drone_posed.label = "servicing_drone"

    # Replacement Starship hex tile held cleanly in the end-effector's 3 vacuum cups & 3 claws!
    # starship_hex_tile has outer glaze at Z=+24 and back sockets at Z=0.
    # Rot(90, 0, 0) maps +Z (glaze) -> -Y (touching vacuum platen at Y=650.5!) and Z=0 (sockets) -> +Y (facing pins at Y=674.5!).
    active_tile = (
        bd.Pos(0.0, y_platen + TILE_THICK + 0.5, ARM_SHOULDER_Z)
        * bd.Rot(90, 0, 0)
        * starship_hex_tile().shape
    )
    active_tile.label = "replacement_hex_tile"

    # Curved 9-meter Starship barrel section with open target bay & 3 exposed mounting pins
    hull = starship_hull_section().shape
    hull.label = "starship_hull"

    return bd.Compound(
        children=[drone_posed, active_tile, hull],
        label="drone_on_starship_hull",
    )


if __name__ == "__main__":
    drone_on_starship_hull()
