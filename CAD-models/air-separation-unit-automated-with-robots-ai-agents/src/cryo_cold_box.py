"""Zone 3: 38 m Cryogenic Cold Box (with Cutaway Internals), Magnetic-Bearing Turboexpander & LOX Pump Skid."""

import build123d as bd
from bd_materials import glass
from cad import model

from lib.constants import (
    COL_AI_CYAN,
    COL_CONCRETE_DARK,
    COL_CRYO_SILVER,
    COL_HSI_ORANGE,
    COL_LN2_TEAL,
    COL_LOX_BLUE,
    COL_SIL3_RED,
    COL_SPACEX_WHITE,
    COL_STEEL_DARK,
    COL_STEEL_MID,
    HUMANOID_VALVE_Z,
    Z3_COLDBOX_D,
    Z3_COLDBOX_H,
    Z3_COLDBOX_PLINTH_H,
    Z3_COLDBOX_W,
    Z3_COLDBOX_X,
    Z3_COLDBOX_Y,
    Z3_EXPANDER_X,
    Z3_EXPANDER_Y,
    Z3_HPC_DIA,
    Z3_LPC_DIA,
    Z3_PUMP_SKID_X,
    Z3_PUMP_SKID_Y,
)
from lib.primitives import (
    box_on_z,
    cryo_valve_unit,
    cyl_on_z,
    paint_aluminum,
    paint_powder,
    paint_stainless,
    pipe_run,
)


