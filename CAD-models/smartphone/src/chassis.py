"""Heat-forged aluminum unibody enclosure with integrated camera plateau
and flush perimeter RF antenna dielectric bands.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import geom
import spec


def _outer_unibody_blank():
    """Contoured outer shell before pockets or plateau."""
    body = geom.rounded_rect_y(
        spec.WIDTH, spec.HEIGHT, spec.CORNER_RADIUS,
        -spec.HALF_T, spec.HALF_T,
        cx=0.0, cz=spec.Z_MID,
    )
    front_edges = body.faces().sort_by(bd.Axis.Y)[0].edges()
    body = body.fillet(spec.FRONT_EDGE_FILLET, front_edges)

    rear_edges = body.faces().sort_by(bd.Axis.Y)[-1].edges()
    body = body.fillet(spec.REAR_EDGE_FILLET, rear_edges)
    return body


def _antenna_band_boxes(width, depth):
    """Return 6 boxes intersecting the outer unibody rim for RF antenna breaks."""
    y_span = spec.THICKNESS + 2.0
    hw = spec.HALF_W
    h = spec.HEIGHT
    boxes = []

    # Left side (-X): upper & lower bands
    for z_pos in (spec.ANTENNA_SIDE_Z_TOP, spec.ANTENNA_SIDE_Z_BOT):
        boxes.append(
            bd.Pos(-hw + depth / 2.0 - 0.5, 0.0, z_pos)
            * bd.Box(depth + 1.0, y_span, width)
        )
    # Right side (+X): upper & lower bands
    for z_pos in (spec.ANTENNA_SIDE_Z_TOP, spec.ANTENNA_SIDE_Z_BOT):
        boxes.append(
            bd.Pos(hw - depth / 2.0 + 0.5, 0.0, z_pos)
            * bd.Box(depth + 1.0, y_span, width)
        )
    # Top edge (+Z)
    boxes.append(
        bd.Pos(spec.ANTENNA_TOP_X, 0.0, h - depth / 2.0 + 0.5)
        * bd.Box(width, y_span, depth + 1.0)
    )
    # Bottom edge (-Z)
    boxes.append(
        bd.Pos(spec.ANTENNA_BOT_X, 0.0, depth / 2.0 - 0.5)
        * bd.Box(width, y_span, depth + 1.0)
    )
    return boxes


@model
def unibody_chassis():
    """Machined heat-forged aluminum unibody enclosure with sculpted camera plateau."""
    body = _outer_unibody_blank()

    # 1. Fuse full-width camera plateau onto rear face and blend transitions
    plateau = geom.rounded_rect_y(
        spec.PLAT_W, spec.PLAT_H, spec.PLAT_R,
        spec.HALF_T - 0.6, spec.PLAT_Y_TOP,
        cx=0.0, cz=spec.PLAT_Z_MID,
    )
    body = body + plateau

    # Blend the plateau base cove where it meets the rear face (Y == +HALF_T)
    base_edges = [
        e for e in body.edges()
        if abs(e.bounding_box().center().Y - spec.HALF_T) < 0.05
        and e.bounding_box().min.X > -spec.PLAT_W / 2.0 - 0.2
        and e.bounding_box().max.X < spec.PLAT_W / 2.0 + 0.2
        and e.bounding_box().min.Z > spec.PLAT_Z0 - 0.2
        and e.bounding_box().max.Z < spec.PLAT_Z1 + 0.2
    ]
    assert base_edges, "Plateau base junction edges not found"
    body = body.fillet(spec.PLAT_BASE_FILLET, base_edges)

    # Round the plateau top perimeter rim
    plat_top_edges = body.faces().sort_by(bd.Axis.Y)[-1].edges()
    body = body.fillet(spec.PLAT_TOP_FILLET, plat_top_edges)

    # 2. Front display rabbet, OLED shelf, earpiece slot, and internal cavity
    front_cuts = [
        # Front cover glass seat
        geom.rounded_rect_y(
            spec.FRONT_GLASS_W + 2.0 * spec.PART_GAP,
            spec.FRONT_GLASS_H + 2.0 * spec.PART_GAP,
            spec.FRONT_GLASS_R + spec.PART_GAP,
            -spec.HALF_T - 1.0,
            spec.FRONT_GLASS_Y1 + 0.12,
            cx=0.0, cz=spec.Z_MID,
        ),
        # Display OLED ledge opening
        geom.rounded_rect_y(
            spec.OLED_FRAME_W + 2.0 * spec.PART_GAP,
            spec.OLED_FRAME_H + 2.0 * spec.PART_GAP,
            spec.OLED_FRAME_R + spec.PART_GAP,
            -spec.HALF_T - 1.0,
            spec.OLED_Y1 + 0.10,
            cx=0.0, cz=spec.Z_MID,
        ),
        # Main internal electronics cavity
        geom.rounded_rect_y(
            spec.CAVITY_W, spec.CAVITY_H, spec.CAVITY_R,
            spec.CAVITY_Y0, spec.CAVITY_Y1,
            cx=0.0, cz=spec.Z_MID,
        ),
        # Upper camera chamber recess inside plateau
        geom.rounded_rect_y(
            spec.PLAT_W - 6.0, spec.PLAT_H - 6.0, spec.PLAT_R - 3.0,
            2.40, 4.45,
            cx=0.0, cz=spec.PLAT_Z_MID,
        ),
        # Top earpiece speaker acoustic slit
        geom.capsule_y(
            spec.EARPIECE_W, spec.EARPIECE_H,
            -spec.HALF_T - 0.5, -2.90,
            cx=0.0, cz=spec.EARPIECE_Z,
        ),
    ]
    body = body - front_cuts

    # 3. Rear Ceramic Shield glass inset rabbet & wireless-charging window
    rear_cuts = [
        geom.rounded_rect_y(
            spec.REAR_GLASS_W + 2.0 * spec.PART_GAP,
            spec.REAR_GLASS_H + 2.0 * spec.PART_GAP,
            spec.REAR_GLASS_R + spec.PART_GAP,
            spec.REAR_GLASS_Y0 - 0.04,
            spec.HALF_T + 1.0,
            cx=0.0, cz=spec.REAR_GLASS_Z_MID,
        ),
        geom.rounded_rect_y(
            spec.REAR_GLASS_W - 2.0 * spec.REAR_SHELF_WIDTH,
            spec.REAR_GLASS_H - 2.0 * spec.REAR_SHELF_WIDTH,
            spec.REAR_GLASS_R - spec.REAR_SHELF_WIDTH,
            spec.CAVITY_Y1 - 0.5,
            spec.REAR_GLASS_Y0 + 0.1,
            cx=0.0, cz=spec.REAR_GLASS_Z_MID,
        ),
    ]
    body = body - rear_cuts

    # 4. Rear camera plateau bores (3 Pro Fusion lenses + Flash + Mic + LiDAR)
    camera_cuts = []
    for cx, cz in (spec.LENS_ULTRAWIDE, spec.LENS_MAIN, spec.LENS_TELEPHOTO):
        # Outer ring seating counterbore
        camera_cuts.append(
            geom.cylinder_y(
                spec.LENS_RING_R + spec.PART_GAP,
                spec.PLAT_Y_TOP - spec.LENS_SEAT_DEPTH,
                spec.PLAT_Y_TOP + 1.0,
                cx=cx, cz=cz,
            )
        )
        # Inner optical barrel pass-through bore
        camera_cuts.append(
            geom.cylinder_y(
                spec.LENS_RING_ID / 2.0 + 0.25,
                3.40,
                spec.PLAT_Y_TOP + 1.0,
                cx=cx, cz=cz,
            )
        )

    # Flash, Rear Mic, LiDAR pockets on right (-X) side of plateau
    camera_cuts.append(
        geom.cylinder_y(
            spec.FLASH_OD / 2.0 + spec.PART_GAP,
            spec.PLAT_Y_TOP - 1.80,
            spec.PLAT_Y_TOP + 1.0,
            cx=spec.FLASH_POS[0], cz=spec.FLASH_POS[1],
        )
    )
    camera_cuts.append(
        geom.cylinder_y(
            spec.REAR_MIC_OD / 2.0,
            spec.PLAT_Y_TOP - 2.20,
            spec.PLAT_Y_TOP + 1.0,
            cx=spec.REAR_MIC_POS[0], cz=spec.REAR_MIC_POS[1],
        )
    )
    camera_cuts.append(
        geom.cylinder_y(
            spec.LIDAR_OD / 2.0 + spec.PART_GAP,
            spec.PLAT_Y_TOP - 1.80,
            spec.PLAT_Y_TOP + 1.0,
            cx=spec.LIDAR_POS[0], cz=spec.LIDAR_POS[1],
        )
    )
    body = body - camera_cuts

    # 5. Side button pockets & bottom edge I/O openings
    hw = spec.HALF_W
    pocket_depth = spec.BTN_DEPTH_IN + 0.25
    io_cuts = [
        # Left side (-X): Action, Volume Up, Volume Down
        geom.capsule_x(
            spec.ACTION_BTN_H + 2.0 * spec.BUTTON_GAP,
            spec.BTN_THK_Y + 2.0 * spec.BUTTON_GAP,
            -hw - 1.0, -hw + pocket_depth,
            cy=0.0, cz=spec.ACTION_BTN_Z,
        ),
        geom.capsule_x(
            spec.VOL_BTN_H + 2.0 * spec.BUTTON_GAP,
            spec.BTN_THK_Y + 2.0 * spec.BUTTON_GAP,
            -hw - 1.0, -hw + pocket_depth,
            cy=0.0, cz=spec.VOL_UP_Z,
        ),
        geom.capsule_x(
            spec.VOL_BTN_H + 2.0 * spec.BUTTON_GAP,
            spec.BTN_THK_Y + 2.0 * spec.BUTTON_GAP,
            -hw - 1.0, -hw + pocket_depth,
            cy=0.0, cz=spec.VOL_DOWN_Z,
        ),
        # Right side (+X): Side/Power button
        geom.capsule_x(
            spec.POWER_BTN_H + 2.0 * spec.BUTTON_GAP,
            spec.BTN_THK_Y + 2.0 * spec.BUTTON_GAP,
            hw - pocket_depth, hw + 1.0,
            cy=0.0, cz=spec.POWER_BTN_Z,
        ),
        # Right side (+X): Camera Control bezel + sapphire button pocket
        geom.capsule_x(
            spec.CAM_CTRL_H + 2.0 * spec.CAM_CTRL_BEZEL_W + 2.0 * spec.PART_GAP,
            spec.CAM_CTRL_THK_Y + 2.0 * spec.CAM_CTRL_BEZEL_W + 2.0 * spec.PART_GAP,
            hw - 1.95, hw + 1.0,
            cy=0.0, cz=spec.CAM_CTRL_Z,
        ),
        # Bottom USB-C opening
        geom.capsule_z(
            spec.USBC_W + 0.12, spec.USBC_H_Y + 0.12,
            -1.0, spec.USBC_DEPTH + 0.25,
            cx=0.0, cy=0.0,
        ),
    ]

    # Bottom security screw counterbores
    for sx in (-spec.SCREW_X, spec.SCREW_X):
        io_cuts.append(
            geom.cylinder_z(spec.SCREW_BORE_D / 2.0, -0.5, spec.SCREW_DEPTH + 0.12, cx=sx, cy=0.0)
        )

    # Bottom symmetrical speaker & microphone perforations
    for hx in (*spec.SPEAKER_HOLE_XS_LEFT, *spec.SPEAKER_HOLE_XS_RIGHT):
        io_cuts.append(
            geom.cylinder_z(spec.SPEAKER_HOLE_D / 2.0, -0.5, spec.WALL_END + 0.4, cx=hx, cy=0.0)
        )

    body = body - io_cuts

    # 6. Antenna dielectric isolation grooves around outer perimeter
    slot_boxes = _antenna_band_boxes(
        spec.ANTENNA_W + 2.0 * spec.ANTENNA_GAP,
        spec.ANTENNA_DEPTH + spec.ANTENNA_GAP,
    )
    body = body - slot_boxes

    # Geometry checks inside the model body
    bb = body.bounding_box()
    assert abs(bb.size.X - spec.WIDTH) < 0.02, f"Width mismatch: {bb.size.X}"
    assert abs(bb.size.Z - spec.HEIGHT) < 0.02, f"Height mismatch: {bb.size.Z}"
    assert abs(bb.min.Y - (-spec.HALF_T)) < 0.02, f"Front Y mismatch: {bb.min.Y}"
    assert abs(bb.max.Y - spec.PLAT_Y_TOP) < 0.02, f"Plateau Y mismatch: {bb.max.Y}"

    body.label = "unibody_chassis"
    body.material = materials.bead_blasted(substrate=metals.aluminum())
    body.material.pbr = body.material.pbr.override(roughness=0.28, metalness=0.82)
    body.color = spec.COL_ALUMINUM_BODY
    return body


@model
def antenna_bands():
    """Six flush-contoured polymer RF antenna isolation inserts matched to the unibody profile."""
    blank = _outer_unibody_blank()
    boxes = _antenna_band_boxes(spec.ANTENNA_W, spec.ANTENNA_DEPTH)
    names = (
        "antenna_left_top",
        "antenna_left_bottom",
        "antenna_right_top",
        "antenna_right_bottom",
        "antenna_top",
        "antenna_bottom",
    )

    mat = plastics.peek()
    mat.pbr = mat.pbr.override(roughness=0.45, metalness=0.05)

    children = []
    for name, box in zip(names, boxes):
        band = blank & box
        solids = band.solids()
        assert len(solids) == 1, f"Antenna band {name} expected 1 solid, got {len(solids)}"
        part = solids[0]
        part.label = name
        part.material = mat
        part.color = spec.COL_ANTENNA_BAND
        children.append(part)

    return bd.Compound(children=children, label="antenna_bands")


if __name__ == "__main__":
    unibody_chassis()
    antenna_bands()
