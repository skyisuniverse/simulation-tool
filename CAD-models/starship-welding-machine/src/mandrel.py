"""Internal Expanding Copper-Backed Mandrel ("Starship Spider Jig").

Mounts on the fixed central floor pedestal inside the annular turntable pit,
raising/lowering along a central 1.36 m column and synchronously expanding
8 radial telescoping arms with curved water-cooled copper backing shoes and
argon root-purge channels against the inner wall of the 9 m Starship ring.
"""

import math

import build123d as bd
from cad import model

from lib import spec


def _annular_sector_solid(
    r_in: float,
    r_out: float,
    arc_deg: float,
    height: float,
    z_bot: float,
    center_angle_deg: float = 0.0,
):
    """Exact analytic extruded annular arc segment centered at center_angle_deg."""
    a0 = center_angle_deg - arc_deg / 2.0
    a1 = center_angle_deg + arc_deg / 2.0
    r0 = math.radians(a0)
    r1 = math.radians(a1)
    rm = math.radians(center_angle_deg)

    p_in0 = (r_in * math.cos(r0), r_in * math.sin(r0))
    p_out0 = (r_out * math.cos(r0), r_out * math.sin(r0))
    p_outm = (r_out * math.cos(rm), r_out * math.sin(rm))
    p_out1 = (r_out * math.cos(r1), r_out * math.sin(r1))
    p_in1 = (r_in * math.cos(r1), r_in * math.sin(r1))
    p_inm = (r_in * math.cos(rm), r_in * math.sin(rm))

    e1 = bd.Line(p_in0, p_out0)
    e2 = bd.ThreePointArc(p_out0, p_outm, p_out1)
    e3 = bd.Line(p_out1, p_in1)
    e4 = bd.ThreePointArc(p_in1, p_inm, p_in0)
    wire = bd.Wire([e1, e2, e3, e4])
    face = bd.Face(wire)
    return bd.Pos(0, 0, z_bot) * bd.extrude(face, height, dir=(0, 0, 1))


