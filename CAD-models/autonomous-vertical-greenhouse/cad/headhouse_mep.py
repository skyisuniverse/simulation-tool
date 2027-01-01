"""Zone 0 Headhouse, Closed-Loop Fertigation Skid, Nursery Racks, Optical Packing Line,
Edge AI Compute Core (GAIA-OS), and 4-Bay Humanoid Docking & Battery Hot-Swap Station.

Footprint: X in [-14800, -9800], Y in [-9500, +9500].
Leaves X in [-11400, -9600] clear as the primary North-South robot distribution spine.
"""

import build123d as bd
from bd_materials import plastics
from cad import model
from cad.build123d import materials as cad_mat

import spec


def _box_between(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _build_fertigation_skid():
    """Closed-loop nutrient mixing, RO/condensate tanks, UV-C/Ozone & nanobubble reactor."""
    parts = []
    steel = cad_mat.brushed()
    tank_mat = plastics.pe()
    dark_mat = cad_mat.powder_coat("RAL7016", finish="satin")

    # Stainless containment drip skid base (X in [-14600, -11800], Y in [-9200, -4500])
    skid = _box_between(-14600.0, -11800.0, -9200.0, -4500.0, 0.0, 120.0)
    spec.apply_look(skid, "fertigation_skid_base", spec.COL_STAINLESS, steel)
    parts.append(skid)

    # 4 Main vertical tanks (RO, Condensate Recovery, Mix A, Mix B)
    tank_specs = [
        ("tank_ro_water", -13950.0, -8300.0, 520.0, 2600.0, spec.COL_TANK_BLUE),
        ("tank_condensate", -12550.0, -8300.0, 520.0, 2600.0, spec.COL_TANK_TEAL),
        ("tank_mix_a", -13950.0, -6800.0, 520.0, 2400.0, spec.COL_WHITE_FOOD),
        ("tank_mix_b", -12550.0, -6800.0, 520.0, 2400.0, spec.COL_WHITE_FOOD),
    ]
    for name, tx, ty, rad, h, col in tank_specs:
        body = bd.Pos(tx, ty, 120.0 + h / 2.0) * bd.Cylinder(radius=rad, height=h)
        spec.apply_look(body, name, col, tank_mat)
        parts.append(body)

    # 3 Precision single-ion dosing & pH tanks along Y = -5400
    for idx, dx in enumerate((-14200.0, -13400.0, -12600.0), start=1):
        dosing = bd.Pos(dx, -5400.0, 120.0 + 700.0) * bd.Cylinder(radius=260.0, height=1400.0)
        spec.apply_look(dosing, f"ion_dosing_tank_{idx}", spec.COL_ALUM_LIGHT, tank_mat)
        parts.append(dosing)

    # Open twin-pillar stainless UV-C sterilization & ultrasonic nanobubble DO reactor rack
    post_l = _box_between(-14450.0, -14260.0, -4900.0, -4550.0, 122.0, 1300.0)
    post_r = _box_between(-12140.0, -11950.0, -4900.0, -4550.0, 122.0, 1300.0)
    spec.apply_look(post_l, "uvc_frame_post_l", spec.COL_STEEL_DARK, dark_mat)
    spec.apply_look(post_r, "uvc_frame_post_r", spec.COL_STEEL_DARK, dark_mat)
    parts.extend([post_l, post_r])

    for z_idx, rz in enumerate((550.0, 980.0), start=1):
        tube = bd.Pos(-13200.0, -4725.0, rz) * bd.Rot(0, 90, 0) * bd.Cylinder(radius=110.0, height=2110.0)
        spec.apply_look(tube, f"uvc_sterilizer_tube_{z_idx}", spec.COL_CYAN_ACCENT, steel)
        parts.append(tube)

    return bd.Compound(children=parts, label="fertigation_skid")


def _build_nursery_and_packing():
    """Germination propagation racks (Y in [-3800, -1000]) + optical packing line (Y in [+800, +3800])."""
    parts = []
    alum = cad_mat.anodized("silver")
    steel = cad_mat.brushed()
    led_mat = plastics.pc()
    led_mat.pbr = led_mat.pbr.override(emissive=spec.COL_LED_CYAN, emissive_intensity=1.2)

    # 2 Nursery germination racks
    for r_idx, ny in enumerate((-3200.0, -1700.0), start=1):
        # 4 corner posts
        for px in (-14500.0, -12100.0):
            for py in (ny - 450.0, ny + 450.0):
                post = _box_between(px - 25.0, px + 25.0, py - 25.0, py + 25.0, 0.0, 2650.0)
                spec.apply_look(post, f"nursery_{r_idx}_post", spec.COL_ALUM_FRAME, alum)
                parts.append(post)
        # 4 ebb-and-flow seedling trays with fresh micro-sprouts
        for tz in (450.0, 1050.0, 1650.0, 2250.0):
            tray = _box_between(-14450.0, -12150.0, ny - 420.0, ny + 420.0, tz, tz + 85.0)
            sprouts = _box_between(-14380.0, -12220.0, ny - 370.0, ny + 370.0, tz + 85.0, tz + 155.0)
            spec.apply_look(tray, f"nursery_{r_idx}_tray_{int(tz)}", spec.COL_WHITE_FOOD)
            spec.apply_look(sprouts, f"nursery_{r_idx}_sprouts_{int(tz)}", spec.COL_LEAF_LIME)
            parts.extend([tray, sprouts])

    # Cold-chain optical grading & packing conveyor (X in [-14500, -11800], Y in [+1400, +3000])
    conv_bed = _box_between(-14500.0, -11800.0, 1750.0, 2650.0, 820.0, 940.0)
    spec.apply_look(conv_bed, "packing_conveyor_bed", spec.COL_STAINLESS, steel)
    parts.append(conv_bed)

    for lx in (-14300.0, -13150.0, -12000.0):
        for ly in (1820.0, 2580.0):
            leg = _box_between(lx - 35.0, lx + 35.0, ly - 35.0, ly + 35.0, 0.0, 820.0)
            spec.apply_look(leg, f"conveyor_leg_{int(lx)}_{int(ly)}", spec.COL_STEEL_DARK)
            parts.append(leg)

    # Hyperspectral optical grading arch over conveyor
    arch_l = _box_between(-13450.0, -12850.0, 1680.0, 1750.0, 940.0, 1750.0)
    arch_r = _box_between(-13450.0, -12850.0, 2650.0, 2720.0, 940.0, 1750.0)
    arch_top = _box_between(-13450.0, -12850.0, 1680.0, 2720.0, 1750.0, 1980.0)
    spec.apply_look(arch_l, "optical_grader_l", spec.COL_AI_RACK)
    spec.apply_look(arch_r, "optical_grader_r", spec.COL_AI_RACK)
    spec.apply_look(arch_top, "optical_grader_hood", spec.COL_AI_RACK)
    parts.extend([arch_l, arch_r, arch_top])

    # Packed chilled produce totes riding on conveyor
    for c_idx, cx in enumerate((-14100.0, -13150.0, -12200.0), start=1):
        crate = _box_between(cx - 260.0, cx + 260.0, 1920.0, 2480.0, 940.0, 1220.0)
        spec.apply_look(crate, f"packed_crate_{c_idx}", spec.COL_TOTE_GREEN)
        parts.append(crate)

    return bd.Compound(children=parts, label="nursery_and_packing")


def _build_ai_core_and_robot_docks():
    """GAIA-OS local Edge AI GPU cluster + 4-bay humanoid inductive charge & hot-swap docks."""
    parts = []
    rack_mat = cad_mat.powder_coat("black", finish="matte")
    accent_mat = plastics.pc()
    accent_mat.pbr = accent_mat.pbr.override(emissive=spec.COL_CYAN_ACCENT, emissive_intensity=1.8)
    dock_mat = cad_mat.anodized("silver")

    # Twin Liquid-Cooled Edge AI Server Cabinets (X in [-14650, -13650], Y in [6600, 8800])
    for idx, ry in enumerate((7150.0, 8250.0), start=1):
        cab = _box_between(-14650.0, -13700.0, ry - 450.0, ry + 450.0, 0.0, 2300.0)
        strip = _box_between(-13700.0, -13660.0, ry - 380.0, ry - 340.0, 200.0, 2150.0)
        spec.apply_look(cab, f"gaia_ai_rack_{idx}", spec.COL_AI_RACK, rack_mat)
        spec.apply_look(strip, f"gaia_ai_led_{idx}", spec.COL_CYAN_ACCENT, accent_mat)
        parts.extend([cab, strip])

    # 4-Bay Humanoid Docking, Inductive Fast-Charge & Hot-Swap Battery Wall
    # Placed along North wall (Y in [8100, 9350], X from -13200 to -10000 -> 4 bays x 800 mm!)
    for bay_idx in range(4):
        bx = -12800.0 + bay_idx * 850.0
        # Back charging pillar & hot-swap battery magazine
        pillar = _box_between(bx - 280.0, bx + 280.0, 8750.0, 9300.0, 0.0, 2050.0)
        pad = _box_between(bx - 320.0, bx + 320.0, 7750.0, 8750.0, 0.0, 45.0)
        led = _box_between(bx - 200.0, bx + 200.0, 8720.0, 8750.0, 1820.0, 1900.0)
        spec.apply_look(pillar, f"robot_dock_pillar_{bay_idx + 1}", spec.COL_STEEL_DARK, dock_mat)
        spec.apply_look(pad, f"robot_dock_pad_{bay_idx + 1}", spec.COL_ALUM_LIGHT, dock_mat)
        spec.apply_look(led, f"robot_dock_status_{bay_idx + 1}", spec.COL_CYAN_ACCENT, accent_mat)
        parts.extend([pillar, pad, led])

    # Modular End-Effector / Dextrous Tool Carousel beside docks (X in [-14550, -13700], Y in [4600, 6100])
    tool_bench = _box_between(-14550.0, -13750.0, 4700.0, 6000.0, 0.0, 1100.0)
    spec.apply_look(tool_bench, "robot_tool_carousel", spec.COL_ALUM_FRAME, dock_mat)
    parts.append(tool_bench)

    return bd.Compound(children=parts, label="ai_core_and_docks")


@model
def zone_0_headhouse():
    """Complete Zone 0 Operations Core."""
    return bd.Compound(
        children=[
            _build_fertigation_skid(),
            _build_nursery_and_packing(),
            _build_ai_core_and_robot_docks(),
        ],
        label="zone_0_headhouse",
    )


if __name__ == "__main__":
    zone_0_headhouse()
