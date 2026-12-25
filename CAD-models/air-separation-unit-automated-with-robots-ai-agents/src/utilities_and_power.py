"""Zone 5: Dry-Cooler Air-Fin Heat Rejection Bank, 138/13.8 kV Substation & 19.8 MWh Grid-Forming BESS."""

import build123d as bd
from cad import model

from lib.constants import (
    COL_AI_CYAN,
    COL_CONCRETE_DARK,
    COL_CRYO_SILVER,
    COL_SAFETY_LANE,
    COL_SPACEX_WHITE,
    COL_STEEL_DARK,
    COL_STEEL_MID,
    Z5_BESS_X,
    Z5_BESS_Y,
    Z5_DRYCOOLER_X,
    Z5_DRYCOOLER_Y,
    Z5_SUBSTATION_X,
    Z5_SUBSTATION_Y,
)
from lib.primitives import box_on_z, cyl_on_z, paint_aluminum, paint_powder


@model
def utilities_and_power():
    """Complete Zone 5: Zero-Water Dry-Cooler Fin-Fan Bay, 138/13.8 kV Substation & BESS Megapacks."""
    parts = []

    # 1. Air-Fin Dry-Cooler Heat Rejection Bank (2 rows x 5 bays -> zero coastal water consumption!)
    dc_pad = box_on_z(21200.0, 9600.0, 260.0, Z5_DRYCOOLER_X, Z5_DRYCOOLER_Y, 0.0)
    dc_pad.label = "dry_cooler_foundation"
    paint_powder(dc_pad, COL_CONCRETE_DARK, finish="matte")
    parts.append(dc_pad)

    frame_solids = None
    fan_shrouds = None
    for row_i, ry in enumerate([Z5_DRYCOOLER_Y - 2300.0, Z5_DRYCOOLER_Y + 2300.0]):
        for col_i in range(5):
            bx = Z5_DRYCOOLER_X - 8000.0 + col_i * 4000.0
            # Elevated fin-tube bundle on 4 steel corner posts
            bay_box = box_on_z(3700.0, 3900.0, 1250.0, bx, ry, 2800.0)
            for lx in (-1650.0, 1650.0):
                for ly in (-1750.0, 1750.0):
                    post = box_on_z(220.0, 220.0, 2540.0, bx + lx, ry + ly, 260.0)
                    bay_box = bay_box + post
            frame_solids = bay_box if frame_solids is None else (frame_solids + bay_box)

            # Forced-draft circular fan shroud + hub atop each bay
            ring = cyl_on_z(1350.0, 750.0, bx, ry, 4050.0) - cyl_on_z(1180.0, 780.0, bx, ry, 4035.0)
            hub = cyl_on_z(360.0, 620.0, bx, ry, 4050.0)
            shroud = ring + hub
            fan_shrouds = shroud if fan_shrouds is None else (fan_shrouds + shroud)

    frame_solids.label = "dry_cooler_fin_bays"
    paint_aluminum(frame_solids, COL_CRYO_SILVER)
    fan_shrouds.label = "dry_cooler_fan_shrouds"
    paint_powder(fan_shrouds, COL_STEEL_DARK)
    parts.extend([frame_solids, fan_shrouds])

    # 2. 138 kV / 13.8 kV Main Electrical Substation & VFD Switchgear House
    sub_pad = box_on_z(11200.0, 7200.0, 260.0, Z5_SUBSTATION_X, Z5_SUBSTATION_Y, 0.0)
    sub_pad.label = "substation_pad"
    paint_powder(sub_pad, COL_CONCRETE_DARK, finish="matte")
    parts.append(sub_pad)

    # Twin 50 MVA Step-Down Transformers
    tx_solids = None
    bushings = None
    for tx_x in (Z5_SUBSTATION_X - 3300.0, Z5_SUBSTATION_X + 300.0):
        tank = box_on_z(2800.0, 2400.0, 2900.0, tx_x, Z5_SUBSTATION_Y + 1500.0, 260.0)
        conservator = bd.Pos(tx_x, Z5_SUBSTATION_Y + 1500.0, 3550.0) * bd.Cylinder(420.0, 2200.0).rotate(bd.Axis.Y, 90.0)
        rad_l = box_on_z(320.0, 1900.0, 2200.0, tx_x - 1560.0, Z5_SUBSTATION_Y + 1500.0, 560.0)
        rad_r = box_on_z(320.0, 1900.0, 2200.0, tx_x + 1560.0, Z5_SUBSTATION_Y + 1500.0, 560.0)
        tx_i = tank + conservator + rad_l + rad_r
        tx_solids = tx_i if tx_solids is None else (tx_solids + tx_i)
        for bx_off in (-700.0, 0.0, 700.0):
            b = cyl_on_z(120.0, 1400.0, tx_x + bx_off, Z5_SUBSTATION_Y + 800.0, 3160.0)
            bushings = b if bushings is None else (bushings + b)

    tx_solids.label = "main_50mva_transformers"
    paint_powder(tx_solids, COL_STEEL_MID)
    bushings.label = "hv_138kv_ceramic_bushings"
    paint_powder(bushings, "#B55D3D")
    parts.extend([tx_solids, bushings])

    # VFD Harmonic-Filter & Medium-Voltage Switchgear House (South side of substation)
    vfd_house = box_on_z(9800.0, 2800.0, 3400.0, Z5_SUBSTATION_X, Z5_SUBSTATION_Y - 1900.0, 260.0)
    vfd_house.label = "vfd_switchgear_house"
    paint_powder(vfd_house, COL_SPACEX_WHITE)
    parts.append(vfd_house)

    # 3. 19.8 MWh Grid-Forming BESS Megapack Array (5 x ~4 MWh units for 30-min cryogenic ride-through)
    bess_pad = box_on_z(9600.0, 7600.0, 260.0, Z5_BESS_X - 2300.0, Z5_BESS_Y, 0.0)
    bess_pad.label = "bess_foundation_pad"
    paint_powder(bess_pad, COL_CONCRETE_DARK, finish="matte")
    parts.append(bess_pad)

    for i in range(5):
        px = (Z5_BESS_X - 2300.0) - 3800.0 + i * 1900.0
        pack = box_on_z(1520.0, 6800.0, 2570.0, px, Z5_BESS_Y, 260.0)
        pack.label = f"bess_megapack_{i + 1}"
        paint_powder(pack, COL_SPACEX_WHITE)
        stripe = box_on_z(1560.0, 6840.0, 180.0, px, Z5_BESS_Y, 2830.0)
        stripe.label = f"bess_megapack_{i + 1}_status_bar"
        paint_powder(stripe, COL_AI_CYAN, finish="gloss")
        parts.extend([pack, stripe])

    return bd.Compound(children=parts, label="zone5_utilities_and_power")


if __name__ == "__main__":
    utilities_and_power()
