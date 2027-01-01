"""Multi-zone hydroponic & aeroponic vertical growing systems with dynamic 8-band LEDs:
  - Zone A: High-Pressure Aeroponic (HPA) Vertical Leafy-Green & Herb Towers + Vertical LEDs
  - Zone B: 5-Tier Everbearing Strawberry Cascading NFT/Aeroponic Racks + Tier LEDs
  - Zone C: High-Wire Precision Drip Coco-Coir Vine Bays (Cherry Tomatoes & Peppers) + Inter-Canopy LEDs
"""

import math
import build123d as bd
from bd_materials import plastics
from cad import model
from cad.build123d import materials as cad_mat

import spec


def _box_between(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _led_emissive_mat(hex_color, intensity=1.4):
    mat = plastics.pc()
    mat.pbr = mat.pbr.override(
        roughness=0.25,
        emissive=hex_color,
        emissive_intensity=intensity,
    )
    return mat


def _build_single_aeroponic_column():
    """One 4.6 m tall food-grade white aeroponic column with spiral leafy-green rosettes."""
    parts = []
    white_mat = plastics.pe()
    leaf_fresh = plastics.pe()
    leaf_lime = plastics.pe()

    # Main cylindrical column (Z = 350 .. 4950, height = 4600, radius = 105)
    col_body = bd.Pos(0, 0, 2650.0) * bd.Cylinder(radius=105.0, height=4600.0)
    spec.apply_look(col_body, "tower_column", spec.COL_WHITE_FOOD, white_mat)
    parts.append(col_body)

    # Top high-pressure misting nozzle manifold cap (Z = 4950 .. 5080)
    cap = bd.Pos(0, 0, 5015.0) * bd.Cylinder(radius=122.0, height=130.0)
    spec.apply_look(cap, "mist_cap", spec.COL_ALUM_FRAME)
    parts.append(cap)

    # 10 staggered tiers of vibrant lettuce/herb foliage clusters around the column
    for tier in range(10):
        zt = 650.0 + tier * 420.0
        angle_offset = (tier % 2) * 45.0
        for k in range(4):
            ang = math.radians(angle_offset + k * 90.0)
            px = math.cos(ang) * 195.0
            py = math.sin(ang) * 195.0
            # Stylized leafy rosette head cleanly clearing the Ø210 mm column wall (195 - 88 = 107 > 105)
            rosette = bd.Pos(px, py, zt) * bd.Sphere(radius=88.0)
            col = spec.COL_LEAF_FRESH if (tier + k) % 2 == 0 else spec.COL_LEAF_LIME
            mat = leaf_fresh if (tier + k) % 2 == 0 else leaf_lime
            spec.apply_look(rosette, f"leaf_head_{tier}_{k}", col, mat)
            parts.append(rosette)

    return bd.Compound(children=parts, label="aeroponic_column")


def _build_vertical_led_bar(height=4500.0, z_bottom=400.0, emitter_hex=spec.COL_LED_SPECTRUM):
    """Liquid-cooled extruded aluminum vertical 8-band SpectraSync LED light bar."""
    zc = z_bottom + height / 2.0
    alum = cad_mat.anodized("silver")
    led_mat = _led_emissive_mat(emitter_hex, intensity=1.6)

    spine = bd.Pos(0, 0, zc) * bd.Box(36.0, 26.0, height)
    spec.apply_look(spine, "led_liquid_spine", spec.COL_ALUM_FRAME, alum)

    # Dual opposing optical diffuser strips
    strip_p = bd.Pos(0, 18.0, zc) * bd.Box(28.0, 10.0, height - 80.0)
    strip_n = bd.Pos(0, -18.0, zc) * bd.Box(28.0, 10.0, height - 80.0)
    spec.apply_look(strip_p, "led_emitter_pos", emitter_hex, led_mat)
    spec.apply_look(strip_n, "led_emitter_neg", emitter_hex, led_mat)

    return bd.Compound(children=[spine, strip_p, strip_n], label="vertical_led_bar")


@model
def zone_a_aeroponic_row():
    """One 6.4 m long double-sided vertical aeroponic tower row (14 columns + liquid-cooled LEDs)."""
    parts = []
    alum = cad_mat.anodized("silver")
    white_mat = plastics.pe()

    # Gravity-return drainage plinth trough (X in [-3200, +3200], Y in [-680, +680], Z in [0, 350])
    plinth = _box_between(-3200.0, 3200.0, -680.0, 680.0, 0.0, 350.0)
    spec.apply_look(plinth, "aeroponic_drain_plinth", spec.COL_WHITE_FOOD, white_mat)
    parts.append(plinth)

    # Overhead structural header & high-pressure mist supply manifold (Z = 5080 .. 5220)
    header = _box_between(-3200.0, 3200.0, -520.0, 520.0, 5080.0, 5180.0)
    spec.apply_look(header, "mist_header_frame", spec.COL_ALUM_FRAME, alum)
    parts.append(header)

    # 7 pairs of vertical columns (14 per row -> 70 columns across Zone A!)
    col_unit = _build_single_aeroponic_column()
    col_xs = [-2700.0 + i * 900.0 for i in range(7)]
    for i, cx in enumerate(col_xs):
        for tag, cy in (("s", -360.0), ("n", 360.0)):
            placed = bd.Pos(cx, cy, 0.0) * col_unit
            placed.label = f"col_{i}_{tag}"
            parts.append(placed)

    # Vertical inter-column SpectraSync LED bars (between columns along center & outer edges)
    led_unit = _build_vertical_led_bar(height=4520.0, z_bottom=400.0, emitter_hex=spec.COL_LED_SPECTRUM)
    led_xs = [-2250.0 + i * 900.0 for i in range(6)]
    for i, lx in enumerate(led_xs):
        for tag, ly in (("mid", 0.0), ("south", -640.0), ("north", 640.0)):
            lbar = bd.Pos(lx, ly, 0.0) * led_unit
            lbar.label = f"led_bar_{i}_{tag}"
            parts.append(lbar)

    return bd.Compound(children=parts, label="zone_a_aeroponic_row")


@model
def zone_b_strawberry_row():
    """One 6.4 m long 5-tier cascading everbearing strawberry NFT/aeroponic rack with LEDs."""
    parts = []
    alum = cad_mat.anodized("silver")
    white_mat = plastics.pe()
    led_mat = _led_emissive_mat(spec.COL_LED_WARM, intensity=1.4)

    # 4 vertical anodized aluminum structural portal frames along X
    frame_xs = (-3150.0, -1050.0, 1050.0, 3150.0)
    for i, fx in enumerate(frame_xs):
        for tag, fy in (("s", -690.0), ("n", 690.0)):
            post = _box_between(fx - 35.0, fx + 35.0, fy - 35.0, fy + 35.0, 0.0, 5050.0)
            spec.apply_look(post, f"rack_post_{i}_{tag}", spec.COL_ALUM_FRAME, alum)
            parts.append(post)
        # Top tie bar
        top_bar = _box_between(fx - 35.0, fx + 35.0, -655.0, 655.0, 4980.0, 5050.0)
        spec.apply_look(top_bar, f"rack_top_tie_{i}", spec.COL_ALUM_FRAME, alum)
        parts.append(top_bar)

    # 5 vertical growing tiers
    tier_zs = (550.0, 1450.0, 2350.0, 3250.0, 4150.0)
    gutter_ys = (-480.0, 0.0, 480.0)

    for t_idx, tz in enumerate(tier_zs):
        # Cross support rails under gutters
        for f_idx, fx in enumerate(frame_xs):
            cross = _box_between(fx - 28.0, fx + 28.0, -655.0, 655.0, tz - 50.0, tz)
            spec.apply_look(cross, f"tier_{t_idx}_cross_{f_idx}", spec.COL_ALUM_LIGHT, alum)
            parts.append(cross)

        # 3 parallel white NFT/aeroponic strawberry gutters per tier
        for g_idx, gy in enumerate(gutter_ys):
            gutter = _box_between(-3100.0, 3100.0, gy - 115.0, gy + 115.0, tz, tz + 140.0)
            spec.apply_look(gutter, f"tier_{t_idx}_gutter_{g_idx}", spec.COL_WHITE_FOOD, white_mat)
            parts.append(gutter)

            # Continuous lush strawberry foliage hedge mound above gutter
            foliage = _box_between(-3000.0, 3000.0, gy - 145.0, gy + 145.0, tz + 140.0, tz + 340.0)
            spec.apply_look(foliage, f"tier_{t_idx}_foliage_{g_idx}", spec.COL_LEAF_DEEP)
            parts.append(foliage)

            # Hanging ripe ruby-red strawberries on the outer aisle edges (pickable by humanoids!)
            if g_idx in (0, 2):
                edge_y = gy - 188.0 if g_idx == 0 else gy + 188.0
                for b_idx in range(10):
                    bx = -2700.0 + b_idx * 600.0
                    berry = bd.Pos(bx, edge_y, tz + 165.0) * bd.Sphere(radius=38.0)
                    spec.apply_look(berry, f"berry_{t_idx}_{g_idx}_{b_idx}", spec.COL_STRAWBERRY)
                    parts.append(berry)

        # Overhead dynamic LED bar array illuminating this tier (mounted 720 mm above gutter)
        led_z = tz + 760.0
        for l_idx, ly in enumerate((-420.0, 0.0, 420.0)):
            led_bar = _box_between(-3080.0, 3080.0, ly - 32.0, ly + 32.0, led_z, led_z + 36.0)
            spec.apply_look(led_bar, f"tier_{t_idx}_led_{l_idx}", spec.COL_LED_WARM, led_mat)
            parts.append(led_bar)

    return bd.Compound(children=parts, label="zone_b_strawberry_row")


@model
def zone_c_vine_row():
    """One 6.8 m long high-wire hydroponic tomato & sweet-pepper bay with inter-canopy LEDs."""
    parts = []
    alum = cad_mat.anodized("silver")
    steel = cad_mat.brushed()
    led_mat = _led_emissive_mat(spec.COL_LED_SPECTRUM, intensity=1.4)
    led_top_mat = _led_emissive_mat(spec.COL_LED_WARM, intensity=1.3)

    # 4 high-wire trellis portal arches along X (Z = 0..5050)
    portal_xs = (-3350.0, -1120.0, 1120.0, 3350.0)
    for i, px in enumerate(portal_xs):
        for tag, py in (("s", -620.0), ("n", 620.0)):
            post = _box_between(px - 32.0, px + 32.0, py - 32.0, py + 32.0, 0.0, 5050.0)
            spec.apply_look(post, f"trellis_post_{i}_{tag}", spec.COL_ALUM_FRAME, alum)
            parts.append(post)
        cross_bot = _box_between(px - 28.0, px + 28.0, -588.0, 588.0, 400.0, 450.0)
        cross_top = _box_between(px - 28.0, px + 28.0, -588.0, 588.0, 4980.0, 5050.0)
        spec.apply_look(cross_bot, f"trellis_bot_{i}", spec.COL_STAINLESS, steel)
        spec.apply_look(cross_top, f"trellis_top_{i}", spec.COL_ALUM_FRAME, alum)
        parts.extend([cross_bot, cross_top])

    # Twin elevated stainless hydroponic drainage troughs + coco-coir slabs + vine hedges
    for side_idx, gy in enumerate((-340.0, 340.0)):
        trough = _box_between(-3300.0, 3300.0, gy - 150.0, gy + 150.0, 450.0, 600.0)
        spec.apply_look(trough, f"vine_trough_{side_idx}", spec.COL_STAINLESS, steel)
        parts.append(trough)

        slab = _box_between(-3200.0, 3200.0, gy - 110.0, gy + 110.0, 600.0, 740.0)
        spec.apply_look(slab, f"coco_slab_{side_idx}", spec.COL_COCO_SLAB)
        parts.append(slab)

        # 6 vertical dwarf vine canopy columns per side (clean gaps for airflow & robotic pruning)
        for v_idx in range(6):
            vx = -2750.0 + v_idx * 1100.0
            # Main lush vine hedge segment
            vine = bd.Pos(vx, gy, 2650.0) * bd.Cylinder(radius=195.0, height=3760.0)
            col = spec.COL_LEAF_DEEP if v_idx % 2 == 0 else spec.COL_LEAF_FRESH
            spec.apply_look(vine, f"vine_canopy_{side_idx}_{v_idx}", col)
            parts.append(vine)

            # Ripening tomato (red) and sweet mini-pepper (golden) fruit clusters facing aisle
            fruit_y = gy - 252.0 if side_idx == 0 else gy + 252.0
            fruit_col = spec.COL_TOMATO if side_idx == 0 else spec.COL_PEPPER
            for fz in (1250.0, 2150.0, 3050.0, 3850.0):
                fruit = bd.Pos(vx, fruit_y, fz) * bd.Sphere(radius=54.0)
                spec.apply_look(fruit, f"fruit_{side_idx}_{v_idx}_{int(fz)}", fruit_col)
                parts.append(fruit)

    # 3 horizontal inter-canopy SpectraSync LED bars running down the center between the twin vine walls
    for iz_idx, iz in enumerate((1650.0, 2850.0, 4050.0)):
        ic_led = _box_between(-3250.0, 3250.0, -35.0, 35.0, iz, iz + 45.0)
        spec.apply_look(ic_led, f"intercanopy_led_{iz_idx}", spec.COL_LED_SPECTRUM, led_mat)
        parts.append(ic_led)

    # Overhead top-lighting LED bars at Z = 4920
    for ty_idx, ty in enumerate((-340.0, 340.0)):
        top_led = _box_between(-3250.0, 3250.0, ty - 45.0, ty + 45.0, 4920.0, 4970.0)
        spec.apply_look(top_led, f"top_led_{ty_idx}", spec.COL_LED_WARM, led_top_mat)
        parts.append(top_led)

    return bd.Compound(children=parts, label="zone_c_vine_row")


@model
def all_growing_zones():
    """Place all 5 rows across Zones A, B, and C."""
    row_a = zone_a_aeroponic_row().shape
    row_b = zone_b_strawberry_row().shape
    row_c = zone_c_vine_row().shape

    children = []
    xa_center = (spec.X_ZA_START + spec.X_ZA_END) / 2.0  # -5500
    xb_center = (spec.X_ZB_START + spec.X_ZB_END) / 2.0  # +2500
    xc_center = (spec.X_ZC_START + spec.X_ZC_END) / 2.0  # +10750

    for idx, ry in enumerate(spec.Y_ROWS, start=1):
        pa = bd.Pos(xa_center, ry, 0.0) * row_a
        pa.label = f"zone_a_row_{idx}"
        pb = bd.Pos(xb_center, ry, 0.0) * row_b
        pb.label = f"zone_b_row_{idx}"
        pc = bd.Pos(xc_center, ry, 0.0) * row_c
        pc.label = f"zone_c_row_{idx}"
        children.extend([pa, pb, pc])

    return bd.Compound(children=children, label="all_growing_zones")


if __name__ == "__main__":
    all_growing_zones()