@model
def cryo_cold_box():
    """38 m Linde Double-Column Cold Box Tower + Turboexpander + Sealless LOX Pump Skid."""
    parts = []
    cx, cy = Z3_COLDBOX_X, Z3_COLDBOX_Y
    w, d, h = Z3_COLDBOX_W, Z3_COLDBOX_D, Z3_COLDBOX_H
    z0 = Z3_COLDBOX_PLINTH_H
    wall_t = 220.0

    # Concrete plinth with cold-isolation curb
    plinth = box_on_z(w + 600.0, d + 600.0, z0, cx, cy, 0.0)
    plinth.label = "cold_box_plinth"
    paint_powder(plinth, COL_CONCRETE_DARK, finish="matte")
    parts.append(plinth)

    # Structural Insulated Cold Box Shell: 3 full walls (North, East, West) + top cap + bottom band,
    # leaving a tall recessed South inspection cutaway revealing the double distillation columns & BAHX!
    shell_h = h - z0
    wall_n = box_on_z(w, wall_t, shell_h, cx, cy + d / 2.0 - wall_t / 2.0, z0)
    wall_w = box_on_z(wall_t, d - wall_t, shell_h, cx - w / 2.0 + wall_t / 2.0, cy - wall_t / 2.0, z0)
    wall_e = box_on_z(wall_t, d - wall_t, shell_h, cx + w / 2.0 - wall_t / 2.0, cy - wall_t / 2.0, z0)
    # South wall lower apron (Z0..Z0+2400) & top lintel (Z0+33000..H) + vertical corner pilasters
    s_apron = box_on_z(w - 2.0 * wall_t, wall_t, 2400.0, cx, cy - d / 2.0 + wall_t / 2.0, z0)
    s_lintel = box_on_z(w - 2.0 * wall_t, wall_t, shell_h - 33000.0, cx, cy - d / 2.0 + wall_t / 2.0, z0 + 33000.0)
    roof = box_on_z(w + 200.0, d + 200.0, 420.0, cx, cy, h)

    # External horizontal structural wind girts around N/E/W faces
    girts = None
    for gz in range(int(z0 + 5000), int(h - 2000), 5500):
        g_n = box_on_z(w + 280.0, 160.0, 220.0, cx, cy + d / 2.0 + 80.0, float(gz))
        g_w = box_on_z(160.0, d + 280.0, 220.0, cx - w / 2.0 - 80.0, cy, float(gz))
        g_e = box_on_z(160.0, d + 280.0, 220.0, cx + w / 2.0 + 80.0, cy, float(gz))
        g = g_n + g_w + g_e
        girts = g if girts is None else (girts + g)

    casing = wall_n + wall_w + wall_e + s_apron + s_lintel + roof + girts
    casing.label = "cold_box_insulated_casing"
    paint_powder(casing, COL_SPACEX_WHITE)
    parts.append(casing)

    # Transparent cutaway inspection glazing on South face (clear >250 mm air gap to internals)
    window = box_on_z(w - 2.0 * wall_t - 40.0, 40.0, 30520.0, cx, cy - d / 2.0 + wall_t / 2.0, z0 + 2440.0)
    window.label = "cold_box_cutaway_glazing"
    window.material = glass.borosilicate()
    window.color = "#A9D6E5"
    parts.append(window)

    # --- CRYOGENIC INTERNALS VISIBLE INSIDE COLD BOX ---
    # 1. High-Pressure Column (HPC, 5.7 bar, Ø 2.65 m, structured aluminum packing)
    hpc_x, hpc_y = cx + 650.0, cy + 400.0
    hpc = cyl_on_z(Z3_HPC_DIA / 2.0, 11800.0, hpc_x, hpc_y, z0 + 2200.0)
    hpc_bot = bd.Pos(hpc_x, hpc_y, z0 + 2200.0) * bd.Sphere(Z3_HPC_DIA / 2.0)
    hpc_full = hpc + hpc_bot
    hpc_full.label = "high_pressure_column_hpc"
    paint_aluminum(hpc_full, "#B8C7D6")
    parts.append(hpc_full)

    # 2. Main Condenser-Reboiler (brazed aluminum core coupling HPC top N2 to LPC sump LOX)
    cond_z = z0 + 14000.0
    cond = cyl_on_z(1580.0, 3200.0, hpc_x, hpc_y, cond_z)
    cond.label = "main_condenser_reboiler"
    paint_powder(cond, COL_LOX_BLUE)
    parts.append(cond)

    # 3. Low-Pressure Column (LPC, 1.35 bar, Ø 3.45 m, 15.5 m tall)
    lpc_z = cond_z + 3200.0
    lpc = cyl_on_z(Z3_LPC_DIA / 2.0, 14800.0, hpc_x, hpc_y, lpc_z)
    lpc_top = bd.Pos(hpc_x, hpc_y, lpc_z + 14800.0) * bd.Sphere(Z3_LPC_DIA / 2.0)
    lpc_full = lpc + lpc_top
    lpc_full.label = "low_pressure_column_lpc"
    paint_aluminum(lpc_full, "#D0DCE8")
    parts.append(lpc_full)

    # 4. Brazed Aluminum Plate-Fin Main Heat Exchanger (BAHX) core block on West side inside box
    bahx = box_on_z(1500.0, 1400.0, 7400.0, cx - 1550.0, cy - 350.0, z0 + 4800.0)
    bahx.label = "main_heat_exchanger_bahx"
    paint_powder(bahx, "#D4AF37")
    parts.append(bahx)

    # 5. Silica-Gel Hydrocarbon (C2H2) Guard Adsorber Trap
    guard = cyl_on_z(520.0, 3200.0, cx - 1550.0, cy + 1350.0, z0 + 2600.0)
    guard.label = "hydrocarbon_guard_adsorber"
    paint_powder(guard, COL_SIL3_RED)
    parts.append(guard)

    # 6. Top PSV-301 SIL-3 Relief Header & Nitrogen Vent Stack
    vent = cyl_on_z(460.0, 3400.0, cx + 650.0, cy + 400.0, h + 420.0)
    psv = cyl_on_z(240.0, 1900.0, cx - 1200.0, cy - 400.0, h + 420.0)
    relief_stack = vent + psv
    relief_stack.label = "cold_box_relief_vent_stack"
    paint_powder(relief_stack, COL_SIL3_RED)
    parts.append(relief_stack)

    # --- MAGNETIC-BEARING DUAL TURBOEXPANDER-BOOSTER SKID (SW of Cold Box) ---
    exp_base = box_on_z(4200.0, 3200.0, 420.0, Z3_EXPANDER_X, Z3_EXPANDER_Y, 0.0)
    exp_cold_1 = bd.Pos(Z3_EXPANDER_X - 850.0, Z3_EXPANDER_Y + 450.0, 1650.0) * bd.Cylinder(580.0, 1400.0).rotate(
        bd.Axis.Y, 90.0
    )
    exp_cold_2 = bd.Pos(Z3_EXPANDER_X + 850.0, Z3_EXPANDER_Y + 450.0, 1650.0) * bd.Cylinder(520.0, 1300.0).rotate(
        bd.Axis.Y, 90.0
    )
    exp_amb_cab = box_on_z(2600.0, 900.0, 1850.0, Z3_EXPANDER_X, Z3_EXPANDER_Y - 850.0, 420.0)
    expander_metal = exp_base + exp_cold_1 + exp_cold_2
    expander_metal.label = "magnetic_turboexpander_skid"
    paint_stainless(expander_metal)
    exp_amb_cab.label = "active_magnetic_bearing_controller"
    paint_powder(exp_amb_cab, COL_AI_CYAN)
    parts.extend([expander_metal, exp_amb_cab])

    # --- SEALLESS CANNED-MOTOR LOX/LN2 PUMP SKID & HUMANOID GC SAMPLE PANEL (SE of Cold Box) ---
    pump_base = box_on_z(4400.0, 3200.0, 380.0, Z3_PUMP_SKID_X, Z3_PUMP_SKID_Y, 0.0)
    # Twin 100%+100% submerged LOX pumps + 1 LN2 pump in vacuum-jacketed sumps
    lox_p1 = cyl_on_z(440.0, 2400.0, Z3_PUMP_SKID_X - 1150.0, Z3_PUMP_SKID_Y + 500.0, 380.0)
    lox_p2 = cyl_on_z(440.0, 2400.0, Z3_PUMP_SKID_X, Z3_PUMP_SKID_Y + 500.0, 380.0)
    ln2_p1 = cyl_on_z(380.0, 2200.0, Z3_PUMP_SKID_X + 1150.0, Z3_PUMP_SKID_Y + 500.0, 380.0)
    pump_skid_body = pump_base + lox_p1 + lox_p2
    pump_skid_body.label = "sealless_lox_pump_skid"
    paint_powder(pump_skid_body, COL_LOX_BLUE)
    ln2_p1.label = "sealless_ln2_pump"
    paint_powder(ln2_p1, COL_LN2_TEAL)
    parts.extend([pump_skid_body, ln2_p1])

    # Online Gas Chromatograph (GC) Trace Acetylene Analyzer & Humanoid Grab-Sample Panel facing South
    gc_panel = box_on_z(1500.0, 620.0, 1750.0, Z3_PUMP_SKID_X - 950.0, Z3_PUMP_SKID_Y - 1050.0, 380.0)
    gc_panel.label = "gc_acetylene_analyzer_panel"
    paint_powder(gc_panel, COL_HSI_ORANGE)
    parts.append(gc_panel)

    # Humanoid extended-stem LOX isolation valves along South edge of pump skid
    parts.append(cryo_valve_unit(Z3_PUMP_SKID_X + 450.0, Z3_PUMP_SKID_Y - 1100.0, HUMANOID_VALVE_Z, "-Y", label="pump_lox_valve_1"))
    parts.append(cryo_valve_unit(Z3_PUMP_SKID_X + 1350.0, Z3_PUMP_SKID_Y - 1100.0, HUMANOID_VALVE_Z, "-Y", label="pump_ln2_valve_2"))

    # Vacuum-jacketed cryo transfer pipes linking Cold Box -> Pump Skid -> Zone 4 Storage Rack
    cb_to_pumps = pipe_run(
        [
            (cx + w / 2.0, cy - 1200.0, 3600.0),
            (Z3_PUMP_SKID_X, cy - 1200.0, 3600.0),
            (Z3_PUMP_SKID_X, Z3_PUMP_SKID_Y + 500.0, 3600.0),
            (Z3_PUMP_SKID_X, Z3_PUMP_SKID_Y + 500.0, 2780.0),
        ],
        radius=200.0,
        label="coldbox_to_lox_pumps_pipe",
        color_hex=COL_LOX_BLUE,
    )
    parts.append(cb_to_pumps)

    return bd.Compound(children=parts, label="zone3_cryo_cold_box")


if __name__ == "__main__":
    cryo_cold_box()
