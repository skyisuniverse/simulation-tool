"""Scheuerle SPMT 6-axle chassis module (8,400 x 2,430 mm, nominal deck Z = 1,500 mm).

Built centered at (0, 0) in XY with nominal ride height deck top at Z = 1,500.0 mm.
Includes:
- Signal Red reinforced upper deck, perimeter C-channel rails, side coupling pockets,
  lashing recesses, and top cylinder access hatches
- Anthracite Grey central torsion spine keel (narrowed to 240 mm below Z = 1,270 mm
  so all 12 dual-wheel bogies clear at ±130 deg steering and ±300 mm hydraulic stroke)
- 12 hollow hydraulic suspension cylinder barrels + slewing ring turret collars
- End-to-end mechanical coupling hooks, shear bulkheads, and side amber marker lights
"""

import build123d as bd
from cad import model

from lib import materials as mat
from lib import specs


@model
def spmt_6axle_module():
    """One Scheuerle 6-axle SPMT chassis module (without bogies, which attach kinematically)."""
    L = specs.MODULE_LENGTH - 4.0      # 8,396 mm (leaves crisp 4 mm bolted coupling seam between modules)
    W = specs.MODULE_WIDTH             # 2,430 mm
    z_top = specs.DECK_HEIGHT_NOMINAL  # 1,500 mm
    z_under = specs.DECK_UNDERSIDE_Z   # 1,270 mm
    deck_h = specs.DECK_DEPTH          # 230 mm
    local_axle_xs = tuple(
        -specs.MODULE_LENGTH / 2.0 + specs.AXLE_PITCH / 2.0 + i * specs.AXLE_PITCH
        for i in range(specs.AXLES_PER_MODULE)
    )

    parts = []

    # 1. Main Signal Red Upper Deck Platform & Perimeter Side Frame
    # Top load plate: Z = 1,455 to 1,500 mm (45 mm thick structural top deck)
    top_plate = bd.Pos(0, 0, z_top - 45.0) * bd.Box(
        L, W, 45.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Left & right outer longitudinal side rails (Z = 1,270 to 1,455 mm, thickness 95 mm)
    rail_h = (z_top - 45.0) - z_under  # 185 mm
    rail_t = 95.0
    rail_L = bd.Pos(0, W / 2.0 - rail_t / 2.0, z_under) * bd.Box(
        L, rail_t, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rail_R = bd.Pos(0, -(W / 2.0 - rail_t / 2.0), z_under) * bd.Box(
        L, rail_t, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Front & rear end coupling bulkheads (Z = 1,270 to 1,455 mm, thickness 110 mm)
    end_F = bd.Pos(L / 2.0 - 55.0, 0, z_under) * bd.Box(
        110.0, W - 2 * rail_t, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    end_R = bd.Pos(-(L / 2.0 - 55.0), 0, z_under) * bd.Box(
        110.0, W - 2 * rail_t, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Transverse structural cross-ribs inside deck depth (at midpoints between axles)
    rib_xs = (-2800.0, -1400.0, 0.0, 1400.0, 2800.0)
    ribs = [
        bd.Pos(rx, 0, z_under)
        * bd.Box(80.0, W - 2 * rail_t, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for rx in rib_xs
    ]

    # Side-by-side coupling pockets / lashing cutouts + recessed marker light housings (6 bays per side)
    cutouts = []
    for ax in local_axle_xs:
        for sy in (-1.0, 1.0):
            # Recessed coupling & tie-down pocket in outer rail face
            cutouts.append(
                bd.Pos(ax, sy * (W / 2.0 - 25.0), z_under + 45.0)
                * bd.Box(320.0, 52.0, 105.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            # Recessed marker light pocket (strictly flush within W = 2,430 mm!)
            cutouts.append(
                bd.Pos(ax + 310.0, sy * (W / 2.0 - 12.0), z_under + 76.0)
                * bd.Box(102.0, 26.0, 46.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
    # Recessed top turret inspection hatch pockets (flush at Z = 1,500 mm, 6 mm deep)
    for ax in local_axle_xs:
        for sy in (-1.0, 1.0):
            cutouts.append(
                bd.Pos(ax, sy * specs.BOGIE_Y_OFFSET, z_top - 6.0)
                * bd.Cylinder(radius=165.0, height=8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )

    # Bore clearances through top deck underside for the 12 cylinder caps? No, cylinders stop at Z=1,455 mm!
    deck_shell = top_plate + rail_L + rail_R + end_F + end_R
    for rib in ribs:
        deck_shell = deck_shell + rib
    deck_shell = deck_shell - cutouts
    deck_shell.label = "deck_frame"
    deck_shell.material = mat.scheuerle_red()
    parts.append(deck_shell)

    # 2. Central Longitudinal Torsion Spine (Anthracite Grey)
    # Upper spine inside deck depth (Y = ±310 mm, Z = 1,270 to 1,455 mm) +
    # Narrow lower keel (Y = ±120 mm, Z = 700 to 1,270 mm) clearing all 12 rotating bogies!
    upper_spine = bd.Pos(0, 0, z_under) * bd.Box(
        L - 220.0, specs.SPINE_UPPER_WIDTH, rail_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    keel_h = z_under - specs.SPINE_LOWER_BOTTOM_Z  # 570 mm
    lower_keel = bd.Pos(0, 0, specs.SPINE_LOWER_BOTTOM_Z) * bd.Box(
        L - 10.0, specs.SPINE_LOWER_WIDTH, keel_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Lower end coupling jaw blocks at X = ±4,140 mm (between tires, within 110 mm of end -> clear of ±3,500 bogies!)
    jaw_F = bd.Pos(L / 2.0 - 45.0, 0, 880.0) * bd.Box(
        90.0, 1480.0, z_under - 880.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    jaw_R = bd.Pos(-(L / 2.0 - 45.0), 0, 880.0) * bd.Box(
        90.0, 1480.0, z_under - 880.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    spine = upper_spine + lower_keel + jaw_F + jaw_R
    # Ensure spine does not overlap deck_shell's ribs (cut ribs region or keep distinct) ->
    # Wait: upper_spine overlaps the 5 transverse ribs inside deck_shell!
    # Let's avoid ANY overlap: cut upper_spine out of the 5 ribs OR only make spine below z_under!
    # Check: below z_under (Z = 700 to 1,270 mm), deck_shell has ZERO geometry!
    # That makes lower_keel + jaw_F + jaw_R 100% disjoint from deck_shell (meeting flush at Z = 1,270 mm)!
    spine_clean = lower_keel + jaw_F + jaw_R
    spine_clean.label = "central_spine"
    spine_clean.material = mat.scheuerle_dark_grey()
    parts.append(spine_clean)

    # 3. 12 Hollow Hydraulic Suspension Cylinder Barrels + Upper Slewing Ring Turrets
    # Barrel: hollow tube OD=152, ID=112, Z=780 to 1,455 mm (meets deck underside/plate cleanly!)
    # Wait: inside deck depth (Z=1,270 to 1,455 mm), there are NO ribs at axle X positions (ribs are at midpoints!),
    # so the cylinder barrel rising up to Z=1,455 mm is 100% free of deck_shell!
    # Upper slewing ring collar: OD=380, ID=152, Z=1,190 to 1,270 mm (at -300 mm lowered: Z=890 mm -> 70 mm over 820 mm tires!)
    cyl_solids = []
    turret_solids = []
    for ax in local_axle_xs:
        for sy in (-1.0, 1.0):
            by = sy * specs.BOGIE_Y_OFFSET
            # Hollow hydraulic cylinder barrel
            outer_c = bd.Pos(ax, by, specs.CYL_BOTTOM_Z_NOMINAL) * bd.Cylinder(
                radius=specs.CYL_OUTER_OD / 2.0,
                height=(z_top - 45.0) - specs.CYL_BOTTOM_Z_NOMINAL,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            inner_c = bd.Pos(ax, by, specs.CYL_BOTTOM_Z_NOMINAL - 2.0) * bd.Cylinder(
                radius=specs.CYL_BORE_ID / 2.0,
                height=(z_top - 45.0) - specs.CYL_BOTTOM_Z_NOMINAL + 4.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            barrel = outer_c - inner_c
            barrel.material = mat.scheuerle_dark_grey()
            cyl_solids.append(barrel)

            # Slewing gear turret ring mounted flush under deck (Z = 1,190 to 1,270 mm)
            t_outer = bd.Pos(ax, by, 1190.0) * bd.Cylinder(
                radius=190.0,
                height=z_under - 1190.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            t_inner = bd.Pos(ax, by, 1188.0) * bd.Cylinder(
                radius=specs.CYL_OUTER_OD / 2.0,
                height=z_under - 1190.0 + 4.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            turret = t_outer - t_inner
            turret.material = mat.dark_charcoal_steel()
            turret_solids.append(turret)

    parts.append(bd.Compound(children=cyl_solids, label="suspension_cylinders"))
    parts.append(bd.Compound(children=turret_solids, label="slewing_turrets"))

    # 4. Recessed Amber LED Side Marker Lights (flush within W = 2,430 mm -> clear of cross-beams!)
    # and 12 Flush Top Turret Inspection Plates (recessed at Z = 1,494 to 1,499.5 mm)
    markers = []
    hatches = []
    for ax in local_axle_xs:
        for sy in (-1.0, 1.0):
            m = bd.Pos(ax + 310.0, sy * (W / 2.0 - 11.0), z_under + 80.0) * bd.Box(
                90.0, 18.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            m.material = mat.amber_beacon()
            markers.append(m)

            h = bd.Pos(ax, sy * specs.BOGIE_Y_OFFSET, z_top - 5.5) * bd.Cylinder(
                radius=158.0, height=5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            h.material = mat.dark_charcoal_steel()
            hatches.append(h)
    parts.append(bd.Compound(children=markers, label="side_marker_lights"))
    parts.append(bd.Compound(children=hatches, label="turret_inspection_hatches"))

    # 5. Side Coupling Pin Bosses (heavy forged vertical pin ears inside each side pocket, strictly inside W/2!)
    lugs = []
    for ax in local_axle_xs:
        for sy in (-1.0, 1.0):
            pin = bd.Pos(ax, sy * (W / 2.0 - 24.0), z_under + 50.0) * bd.Cylinder(
                radius=18.0, height=95.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            pin.material = mat.galvanized_steel()
            lugs.append(pin)
    parts.append(bd.Compound(children=lugs, label="side_lashing_pins"))

    comp = bd.Compound(children=parts, label="spmt_6axle_module")
    bb = comp.bounding_box()
    assert abs(bb.max.Z - specs.DECK_HEIGHT_NOMINAL) < 0.5, f"Deck top must be 1500, got {bb.max.Z}"
    assert abs(bb.min.Z - specs.SPINE_LOWER_BOTTOM_Z) < 0.5, f"Keel bottom mismatch: {bb.min.Z}"
    return comp


if __name__ == "__main__":
    spmt_6axle_module()
