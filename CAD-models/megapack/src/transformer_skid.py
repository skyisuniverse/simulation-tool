"""Factory-integrated Medium-Voltage Transformer, Switchgear & Field Communicator Skid for Megablock.

Occupies X in [-1360, +1360], Y in [-1450, +1450], Z in [0, 2760] cleanly centered between the
left and right back-to-back Megapack 3 pairs (separated by TRANSFORMER_BAY_GAP = 3200 mm).

Matches the Megablock MV assembly visible on https://www.tesla.com/megapack:
- Built-in dark charcoal structural steel oil-containment skid matching Megapack 3 skid height (160 mm)
- Liquid-filled MV step-up transformer tank with 18-fin corrugated radiator cooling banks on front & rear
- Top cylindrical oil conservator tank, 3 ribbed HV ceramic bushings, pressure-relief & Buchholz assembly
- Integrated NEMA 3R MV switchgear & protection cabinet with dual doors & latches
- Roof-mounted Tesla Field Communicator telemetry enclosure & antenna mast
"""

import build123d as bd
from cad import model
from cad.build123d import materials

import spec


def _box_range(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> bd.Solid:
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _build_containment_skid() -> bd.Solid:
    """Built-in structural steel oil-containment skid (Z in [0, 160])."""
    base_plate = _box_range(-1320.0, 1320.0, -1380.0, 1380.0, 0.0, 28.0)
    rail_f = _box_range(-1320.0, 1320.0, -1380.0, -1240.0, 28.0, spec.SKID_H)
    rail_r = _box_range(-1320.0, 1320.0, 1240.0, 1380.0, 28.0, spec.SKID_H)
    rail_l = _box_range(-1320.0, -1180.0, -1240.0, 1240.0, 28.0, spec.SKID_H)
    rail_rt = _box_range(1180.0, 1320.0, -1240.0, 1240.0, 28.0, spec.SKID_H)
    # Internal support cross-beams under transformer & switchgear
    cross1 = _box_range(-1180.0, 1180.0, -680.0, -560.0, 28.0, spec.SKID_H)
    cross2 = _box_range(-1180.0, 1180.0, 560.0, 680.0, 28.0, spec.SKID_H)
    cross3 = _box_range(520.0, 640.0, -1240.0, 1240.0, 28.0, spec.SKID_H)
    skid = base_plate + rail_f + rail_r + rail_l + rail_rt + cross1 + cross2 + cross3
    skid = skid.solid()
    skid.label = "mv_containment_skid"
    skid.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    return skid


def _build_transformer_tank_and_radiators() -> bd.Compound:
    """MV step-up transformer main tank + corrugated cooling radiator fin banks + conservator + bushings."""
    z0 = spec.SKID_H  # 160.0
    parts = []

    # 1. Main sealed transformer steel tank (X in [-1120, +540], Y in [-1020, +1020], Z in [160, 2240])
    tank = _box_range(-1120.0, 540.0, -1020.0, 1020.0, z0, 2240.0)
    lid = _box_range(-1150.0, 570.0, -1050.0, 1050.0, 2240.0, 2295.0)
    lid = lid.chamfer(8.0, None, lid.edges().filter_by(lambda e: e.center().Z > 2290.0))
    # Left-side HV busbar terminal box receiving cables from left Megapack 3 pair
    l_term = _box_range(-1320.0, -1120.0, 200.0, 680.0, 380.0, 920.0)
    main_tank = (tank + lid + l_term).solid()
    main_tank.label = "mv_transformer_tank"
    main_tank.material = materials.powder_coat(spec.COLOR_TRANSFORMER, finish="satin")
    parts.append(main_tank)

    # 2. Front (-Y) and Rear (+Y) corrugated cooling radiator fin banks (signature Megablock detail!)
    for side, y_sign in (("front", -1.0), ("rear", 1.0)):
        y_inner = y_sign * 1020.0
        y_outer = y_sign * 1410.0
        y0, y1 = min(y_inner, y_outer), max(y_inner, y_outer)
        y_hdr = y_sign * 1190.0

        # Upper and lower oil manifold collector pipes
        top_hdr = bd.Pos(-290.0, y_hdr, 2040.0) * bd.Rot(0, 90, 0) * bd.Cylinder(44.0, 1520.0)
        bot_hdr = bd.Pos(-290.0, y_hdr, 440.0) * bd.Rot(0, 90, 0) * bd.Cylinder(44.0, 1520.0)
        # Stub pipes connecting headers into tank wall
        stubs = []
        for sx in (-900.0, -290.0, 320.0):
            stubs.append(bd.Pos(sx, y_sign * 1105.0, 2040.0) * bd.Rot(90, 0, 0) * bd.Cylinder(38.0, 170.0))
            stubs.append(bd.Pos(sx, y_sign * 1105.0, 440.0) * bd.Rot(90, 0, 0) * bd.Cylinder(38.0, 170.0))

        rad = top_hdr + bot_hdr
        for st in stubs:
            rad = rad + st

        # 18 crisp vertical corrugated radiator cooling fins spanning X in [-1010, +430]
        n_fins = 18
        for i in range(n_fins):
            fx = -1010.0 + i * (1440.0 / (n_fins - 1))
            fin = _box_range(fx - 12.0, fx + 12.0, y0, y1, 360.0, 2120.0)
            rad = rad + fin

        rad = rad.solid()
        rad.label = f"transformer_radiators_{side}"
        rad.material = materials.powder_coat(spec.COLOR_TRANSFORMER, finish="satin")
        parts.append(rad)

    # 3. Top cylindrical oil conservator expansion drum on cradles (Z in [2295, 2720], Y = +460)
    drum = bd.Pos(-290.0, 460.0, 2545.0) * bd.Rot(0, 90, 0) * bd.Cylinder(175.0, 1280.0)
    cradle_l = _box_range(-740.0, -680.0, 320.0, 600.0, 2295.0, 2450.0)
    cradle_r = _box_range(100.0, 160.0, 320.0, 600.0, 2295.0, 2450.0)
    conservator = (drum + cradle_l + cradle_r).solid()
    conservator.label = "oil_conservator_tank"
    conservator.material = materials.powder_coat(spec.COLOR_TRANSFORMER, finish="satin")
    parts.append(conservator)

    # 4. Three Medium-Voltage (35 kV class) ribbed polymer/ceramic insulator bushings (front-top)
    for idx, bx in enumerate((-760.0, -290.0, 180.0), start=1):
        flange = bd.Pos(bx, -420.0, 2315.0) * bd.Cylinder(78.0, 40.0)
        core = bd.Pos(bx, -420.0, 2505.0) * bd.Cylinder(38.0, 360.0)
        bushing = flange + core
        # 5 weather sheds along insulator stalk
        for sz in (2385.0, 2445.0, 2505.0, 2565.0, 2625.0):
            bushing = bushing + (bd.Pos(bx, -420.0, sz) * bd.Cylinder(72.0, 18.0))
        bushing = bushing.solid()
        bushing.label = f"mv_hv_bushing_{idx}"
        bushing.material = materials.powder_coat(spec.COLOR_BUSHING, finish="gloss")
        parts.append(bushing)

        # Bare copper HV terminal stud on top of each bushing
        stud = bd.Pos(bx, -420.0, 2715.0) * bd.Cylinder(16.0, 60.0)
        stud.label = f"mv_bushing_terminal_{idx}"
        stud.material = materials.bare_copper()
        parts.append(stud)

    return bd.Compound(children=parts, label="mv_transformer")


def _build_switchgear_and_communicator() -> bd.Compound:
    """Integrated MV Switchgear cabinet (X in [580, 1300]) + Tesla Field Communicator on roof."""
    z0 = spec.SKID_H  # 160.0
    parts = []

    # Main white NEMA 3R switchgear enclosure (X in [580, 1300], Y in [-1040, +1040], Z in [160, 2460])
    cab = _box_range(580.0, 1300.0, -1040.0, 1040.0, z0, 2460.0)
    # Right-side HV busbar terminal box facing the right Megapack 3 pair (Y in [-680, -200])
    r_term = _box_range(1300.0, 1360.0, -680.0, -200.0, 380.0, 920.0)
    cab = (cab + r_term).solid()
    cab.label = "mv_switchgear_cabinet"
    cab.material = materials.powder_coat(spec.COLOR_WHITE_BODY, finish="satin")
    parts.append(cab)

    # Recessed front switchgear double-door relief trim + dark latches (facing -Y at Y = -1040)
    for idx, (dx0, dx1) in enumerate(((620.0, 930.0), (950.0, 1260.0)), start=1):
        door = _box_range(dx0, dx1, -1068.0, -1040.0, 260.0, 2360.0)
        door.label = f"switchgear_door_{idx}"
        door.material = materials.powder_coat(spec.COLOR_WHITE_BODY, finish="satin")
        parts.append(door)

        latch = _box_range(dx1 - 60.0, dx1 - 36.0, -1086.0, -1068.0, 1050.0, 1220.0)
        latch.label = f"switchgear_latch_{idx}"
        latch.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
        parts.append(latch)

    # Switchgear observation/meter window bezel on door 1
    win = _box_range(700.0, 860.0, -1076.0, -1068.0, 1620.0, 1860.0)
    win.label = "switchgear_meter_bezel"
    win.material = materials.anodized_black()
    parts.append(win)

    # Tesla Field Communicator (mounted atop the switchgear cabinet: Z in [2460, 2760])
    comm_box = _box_range(720.0, 1160.0, -320.0, 320.0, 2460.0, 2700.0)
    comm_box = comm_box.chamfer(8.0, None, comm_box.edges().filter_by(lambda e: e.center().Z > 2690.0))
    comm_box.label = "tesla_field_communicator"
    comm_box.material = materials.powder_coat(spec.COLOR_WHITE_BODY, finish="satin")
    parts.append(comm_box)

    # Dual LTE/Starlink telemetry radome pucks & status beacon on Field Communicator roof
    radome = bd.Pos(940.0, 0.0, 2728.0) * bd.Cylinder(95.0, 56.0)
    radome.label = "communicator_radome"
    radome.material = materials.powder_coat("#D0D6DC", finish="matte")
    parts.append(radome)

    # Side dark cable glands matching the Megapack 3 terminal glands (at X = -1320 and X = +1360)
    gland_l = bd.Pos(-1335.0, 515.0, 580.0) * bd.Rot(0, 90, 0) * bd.Cylinder(48.0, 30.0)
    gland_l.label = "mv_gland_left"
    gland_l.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    parts.append(gland_l)

    gland_r = bd.Pos(1375.0, -515.0, 580.0) * bd.Rot(0, 90, 0) * bd.Cylinder(48.0, 30.0)
    gland_r.label = "mv_gland_right"
    gland_r.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    parts.append(gland_r)

    return bd.Compound(children=parts, label="mv_switchgear_and_comms")


@model
def mv_transformer_skid():
    """Factory-integrated Megablock MV Transformer, Switchgear & Tesla Field Communicator skid."""
    skid = _build_containment_skid()
    xfmr = _build_transformer_tank_and_radiators()
    swg = _build_switchgear_and_communicator()
    return bd.Compound(children=[skid, xfmr, swg], label="mv_transformer_skid")


if __name__ == "__main__":
    mv_transformer_skid()
