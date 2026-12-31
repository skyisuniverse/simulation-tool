"""Flat-packed Starship-class Starlink V3 satellite model.

Local coordinate frame:
    X in [-1800, +1800] (3600 mm wide across Pez slot)
    Y in [-2600, +2600] (5200 mm long along deployment axis; +Y is nose/leading edge)
    Z in [0, 256]       (main deck 0..216 mm; 4 corner stacking cups extend to 256 mm
                         for 260 mm stack pitch with 4 mm non-interfering clearance)
"""

import build123d as bd
from cad import model

from lib.spec import (
    SAT_L,
    SAT_W,
    apply_material,
    mat_accent_orange,
    mat_dark_anodized,
    mat_gold_mli,
    mat_phased_array,
    mat_sat_chassis,
    mat_solar_panel,
    mat_steel_rail,
    mat_titanium_frame,
)


def _rounded_rect_plate(w, l, h, corner_r, z0):
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            bd.RectangleRounded(w, l, corner_r)
        bd.extrude(amount=h)
    return bp.part


def build_starlink_satellite(label="starlink_v3"):
    """Build a detailed flat-packed Starlink V3 satellite Compound with zero internal overlaps."""
    hw = SAT_W / 2.0        # 1800
    hl = SAT_L / 2.0        # 2600

    # 1. Main honeycomb aluminum chassis deck + perimeter guide skids + 4 corner stacking cups
    deck = _rounded_rect_plate(SAT_W - 80.0, SAT_L - 80.0, 102.0, 90.0, 18.0)  # Z: 18..120, Y: -2560..+2560

    # Port and starboard longitudinal guide skids (ride on deployment chute & rack guides)
    skid_l = SAT_L - 260.0
    skid_w = 56.0
    skid_h = 84.0
    skids = []
    for sx in (-1, 1):
        skid = bd.Pos(sx * (hw - skid_w / 2.0), 0, 18.0 + skid_h / 2.0) * bd.Box(
            skid_w, skid_l, skid_h
        )
        skids.append(skid)

    # 4 corner nesting shear-cone stacking posts (Z = 0..256 mm; stack pitch = 260 mm)
    cup_x = hw - 140.0      # 1660
    cup_y = hl - 180.0      # 2420
    cups = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            base_col = bd.Pos(sx * cup_x, sy * cup_y, 110.0) * bd.Cylinder(78.0, 220.0)
            cone = bd.Pos(sx * cup_x, sy * cup_y, 238.0) * bd.Cone(64.0, 38.0, 36.0)
            cups.append(base_col)
            cups.append(cone)

    chassis = deck.fuse(*skids, *cups)
    chassis.label = "chassis_deck"
    apply_material(chassis, mat_sat_chassis)

    # 2. Underside Ka/Ku-band phased-array antenna radome tiles (2x2 array, Z = 1..17 mm)
    tile_w = 1520.0
    tile_l = 2020.0
    tile_h = 16.0
    tiles = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            t = _rounded_rect_plate(tile_w, tile_l, tile_h, 36.0, 1.0)
            tiles.append(bd.Pos(sx * 820.0, sy * 1120.0, 0) * t)
    phased_array = tiles[0].fuse(*tiles[1:])
    phased_array.label = "phased_array_radomes"
    apply_material(phased_array, mat_phased_array)

    # 3. Folded accordion dual-wing solar array blanket on upper deck (Z = 122..202 mm)
    wing_w = 1520.0
    wing_l = 4080.0
    wing_h = 80.0
    wing_y = 60.0           # Y in [-1980, +2100]
    wings = []
    for sx in (-1, 1):
        w_box = _rounded_rect_plate(wing_w, wing_l, wing_h, 24.0, 122.0)
        wings.append(bd.Pos(sx * 810.0, wing_y, 0) * w_box)
    solar_wings = wings[0].fuse(*wings[1:])
    solar_wings.label = "folded_solar_arrays"
    apply_material(solar_wings, mat_solar_panel)

    # Solar array deployment hinge ribs & central spine tie-down frame (clears wings & deck)
    spine = bd.Pos(0, wing_y, 168.5) * bd.Box(72.0, wing_l + 40.0, 95.0)   # Z: 121..216, X: -36..+36
    cross_ribs = []
    for ry in (-1650.0, -550.0, 550.0, 1650.0):
        rib = bd.Pos(0, wing_y + ry, 210.0) * bd.Box(3180.0, 44.0, 12.0)   # Z: 204..216
        cross_ribs.append(rib)
    solar_frame = spine.fuse(*cross_ribs)
    solar_frame.label = "solar_hinge_frame"
    apply_material(solar_frame, mat_dark_anodized)

    # 4. Aft propulsion & optical inter-satellite laser link module (Y = -2460..-2040, Z = 121..207)
    avionics_box = bd.Pos(0, -2250.0, 164.0) * bd.Box(1320.0, 420.0, 86.0)
    avionics_box.label = "avionics_mli_bay"
    apply_material(avionics_box, mat_gold_mli)

    # Twin Argon Hall-effect ion thrusters pointing -Y + Twin optical laser-link turrets + fore star-tracker bar
    thrusters = []
    for sx in (-1, 1):
        # Hall thruster annulus housing pointing -Y (Y in [-2554, -2464], clears avionics_box at -2460)
        noz = (
            bd.Pos(sx * 440.0, -2509.0, 164.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(42.0, 90.0)
        )
        # Optical laser-link turret pedestal + optical gimbal head (X = +/-1060, Z = 121..218)
        ped = bd.Pos(sx * 1060.0, -2260.0, 151.0) * bd.Cylinder(95.0, 60.0)
        head = bd.Pos(sx * 1060.0, -2260.0, 198.0) * bd.Box(130.0, 150.0, 40.0)
        thrusters.extend([noz, ped, head])
    # Forward star-tracker / reaction-control nose bar (Y in [+2210, +2430], Z in [121, 195])
    nose_bar = bd.Pos(0, 2320.0, 158.0) * bd.Box(1920.0, 220.0, 74.0)
    thrusters.append(nose_bar)
    prop_optics = thrusters[0].fuse(*thrusters[1:])
    prop_optics.label = "propulsion_and_laser_links"
    apply_material(prop_optics, mat_titanium_frame)

    # 5. Aft pusher interface strike plate (-2600..-2562) & fore nose guide bumper (+2562..+2600)
    aft_strike = bd.Pos(0, -hl + 19.0, 69.0) * bd.Box(1180.0, 38.0, 96.0)
    fore_bumper = bd.Pos(0, hl - 19.0, 69.0) * bd.Box(1180.0, 38.0, 96.0)
    end_bumpers = aft_strike.fuse(fore_bumper)
    end_bumpers.label = "end_strike_bumpers"
    apply_material(end_bumpers, mat_steel_rail)

    # 6. Four high-visibility orange launch-snubber pads on outer deck rails (Z = 122..146)
    snubbers = []
    for sx in (-1, 1):
        for sy in (-1400.0, 1200.0):
            pad = bd.Pos(sx * (hw - 42.0), sy, 134.0) * bd.Box(84.0, 260.0, 24.0)
            snubbers.append(pad)
    latch_pads = snubbers[0].fuse(*snubbers[1:])
    latch_pads.label = "hold_down_snubber_pads"
    apply_material(latch_pads, mat_accent_orange)

    sat = bd.Compound(
        children=[
            chassis,
            phased_array,
            solar_wings,
            solar_frame,
            avionics_box,
            prop_optics,
            end_bumpers,
            latch_pads,
        ],
        label=label,
    )
    bb = sat.bounding_box()
    assert abs(bb.size.X - SAT_W) < 2.0, f"SAT_W mismatch: {bb.size}"
    assert abs(bb.size.Y - SAT_L) < 2.0, f"SAT_L mismatch: {bb.size}"
    assert bb.max.Z <= 258.0, f"SAT height too tall: {bb.max.Z}"
    return sat


@model
def starlink_satellite():
    return build_starlink_satellite("starlink_v3")


if __name__ == "__main__":
    starlink_satellite()
