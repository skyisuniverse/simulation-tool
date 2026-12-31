"""100% Renewable Power & Grid-Forming Storage CAD Hardware:
- Tesla Megapack 3 (8.1 m x 1.6 m x 2.8 m, 5 MWh LFP, 2.5 MW)
- Tesla Megablock (4x Megapack 3 = 20 MWh AC + integrated central 34.5 kV MV transformer & switchgear skid)
- Rooftop Solar PV Array Blocks, Solar Carport Canopies, Ground-Mount Solar Trackers
- HV/MV Grid-Forming Substation, Closed-Loop Chiller Yard, and Autonomous V4 Supercharger Strip
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import (
    CARPORT_CANOPY_Z,
    CARPORT_CLEAR_Z,
    MEGABLOCK_PAD_HGT,
    MEGABLOCK_PAD_LEN,
    MEGABLOCK_PAD_WID,
    MEGAPACK3_GAP_X,
    MEGAPACK3_GAP_Y,
    MEGAPACK3_HGT,
    MEGAPACK3_LEN,
    MEGAPACK3_WID,
)
from lib.materials import (
    aluminum_frame,
    concrete_slab,
    copper_busbar,
    led_cyan,
    megapack_charcoal,
    megapack_white,
    solar_cell_glass,
    structural_steel,
    tesla_red,
    transformer_grey,
    wall_cladding_dark,
    wall_cladding_white,
)


@memo
def build_megapack3():
    """True 1:1 Tesla Megapack 3 (8,100 x 1,600 x 2,800 mm, 5 MWh LFP, 2.5 MW).

    Bottom of skid plinth sits at Z = 0, centered on X = 0, Y = 0.
    """
    parts = []
    L = MEGAPACK3_LEN   # 8,100
    W = MEGAPACK3_WID   # 1,600
    H = MEGAPACK3_HGT   # 2,800

    # Heavy charcoal mounting skid base Z = 0 .. 180
    base = megapack_charcoal(bd.Pos(0, 0, 90.0) * bd.Box(L, W, 180.0))
    base.label = "mp3_base_skid"

    # Battery bay satin-white insulated shell (4/5 of length, X = -4,050 .. +2,350, Z = 184 .. 2,520)
    bat_len = 6_400.0
    bat_h = 2_336.0
    bat_box = megapack_white(bd.Pos(-850.0, 0, 184.0 + bat_h / 2.0) * bd.Box(bat_len, W, bat_h))
    bat_box.label = "mp3_lfp_battery_enclosure"

    # Integrated SiC Inverter & Simplified Thermal Bay at +X end (X = +2,360 .. +4,050, Z = 184 .. 2,520)
    inv_len = 1_690.0
    inv_box = megapack_charcoal(bd.Pos(3_205.0, 0, 184.0 + bat_h / 2.0) * bd.Box(inv_len, W, bat_h))
    inv_box.label = "mp3_sic_inverter_thermal_bay"

    # Subtle recessed vertical door accent bars on both flanks (3 vertical seams)
    for idx, dx in enumerate((-2_450.0, -850.0, 750.0), start=1):
        for sy, side in ((1.0, "n"), (-1.0, "s")):
            seam = megapack_charcoal(bd.Pos(dx, sy * (W / 2.0 + 8.0), 1_350.0) * bd.Box(40.0, 12.0, 2_120.0))
            seam.label = f"mp3_door_seam_{idx}_{side}"
            parts.append(seam)

    # Top Over-Pressure Deflagration Vents & Thermal Fan Shroud Z = 2,524 .. 2,800
    hood = megapack_charcoal(bd.Pos(0, 0, 2_524.0 + 138.0) * bd.Box(L - 120.0, W - 120.0, 276.0))
    hood.label = "mp3_thermal_vent_hood"

    parts.extend([base, bat_box, inv_box, hood])
    return bd.Compound(children=parts, label="megapack_3")


@memo
def build_megablock():
    """True 1:1 Tesla Megablock (20 MWh AC plug-and-play utility skid: 20.6 m x 5.6 m x 3.25 m).

    Bundles 4x Megapack 3 units (2x2 twin pairs) directly connected via enclosed flexible busbars
    into a factory-integrated central 34.5 kV Medium-Voltage Transformer & Switchgear Skid.
    Achieves ~248 MWh/acre site density and ~91% AC round-trip efficiency.
    """
    parts = []

    # Reinforced concrete equipment pad Z = 0 .. 350
    pad = concrete_slab(bd.Pos(0, 0, MEGABLOCK_PAD_HGT / 2.0) * bd.Box(MEGABLOCK_PAD_LEN, MEGABLOCK_PAD_WID, MEGABLOCK_PAD_HGT), color="#bec4cc")
    pad.label = "megablock_concrete_pad"

    mp3_proto = build_megapack3()
    z_top = MEGABLOCK_PAD_HGT + 4.0
    x_off = MEGAPACK3_GAP_X / 2.0 + MEGAPACK3_LEN / 2.0  # 1,600 + 4,050 = 5,650 mm
    y_off = MEGAPACK3_GAP_Y / 2.0 + MEGAPACK3_WID / 2.0  # 450 + 800 = 1,250 mm

    # 4 Megapack 3 units oriented with SiC inverter bays facing INWARD toward central MV transformer!
    placements = [
        ("megapack3_sw", -x_off, -y_off, 0.0),    # inverter (+X) faces center
        ("megapack3_nw", -x_off, y_off, 0.0),     # inverter (+X) faces center
        ("megapack3_se", x_off, -y_off, 180.0),   # inverter rotated 180 -> faces center (-X)
        ("megapack3_ne", x_off, y_off, 180.0),    # inverter rotated 180 -> faces center (-X)
    ]
    for name, px, py, yaw in placements:
        u = bd.Pos(px, py, z_top) * (bd.Rot(0, 0, yaw) * mp3_proto)
        u.label = name
        parts.append(u)

    # Central Factory-Integrated 34.5 kV Medium-Voltage Step-Up Transformer (X = -1,200 .. +1,200, Y = -1,050 .. +1,050)
    xfmr = transformer_grey(bd.Pos(0, 200.0, z_top + 1_300.0) * bd.Box(2_100.0, 2_050.0, 2_600.0))
    xfmr.label = "mv_stepup_transformer_34kv"

    # Integrated Ring-Main Switchgear & Breaker Cabinet beside transformer (South side)
    swgr = megapack_charcoal(bd.Pos(0, -1_550.0, z_top + 1_150.0) * bd.Box(2_100.0, 1_150.0, 2_300.0))
    swgr.label = "mv_switchgear_cabinet"

    # 3 HV Polymer Bushings on top of transformer
    for idx, bx in enumerate((-550.0, 0.0, 550.0), start=1):
        bush = copper_busbar(bd.Pos(bx, 200.0, z_top + 2_604.0 + 260.0) * bd.Cylinder(95.0, 520.0))
        bush.label = f"mv_bushing_{idx}"
        parts.append(bush)

    # Pre-engineered enclosed copper busbar bridge ducts linking all 4 Megapack 3s to central transformer
    for sx, side in ((-1.0, "w"), (1.0, "e")):
        for sy, yname in ((-1.0, "s"), (1.0, "n")):
            duct = aluminum_frame(bd.Pos(sx * 1_320.0, sy * y_off, z_top + 1_100.0) * bd.Box(520.0, 420.0, 420.0))
            duct.label = f"busbar_bridge_{side}{yname}"
            parts.append(duct)

    parts.extend([pad, xfmr, swgr])
    return bd.Compound(children=parts, label="tesla_megablock_20mwh")


@memo
def build_hv_substation_and_chillers():
    """Campus 34.5 kV / 230 kV Grid-Forming Substation + Closed-Loop Thermal Chiller Plant (~78 m x 52 m)."""
    parts = []
    # Substation concrete yard pad Z = 0 .. 300
    pad = concrete_slab(bd.Pos(0, 0, 150.0) * bd.Box(78_000.0, 52_000.0, 300.0), color="#c3c8cf")
    pad.label = "substation_utility_pad"

    # Microgrid Autobidder & Switchgear Control Building (West half of utility pad)
    ctrl_bldg = wall_cladding_white(bd.Pos(-23_000.0, 8_000.0, 305.0 + 2_800.0) * bd.Box(24_000.0, 16_000.0, 5_600.0))
    ctrl_bldg.label = "microgrid_control_house"
    ctrl_roof = wall_cladding_dark(bd.Pos(-23_000.0, 8_000.0, 6_110.0) * bd.Box(24_400.0, 16_400.0, 400.0))
    ctrl_roof.label = "microgrid_control_roof"

    # 3 Main Utility 100 MVA Step-Up Transformers (Grid-Forming Tie + Solar Collector Tie)
    for idx, tx in enumerate((-26_000.0, -16_000.0, -6_000.0), start=1):
        xf = transformer_grey(bd.Pos(tx, -12_000.0, 305.0 + 2_300.0) * bd.Box(5_800.0, 4_600.0, 4_600.0))
        xf.label = f"main_100mva_transformer_{idx}"
        parts.append(xf)
        for bi, bdx in enumerate((-1_500.0, 0.0, 1_500.0), start=1):
            b = copper_busbar(bd.Pos(tx + bdx, -12_000.0, 5_650.0) * bd.Cylinder(180.0, 1_450.0))
            b.label = f"hv_bushing_{idx}_{bi}"
            parts.append(b)

    # HV Transmission Take-Off Steel Gantry Portal
    for gx in (-29_500.0, -16_000.0, -2_500.0):
        mast = structural_steel(bd.Pos(gx, -21_500.0, 305.0 + 6_500.0) * bd.Box(650.0, 650.0, 13_000.0))
        mast.label = f"hv_gantry_mast_{int(abs(gx))}"
        parts.append(mast)
    gantry_beam = structural_steel(bd.Pos(-16_000.0, -21_500.0, 13_660.0) * bd.Box(28_200.0, 650.0, 680.0))
    gantry_beam.label = "hv_gantry_crossbeam"
    parts.append(gantry_beam)

    # Closed-Loop Heat-Recovery Chiller & Cooling Tower Array (East half: X = +6,000 .. +34,000)
    # Cools Giga Press dies, dry-cathode calenders, and Factory Cortex AI liquid loops!
    tower_proto = wall_cladding_white(bd.Box(6_800.0, 6_800.0, 5_800.0))
    shroud_proto = wall_cladding_dark(bd.Cylinder(2_400.0, 1_200.0))
    for ix in range(3):
        for iy in range(2):
            cx = 12_000.0 + ix * 9_800.0
            cy = -11_000.0 + iy * 19_000.0
            t = bd.Pos(cx, cy, 305.0 + 2_900.0) * tower_proto
            t.label = f"cooling_tower_{ix}_{iy}"
            s = bd.Pos(cx, cy, 6_710.0) * shroud_proto
            s.label = f"cooling_fan_shroud_{ix}_{iy}"
            parts.extend([t, s])

    parts.extend([pad, ctrl_bldg, ctrl_roof])
    return bd.Compound(children=parts, label="hv_substation_and_chillers")


@memo
def build_solar_carport_canopy(length_x=38_000.0, width_y=16_500.0):
    """Elevated Bifacial Photovoltaic Carport Canopy shading the Autonomous Outbound Delivery Lot."""
    parts = []
    # Row of 4 central structural steel support columns (clean clear drive-through height = 4.2 m)
    n_cols = 4
    col_proto = structural_steel(bd.Box(480.0, 480.0, CARPORT_CLEAR_Z))
    for i in range(n_cols):
        cx = -length_x / 2.0 + 4_500.0 + i * ((length_x - 9_000.0) / (n_cols - 1))
        c = bd.Pos(cx, 0, CARPORT_CLEAR_Z / 2.0) * col_proto
        c.label = f"carport_col_{i}"
        parts.append(c)

    # Transverse cantilevered rafters
    rafter_proto = structural_steel(bd.Box(380.0, width_y - 600.0, 360.0))
    for i in range(n_cols):
        cx = -length_x / 2.0 + 4_500.0 + i * ((length_x - 9_000.0) / (n_cols - 1))
        r = bd.Pos(cx, 0, CARPORT_CLEAR_Z + 185.0) * rafter_proto
        r.label = f"carport_rafter_{i}"
        parts.append(r)

    # Longitudinal steel purlins
    for sy, side in ((-1.0, "s"), (0.0, "c"), (1.0, "n")):
        p = structural_steel(bd.Pos(0, sy * (width_y * 0.36), CARPORT_CLEAR_Z + 475.0) * bd.Box(length_x - 400.0, 220.0, 200.0))
        p.label = f"carport_purlin_{side}"
        parts.append(p)

    # Continuous monocrystalline solar canopy deck (aluminum perimeter frame + tiled PV array banks)
    frame = aluminum_frame(bd.Pos(0, 0, CARPORT_CANOPY_Z + 140.0) * bd.Box(length_x, width_y, 120.0))
    frame.label = "carport_pv_frame"
    parts.append(frame)

    # 8 discrete glossy solar sub-arrays cleanly on top of aluminum frame (zero Z overlap)
    bank_len = (length_x - 1_400.0) / 4.0 - 200.0
    bank_wid = (width_y - 1_200.0) / 2.0 - 200.0
    bank_proto = solar_cell_glass(bd.Box(bank_len, bank_wid, 45.0))
    for ix in range(4):
        for iy in range(2):
            bx = -length_x / 2.0 + 700.0 + bank_len / 2.0 + ix * (bank_len + 200.0)
            by = -width_y / 2.0 + 600.0 + bank_wid / 2.0 + iy * (bank_wid + 200.0)
            b = bd.Pos(bx, by, CARPORT_CANOPY_Z + 225.0) * bank_proto
            b.label = f"carport_pv_bank_{ix}_{iy}"
            parts.append(b)

    return bd.Compound(children=parts, label="solar_carport_canopy")


@memo
def build_ground_solar_tracker_row(length_x=62_000.0, width_y=4_600.0):
    """Single-axis utility-scale ground-mount solar tracker row (gateway to adjacent solar farm)."""
    parts = []
    # Driven steel piles along length_x
    n_piles = 6
    pile_proto = structural_steel(bd.Box(220.0, 220.0, 1_850.0))
    for i in range(n_piles):
        px = -length_x / 2.0 + 3_000.0 + i * ((length_x - 6_000.0) / (n_piles - 1))
        p = bd.Pos(px, 0, 925.0) * pile_proto
        p.label = f"tracker_pile_{i}"
        parts.append(p)

    # Torque tube Z = 1,860 .. 2,060
    tube = aluminum_frame(bd.Pos(0, 0, 1_960.0) * (bd.Rot(0, 90, 0) * bd.Cylinder(95.0, length_x - 1_000.0)))
    tube.label = "tracker_torque_tube"

    # Tilted solar array plane (tilted 14 deg toward South) cleanly above torque tube
    panel = solar_cell_glass(
        bd.Pos(0, 0, 2_380.0) * (bd.Rot(14, 0, 0) * bd.Box(length_x, width_y, 70.0))
    )
    panel.label = "tracker_pv_deck"

    parts.extend([tube, panel])
    return bd.Compound(children=parts, label="ground_solar_tracker_row")


@memo
def build_v4_supercharger_strip(n_stalls=8):
    """Autonomous Outbound V4 Supercharger + Wireless Cybercab Inductive Pad Top-Off Strip."""
    parts = []
    pitch = 4_200.0
    total_y = n_stalls * pitch
    curb = concrete_slab(bd.Pos(0, 0, 90.0) * bd.Box(1_400.0, total_y, 180.0), color="#d0d4da")
    curb.label = "supercharger_curb"

    post_proto = wall_cladding_white(bd.Box(420.0, 620.0, 2_180.0))
    accent_proto = tesla_red(bd.Box(440.0, 140.0, 1_650.0))
    inductive_proto = structural_steel(bd.Box(1_800.0, 1_400.0, 36.0))
    pad_glow_proto = led_cyan(bd.Box(1_200.0, 900.0, 12.0))

    for i in range(n_stalls):
        py = -total_y / 2.0 + pitch / 2.0 + i * pitch
        post = bd.Pos(0, py, 185.0 + 1_090.0) * post_proto
        post.label = f"v4_stall_{i}"
        # Red Tesla side-accent cleanly inset/offset on front face
        acc = bd.Pos(225.0, py, 1_280.0) * (bd.Box(16.0, 120.0, 1_550.0))
        acc = tesla_red(acc)
        acc.label = f"v4_accent_{i}"
        # Inductive wireless charging pad on tarmac beside stall (for mirrorless Cybercab!)
        ind = bd.Pos(3_200.0, py, 18.0) * inductive_proto
        ind.label = f"cybercab_wireless_pad_{i}"
        glow = bd.Pos(3_200.0, py, 44.0) * pad_glow_proto
        glow.label = f"wireless_pad_led_{i}"
        parts.extend([post, acc, ind, glow])

    parts.append(curb)
    return bd.Compound(children=parts, label="v4_supercharger_strip")


@model
def megablock_unit():
    """Single 20 MWh Tesla Megablock (4x Megapack 3 + Integrated 34.5 kV MV Transformer & Switchgear)."""
    return build_megablock()


@model
def megablock_energy_yard():
    """Detailed 8-Megablock Utility Storage Yard (32x Megapack 3 = 160 MWh AC) + Collector Bus."""
    parts = []
    block_proto = build_megablock()
    # 4 columns along X (pitch 24.5 m) x 2 rows along Y (pitch 10.2 m)
    for ix in range(4):
        for iy in range(2):
            bx = -36_750.0 + ix * 24_500.0
            by = -5_100.0 + iy * 10_200.0
            b = bd.Pos(bx, by, 0) * block_proto
            b.label = f"megablock_r{iy}_c{ix}"
            parts.append(b)
    # Central underground-covered MV collector busbar trench along Y = 0
    trench = structural_steel(bd.Pos(0, 0, 40.0) * bd.Box(96_000.0, 1_800.0, 80.0))
    trench.label = "mv_34kv_collector_trench"
    parts.append(trench)
    return bd.Compound(children=parts, label="megablock_energy_yard")


if __name__ == "__main__":
    megablock_unit()
    megablock_energy_yard()