@model
def mandrel_mast():
    """Fixed central mast column, floor base flange, gussets, 4 vertical guide rails, and lift drive."""
    parts = []

    # Heavy circular base flange bolted to concrete floor (Z = 0..80)
    base_flange = bd.Cylinder(
        spec.MAST_BASE_R,
        spec.MAST_BASE_H,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(spec.apply_look(base_flange, spec.mat_frame_dark(), label="mast_base_flange"))

    # 12 Base radial stiffening gussets (Z = 80.5..580, R = 682..1110)
    gussets = []
    for i in range(12):
        ang = 360.0 * i / 12.0
        rad = math.radians(ang)
        pts = [(682.0, 80.5), (1110.0, 80.5), (1110.0, 140.0), (682.0, 580.0)]
        face = bd.Face(bd.Wire(bd.Polyline(*pts, close=True)))
        # Sketch lies in XY; rotate into XZ plane then revolve angle around Z
        gus = (
            bd.Rot(0, 0, ang)
            * bd.Pos(0, -18.0, 0)
            * bd.Rot(90, 0, 0)
            * bd.extrude(face, 36.0, dir=(0, 0, -1))
        )
        gussets.append(spec.apply_look(gus, spec.mat_frame_mid(), label=f"mast_gusset_{i}"))
    parts.append(bd.Compound(children=gussets, label="mast_base_gussets"))

    # Central heavy steel tubular mast column (Z = 80.5..MAST_Z_TOP)
    col_h = spec.MAST_Z_TOP - 80.5
    col_outer = bd.Cylinder(
        spec.MAST_R, col_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    col_inner = bd.Cylinder(
        spec.MAST_R - 80.0, col_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    column = bd.Pos(0, 0, 80.5) * (col_outer - col_inner)
    parts.append(spec.apply_look(column, spec.mat_frame_dark(), label="mast_column"))

    # 4 Vertical precision linear guide rails at 22.5 + k*90 deg (between spider arm angles)
    rails = []
    rail_z0 = 640.0
    rail_h = spec.MAST_Z_TOP - rail_z0 - 120.0
    for i in range(4):
        ang = 22.5 + 90.0 * i
        rad = math.radians(ang)
        r_rail = spec.MAST_R + 28.0  # R = 682..734 mm (clears SPIDER_HUB_R_IN = 740 mm)
        rail = (
            bd.Pos(r_rail * math.cos(rad), r_rail * math.sin(rad), rail_z0)
            * bd.Rot(0, 0, ang)
            * bd.Box(52.0, 65.0, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        rails.append(spec.apply_look(rail, spec.mat_chrome_rod(), label=f"mast_rail_{i}"))
    parts.append(bd.Compound(children=rails, label="mast_guide_rails"))

    # Top mast cap plate & Z-elevation rotary servo drive + hydraulic/argon rotary manifold
    top_cap = bd.Pos(0, 0, spec.MAST_Z_TOP + 0.5) * bd.Cylinder(
        spec.MAST_R + 60.0, 65.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(top_cap, spec.mat_frame_mid(), label="mast_top_cap"))

    top_drive = bd.Pos(0, 0, spec.MAST_Z_TOP + 66.0) * bd.Cylinder(
        290.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(top_drive, spec.mat_servo_teal(), label="mast_z_drive"))

    argon_manifold = bd.Pos(0, 0, spec.MAST_Z_TOP + 387.0) * bd.Cylinder(
        180.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(argon_manifold, spec.mat_copper(), label="argon_rotary_manifold"))

    # Under-pit hydraulic & argon distribution vault manifold (stays inside BED_R_IN = 2400 mm!)
    pit_manifold = bd.Pos(0.0, 1520.0, 0.0) * bd.Box(
        680.0, 440.0, 290.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(pit_manifold, spec.mat_anodized_black(), label="pit_utility_manifold"))

    pit_pipe = (
        bd.Pos(0.0, 1210.0, 180.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(58.0, 174.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(pit_pipe, spec.mat_brass(), label="pit_manifold_feed"))

    return bd.Compound(children=parts, label="mandrel_mast")


def _fixed_spider_boom(angle_deg: float, idx: int):
    """One fixed radial outer guide boom + hollow hydraulic cylinder barrel on the spider hub."""
    parts = []
    # Boom runs radially from R = 1182 to R = 3660 mm (length 2478 mm), centered on Z_SEAM
    r_start = spec.SPIDER_HUB_R_OUT + 2.0
    r_end = 3660.0
    boom_len = r_end - r_start
    r_mid = (r_start + r_end) / 2.0

    # Upper and lower heavy box-channel flanges (clear central slot Z = Z_SEAM +/- 145 mm)
    for tag, dz in (("top", 195.0), ("bot", -195.0)):
        beam = (
            bd.Pos(r_mid, 0, spec.Z_SEAM + dz)
            * bd.Box(boom_len, 280.0, 90.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        parts.append(spec.apply_look(beam, spec.mat_frame_mid(), label=f"boom_{tag}_{idx}"))

    # Twin outer side guide cheek plates (leave Y = -115..+115 wide open for telescoping slider)
    for tag, dy in (("left", 132.0), ("right", -132.0)):
        cheek = (
            bd.Pos(r_mid, dy, spec.Z_SEAM)
            * bd.Box(boom_len - 40.0, 26.0, 298.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        parts.append(spec.apply_look(cheek, spec.mat_frame_dark(), label=f"boom_cheek_{tag}_{idx}"))

    # Front bronze wear-guide collar ring at R = 3661..3710 (hollow center for piston rod + side rails)
    collar_outer = bd.Box(
        48.0, 310.0, 490.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    collar_hole = bd.Box(
        52.0, 236.0, 296.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    collar = bd.Pos(r_end + 25.0, 0, spec.Z_SEAM) * (collar_outer - collar_hole)
    parts.append(spec.apply_look(collar, spec.mat_bronze(), label=f"boom_guide_collar_{idx}"))

    # Hollow hydraulic cylinder barrel centered inside boom (R = 1220..3320, R_in=58, R_out=96)
    cyl_len = 2100.0
    cyl_r0 = 1220.0
    barrel_out = bd.Cylinder(96.0, cyl_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    barrel_in = bd.Cylinder(58.0, cyl_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    barrel = (
        bd.Pos(cyl_r0, 0, spec.Z_SEAM)
        * bd.Rot(0, 90, 0)
        * (barrel_out - barrel_in)
    )
    parts.append(spec.apply_look(barrel, spec.mat_servo_teal(), label=f"hyd_barrel_{idx}"))

    # Cylinder rear clevis cap (R = 1185..1219)
    rear_cap = (
        bd.Pos(1202.0, 0, spec.Z_SEAM)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(108.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(rear_cap, spec.mat_frame_dark(), label=f"hyd_cap_{idx}"))

    # Rotate whole radial boom to its arm angle around Z
    boom = bd.Compound(children=parts, label=f"spider_boom_{idx}")
    return bd.Rot(0, 0, angle_deg) * boom


@model
def mandrel_spider_hub():
    """Vertical spider carriage hub + 8 fixed radial guide booms (moves on mandrel_z)."""
    parts = []
    z0 = spec.Z_SEAM - spec.SPIDER_HUB_H / 2.0

    # Inner hub cylinder wrapping the central mast (R = 740..840)
    hub_inner = (
        bd.Pos(0, 0, z0)
        * (
            bd.Cylinder(840.0, spec.SPIDER_HUB_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(
                spec.SPIDER_HUB_R_IN,
                spec.SPIDER_HUB_H,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    )
    parts.append(spec.apply_look(hub_inner, spec.mat_carriage_light(), label="spider_hub_core"))

    # Upper and lower heavy circular hub flange decks (R = 841..1180)
    for tag, zf in (("bot", z0), ("top", z0 + spec.SPIDER_HUB_H - 70.0)):
        flange = (
            bd.Pos(0, 0, zf)
            * (
                bd.Cylinder(
                    spec.SPIDER_HUB_R_OUT, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
                - bd.Cylinder(841.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        )
        parts.append(spec.apply_look(flange, spec.mat_frame_dark(), label=f"spider_hub_{tag}_flange"))

    # 8 Radial structural webs inside hub between flanges
    webs = []
    for i in range(spec.MANDREL_ARMS):
        ang = 360.0 * i / spec.MANDREL_ARMS + 22.5
        rad = math.radians(ang)
        web = (
            bd.Pos(1010.0 * math.cos(rad), 1010.0 * math.sin(rad), z0 + 70.5)
            * bd.Rot(0, 0, ang)
            * bd.Box(335.0, 42.0, spec.SPIDER_HUB_H - 141.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        webs.append(spec.apply_look(web, spec.mat_frame_mid(), label=f"hub_web_{i}"))
    parts.append(bd.Compound(children=webs, label="hub_webs"))

    # 4 External Linear Bearing Guide Blocks bolted above & below spider hub flanges, gripping rails
    blocks = []
    for i in range(4):
        ang = 22.5 + 90.0 * i
        rad = math.radians(ang)
        for tag, dz in (("up", spec.SPIDER_HUB_H / 2.0 + 72.0), ("dn", -(spec.SPIDER_HUB_H / 2.0 + 72.0))):
            blk = (
                bd.Pos(775.0 * math.cos(rad), 775.0 * math.sin(rad), spec.Z_SEAM + dz)
                * bd.Rot(0, 0, ang)
                * bd.Box(68.0, 128.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            )
            blocks.append(spec.apply_look(blk, spec.mat_safety_yellow(), label=f"guide_blk_{i}_{tag}"))
    parts.append(bd.Compound(children=blocks, label="hub_guide_blocks"))

    # 8 Fixed radial guide booms + hollow hydraulic barrels
    for i in range(spec.MANDREL_ARMS):
        ang = 360.0 * i / spec.MANDREL_ARMS
        parts.append(_fixed_spider_boom(ang, i))

    return bd.Compound(children=parts, label="mandrel_spider_hub")


def build_backing_shoe_arm(angle_deg: float, idx: int):
    """Build one radially-moving curved water-cooled copper backing shoe + bolster + telescoping ram,
    positioned in its as-built CLAMPED state (R_out = 4495.5 mm) at angle_deg."""
    parts = []
    z_bot = spec.Z_SEAM - spec.SHOE_HEIGHT / 2.0

    # 1. Curved Water-Cooled Copper Backing Shoe with recessed central Argon root-purge groove
    # Split cleanly into lower copper band, recessed groove backing core, and upper copper band
    # so we get an exact analytic 18mm x 6mm purge channel with zero boolean cuts!
    groove_h = 18.0
    band_h = (spec.SHOE_HEIGHT - groove_h) / 2.0
    r_cu_in = spec.SHOE_R_OUT - 38.0  # 4457.5 mm

    cu_low = _annular_sector_solid(r_cu_in, spec.SHOE_R_OUT, spec.SHOE_ARC_DEG, band_h - 0.1, z_bot)
    cu_mid = _annular_sector_solid(
        r_cu_in, spec.SHOE_R_OUT - 6.0, spec.SHOE_ARC_DEG, groove_h + 0.2, z_bot + band_h - 0.1
    )
    cu_high = _annular_sector_solid(
        r_cu_in, spec.SHOE_R_OUT, spec.SHOE_ARC_DEG, band_h - 0.1, z_bot + band_h + groove_h + 0.1
    )
    copper_shoe = cu_low + cu_mid + cu_high
    parts.append(spec.apply_look(copper_shoe, spec.mat_copper(), label=f"copper_shoe_{idx}"))

    # 2. Heavy Curved Steel Backing Bolster Saddle behind the copper shoe (R = 4385..4456.5)
    bolster = _annular_sector_solid(
        4385.0, r_cu_in - 1.0, spec.SHOE_ARC_DEG - 4.0, spec.SHOE_HEIGHT - 30.0, z_bot + 15.0
    )
    parts.append(spec.apply_look(bolster, spec.mat_frame_dark(), label=f"shoe_bolster_{idx}"))

    # 3. Upper & Lower Pneumatic Ring-Alignment Clamping Finger Bars + Actuator Standoff Posts
    for tag, z_bar, z_post in (
        ("upper", spec.Z_SEAM + spec.SHOE_HEIGHT / 2.0 + 18.0, spec.Z_SEAM + spec.SHOE_HEIGHT / 2.0 - 14.0),
        ("lower", spec.Z_SEAM - spec.SHOE_HEIGHT / 2.0 - 78.0, spec.Z_SEAM - spec.SHOE_HEIGHT / 2.0 - 17.0),
    ):
        clamp_bar = _annular_sector_solid(4426.0, spec.SHOE_R_OUT - 1.0, spec.SHOE_ARC_DEG - 8.0, 60.0, z_bar)
        parts.append(spec.apply_look(clamp_bar, spec.mat_safety_yellow(), label=f"clamp_bar_{tag}_{idx}"))
        # 4 steel actuator brackets connecting bolster cleanly to each clamping bar (zero floating!)
        for k, a_off in enumerate((-11.0, -4.0, 4.0, 11.0)):
            rad_k = math.radians(a_off)
            r_p = 4442.0
            post = (
                bd.Pos(r_p * math.cos(rad_k), r_p * math.sin(rad_k), z_post)
                * bd.Rot(0, 0, a_off)
                * bd.Box(24.0, 42.0, 31.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            parts.append(spec.apply_look(post, spec.mat_frame_mid(), label=f"clamp_post_{tag}_{idx}_{k}"))

    # 4. Central Thrust Saddle Block joining bolster to telescoping piston rod & guide bars
    # Note: R=4385 curved bolster inner face at Y=0 is X=4385; at Y=+/-100 it is X=4383.8 -> start block at 4380
    saddle = bd.Pos(4255.0, 0, spec.Z_SEAM) * bd.Box(
        245.0, 260.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(saddle, spec.mat_carriage_light(), label=f"thrust_saddle_{idx}"))

    # 5. Twin diagonal thrust braces from thrust saddle out to bolster wings (Y = +/- 145..615 mm)
    for tag, side in (("left", 1.0), ("right", -1.0)):
        brace_ang = side * 9.5
        brace = (
            bd.Pos(4290.0, side * 388.0, spec.Z_SEAM)
            * bd.Rot(0, 0, brace_ang)
            * bd.Box(68.0, 465.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        parts.append(spec.apply_look(brace, spec.mat_frame_mid(), label=f"wing_brace_{tag}_{idx}"))

    # 6. Central Hard-Chrome Hydraulic Piston Rod (R = 2600..4131, radius 48 mm)
    # Fits cleanly inside fixed hollow barrel (R_in = 58 mm, R = 1220..3320) at ALL stroke positions (0..250 mm)!
    rod_len = 1530.0
    piston_rod = (
        bd.Pos(2600.0, 0, spec.Z_SEAM)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(48.0, rod_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_look(piston_rod, spec.mat_chrome_rod(), label=f"hyd_rod_{idx}"))

    # 7. Upper & Lower Anti-Rotation Telescoping Guide Rods (Z = Z_SEAM +/- 118 mm, R = 3380..4131)
    # Wait: fixed barrel ends at R = 3320 and outer radius is 96 mm; guide rods at Z = +/- 122 mm,
    # radius 18 mm -> Z = +/-104..+/-140 (clears barrel R=96 AND boom top/bot beams at Z=+/-150,
    # and clears cheeks at Y=+/-119!). Even at full 250 mm retraction, R goes from 3380 to 3130 ->
    # STILL clears barrel (96 < 104)! Zero interference everywhere!
    for tag, dz in (("up", 122.0), ("dn", -122.0)):
        g_rod = (
            bd.Pos(3380.0, 0, spec.Z_SEAM + dz)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(18.0, 750.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(spec.apply_look(g_rod, spec.mat_chrome_rod(), label=f"guide_rod_{tag}_{idx}"))

    # 8. Water-cooling & Argon purge manifold blocks on upper/lower back of thrust saddle
    for tag, dy in (("water_in", 85.0), ("argon_in", -85.0)):
        port = bd.Pos(4190.0, dy, spec.Z_SEAM + 185.0) * bd.Box(
            90.0, 60.0, 50.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(port, spec.mat_brass(), label=f"manifold_{tag}_{idx}"))

    shoe_arm = bd.Compound(children=parts, label=f"backing_shoe_{idx}")
    return bd.Rot(0, 0, angle_deg) * shoe_arm


@model
def mandrel_assembly():
    """Standalone preview of the complete Internal Expanding Copper-Backed Mandrel."""
    mast = mandrel_mast().shape
    hub = mandrel_spider_hub().shape
    shoes = [build_backing_shoe_arm(360.0 * i / spec.MANDREL_ARMS, i) for i in range(spec.MANDREL_ARMS)]
    return bd.Compound(children=[mast, hub, *shoes], label="mandrel_assembly")


if __name__ == "__main__":
    mandrel_mast()
    mandrel_spider_hub()
    mandrel_assembly()
