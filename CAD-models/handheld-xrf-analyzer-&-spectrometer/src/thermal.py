"""Passive finned CNC aluminum side heatsink radiators for the Handheld ED-XRF Analyzer.

Mounts cleanly inside the recessed left (+Y) and right (-Y) mid-barrel pockets
(X = 26..82, Z = 188..228, |Y| >= 27.6 mm), thermally bridging the internal optical
bench (X-ray tube anode + SDD Peltier cooler hot-side) directly to ambient air while
maintaining a sealed IP52 enclosure with no cooling fans.
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

from housing import _barrel_loft
from lib.spec import COLOR_HEATSINK_ALU


def _build_side_heatsink(side_sign: float, name: str) -> bd.Compound:
    """Build one conformally trimmed 9-fin aluminum heatsink radiator + 2 M3 screws."""
    # Base thermal contact plate seated at |Y| = 27.6 mm (mating internal optical bench)
    # 55.6 x 39.6 mm fits inside the 56 x 40 mm housing pocket with a crisp 0.2 mm IP52 seal seam
    pl_base = bd.Plane(
        origin=(54.0, side_sign * 27.6, 208.0),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, side_sign, 0.0),
    )
    base_plate = bd.extrude(pl_base * bd.RectangleRounded(55.6, 39.6, 5.8), 4.2)

    # 9 horizontal cooling fins extending outward from the base plate
    fins = []
    for k in range(9):
        zf = 192.0 + k * 4.0  # spans Z = 192 to 224 mm
        fin = bd.Pos(54.0, side_sign * 39.5, zf) * bd.Box(50.0, 16.0, 1.5)
        fins.append(fin)

    # Side perimeter frame bars at front & rear edges of the fin array for drop protection
    bar_front = bd.Pos(77.5, side_sign * 37.5, 208.0) * bd.Box(6.5, 13.0, 34.0)
    bar_rear = bd.Pos(30.5, side_sign * 37.5, 208.0) * bd.Box(6.5, 13.0, 34.0)

    raw_sink = base_plate
    for part in [*fins, bar_front, bar_rear]:
        raw_sink = raw_sink + part

    # Conformally trim the outer contour of the fins to follow the exact barrel loft taper!
    outer_contour = _barrel_loft(wall_inset=0.2)
    pocket_keepin = bd.extrude(pl_base * bd.RectangleRounded(55.6, 39.6, 5.8), 25.0)
    sink = raw_sink & outer_contour & pocket_keepin

    # Two M3 countersunk screw recesses centered cleanly inside the 6.5 mm end bars
    screw_x = [30.8, 77.2]
    screw_cuts = []
    screws = []
    for i, sx in enumerate(screw_x):
        y_face = 38.2 if sx < 50 else 32.8
        cut = (
            bd.Pos(sx, side_sign * (y_face + 2.0), 208.0)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(2.1, 8.0)
        )
        screw_cuts.append(cut)

        head = (
            bd.Pos(sx, side_sign * (y_face - 1.1), 208.0)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(1.85, 1.5)
        )
        head.label = f"{name}_screw_{i + 1}"
        head.material = metals.stainless()
        head.color = "#C0C6CE"
        screws.append(head)

    sink = sink - screw_cuts
    sink.label = name
    sink.material = materials.anodized(COLOR_HEATSINK_ALU, substrate=metals.aluminum())
    sink.color = COLOR_HEATSINK_ALU

    return bd.Compound(children=[sink, *screws], label=f"{name}_asm")


def build_heatsinks() -> bd.Compound:
    """Build left and right passive aluminum side heatsinks."""
    left = _build_side_heatsink(1.0, "heatsink_left")
    right = _build_side_heatsink(-1.0, "heatsink_right")
    return bd.Compound(children=[left, right], label="heatsinks")


@model
def heatsinks():
    """Passive finned CNC aluminum side heatsink radiators."""
    return build_heatsinks()


if __name__ == "__main__":
    heatsinks()
