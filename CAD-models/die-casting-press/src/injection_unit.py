"""Cold-Chamber 5S High-Speed Injection Unit, Shot Sleeve with Molten Al Pouring Spout,
Articulated Beryllium-Copper Injection Plunger, 3-Stage Injection & Intensifier Cylinders,
Close-Coupled Servo Manifold Block, and 8-Vessel High-Pressure Accumulator Battery Bank.
"""

import math
import build123d as bd
from cad import model

import spec


def _box_xyz(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _fuse_all(parts):
    res = parts[0]
    for p in parts[1:]:
        res = res + p
    return res


def _vertical_pressure_vessel(x: float, y: float, z0: float, z1: float, radius: float):
    """Build a vertical high-pressure accumulator / N2 gas cylinder with hemispherical
    domed ends, bottom mounting flange, and top valve boss.
    """
    body_z0 = z0 + radius
    body_z1 = z1 - radius
    cyl_h = body_z1 - body_z0
    zm = (body_z0 + body_z1) / 2.0

    shell = (
        bd.Pos(x, y, zm) * bd.Cylinder(radius, cyl_h)
        + bd.Pos(x, y, body_z0) * bd.Sphere(radius)
        + bd.Pos(x, y, body_z1) * bd.Sphere(radius)
    )
    # Bottom support collar & discharge flange
    bot_flange = bd.Pos(x, y, z0 + 60.0) * bd.Cylinder(radius * 0.72, 120.0)
    top_neck = bd.Pos(x, y, z1 + 45.0) * bd.Cylinder(radius * 0.34, 110.0)
    return shell + bot_flange + top_neck


@model
def injection_unit_stationary():
    """Stationary Cold-Chamber 5S Injection System (-X side, X = -13,450 .. -1,050 mm):
    - H13 Cold-Chamber Shot Sleeve & Pouring Spout
    - Twin Shot-Height Positioning Jack Frame & Injection Tie Bars
    - Hollow 3-Stage Injection Cylinder & Rear Intensifier Cylinder
    - Close-Coupled 5S Proportional Servo Valve Manifold
    - 8-Vessel High-Pressure Piston Accumulator & Nitrogen Backup Bottle Rack
    """
    sz = spec.SHOT_Z  # 2,900.0 mm

    # -------------------------------------------------------------------------
    # 1. H13 Cold-Chamber Shot Sleeve & Molten Aluminum Pouring Spout
    # -------------------------------------------------------------------------
    sl_len = spec.SHOT_SLEEVE_X1 - spec.SHOT_SLEEVE_X0  # 3,300 mm (-4350 .. -1050)
    sl_xc = (spec.SHOT_SLEEVE_X0 + spec.SHOT_SLEEVE_X1) / 2.0
    sleeve_outer = bd.Pos(sl_xc, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.SHOT_SLEEVE_OD / 2.0, sl_len)
    # Bolted mounting collar against -X face of Fixed Platen (X = -2530 .. -2400)
    sleeve_flange = bd.Pos(spec.FIXED_PLATEN_X0 - 65.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(355.0, 130.0)
    # Top Molten Aluminum Pouring Hopper / Funnel at X = POUR_HOLE_X (-3750)
    pour_neck = bd.Pos(spec.POUR_HOLE_X, 0, sz + 290.0) * bd.Cylinder(175.0, 220.0)
    pour_lip = bd.Pos(spec.POUR_HOLE_X, 0, sz + 430.0) * bd.Cone(175.0, 255.0, 110.0)
    pour_cut = bd.Pos(spec.POUR_HOLE_X, 0, sz + 270.0) * bd.Cylinder(125.0, 560.0)
    # Hollow shot sleeve chamber bore (ID 300 mm all the way through)
    sleeve_bore = bd.Pos(sl_xc, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.SHOT_SLEEVE_ID / 2.0, sl_len + 40.0)

    shot_sleeve = (sleeve_outer + sleeve_flange + pour_neck + pour_lip) - [sleeve_bore, pour_cut]
    shot_sleeve.label = "cold_chamber_shot_sleeve"
    shot_sleeve.material = spec.mat_tool_steel()

    # Thermal-control water-cooling collar jackets wrapped around exposed shot sleeve
    jacket = (
        bd.Pos(-3100.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.SHOT_SLEEVE_OD / 2.0 + 42.0, 760.0)
        - bd.Pos(-3100.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.SHOT_SLEEVE_OD / 2.0 + 2.0, 800.0)
    )
    jacket.label = "shot_sleeve_cooling_jacket"
    jacket.material = spec.mat_brass_fitting()

    # -------------------------------------------------------------------------
    # 2. Front Injection Yoke, Twin Injection Tie Bars & Shot-Height Jack Frame
    # -------------------------------------------------------------------------
    yoke = _box_xyz(spec.INJ_FRONT_BLOCK_X0, spec.INJ_FRONT_BLOCK_X1, -960.0, 960.0, sz - 520.0, sz + 520.0)
    yoke_rod_bore = bd.Pos((spec.INJ_FRONT_BLOCK_X0 + spec.INJ_FRONT_BLOCK_X1) / 2.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(105.0, 600.0)
    # 2x bores for twin horizontal injection tie bars at Y = +/- 720, Z = SHOT_Z
    yoke_tb_bores = [
        bd.Pos((spec.INJ_FRONT_BLOCK_X0 + spec.INJ_FRONT_BLOCK_X1) / 2.0, sy * 720.0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(108.0, 600.0)
        for sy in (-1, 1)
    ]
    yoke = yoke - ([yoke_rod_bore] + yoke_tb_bores)
    yoke.label = "injection_front_yoke"
    yoke.material = spec.mat_platen_light()

    # Twin horizontal Injection Reaction Tie Bars (Ø210 mm, X = -7200 .. -2400 mm, bolted to Fixed Platen!)
    itb_len = spec.FIXED_PLATEN_X0 - spec.INJ_CYL_X1  # 4,800 mm
    itb_xc = (spec.INJ_CYL_X1 + spec.FIXED_PLATEN_X0) / 2.0
    inj_tie_bars = [
        bd.Pos(itb_xc, sy * 720.0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(105.0, itb_len)
        for sy in (-1, 1)
    ]
    inj_tb_grp = bd.Compound(children=inj_tie_bars, label="injection_reaction_tie_bars")
    inj_tb_grp.material = spec.mat_chrome_rod()

    # Twin Vertical Shot-Height Positioning Hydraulic Jack Pedestals (supporting Front Yoke & Main Cylinder onto Injection Bed Z=1150)
    support_parts = []
    # Front yoke vertical columns + hydraulic positioning jack barrels (X = -4600, Y = +/- 760)
    for sy in (-1, 1):
        col = _box_xyz(-4820, -4380, sy * 760 - 160, sy * 760 + 160, spec.RAIL_BASE_Z, sz - 520.0)
        support_parts.append(col)
    # Shot sleeve front steady rest cradle (X = -3250 .. -2950, below cooling jacket R=272)
    cradle_base = _box_xyz(-3250, -2950, -380, 380, spec.RAIL_BASE_Z, sz - 240.0)
    cradle_cut = bd.Pos(-3100.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.SHOT_SLEEVE_OD / 2.0 + 46.0, 360.0)
    support_parts.append(cradle_base - cradle_cut)
    # Heavy rear injection cylinder cradle pedestals (X = -7650..-7200 and -10300..-9850)
    for x0p, x1p in ((-7650, -7200), (-10300, -9850)):
        ped = (
            _box_xyz(x0p, x1p, -1080, -420, spec.RAIL_BASE_Z, sz - 680.0)
            + _box_xyz(x0p, x1p, 420, 1080, spec.RAIL_BASE_Z, sz - 680.0)
            + _box_xyz(x0p, x1p, -1080, 1080, spec.RAIL_BASE_Z, spec.RAIL_BASE_Z + 220.0)
        )
        support_parts.append(ped)

    inj_supports = bd.Compound(children=support_parts, label="injection_support_pedestals")
    inj_supports.material = spec.mat_bed_anthracite()

    # -------------------------------------------------------------------------
    # 3. Massive 3-Stage Injection Cylinder & Rear Intensifier Cylinder
    # -------------------------------------------------------------------------
    cyl_len = spec.INJ_CYL_X1 - spec.INJ_CYL_X0  # 3,100 mm (-10300 .. -7200)
    cyl_xc = (spec.INJ_CYL_X0 + spec.INJ_CYL_X1) / 2.0

    front_head = _box_xyz(spec.INJ_CYL_X1 - 360.0, spec.INJ_CYL_X1, -920.0, 920.0, sz - 680.0, sz + 680.0)
    rear_head = _box_xyz(spec.INJ_CYL_X0, spec.INJ_CYL_X0 + 360.0, -780.0, 780.0, sz - 680.0, sz + 680.0)
    main_barrel = bd.Pos(cyl_xc, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(460.0, cyl_len)
    # Rear Intensifier Cylinder (X = -11700 .. -10300, massive stepped OD 1,240 mm)
    int_len = spec.INTENSIFIER_X1 - spec.INTENSIFIER_X0  # 1,400 mm
    int_xc = (spec.INTENSIFIER_X0 + spec.INTENSIFIER_X1) / 2.0
    int_barrel = bd.Pos(int_xc, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(620.0, int_len)
    int_cap = bd.Pos(spec.INTENSIFIER_X0 + 130.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(690.0, 260.0)

    # Hollow internal cylinder bore (ID 560 mm inside main barrel so Ø540 plunger piston travels cleanly!)
    # Plus front gland bore (ID 210 mm for Ø170 chrome plunger rod)
    main_bore = bd.Pos(cyl_xc, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(280.0, cyl_len - 320.0)
    front_gland = bd.Pos(spec.INJ_CYL_X1 - 160.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(105.0, 420.0)

    inj_cyl = (front_head + rear_head + main_barrel + int_barrel + int_cap) - [main_bore, front_gland]
    inj_cyl.label = "injection_and_intensifier_cylinder"
    inj_cyl.material = spec.mat_idra_blue()

    # 4 External high-strength cylinder tie-rods spanning cleanly between inner faces of front & rear heads
    # (X = -9,940 .. -7,560) with outer clamping nuts on the front head face!
    cyl_ties = []
    for sy in (-1, 1):
        for s_z in (-1, 1):
            cyl_ties.append(bd.Pos(cyl_xc, sy * 580.0, sz + s_z * 540.0) * bd.Rot(0, 90, 0) * bd.Cylinder(42.0, cyl_len - 720.0))
            cyl_ties.append(bd.Pos(spec.INJ_CYL_X1 + 45.0, sy * 580.0, sz + s_z * 540.0) * bd.Rot(0, 90, 0) * bd.Cylinder(62.0, 90.0))
    cyl_tie_grp = bd.Compound(children=cyl_ties, label="injection_cylinder_tie_rods")
    cyl_tie_grp.material = spec.mat_machined_steel()

    # -------------------------------------------------------------------------
    # 4. Close-Coupled 5S High-Flow Servo Valve Manifold Block
    # -------------------------------------------------------------------------
    # Sits cleanly directly atop the injection/intensifier cylinder heads (Z = sz + 680 .. sz + 1380)
    man_z0 = sz + 680.0  # 3,580 mm
    man_block = _box_xyz(-10450.0, -7650.0, -620.0, 620.0, man_z0, man_z0 + 640.0)
    # 6x Massive high-flow 2-way proportional cartridge servo valves mounted vertically on manifold top
    valves = []
    for xv in (-10050.0, -9250.0, -8450.0):
        for sy in (-1, 1):
            valves.append(bd.Pos(xv, sy * 320.0, man_z0 + 640.0 + 165.0) * bd.Cylinder(145.0, 330.0))
            valves.append(_box_xyz(xv - 95, xv + 95, sy * 320 - 95, sy * 320 + 95, man_z0 + 970.0, man_z0 + 1140.0))
    for v in valves:
        man_block = man_block + v
    man_block.label = "servo_5s_valve_manifold"
    man_block.material = spec.mat_machined_steel()

    # -------------------------------------------------------------------------
    # 5. 8-Vessel High-Pressure Piston Accumulator & Nitrogen Backup Battery Bank
    # -------------------------------------------------------------------------
    rack_z0 = spec.RAIL_BASE_Z  # 1,150 mm

    # 4x Crimson High-Pressure Hydraulic Piston Accumulators (OD 540 mm, R=270 mm, Z = 1350 .. 5750 mm)
    #   Top neck ends at z1 + 100 = 5,850 mm
    red_positions = (
        (-11050.0, -1080.0),
        (-11050.0, +1080.0),
        (-12250.0, -380.0),
        (-12250.0, +380.0),
    )
    red_vessels = []
    for idx, (vx, vy) in enumerate(red_positions):
        v = _vertical_pressure_vessel(vx, vy, rack_z0 + 200.0, 5750.0, 270.0)
        v.label = f"hydraulic_accumulator_{idx + 1}"
        v.material = spec.mat_accum_red()
        red_vessels.append(v)

    # 4x Teal High-Pressure Nitrogen Gas Backup Vessels (OD 520 mm, R=260 mm, Z = 1350 .. 5650 mm)
    #   Top neck ends at z1 + 100 = 5,750 mm
    n2_positions = (
        (-12250.0, -1080.0),
        (-12250.0, +1080.0),
        (-13000.0, -380.0),
        (-13000.0, +380.0),
    )
    n2_vessels = []
    for idx, (vx, vy) in enumerate(n2_positions):
        v = _vertical_pressure_vessel(vx, vy, rack_z0 + 200.0, 5650.0, 260.0)
        v.label = f"nitrogen_backup_bottle_{idx + 1}"
        v.material = spec.mat_n2_teal()
        n2_vessels.append(v)

    # Welded Structural Steel Accumulator Rack Frame (fused into one clean welded frame!)
    rack_parts_clean = [
        _box_xyz(-13480.0, -10580.0, -1520.0, 1520.0, rack_z0, rack_z0 + 200.0),
        *[_box_xyz(xc_col - 85, xc_col + 85, sy * 1440 - 75, sy * 1440 + 75, rack_z0 + 200.0, 5350.0)
          for xc_col in (-13390.0, -11950.0, -10665.0) for sy in (-1, 1)],
        *[_box_xyz(-13475.0, -10580.0, sy * 1440 - 65, sy * 1440 + 65, zb - 70, zb + 70)
          for sy in (-1, 1) for zb in (3250.0, 5150.0)],
        *[_box_xyz(-13460.0, -13320.0, -1365.0, 1365.0, zb - 70, zb + 70) for zb in (3250.0, 5150.0)],
        _box_xyz(-11710.0, -11590.0, -1365.0, 1365.0, 5080.0, 5220.0),
    ]
    accum_rack = _fuse_all(rack_parts_clean)
    accum_rack.label = "accumulator_rack_frame"
    accum_rack.material = spec.mat_bed_anthracite()

    # Brass Charging Valve Heads mounted cleanly ON TOP of each vessel neck (zero overlap!)
    # Red neck top = 5,850 mm -> brass valve Z = 5,850 .. 5,910 mm
    # N2 neck top  = 5,750 mm -> brass valve Z = 5,750 .. 5,810 mm
    valve_heads = []
    for vx, vy in red_positions:
        valve_heads.append(bd.Pos(vx, vy, 5880.0) * bd.Cylinder(58.0, 60.0))
    for vx, vy in n2_positions:
        valve_heads.append(bd.Pos(vx, vy, 5780.0) * bd.Cylinder(58.0, 60.0))
    brass_heads = bd.Compound(children=valve_heads, label="accumulator_charging_valves")
    brass_heads.material = spec.mat_brass_fitting()

    # Welded High-Pressure Nitrogen Overhead Header (Z = 6,020 mm) & Hydraulic Oil Collector Pipes
    n2_header_parts = [
        bd.Pos(-12250.0, 0, 6020.0) * bd.Rot(90, 0, 0) * bd.Cylinder(52.0, 2240.0),
        bd.Pos(-13000.0, 0, 6020.0) * bd.Rot(90, 0, 0) * bd.Cylinder(52.0, 840.0),
        bd.Pos(-11050.0, 0, 6020.0) * bd.Rot(90, 0, 0) * bd.Cylinder(52.0, 2240.0),
        *[bd.Pos(-12025.0, sy * 380.0, 6020.0) * bd.Rot(0, 90, 0) * bd.Cylinder(52.0, 2000.0) for sy in (-1, 1)],
        *[bd.Pos(vx, vy, 5965.0) * bd.Cylinder(38.0, 110.0) for vx, vy in red_positions],
        *[bd.Pos(vx, vy, 5915.0) * bd.Cylinder(38.0, 210.0) for vx, vy in n2_positions],
    ]
    n2_header = _fuse_all(n2_header_parts)
    n2_header.label = "accumulator_n2_header"
    n2_header.material = spec.mat_dark_pipe()

    # Hydraulic oil discharge elbows bridging flanking Red accumulators (front face X=-10,780) -> 5S Manifold (side face Y=+/-620, Z=3,900)
    oil_pipes = []
    for sy in (-1, 1):
        p_x = bd.Pos(-10510.0, sy * 1080.0, 3900.0) * bd.Rot(0, 90, 0) * bd.Cylinder(68.0, 540.0)
        p_elbow = bd.Pos(-10240.0, sy * 1080.0, 3900.0) * bd.Sphere(68.0)
        p_y = bd.Pos(-10240.0, sy * 850.0, 3900.0) * bd.Rot(90, 0, 0) * bd.Cylinder(68.0, 460.0)
        oil_pipes.append(p_x + p_elbow + p_y)
    hp_piping = bd.Compound(children=[n2_header] + oil_pipes, label="accumulator_high_pressure_piping")
    hp_piping.material = spec.mat_dark_pipe()

    return bd.Compound(
        children=[
            shot_sleeve,
            jacket,
            yoke,
            inj_tb_grp,
            inj_supports,
            inj_cyl,
            cyl_tie_grp,
            man_block,
            accum_rack,
            *red_vessels,
            *n2_vessels,
            hp_piping,
            brass_heads,
        ],
        label="injection_unit_stationary",
    )


@model
def injection_plunger():
    """Articulated Cold-Chamber Injection Plunger Assembly:
    - Beryllium-Copper Plunger Tip (Ø294 mm inside Ø300 mm shot sleeve)
    - Hard-Chrome Injection Plunger Rod (Ø170 mm)
    - Quick-Disconnect Split Coupling Muff (travels cleanly across open coupling bay)
    - Internal Hydraulic Drive Piston (Ø540 mm inside Ø560 mm main injection cylinder)

    Built at retracted (stroke = 0) position; advances +X up to 1,800 mm during injection!
    """
    sz = spec.SHOT_Z

    # Beryllium-Copper Plunger Tip just behind the ladle pour hole (X = -4,180 .. -3,940 mm)
    tip = bd.Pos(-4060.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.PLUNGER_TIP_DIA / 2.0, 240.0)
    tip.label = "beryllium_copper_plunger_tip"
    tip.material = spec.mat_copper_tip()

    # Hard-Chrome Plunger Rod running from Tip (-4,180) to Hydraulic Piston (-9,760)
    rod_x0 = -9760.0
    rod_x1 = -4180.0
    rod = bd.Pos((rod_x0 + rod_x1) / 2.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.PLUNGER_ROD_DIA / 2.0, rod_x1 - rod_x0)
    # Main Hydraulic Piston Head inside hollow Ø560 mm injection cylinder bore (X = -10,000 .. -9,760 mm)
    piston = bd.Pos(-9880.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(270.0, 240.0)
    rod_full = rod + piston
    rod_full.label = "injection_plunger_rod"
    rod_full.material = spec.mat_chrome_rod()

    # Quick-Disconnect Split Coupling Collar positioned near rear of open coupling bay (X = -7,060 .. -6,740 mm)
    # At max stroke (+1,800 mm) moves to X = -5,260 .. -4,940 mm -> 90 mm clear of Front Yoke (-4,850 mm)!
    muff = (
        bd.Pos(-6900.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(145.0, 320.0)
        - bd.Pos(-6900.0, 0, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.PLUNGER_ROD_DIA / 2.0 + 1.0, 340.0)
    )
    muff.label = "plunger_quick_coupling"
    muff.material = spec.mat_toggle_gunmetal()

    return bd.Compound(children=[tip, rod_full, muff], label="injection_plunger_assembly")


if __name__ == "__main__":
    injection_unit_stationary()
    injection_plunger()
