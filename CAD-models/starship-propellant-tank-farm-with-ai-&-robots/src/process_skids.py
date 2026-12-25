"""Cryogenic process skids, humanoid-accessible valve manifolds, and methane flare stack
for the Autonomous Starbase Propellant Tank Farm.

Models (1:1 scale, mm, +Z up, seated at Z = 0):
- lox_pump_skid / lch4_pump_skid: Subcooler heat exchanger + 3 high-flow VFD cryo pumps
- lox_valve_manifold / lch4_valve_manifold: Autonomous & humanoid-override cryogenic valve tree
- flare_stack: 32 m derrick-supported methane boil-off & emergency detank flare stack
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from constants import COLORS, FLARE_HEIGHT


def _concrete_mat(hex_color: str):
    mat = plastics.phenolic()
    mat.pbr = mat.pbr.override(roughness=0.88, metalness=0.0)
    return mat, hex_color


def _build_pump_subcooler_skid(fluid: str) -> bd.Compound:
    is_lox = fluid.upper() == "LOX"
    accent_hex = COLORS["lox_blue"] if is_lox else COLORS["lch4_orange"]
    tag = "lox" if is_lox else "lch4"

    # 1. Heavy structural steel skid base with perimeter safety curbing (6000 x 8000 x 450)
    base_slab = bd.Box(
        6_000.0,
        8_000.0,
        360.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    base_slab.label = f"{tag}_skid_base"
    base_slab.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")

    # Yellow hazard perimeter bumper strips (flush on Z = 360 .. 450 along edges)
    trim_l = bd.Pos(-2_920.0, 0, 360.0) * bd.Box(
        160.0,
        8_000.0,
        90.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    trim_r = bd.Pos(2_920.0, 0, 360.0) * bd.Box(
        160.0,
        8_000.0,
        90.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    safety_trim = bd.Compound(children=[trim_l, trim_r], label=f"{tag}_skid_trim")
    for t in (trim_l, trim_r):
        t.label = f"{tag}_trim_rail"
        t.material = materials.powder_coat(COLORS["safety_yellow"], finish="satin")

    # 2. Horizontal vacuum-jacketed subcooler heat exchanger vessel on West side of skid (X = -1350)
    hx_x = -1_350.0
    hx_zc = 2_100.0
    hx_r = 980.0
    hx_cyl_len = 5_000.0
    hx_cyl = bd.Pos(hx_x, -hx_cyl_len / 2.0, hx_zc) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        hx_r,
        hx_cyl_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    hx_dome_s = bd.Pos(hx_x, -hx_cyl_len / 2.0, hx_zc) * bd.Sphere(hx_r)
    hx_dome_n = bd.Pos(hx_x, hx_cyl_len / 2.0, hx_zc) * bd.Sphere(hx_r)
    subcooler = hx_cyl + [hx_dome_s, hx_dome_n]
    subcooler.label = f"{tag}_subcooler_vessel"
    subcooler.material = metals.stainless()
    subcooler.color = COLORS["stainless_bright"]

    # Subcooler cradles (Z = 360 .. 1650 with cylindrical cutout R = hx_r + 4)
    hx_cut = bd.Pos(hx_x, -hx_cyl_len / 2.0, hx_zc) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        hx_r + 4.0,
        hx_cyl_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cradles = []
    for cy in (-1_800.0, 1_800.0):
        cr = bd.Pos(hx_x, cy, 360.0) * bd.Box(
            2_100.0,
            450.0,
            1_350.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cr = cr - hx_cut
        cr.label = f"{tag}_hx_cradle"
        cr.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")
        cradles.append(cr)

    # 3. Three vertical VFD high-flow cryogenic centrifugal transfer pumps (X = +1350, Y = -2200, 0, +2200)
    # Build one shared pump solid + motor housing so B-rep is reused 3x!
    pump_ped = bd.Box(
        1_100.0,
        1_100.0,
        460.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    volute = bd.Pos(0, 0, 460.0) * bd.Cylinder(
        520.0,
        680.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    thermal_neck = bd.Pos(0, 0, 1_140.0) * bd.Cylinder(
        240.0,
        420.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pump_lower_solid = pump_ped + [volute, thermal_neck]
    pump_lower_solid.material = metals.stainless()
    pump_lower_solid.color = COLORS["stainless_brushed"]

    motor_body = bd.Pos(0, 0, 1_560.0) * bd.Cylinder(
        420.0,
        1_280.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    motor_cap = bd.Pos(0, 0, 2_840.0) * bd.Cylinder(
        340.0,
        240.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    motor_jbox = bd.Pos(420.0, 0, 2_100.0) * bd.Box(
        240.0,
        360.0,
        420.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    motor_solid = motor_body + [motor_cap, motor_jbox]
    motor_solid.material = materials.powder_coat(accent_hex, finish="satin")

    pump_units = []
    for idx, py in enumerate((-2_200.0, 0.0, 2_200.0), start=1):
        pl = bd.Pos(1_350.0, py, 360.0) * pump_lower_solid
        pm = bd.Pos(1_350.0, py, 360.0) * motor_solid
        pl.label = f"{tag}_pump_{idx}_cryo_end"
        pm.label = f"{tag}_pump_{idx}_vfd_motor"
        pump_units.append(bd.Compound(children=[pl, pm], label=f"{tag}_cryo_pump_{idx}"))

    # 4. Vacuum-jacketed suction manifold (X = +220, Z = 1160) & overhead discharge header (X = +2250, Z = 3550)
    suction_hdr = bd.Pos(220.0, 0, 1_160.0) * bd.Rot(90, 0, 0) * bd.Cylinder(210.0, 5_800.0)
    suction_branches = [
        bd.Pos(220.0, py, 1_160.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(130.0, 610.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for py in (-2_200.0, 0.0, 2_200.0)
    ]
    # Vertical discharge risers clear of pump volutes (at X = +2250) + overhead collector
    discharge_hdr = bd.Pos(2_250.0, 0, 3_620.0) * bd.Rot(90, 0, 0) * bd.Cylinder(200.0, 5_800.0)
    risers = []
    for py in (-2_200.0, 0.0, 2_200.0):
        horiz = (
            bd.Pos(1_870.0, py, 1_160.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(130.0, 380.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        vert = bd.Pos(2_250.0, py, 1_160.0) * bd.Cylinder(
            130.0,
            2_460.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        risers.extend([horiz, vert])
    piping = suction_hdr + [*suction_branches, discharge_hdr, *risers]
    piping.label = f"{tag}_skid_piping"
    piping.material = metals.stainless()
    piping.color = accent_hex

    # 5. Edge-AI Acoustic/Vibration Diagnostics Cabinet at South end of skid (Y = -3620)
    edge_cab = bd.Pos(0.0, -3_620.0, 360.0) * bd.Box(
        1_500.0,
        560.0,
        1_850.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    edge_cab.label = f"{tag}_ai_sensor_cabinet"
    edge_cab.material = materials.powder_coat(COLORS["bunker_slate"], finish="satin")

    led_strip = bd.Pos(0.0, -3_916.0, 2_020.0) * bd.Box(
        1_300.0,
        24.0,
        70.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
    )
    led_strip.label = f"{tag}_ai_status_bar"
    led_strip.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)

    return bd.Compound(
        children=[
            base_slab,
            safety_trim,
            subcooler,
            *cradles,
            *pump_units,
            piping,
            edge_cab,
            led_strip,
        ],
        label=f"{tag}_pump_subcooler_skid",
    )


def _build_valve_manifold_tree(fluid: str) -> bd.Compound:
    """Humanoid-accessible cryogenic valve manifold station (5.6 m x 2.6 m x 3.0 m).

    Handwheels sit at Y = -580, Z = 1150 mm: exact ergonomic chest/waist reach for
    our 1.85 m cryo-hardened humanoid robots standing at Y = -2150 relative to manifold.
    """
    is_lox = fluid.upper() == "LOX"
    accent_hex = COLORS["lox_blue"] if is_lox else COLORS["lch4_orange"]
    tag = "lox" if is_lox else "lch4"

    # 1. Base grating deck (Z = 0 .. 220)
    deck = bd.Box(
        5_600.0,
        2_600.0,
        220.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    deck.label = f"{tag}_manifold_deck"
    deck.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")

    # 2. Structural steel canopy portal frame (columns at X = +-2500, Y = +-950; roof at Z = 2850..3000)
    cols = []
    for cx in (-2_500.0, 2_500.0):
        for cy in (-950.0, 950.0):
            cols.append(
                bd.Pos(cx, cy, 220.0)
                * bd.Box(
                    220.0,
                    220.0,
                    2_630.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
    canopy = bd.Pos(0, 0, 2_850.0) * bd.Box(
        5_500.0,
        2_400.0,
        150.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    frame = canopy + cols
    frame.label = f"{tag}_manifold_canopy"
    frame.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")

    # 3. Main lower cryogenic distribution header (Z = 1150, Y = +200) & upper purge header (Z = 2250)
    # Segment main header between the 4 valve bodies (X = -1600, -550, +550, +1600; body R = 260) so zero overlap!
    main_segs = []
    for x0, x1 in (
        (-2_380.0, -1_860.0),
        (-1_340.0, -810.0),
        (-290.0, 290.0),
        (810.0, 1_340.0),
        (1_860.0, 2_380.0),
    ):
        xm = 0.5 * (x0 + x1)
        main_segs.append(
            bd.Pos(xm, 200.0, 1_150.0) * bd.Rot(0, 90, 0) * bd.Cylinder(210.0, x1 - x0)
        )
    purge_hdr = bd.Pos(0, 620.0, 2_320.0) * bd.Rot(0, 90, 0) * bd.Cylinder(130.0, 4_760.0)
    purge_hangers = [
        bd.Pos(sx, 620.0, 2_450.0)
        * bd.Box(
            120.0,
            120.0,
            400.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        for sx in (-1_800.0, 0.0, 1_800.0)
    ]
    hdr_supports = [
        bd.Pos(sx, 200.0, 220.0)
        * bd.Box(
            180.0,
            300.0,
            720.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        for sx in (-2_050.0, 0.0, 2_050.0)
    ]
    headers = bd.Compound(children=[*main_segs, *hdr_supports, purge_hdr, *purge_hangers], label=f"{tag}_manifold_headers")
    for ch in headers.children:
        ch.label = f"{tag}_hdr_part"
        ch.material = metals.stainless()
        ch.color = COLORS["stainless_bright"]

    # 4. Four cryogenic globe valves with top pneumatic actuators + front humanoid manual handwheels
    # Build one shared valve body + handwheel cleanly, then place 4x
    valve_body = bd.Cylinder(260.0, 480.0)
    bonnet = bd.Pos(0, 0, 240.0) * bd.Cylinder(
        110.0,
        580.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    actuator = bd.Pos(0, 0, 820.0) * bd.Cylinder(
        210.0,
        280.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Stem projecting toward -Y for humanoid handwheel (from Y = -260 to Y = -710)
    stem = bd.Pos(0, -260.0, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(
        52.0,
        450.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    v_solid = valve_body + [bonnet, actuator, stem]
    v_solid.material = metals.stainless()
    v_solid.color = COLORS["stainless_brushed"]

    # Ergonomic handwheel seated flush at stem tip Y = -540 (hub Y = -570..-510 -> stem ends at -510!)
    rim = bd.Rot(90, 0, 0) * bd.Torus(195.0, 24.0)
    hub = bd.Rot(90, 0, 0) * bd.Cylinder(58.0, 60.0)
    spoke_h = bd.Box(380.0, 28.0, 28.0)
    spoke_v = bd.Box(28.0, 28.0, 380.0)
    wheel_solid = rim + [hub, spoke_h, spoke_v]
    wheel_solid.material = materials.powder_coat(accent_hex, finish="satin")

    valves = []
    for idx, vx in enumerate((-1_600.0, -550.0, 550.0, 1_600.0), start=1):
        vb = bd.Pos(vx, 200.0, 1_150.0) * v_solid
        vw = bd.Pos(vx, -540.0, 1_150.0) * wheel_solid
        vb.label = f"{tag}_cryo_valve_{idx}"
        vw.label = f"{tag}_handwheel_{idx}"
        valves.extend([vb, vw])

    # 5. Center AI Vision Fiducial & Telemetry Display mounted on vertical mast from deck (Z = 220..1530)
    panel_box = bd.Pos(0, -260.0, 1_780.0) * bd.Box(680.0, 160.0, 500.0)
    panel_post = bd.Pos(0, -260.0, 220.0) * bd.Box(
        110.0,
        110.0,
        1_310.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    panel = panel_box + panel_post
    panel.label = f"{tag}_fiducial_panel"
    panel.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")

    screen = bd.Pos(0, -352.0, 1_780.0) * bd.Box(580.0, 16.0, 360.0)
    screen.label = f"{tag}_telemetry_screen"
    screen.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)

    return bd.Compound(
        children=[deck, frame, headers, *valves, panel, screen],
        label=f"{tag}_valve_manifold",
    )


def _build_flare_stack() -> bd.Compound:
    """32 m Methane Boil-Off & Emergency Detank Derrick Flare Stack."""
    # 1. Concrete foundation pad (5400 x 5400 x 600)
    pad = bd.Box(
        5_400.0,
        5_400.0,
        600.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pad.label = "flare_pad"
    pad.material, pad.color = _concrete_mat(COLORS["concrete_dark"])

    # 2. Liquid Methane Knock-Out Drum at base (X = -1550, Y = 0, len = 2100 -> clear of derrick legs!)
    ko_drum = bd.Pos(-1_550.0, 0, 1_550.0) * bd.Rot(90, 0, 0) * bd.Cylinder(680.0, 2_100.0)
    ko_saddles = [
        bd.Pos(-1_550.0, sy, 600.0)
        * bd.Box(
            1_200.0,
            260.0,
            520.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        for sy in (-700.0, 700.0)
    ]
    # Feed pipe stops at X = -312 (tangent outside riser R = 310)
    ko_feed = bd.Pos(-870.0, 0, 1_550.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        200.0,
        558.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ko_unit = ko_drum + [*ko_saddles, ko_feed]
    ko_unit.label = "knockout_drum"
    ko_unit.material = materials.powder_coat(COLORS["cryo_white"], finish="satin")

    # 3. Central Stainless Flare Riser Pipe (Z = 600 .. 30800, R = 310)
    riser_h = FLARE_HEIGHT - 1_800.0
    riser = bd.Pos(0, 0, 600.0) * bd.Cylinder(
        310.0,
        riser_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    riser.label = "flare_riser_pipe"
    riser.material = metals.stainless()
    riser.color = COLORS["stainless_brushed"]

    # 4. 4-Legged Tapered Steel Derrick Structure (Z = 600 .. 28600)
    # Build 4 tilted tubular legs + 6 horizontal collar frames (fused as one structural derrick)
    derrick_parts = []
    z0, z1 = 600.0, 28_600.0
    r0, r1 = 2_100.0, 820.0
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        ang = math.radians(ang_deg)
        p0 = bd.Vector(r0 * math.cos(ang), r0 * math.sin(ang), z0)
        p1 = bd.Vector(r1 * math.cos(ang), r1 * math.sin(ang), z1)
        vec = p1 - p0
        length = vec.length
        # Compute plane normal along vec
        plane = bd.Plane(origin=p0, z_dir=vec.normalized())
        leg = plane * bd.Cylinder(
            105.0,
            length,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        derrick_parts.append(leg)

    for k in range(1, 7):
        frac = k / 6.0
        zk = z0 + frac * (z1 - z0)
        rk = r0 + frac * (r1 - r0)
        side = rk * math.sqrt(2.0)
        ring_outer = bd.Pos(0, 0, zk) * bd.Box(side + 140.0, side + 140.0, 180.0)
        ring_inner = bd.Pos(0, 0, zk) * bd.Box(side - 140.0, side - 140.0, 220.0)
        derrick_parts.append(ring_outer - ring_inner)

    derrick = derrick_parts[0] + derrick_parts[1:]
    # Trim angled leg undersides flush at Z = 600 so they seat cleanly on flare_pad
    derrick = derrick - bd.Box(
        6_000.0,
        6_000.0,
        600.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    derrick.label = "flare_derrick"
    derrick.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")

    # 5. Sonic Flare Burner Tip, Aviation Orange Shroud & Pilot Igniters (Z = 30800 .. 32000)
    z_tip = 600.0 + riser_h
    shroud = bd.Pos(0, 0, z_tip) * bd.Cone(
        480.0,
        360.0,
        1_200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    shroud.label = "flare_burner_tip"
    shroud.material = materials.powder_coat(COLORS["flare_tip"], finish="satin")

    return bd.Compound(
        children=[pad, ko_unit, riser, derrick, shroud],
        label="methane_flare_stack",
    )


@model
def lox_pump_skid():
    return _build_pump_subcooler_skid("LOX")


@model
def lch4_pump_skid():
    return _build_pump_subcooler_skid("LCH4")


@model
def lox_valve_manifold():
    return _build_valve_manifold_tree("LOX")


@model
def lch4_valve_manifold():
    return _build_valve_manifold_tree("LCH4")


@model
def flare_stack():
    return _build_flare_stack()


if __name__ == "__main__":
    lox_pump_skid()
    lch4_pump_skid()
    lox_valve_manifold()
    lch4_valve_manifold()
    flare_stack()
