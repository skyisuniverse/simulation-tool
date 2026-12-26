"""Built-in structural steel foundation skid and IP66 enclosure shell for Tesla Megapack 3.

Matches the Megapack 3 architecture from https://www.tesla.com/megapack:
- Recessed dark charcoal built-in foundation skid (I-beams + cross-members + integrated wireways)
- Smooth, flush penetration-free roof with subtle perimeter drip seam
- 7-bay partitioned IP66 structural cabinet with fire-rated internal bulkheads
- Right end-wall stainless grab rail, recessed E-Stop / service interface pocket
- Rear corner lifting gussets, bolted white MV/AC busbar junction housing & wireway shroud
"""

import build123d as bd
from cad import model
from cad.build123d import materials

import spec


def _box_range(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> bd.Solid:
    """Create a solid box spanning exact world coordinates [x0, x1] x [y0, y1] x [z0, z1]."""
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _i_beam_x(x0: float, x1: float, yc: float, z0: float, z1: float, flange_w: float, flange_t: float, web_t: float) -> bd.Solid:
    """Create a longitudinal wide-flange steel I-beam along X."""
    bot = _box_range(x0, x1, yc - flange_w / 2.0, yc + flange_w / 2.0, z0, z0 + flange_t)
    top = _box_range(x0, x1, yc - flange_w / 2.0, yc + flange_w / 2.0, z1 - flange_t, z1)
    web = _box_range(x0, x1, yc - web_t / 2.0, yc + web_t / 2.0, z0 + flange_t, z1 - flange_t)
    return (bot + top + web).solid()


def _build_foundation_skid() -> bd.Solid:
    """Built-in structural steel foundation skid (Z in [0, 160], recessed from perimeter)."""
    x_lim = spec.HALF_L - 40.0   # +/- 4210 mm
    z0, z1 = 0.0, spec.SKID_H    # 0 to 160 mm

    # Twin longitudinal main wide-flange I-beams (recessed 95 mm inward from front/rear)
    beam_y = 580.0
    flange_w = 190.0
    flange_t = 18.0
    web_t = 16.0
    front_beam = _i_beam_x(-x_lim, x_lim, -beam_y, z0, z1, flange_w, flange_t, web_t)
    rear_beam = _i_beam_x(-x_lim, x_lim, beam_y, z0, z1, flange_w, flange_t, web_t)

    parts = [front_beam, rear_beam]

    # Transverse structural cross-members tying front & rear rails under every bulkhead & end
    cross_xs = [-4120.0, -2975.0, -1755.0, -535.0, 535.0, 1755.0, 2975.0, 4120.0]
    for cx in cross_xs:
        parts.append(
            _box_range(cx - 55.0, cx + 55.0, -beam_y + web_t / 2.0, beam_y - web_t / 2.0, z0 + 18.0, z1 - 12.0)
        )

    # Recessed outer foundation bearing skirts / leveling pads along ends and center
    pad_xs = [(-4200.0, -3700.0), (-700.0, 700.0), (3700.0, 4200.0)]
    for px0, px1 in pad_xs:
        parts.append(_box_range(px0, px1, -720.0, 720.0, z0, z0 + 18.0))

    # Integrated under-floor cable/bus wireway trough along the rear half of the skid
    parts.append(_box_range(-x_lim + 60.0, x_lim - 60.0, 120.0, 380.0, z0 + 35.0, z1))

    skid = parts[0]
    for p in parts[1:]:
        skid = skid + p

    # Cut forklift / crane rigging spreader slots through the front and rear beam webs
    cutters = []
    for rx in (-2400.0, 2400.0):
        cutters.append(_box_range(rx - 140.0, rx + 140.0, -760.0, 760.0, 36.0, 118.0))
    # Cut leveling jack / anchor bolt access pockets along outer front/rear rail bottom flange
    for ax in (-3585.0, -1145.0, 1145.0, 3585.0):
        cutters.append(_box_range(ax - 75.0, ax + 75.0, -685.0, -620.0, 0.0, 22.0))
        cutters.append(_box_range(ax - 75.0, ax + 75.0, 620.0, 685.0, 0.0, 22.0))

    skid = (skid - cutters).solid()
    skid.label = "foundation_skid"
    skid.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    return skid


def _build_enclosure_shell() -> bd.Solid:
    """Main IP66 white structural cabinet shell: base sill, rear/end walls, bulkheads, flush roof."""
    hl = spec.HALF_L
    hd = spec.HALF_D
    z_sill0 = spec.SKID_H      # 160
    z_sill1 = spec.BAY_Z_MIN   # 260
    z_roof0 = spec.ROOF_Z_MIN  # 2660
    z_roof1 = spec.HEIGHT - 14.0  # 2786 (14 mm top roof cap sits separately for crisp seam line)

    # 1. Lower continuous perimeter sill & insulated structural floor deck
    sill = _box_range(-hl, hl, -hd, hd, z_sill0, z_sill1)

    # 2. Rear insulated structural wall
    rear_wall = _box_range(-hl, hl, spec.INTERIOR_Y_MAX, hd, z_sill1, z_roof0)

    # 3. Left and right insulated end walls (main depth behind front gasket plane)
    left_end = _box_range(-hl, -hl + spec.END_WALL_THICK, spec.GASKET_Y, spec.INTERIOR_Y_MAX, z_sill1, z_roof0)
    right_end = _box_range(hl - spec.END_WALL_THICK, hl, spec.GASKET_Y, spec.INTERIOR_Y_MAX, z_sill1, z_roof0)

    # 4. Crisp outer front corner vertical posts (55 mm wide, clear of doors by 6 mm reveal)
    left_post = _box_range(-hl, -hl + spec.CORNER_TRIM_W, -hd, spec.GASKET_Y, z_sill1, z_roof0)
    right_post = _box_range(hl - spec.CORNER_TRIM_W, hl, -hd, spec.GASKET_Y, z_sill1, z_roof0)

    # 5. Top structural header beam & roof box (completely flush, zero roof penetrations)
    roof_box = _box_range(-hl, hl, -hd, hd, z_roof0, z_roof1)

    # 6. Center thermal bay white TESLA logo header fascia (Z in [2500, 2660], flush at Y = -825)
    thermal_header = _box_range(
        -spec.THERMAL_BAY_HALF_W - 10.0,
        spec.THERMAL_BAY_HALF_W + 10.0,
        -hd,
        spec.GASKET_Y,
        spec.THERMAL_HEADER_Z_MIN,
        z_roof0,
    )

    # 7. Six internal fire-rated vertical divider bulkheads separating the 7 bays
    parts = [sill, rear_wall, left_end, right_end, left_post, right_post, roof_box, thermal_header]
    for bx0, bx1 in spec.BULKHEAD_X_RANGES:
        parts.append(_box_range(bx0, bx1, spec.GASKET_Y, spec.INTERIOR_Y_MAX, z_sill1, z_roof0))

    # 8. Four rear structural corner lifting / crane-rigging alignment gusset ears
    #    (visible along the top rear edge in Tesla's Megapack 3 hero render)
    for lx0, lx1 in ((-hl, -hl + 140.0), (hl - 140.0, hl)):
        parts.append(_box_range(lx0, lx1, hd - 95.0, hd, z_roof1, spec.HEIGHT + 45.0))

    shell = parts[0]
    for p in parts[1:]:
        shell = shell + p

    # Exterior architectural details cut cleanly into the shell:
    cutters = []

    # (a) Subtle horizontal drip-groove reveal along the upper fascia (Y = -825) at Z = 2666..2674
    cutters.append(_box_range(-hl - 1.0, hl + 1.0, -hd - 1.0, -hd + 8.0, 2664.0, 2672.0))

    # (b) Subtle perimeter bottom sill drain / tie-down pockets (matching Tesla Megapack 3 render)
    for sx in (-3850.0, -2975.0, -1755.0, -535.0, 535.0, 1755.0, 2975.0, 3850.0):
        cutters.append(_box_range(sx - 28.0, sx + 28.0, -hd - 1.0, -hd + 18.0, z_sill0 + 16.0, z_sill0 + 52.0))

    # (c) Recessed right end-wall E-Stop / manual disconnect pocket (near front-lower corner)
    #     End wall spans X in [4180, 4250]; cut a 36 mm deep recess at X in [4214, 4251]
    cutters.append(_box_range(hl - 36.0, hl + 1.0, -640.0, -340.0, 740.0, 1140.0))

    # (d) Subtle rear wall vertical stiffening flutes (keep exterior rear architectural)
    for rx in (-3585.0, -2365.0, -1145.0, 0.0, 1145.0, 2365.0, 3585.0):
        cutters.append(_box_range(rx - 440.0, rx + 440.0, hd - 10.0, hd + 1.0, 360.0, 2560.0))

    # (e) Lifting shackle bores through the rear top lifting ears
    for lx in (-hl + 70.0, hl - 70.0):
        bore = bd.Pos(lx, hd - 48.0, spec.HEIGHT + 12.0) * bd.Rot(0, 90, 0) * bd.Cylinder(22.0, 150.0)
        cutters.append(bore)

    shell = (shell - cutters).solid()
    shell.label = "enclosure_shell"
    shell.material = materials.powder_coat(spec.COLOR_WHITE_BODY, finish="satin")
    return shell


def _build_roof_cap() -> bd.Solid:
    """Completely flush, penetration-free weatherproof roof membrane cap (Z in [2786, 2800])."""
    hl = spec.HALF_L
    hd = spec.HALF_D
    # Leaves clearance around the two rear corner lifting ears (X in [-hl, -hl+142] and [hl-142, hl], Y > hd-97)
    cap = _box_range(-hl, hl, -hd, hd, spec.HEIGHT - 14.0, spec.HEIGHT)
    notches = [
        _box_range(-hl - 1.0, -hl + 142.0, hd - 97.0, hd + 1.0, spec.HEIGHT - 15.0, spec.HEIGHT + 1.0),
        _box_range(hl - 142.0, hl + 1.0, hd - 97.0, hd + 1.0, spec.HEIGHT - 15.0, spec.HEIGHT + 1.0),
    ]
    cap = (cap - notches).solid()
    cap = cap.chamfer(4.0, None, cap.edges().filter_by(lambda e: e.center().Z > spec.HEIGHT - 1.0))
    cap.label = "roof_cap"
    cap.material = materials.powder_coat(spec.COLOR_WHITE_ROOF, finish="satin")
    return cap


def _build_gasket_frames() -> bd.Compound:
    """Dark EPDM weather-seal door-jamb gasket strips recessed behind the door plane (Y in [-776, -765])."""
    strips = []
    # Vertical gasket mullions along the front face of all 6 internal bulkheads
    for idx, (bx0, bx1) in enumerate(spec.BULKHEAD_X_RANGES, start=1):
        # Bulkheads 3 & 4 flank the center TESLA header (which drops to Z=2500), so stop below it
        z_top = spec.THERMAL_HEADER_Z_MIN if idx in (3, 4) else spec.ROOF_Z_MIN
        g = _box_range(bx0 + 3.0, bx1 - 3.0, spec.DOOR_BACK_Y + 1.0, spec.GASKET_Y, spec.BAY_Z_MIN, z_top)
        g.label = f"gasket_mullion_{idx}"
        g.material = materials.powder_coat(spec.COLOR_DARK_TRIM, finish="matte")
        strips.append(g)

    # Top & bottom horizontal gasket seal strips across the 6 battery bays
    for idx, (x0, x1) in enumerate(
        [
            (-4180.0, -2990.0),
            (-2960.0, -1770.0),
            (-1740.0, -550.0),
            (550.0, 1740.0),
            (1770.0, 2960.0),
            (2990.0, 4180.0),
        ],
        start=1,
    ):
        top_g = _box_range(x0, x1, spec.DOOR_BACK_Y + 1.0, spec.GASKET_Y, spec.ROOF_Z_MIN - 14.0, spec.ROOF_Z_MIN)
        bot_g = _box_range(x0, x1, spec.DOOR_BACK_Y + 1.0, spec.GASKET_Y, spec.BAY_Z_MIN, spec.BAY_Z_MIN + 14.0)
        g = (top_g + bot_g)
        g.label = f"gasket_horiz_{idx}"
        g.material = materials.powder_coat(spec.COLOR_DARK_TRIM, finish="matte")
        strips.append(g)

    return bd.Compound(children=strips, label="door_gaskets")


def _build_end_wall_hardware() -> bd.Compound:
    """Right end-wall stainless grab rail, recessed E-Stop box, and rear MV/AC busbar junction box."""
    hl = spec.HALF_L
    hd = spec.HALF_D
    parts = []

    # 1. Stainless vertical D-handle grab rail near front-lower corner of right end wall
    #    Mounted cleanly on outer right wall face X = +4250, at Y = -720, Z in [820, 1140]
    rail_y = -720.0
    rail_r = 14.0
    standoff = 52.0
    z_bot, z_top = 820.0, 1140.0
    v_bar = bd.Pos(hl + standoff, rail_y, (z_bot + z_top) / 2.0) * bd.Cylinder(rail_r, z_top - z_bot)
    top_arm = bd.Pos(hl + standoff / 2.0, rail_y, z_top - rail_r) * bd.Rot(0, 90, 0) * bd.Cylinder(rail_r, standoff)
    bot_arm = bd.Pos(hl + standoff / 2.0, rail_y, z_bot + rail_r) * bd.Rot(0, 90, 0) * bd.Cylinder(rail_r, standoff)
    top_flange = _box_range(hl, hl + 8.0, rail_y - 26.0, rail_y + 26.0, z_top - 42.0, z_top + 14.0)
    bot_flange = _box_range(hl, hl + 8.0, rail_y - 26.0, rail_y + 26.0, z_bot - 14.0, z_bot + 42.0)
    grab_rail = (v_bar + top_arm + bot_arm + top_flange + bot_flange).solid()
    grab_rail.label = "end_grab_rail"
    grab_rail.material = materials.brushed()
    parts.append(grab_rail)

    # 2. Recessed E-Stop & Customer Emergency Disconnect plate inside right end wall pocket
    #    Pocket cut was X in [4214, 4250], Y in [-640, -340], Z in [740, 1140]
    estop_plate = _box_range(hl - 35.0, hl - 25.0, -636.0, -344.0, 744.0, 1136.0)
    estop_plate.label = "estop_backing_plate"
    estop_plate.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    parts.append(estop_plate)

    # Yellow/dark bezel collar + red E-stop mushroom actuator inside the recessed pocket
    estop_collar = bd.Pos(hl - 18.0, -490.0, 960.0) * bd.Rot(0, 90, 0) * bd.Cylinder(44.0, 14.0)
    estop_collar.label = "estop_bezel"
    estop_collar.material = materials.powder_coat("#E0B020", finish="satin")
    parts.append(estop_collar)

    estop_btn = (
        bd.Pos(hl - 7.0, -490.0, 960.0) * bd.Rot(0, 90, 0) * bd.Cylinder(28.0, 8.0)
        + bd.Pos(hl - 2.0, -490.0, 960.0) * bd.Rot(0, 90, 0) * bd.Cylinder(34.0, 12.0)
    ).solid()
    estop_btn.label = "estop_button"
    estop_btn.material = materials.powder_coat(spec.COLOR_SAFETY_RED, finish="gloss")
    parts.append(estop_btn)

    # Small recessed auxiliary service handle / lock plate beneath E-Stop
    aux_handle = _box_range(hl - 25.0, hl - 10.0, -560.0, -420.0, 790.0, 860.0)
    aux_handle.label = "aux_service_port"
    aux_handle.material = materials.anodized_black()
    parts.append(aux_handle)

    # 3. Rear-right corner bolted white MV/AC busbar junction housing & vertical wireway shroud
    #    (Distinctive hardware protruding cleanly along the rear seam in Tesla's Megapack 3 photo)
    #    Positioned on the rear face Y >= +825 at the right end (X in [4020, 4240]) so it mates
    #    cleanly inside the back-to-back gap without interfering with the enclosure shell.
    jbox_body = _box_range(4030.0, 4230.0, hd, hd + 74.0, 1420.0, 2180.0)
    jbox_flange_l = _box_range(4002.0, 4030.0, hd, hd + 18.0, 1440.0, 2160.0)
    jbox_flange_r = _box_range(4230.0, 4248.0, hd, hd + 18.0, 1440.0, 2160.0)
    wireway_shroud = _box_range(4070.0, 4190.0, hd, hd + 52.0, 260.0, 1420.0)
    bus_housing = (jbox_body + jbox_flange_l + jbox_flange_r + wireway_shroud).solid()
    bus_housing.label = "rear_busbar_junction"
    bus_housing.material = materials.powder_coat(spec.COLOR_WHITE_BODY, finish="satin")
    parts.append(bus_housing)

    # Side bolt heads along the junction flange for crisp mechanical detail
    bolts = []
    for bz in (1490.0, 1650.0, 1810.0, 1970.0, 2110.0):
        bolts.append(bd.Pos(4016.0, hd + 22.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(7.0, 8.0))
        bolts.append(bd.Pos(4239.0, hd + 22.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(7.0, 8.0))
    bolt_grp = bd.Compound(children=bolts, label="junction_bolts")
    for b in bolt_grp.children:
        b.material = materials.brushed()
    parts.append(bolt_grp)

    # Left end wall lower HV bus connector port box (connects to MV transformer in Megablock!)
    left_port = _box_range(-hl - 55.0, -hl, 220.0, 560.0, 420.0, 740.0)
    left_port.label = "left_mv_terminal_box"
    left_port.material = materials.powder_coat(spec.COLOR_WHITE_BODY, finish="satin")
    parts.append(left_port)

    left_port_collar = bd.Pos(-hl - 70.0, 390.0, 580.0) * bd.Rot(0, 90, 0) * bd.Cylinder(48.0, 30.0)
    left_port_collar.label = "left_mv_cable_gland"
    left_port_collar.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    parts.append(left_port_collar)

    return bd.Compound(children=parts, label="exterior_hardware")


@model
def foundation_and_chassis():
    """Standalone previewable model of the Megapack 3 built-in foundation skid and IP66 shell."""
    skid = _build_foundation_skid()
    shell = _build_enclosure_shell()
    roof = _build_roof_cap()
    gaskets = _build_gasket_frames()
    hw = _build_end_wall_hardware()
    return bd.Compound(children=[skid, shell, roof, gaskets, hw], label="foundation_and_chassis")


if __name__ == "__main__":
    foundation_and_chassis()
