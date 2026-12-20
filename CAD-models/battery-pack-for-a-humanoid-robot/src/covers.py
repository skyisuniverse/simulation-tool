"""Front (-Y) thermal mating cover, Rear (+Y) sculpted CNC heatsink armor cover, and 36x M4 fasteners.

- Front cover (Y = -44.8 .. -39.3): 6061-T6 CNC plate with blind-mate dock opening, blind internal
  dock flange tapped holes, external weight-relief truss pockets, and 18 flush-recessed M4 bores.
- Rear armor cover (Y = +39.3 .. +51.0): Sculpted CNC exoskeleton heatsink with 13 vertical main
  cooling fins, upper-left MOSFET heatsink fins, central smoked-lens 5-LED SoC fuel-gauge lightpipe,
  recessed illuminated power/wake push-button, HV-orange sealed USB-C/charge port plug, and 18 M4 bores.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    BMS_PCB_Y_BACK,
    BOLT_X_SIDE,
    BOLT_X_TOP_BOT,
    BOLT_Z_BOT,
    BOLT_Z_SIDES,
    BOLT_Z_TOP,
    DOCK_CENTER_Z,
    DOCK_HEIGHT,
    DOCK_WIDTH,
    FRAME_HALF_Y,
    FRONT_COVER_THICK,
    FRONT_OUTER_Y,
    LATCH_CROWN_Z_MIN,
    PACK_HALF_W,
    REAR_BASE_THICK,
    REAR_FIN_HEIGHT,
)


def _perimeter_bolt_xz() -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for z in BOLT_Z_SIDES:
        pts.append((-BOLT_X_SIDE, z))
        pts.append((BOLT_X_SIDE, z))
    for x in BOLT_X_TOP_BOT:
        pts.append((x, BOLT_Z_BOT))
        pts.append((x, BOLT_Z_TOP))
    return pts


def _cover_outer_face():
    """Return the 2D XZ outer face of the front/rear covers (Z = 0 .. LATCH_CROWN_Z_MIN)."""
    hw = PACK_HALF_W
    h = LATCH_CROWN_Z_MIN  # 358.0
    c_bot = 6.0
    c_top = 2.0
    pts = [
        (-hw + c_bot, 0.0),
        (hw - c_bot, 0.0),
        (hw, c_bot),
        (hw, h - c_top),
        (hw - c_top, h),
        (-hw + c_top, h),
        (-hw, h - c_top),
        (-hw, c_bot),
    ]
    return bd.Plane.XZ * bd.Face(bd.Wire.make_polygon(pts, close=True))


@model
def front_cover():
    """Front (-Y) CNC-machined 6061-T6 mating thermal cover plate."""
    outer = _cover_outer_face()
    # Cut the blind-mate dock pass-through window (0.4 mm clearance per side)
    dock_cut = bd.Pos(0, 0, DOCK_CENTER_Z) * (
        bd.Plane.XZ * bd.RectangleRounded(DOCK_WIDTH + 0.8, DOCK_HEIGHT + 0.8, 3.2)
    )
    # Cut 18x M4 through-holes directly in 2D
    bolt_holes = [
        bd.Pos(bx, 0, bz) * (bd.Plane.XZ * bd.Circle(2.2))
        for bx, bz in _perimeter_bolt_xz()
    ]

    plate = bd.extrude(
        bd.Pos(0, -FRAME_HALF_Y, 0) * (outer - dock_cut - bolt_holes),
        amount=FRONT_COVER_THICK,
        dir=(0, -1, 0),
    )

    # Subtractive 3D features: outer bolt counterbores, CNC weight-relief pockets, inner dock tapped holes
    cuts = []

    # 18x recessed M4 counterbores (D = 7.6 mm, depth 3.4 mm from Y = -44.8 -> seat at Y = -41.4)
    for bx, bz in _perimeter_bolt_xz():
        cuts.append(
            bd.Pos(bx, FRONT_OUTER_Y + 1.7 - 0.5, bz)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(3.8, 4.4)
        )

    # 4 rows x 3 cols of shallow 2.0 mm aerospace weight-relief truss pockets on lower front (-Y)
    # Leaves 3.5 mm solid aluminum over the cell bay for thermal conduction and stiffness
    for pz in (52.0, 118.0, 184.0, 250.0):
        for px in (-62.0, 0.0, 62.0):
            p_face = bd.Pos(px, 0, pz) * (bd.Plane.XZ * bd.RectangleRounded(52.0, 54.0, 6.0))
            cuts.append(
                bd.extrude(bd.Pos(0, FRONT_OUTER_Y - 0.5, 0) * p_face, amount=2.5, dir=(0, 1, 0))
            )

    # 4x blind M3 tapped holes on INNER face (-39.3) for dock mounting flange (depth 3.0 mm)
    for sx in (-1.0, 1.0):
        for sz in (-16.0, 16.0):
            cuts.append(
                bd.Pos(sx * 41.0, -FRAME_HALF_Y - 1.5 + 0.5, DOCK_CENTER_Z + sz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(1.3, 4.0)
            )

    plate = plate - cuts
    plate.label = "front_thermal_cover"
    plate.material = materials.anodized("#525C6C")
    return plate


def _build_rear_armor_plate():
    """Construct the sculpted CNC anodized heatsink rear armor body (Y = +39.3 .. +51.0)."""
    outer = _cover_outer_face()
    bolt_holes = [
        bd.Pos(bx, 0, bz) * (bd.Plane.XZ * bd.Circle(2.2))
        for bx, bz in _perimeter_bolt_xz()
    ]
    # Base flange plate spanning full width/height: Y in [+39.3, +43.8] (4.5 mm thick)
    base = bd.extrude(
        bd.Pos(0, FRAME_HALF_Y, 0) * (outer - bolt_holes),
        amount=REAR_BASE_THICK,
        dir=(0, 1, 0),
    )

    y_base_out = FRAME_HALF_Y + REAR_BASE_THICK  # +43.8

    # Sculpted raised exoskeleton armor shroud inboard of perimeter bolt shelf
    # Spans X in [-106, +106] (212 mm), Z in [12, 348] (336 mm) with chamfered aerospace silhouette
    aw = 106.0
    z0, z1 = 12.0, 348.0
    cham = 12.0
    shroud_pts = [
        (-aw + cham, z0),
        (aw - cham, z0),
        (aw, z0 + cham),
        (aw, z1 - cham),
        (aw - cham, z1),
        (-aw + cham, z1),
        (-aw, z1 - cham),
        (-aw, z0 + cham),
    ]
    shroud_2d = bd.Plane.XZ * bd.Face(bd.Wire.make_polygon(shroud_pts, close=True))

    # Carve out the main cell-bay heatsink channel pocket inside the shroud (leaving 13 vertical fins!)
    # Cell heatsink bay: X in [-94, +94], Z in [22, 286]
    # Keep 2 horizontal stiffening ribs across the fins at Z = 108 and Z = 198 (6 mm tall each)
    # and 13 vertical cooling fins (3.6 mm wide, 14.5 mm pitch -> X = -87 .. +87)
    fin_pockets = []
    # Vertical channels between the 13 fins (14 channels from X=-94 to +94)
    fin_xs = [-87.0 + i * 14.5 for i in range(13)]  # -87.0, -72.5, ..., +87.0
    fin_w = 3.8
    # Channel intervals in X
    edges_x = [-94.0]
    for fx in fin_xs:
        edges_x.append(fx - fin_w / 2.0)
        edges_x.append(fx + fin_w / 2.0)
    edges_x.append(94.0)

    # 3 vertical fin bays separated by two structural tie-ribs (Z=105..111, Z=195..201)
    z_bays = [(24.0, 105.0), (111.0, 195.0), (201.0, 284.0)]
    for za, zb in z_bays:
        zc = (za + zb) / 2.0
        zh = zb - za
        for k in range(0, len(edges_x), 2):
            xa, xb = edges_x[k], edges_x[k + 1]
            cw = xb - xa
            if cw > 1.5:
                xc = (xa + xb) / 2.0
                fin_pockets.append(
                    bd.Pos(xc, 0, zc)
                    * (bd.Plane.XZ * bd.RectangleRounded(cw, zh, min(1.5, cw / 3.0)))
                )

    # Upper-left MOSFET heatsink cooling channels directly over BMS thermal pedestal
    # X in [-86, -42], Z in [306, 342] -> 4 vertical channels creating 5 compact cooling fins
    for mx in (-80.0, -70.0, -60.0, -50.0):
        fin_pockets.append(
            bd.Pos(mx, 0, 324.0) * (bd.Plane.XZ * bd.RectangleRounded(5.5, 34.0, 1.5))
        )

    shroud_with_fins_2d = shroud_2d - fin_pockets
    armor_fins = bd.extrude(
        bd.Pos(0, y_base_out, 0) * shroud_with_fins_2d,
        amount=REAR_FIN_HEIGHT,
        dir=(0, 1, 0),
    )

    body = base + armor_fins

    # Subtractive 3D cutouts on the rear armor cover:
    cuts = []

    # 1. 18x recessed M4 perimeter counterbores on the Y=+43.8 flange shelf (depth 2.8 mm -> seat at +41.0)
    for bx, bz in _perimeter_bolt_xz():
        cuts.append(
            bd.Pos(bx, y_base_out - 1.4 + 0.5, bz)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(3.8, 3.8)
        )

    # 2. Central 5-LED SoC Fuel-Gauge Light-Pipe Window (X in [-27, +27], Z in [331.5, 338.5])
    soc_win_2d = bd.Pos(0, 0, 335.0) * (bd.Plane.XZ * bd.RectangleRounded(54.0, 7.0, 2.0))
    cuts.append(
        bd.extrude(bd.Pos(0, FRAME_HALF_Y - 1.0, 0) * soc_win_2d, amount=14.0, dir=(0, 1, 0))
    )

    # 3. Recessed Circular Power / Wake Button Bore (X = 0.0, Z = 316.0, D = 15.6 mm)
    cuts.append(
        bd.Pos(0.0, FRAME_HALF_Y + 6.0, 316.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(7.8, 16.0)
    )

    # 4. Sealed Diagnostic USB-C / Direct Charge Service Port Pocket (X = +58.0, Z = 326.0)
    port_inner_2d = bd.Pos(58.0, 0, 326.0) * (bd.Plane.XZ * bd.RectangleRounded(14.0, 8.0, 2.0))
    cuts.append(
        bd.extrude(bd.Pos(0, FRAME_HALF_Y - 1.0, 0) * port_inner_2d, amount=14.0, dir=(0, 1, 0))
    )
    # Stepped outer lip seat for the orange silicone waterproof cap
    port_lip_2d = bd.Pos(58.0, 0, 326.0) * (bd.Plane.XZ * bd.RectangleRounded(20.0, 13.0, 3.0))
    cuts.append(
        bd.extrude(bd.Pos(0, y_base_out + 1.5, 0) * port_lip_2d, amount=7.5, dir=(0, 1, 0))
    )

    body = body - cuts
    body.label = "rear_armor_heatsink"
    body.material = materials.anodized("#3B4350")
    return body


def _build_rear_ui_inserts():
    """Construct the SoC light-pipe lens, illuminated wake button + halo ring, and sealed port cap."""
    y_outer = FRAME_HALF_Y + REAR_BASE_THICK + REAR_FIN_HEIGHT  # +51.0
    parts = []

    # 1. Smoked Polycarbonate SoC Light-Pipe Bar (clears 54 x 7 mm window by 0.2 mm -> 53.6 x 6.6 mm)
    #    Extends from Y = +16.0 (1.0 mm behind the green BMS LEDs at Y=+15.0) to Y = +50.4 (flush recessed)
    lp_2d = bd.Pos(0, 0, 335.0) * (bd.Plane.XZ * bd.RectangleRounded(53.4, 6.4, 1.8))
    lightpipe = bd.extrude(
        bd.Pos(0, BMS_PCB_Y_BACK + 4.0, 0) * lp_2d,
        amount=(y_outer - 0.6) - (BMS_PCB_Y_BACK + 4.0),
        dir=(0, 1, 0),
    )
    lightpipe.label = "soc_lightpipe_lens"
    lightpipe.material = materials.led_lens("green", diffused=True)
    parts.append(lightpipe)

    # 2. Cyan Illuminated Halo Ring around Wake Button (OD=15.2, ID=12.6, clears 15.6 mm bore by 0.2 mm)
    halo_2d = bd.Pos(0, 0, 316.0) * (
        (bd.Plane.XZ * bd.Circle(7.6)) - (bd.Plane.XZ * bd.Circle(6.3))
    )
    halo = bd.extrude(bd.Pos(0, FRAME_HALF_Y + 0.5, 0) * halo_2d, amount=10.8, dir=(0, 1, 0))
    halo.label = "wake_button_halo"
    halo.material = materials.led_lens("cyan", diffused=True)
    parts.append(halo)

    # 3. Recessed Anodized Wake Push-Button Cap + Plunger Stem (clears halo ID=12.6 -> cap OD=12.0)
    #    Cap sits Y = +41.5 .. +50.2; plunger stem meets wake switch actuator face cleanly at Y = +17.6
    btn_cap = bd.Pos(0.0, 45.85, 316.0) * bd.Rot(90, 0, 0) * bd.Cylinder(6.0, 8.7)
    btn_stem = bd.Pos(0.0, (17.6 + 41.5) / 2.0, 316.0) * bd.Rot(90, 0, 0) * bd.Cylinder(2.4, 23.9)
    btn = btn_cap + btn_stem
    btn.label = "wake_push_button"
    btn.material = materials.anodized("#4C566A")
    parts.append(btn)

    # 4. HV-Orange Silicone Waterproof Service Port Cap at (X=+58.0, Z=326.0)
    #    Inner sealing bung (13.4 x 7.4 mm, Y = +39.8 .. +45.3) + outer flush cap (19.4 x 12.4 mm, Y = +45.3 .. +50.6)
    bung_2d = bd.Pos(58.0, 0, 326.0) * (bd.Plane.XZ * bd.RectangleRounded(13.4, 7.4, 1.8))
    bung = bd.extrude(bd.Pos(0, FRAME_HALF_Y + 0.5, 0) * bung_2d, amount=5.5, dir=(0, 1, 0))
    cap_2d = bd.Pos(58.0, 0, 326.0) * (bd.Plane.XZ * bd.RectangleRounded(19.4, 12.4, 2.8))
    cap = bd.extrude(bd.Pos(0, FRAME_HALF_Y + REAR_BASE_THICK + 1.5, 0) * cap_2d, amount=5.3, dir=(0, 1, 0))
    # Subtle grip ridge on top of cap
    tab = bd.Pos(64.5, y_outer - 0.1, 326.0) * bd.Box(2.4, 0.8, 7.0)
    port_plug = bung + cap + tab
    port_plug.label = "service_port_plug"
    port_plug.material = plastics.rubber()
    port_plug.color = "#E85D04"
    parts.append(port_plug)

    return bd.Compound(children=parts, label="rear_ui_inserts")


@model
def rear_armor_cover():
    """Rear (+Y) sculpted CNC heatsink armor cover with SoC lightpipe, wake button, and sealed port cap."""
    armor = _build_rear_armor_plate()
    ui = _build_rear_ui_inserts()
    return bd.Compound(children=[armor, ui], label="rear_armor_cover")


def build_cover_fasteners():
    """Construct all 36x M4 black-oxide stainless socket head cap screws (18 front, 18 rear)."""
    # Front screw: head Y in [-44.6, -41.4] (H=3.2, D=7.0), shank Y in [-41.4, -31.4] (L=10.0, D=3.1)
    f_head = bd.Pos(0, -43.0, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(3.5, 3.2)
    f_shank = bd.Pos(0, -36.4, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(1.55, 10.0)
    f_hex = bd.Pos(0, -44.2, 0) * bd.Rot(90, 0, 0) * bd.extrude(
        bd.RegularPolygon(radius=1.8, side_count=6), amount=2.0
    )
    f_proto = (f_head + f_shank) - f_hex
    f_proto.material = materials.black_oxide()

    # Rear screw: head Y in [+41.0, +43.6] (H=2.6, D=7.0), shank Y in [+31.4, +41.0] (L=9.6, D=3.1)
    r_head = bd.Pos(0, 42.3, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(3.5, 2.6)
    r_shank = bd.Pos(0, 36.2, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(1.55, 9.6)
    r_hex = bd.Pos(0, 43.8, 0) * bd.Rot(90, 0, 0) * bd.extrude(
        bd.RegularPolygon(radius=1.8, side_count=6), amount=2.0
    )
    r_proto = (r_head + r_shank) - r_hex
    r_proto.material = materials.black_oxide()

    bolts = []
    for i, (bx, bz) in enumerate(_perimeter_bolt_xz(), start=1):
        bf = bd.Pos(bx, 0, bz) * f_proto
        bf.label = f"m4_front_bolt_{i:02d}"
        br = bd.Pos(bx, 0, bz) * r_proto
        br.label = f"m4_rear_bolt_{i:02d}"
        bolts.extend([bf, br])
    return bd.Compound(children=bolts, label="cover_fasteners")


if __name__ == "__main__":
    front_cover()
    rear_armor_cover()
