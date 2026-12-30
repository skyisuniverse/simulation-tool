"""High-Pressure Water Deluge Tank Farm, GN2 Pressurization Spheres, and Twin DN1000 Deluge Headers.

Modeled on SpaceX Starbase's rapid-discharge nitrogen-pressurized water deluge architecture:
  - 6 massive horizontal pressurized water storage vessels (4 lower + 2 elevated stacked tanks).
  - 4 high-pressure Gaseous Nitrogen (GN2) pressurization spheres driving instant high-flow water discharge.
  - Twin DN1000 main supply headers routing through the East Blast Wall portal and plunging cleanly
    behind the Main Flame Deflector to feed the water-cooled showerhead plate and side spray headers.
  - Dedicated DN500 deluge branch feeding the Vertical Raptor Bay Flame Deflector.

Models:
  - deluge_system: Complete pressurized water deluge farm and distribution piping.
"""

import math
import build123d as bd
from cad import model

from lib import dimensions as D
from lib import materials as M
from lib.geo import (
    cylinder_between,
    fuse_many,
    horizontal_bullet_tank,
    swept_pipe,
)


def _make_water_bullet_unit():
    """Single horizontal Y-aligned pressurized water deluge bullet tank on dual saddles."""
    r = 1350.0
    cyl_len = 7000.0   # Total length ~9,025 mm
    z_center = 2450.0  # Bottom of vessel at Z = 1,100 mm

    vessel = bd.Pos(0, 0, z_center) * horizontal_bullet_tank(r, cyl_len, head_ratio=0.75, axis="Y")
    M.apply_look(vessel, M.structural_steel_grey, label="deluge_water_tank")

    # Concrete cradle saddles carved +2 mm clear of tank OD
    saddles_raw = fuse_many([
        bd.Pos(0.0, sy * 2300.0, 0.0) * bd.Box(
            2400.0, 680.0, 1950.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        for sy in (-1.0, 1.0)
    ])
    cradle_cut = bd.Pos(0, 0, z_center) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        r + 2.0, cyl_len + 400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    saddles = saddles_raw - cradle_cut
    M.apply_look(saddles, M.concrete_trench, label="deluge_tank_saddles")
    return vessel, saddles


def _make_upper_stacked_rack_and_tank():
    """Elevated steel cradle frame & stacked upper pressurized water tank (Z = 0..7,050 mm)."""
    r = 1350.0
    cyl_len = 7000.0
    z_center = 5650.0  # Clears lower tanks (top at Z = 3,800) by 500 mm!

    vessel = bd.Pos(0, 0, z_center) * horizontal_bullet_tank(r, cyl_len, head_ratio=0.75, axis="Y")
    M.apply_look(vessel, M.structural_steel_grey, label="deluge_upper_water_tank")

    # Heavy steel portal support bents spanning cleanly between the two lower tanks (±1,850 local X -> clear of ±1,350!)
    frame_parts = []
    for sy in (-2300.0, 2300.0):
        # Twin vertical steel legs placed strictly at X = 0 (wait: lower tanks are at local X = ±1,850,
        # so clear gap between lower tanks is X ∈ [-500, +500]! Let's support from center spine + outer legs at X = ±3,400?
        # Even cleaner: straddle frame legs sit cleanly at local X = 0 (in the 1,000 mm aisle between lower tanks)
        # AND outer columns at local X = ±3,350 — wait: check world X!
        # Lower tanks at X = 16,500, 20,200, 23,900, 27,600 (3,700 mm pitch, 2,700 mm OD -> 1,000 mm aisle!).
        # Center of Pair 1 = 18,350 (aisle is 17,850..18,850). Center of Pair 2 = 25,750 (aisle is 25,250..26,250).
        # Heavy T-column pier right in the 1,000 mm aisle (width 560 mm -> 220 mm clearance each side!) with cantilever saddle beam!
        frame_parts.append(
            bd.Pos(0.0, sy, 0.0) * bd.Box(
                560.0, 560.0, 4450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
        )
        # Cantilever cradle beam supporting upper vessel at Z = 4,150..4,900
        frame_parts.append(
            bd.Pos(0.0, sy, 4150.0) * bd.Box(
                2500.0, 560.0, 750.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
        )
        # Knee braces from center column (Z = 3,900) out to beam tips (X = ±1,100, Z = 4,200)
        frame_parts.append(cylinder_between((0.0, sy, 3900.0), (-1100.0, sy, 4250.0), 130.0))
        frame_parts.append(cylinder_between((0.0, sy, 3900.0), ( 1100.0, sy, 4250.0), 130.0))

    # Longitudinal tie beam connecting the two T-columns at Z = 4,200
    frame_parts.append(
        bd.Pos(0.0, 0.0, 4150.0) * bd.Box(
            420.0, 4600.0, 360.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
    )
    frame_raw = fuse_many(frame_parts)
    cradle_cut = bd.Pos(0, 0, z_center) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        r + 2.0, cyl_len + 400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    frame = frame_raw - cradle_cut
    M.apply_look(frame, M.structural_steel_dark, label="deluge_upper_rack_frame")
    return vessel, frame


def _make_gn2_sphere_unit():
    """High-pressure Gaseous Nitrogen (GN2) pressurization sphere on 4 tubular legs."""
    r = 1320.0
    z_c = 2250.0
    sphere = bd.Pos(0, 0, z_c) * bd.Sphere(r)
    legs = [sphere]
    for k in range(4):
        ang = math.radians(k * 90.0 + 45.0)
        p_bot = (r * 0.88 * math.cos(ang), r * 0.88 * math.sin(ang), 0.0)
        p_top = (r * 0.82 * math.cos(ang), r * 0.82 * math.sin(ang), z_c)
        legs.append(cylinder_between(p_bot, p_top, 130.0))
        legs.append(
            bd.Pos(p_bot[0], p_bot[1], 0.0)
            * bd.Cylinder(240.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    unit = fuse_many(legs)
    M.apply_look(unit, M.gn2_green, label="gn2_pressurization_sphere")
    return unit


def _make_deluge_supply_headers():
    """Twin DN1000 main water deluge headers + Raptor DN500 branch routing cleanly into both flame trenches."""
    # Collector manifold along the front of the water tanks (Y = -15,050, Z = 1,400, strictly South of blast wall buttresses!)
    # Note: Blast wall back is -13,000, buttresses reach -15,000 only at X = -28,000..+28,000 step 7,000 ->
    # At X = 21,000 and 28,000 there are buttresses reaching Y = -15,000 (not at 14,000 or 17,500)!
    # Let's place collector header at Y = -15,300 (cleanly clear of buttresses AND tanks ending at Y = -15,287?
    # Wait: lower tank front head ends at -19,800 + 4,512 = -15,288! So place collector at Z = 900, Y = -15,250
    # right underneath the curved ellipsoidal front noses of the bullets (whose bottom at the nose is Z = 2,450 - 0 = 2,450!)
    # Check: at Y = -15,250, bullet centerline Z = 2,450 -> vertical clearance = 1,550 mm! ZERO overlap!
    pipes = []

    # 1. Collector header across all 4 lower water tanks (X = 16,500..27,600, Y = -15,350, Z = 760)
    collector = swept_pipe(
        [
            (27600.0, -15350.0, 760.0),
            (16800.0, -15350.0, 760.0),
        ],
        radius=380.0,
    )
    pipes.append(collector)
    # Bottom discharge taps cleanly below lower tank cylinder underside (Z = 1,100 -> 760, top 960 < 1,100!)
    for tx in (16500.0, 20200.0, 23900.0, 27600.0):
        pipes.append(
            swept_pipe(
                [
                    (tx, -16600.0, 1098.0),
                    (tx, -16600.0,  760.0),
                    (tx, -15350.0,  760.0),
                ],
                radius=190.0,
                bend_radius=200.0,
            )
        )

    # 2. Primary DN1000 Header A -> Through East Deluge Portal (X = 16,800) -> along Y = -8,600 ->
    #    passes cleanly over rear trench coping (Z = 1,050 > 220) -> drops at (X = +3,600, Y = -7,000)
    #    straight into Upper Main Rear Plenum (Z = -3,500)!
    header_a = swept_pipe(
        [
            (16800.0, -15350.0,   760.0),
            (16800.0, -13500.0,  1050.0),
            (16800.0,  -8600.0,  1050.0),
            ( 3600.0,  -8600.0,  1050.0),
            ( 3600.0,  -7000.0,  1050.0),
            ( 3600.0,  -7000.0, -3500.0),
        ],
        radius=390.0,
        bend_radius=750.0,
    )
    pipes.append(header_a)

    # 3. Primary DN1000 Header B -> Through East Deluge Portal (X = 18,300) -> along Y = -9,700 ->
    #    crosses over rear trench coping (Z = 1,050) -> drops at (X = +5,000, Y = -7,000)
    #    straight into Lower Main Rear Plenum (Z = -5,400)!
    header_b = swept_pipe(
        [
            (18300.0, -15350.0,   760.0),
            (18300.0, -13500.0,  1050.0),
            (18300.0,  -9700.0,  1050.0),
            ( 5000.0,  -9700.0,  1050.0),
            ( 5000.0,  -7000.0,  1050.0),
            ( 5000.0,  -7000.0, -5400.0),
        ],
        radius=390.0,
        bend_radius=750.0,
    )
    pipes.append(header_b)

    # 4. Dedicated DN500 Branch to Vertical Raptor Bay Flame Deflector:
    #    Splits off Header B at (X = +5,000, Y = -9,700, Z = 1,050) -> runs straight West along Y = -9,600
    #    right through the Isolation Wall slot (X = -15,200, Y = -9,600, Z = 0..1,800) -> turns North at
    #    X = -21,000 (center of Raptor bay, clear of all 4 legs!) -> drops into Raptor Plenum at Z = -3,100!
    raptor_deluge = swept_pipe(
        [
            (  5000.0, -9600.0,  1050.0),
            (-21000.0, -9600.0,  1050.0),
            (-21000.0, -3720.0,  1050.0),
            (-21000.0, -3720.0, -3100.0),
        ],
        radius=230.0,
        bend_radius=650.0,
    )
    pipes.append(raptor_deluge)

    # 5. Upper Main Mount Ring Deluge Riser (DN350):
    #    Splits off Header A cleanly at X = +1,800 (open center South bay, 1.9+ m clear of all 6 legs!),
    #    rises vertically along Y = -8,600 up to Z = 9,120, then enters Ring Deluge Spray Manifold at R = 5,020!
    ring_riser = swept_pipe(
        [
            (3600.0, -8600.0, 1050.0),
            (1800.0, -8600.0, 1050.0),
            (1800.0, -8600.0, 9120.0),
            (1800.0, -4860.0, 9120.0),
        ],
        radius=175.0,
        bend_radius=550.0,
    )
    pipes.append(ring_riser)

    # High-pressure deluge fast-acting control valve housings (in the protected valve skid at Y = -14,200)
    for vx in (16800.0, 18300.0):
        pipes.append(
            bd.Pos(vx, -14100.0, 1050.0) * bd.Box(
                1100.0, 900.0, 1450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
        )

    deluge_mains = fuse_many(pipes)
    M.apply_look(deluge_mains, M.deluge_blue, label="deluge_high_pressure_headers")
    return deluge_mains


@model
def deluge_system():
    """Complete nitrogen-pressurized high-flow water deluge tank farm and supply piping."""
    lower_tank, lower_saddle = _make_water_bullet_unit()
    lower_parts = []
    tank_xs = (16500.0, 20200.0, 23900.0, 27600.0)
    for i, tx in enumerate(tank_xs, start=1):
        t = bd.Pos(tx, -19800.0, 0.0) * lower_tank
        t.label = f"deluge_water_tank_lower_{i}"
        s = bd.Pos(tx, -19800.0, 0.0) * lower_saddle
        s.label = f"deluge_tank_saddles_{i}"
        lower_parts.extend([t, s])

    upper_tank, upper_rack = _make_upper_stacked_rack_and_tank()
    upper_parts = []
    for i, ux in enumerate((18350.0, 25750.0), start=1):
        t = bd.Pos(ux, -19800.0, 0.0) * upper_tank
        t.label = f"deluge_water_tank_upper_{i}"
        r = bd.Pos(ux, -19800.0, 0.0) * upper_rack
        r.label = f"deluge_upper_rack_{i}"
        upper_parts.extend([t, r])

    sphere_proto = _make_gn2_sphere_unit()
    spheres = []
    for i, sx in enumerate(tank_xs, start=1):
        sp = bd.Pos(sx, -26200.0, 0.0) * sphere_proto
        sp.label = f"gn2_pressurization_sphere_{i}"
        spheres.append(sp)

    headers = _make_deluge_supply_headers()

    return bd.Compound(
        children=[*lower_parts, *upper_parts, *spheres, headers],
        label="deluge_system",
    )


if __name__ == "__main__":
    deluge_system()
