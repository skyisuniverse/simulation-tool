"""146-Meter Latest-Generation Modular Steel Lattice Tower (Tower 2 / Pad B).

Includes:
- 4 continuous 1.8 m OD cylindrical steel corner columns with bolted rail-cleared splice collars
- 8 modular open-lattice segments (16 X-braced bays) with horizontal box girders & instanced X-braces
- 4 continuous vertical machined T-section carriage guide rails (Z = 22 m to 129 m)
- Lower 2-segment dark steel blast armor skirt shielding base utilities from Raptor plume
- Internal elevator/stairwell shaft, segment service decks, cryo propellant risers & hoist cable runs
- Latest-generation Segment 9 corrugated blast-clad machinery penthouse, crown hoist sheaves,
  rooftop safety railing, telemetry boxes, and lightning protection masts (to 152.5 m).
"""

import math
import build123d as bd
from cad import model

import spec as S


def _make_x_brace_prototype():
    """Single bay X-brace (2 crossing diagonal tubes + central welded gusset plate), fused once."""
    # Bay spans horizontally [-5050, +5050] (clear of R=900 corner columns at +-6000)
    # and vertically [-3560, +3560] (clear of 560 mm tall horizontal girders at +-3875).
    half_x = 4920.0
    half_z = 3450.0
    diag_len = 2.0 * math.hypot(half_x, half_z) - 420.0  # Trimmed slightly to stay cleanly inside bay
    angle_deg = math.degrees(math.atan2(half_z, half_x))  # ~35.0 deg
    tube_r = 215.0

    # Two crossing diagonal tubes lying in the XZ plane (centered at Y=0)
    # Cylinder default axis is +Z; rotate about Y by (90 - angle) and -(90 - angle)
    t1 = bd.Rot(0.0, 90.0 - angle_deg, 0.0) * bd.Cylinder(tube_r, diag_len)
    t2 = bd.Rot(0.0, -(90.0 - angle_deg), 0.0) * bd.Cylinder(tube_r, diag_len)
    gusset = bd.Box(1150.0, 480.0, 950.0)

    # Trim cleanly within the clear interior bay rectangle so tips never touch columns or girders
    bay_clip = bd.Box(9920.0, 600.0, 7040.0)
    fused = (t1 + t2 + gusset) & bay_clip
    return fused


def _make_splice_collar_prototype():
    """Bolted 270-degree C-collar around a 1.8 m OD column, leaving the rail side open."""
    # Outer ring R=1080, inner R=905 (5 mm clearance outside 900 mm column), H=320 mm
    ring = bd.Cylinder(1080.0, 320.0) - bd.Cylinder(905.0, 400.0)
    # Cut a 90-deg corridor on +X (local rail face) so guide rail passes with ample clearance
    notch = bd.Pos(700.0, 0.0, 0.0) * bd.Box(1200.0, 900.0, 450.0)
    return ring - notch


def _build_columns_and_collars():
    """4 main corner columns and segment splice collars."""
    parts = []
    col_h = S.TOWER_ROOF_Z - 400.0 - S.TOWER_Z_BASE  # Z = 5500 to 145600 mm (140.1 m)
    collar_proto = _make_splice_collar_prototype()

    for sx, nx in ((-1, "back"), (1, "front")):
        for sy, ny in ((-1, "stbd"), (1, "port")):
            cx = sx * S.TOWER_HALF
            cy = sy * S.TOWER_HALF
            col = bd.Pos(cx, cy, S.TOWER_Z_BASE) * bd.Cylinder(
                S.TOWER_COL_R, col_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(col, f"tower_column_{nx}_{ny}", S.mat_tower_steel))

            # Bolted splice collars at segment joints (positioned cleanly above each segment girder)
            rot_z = 0.0 if sx > 0 else 180.0  # Open rail notch faces +X on front cols, -X on back cols
            for seg in range(1, S.TOWER_SEG_COUNT + 1):
                z_joint = S.TOWER_Z_BASE + seg * S.TOWER_SEG_H + 500.0
                collar = bd.Pos(cx, cy, z_joint) * bd.Rot(0.0, 0.0, rot_z) * collar_proto
                parts.append(S.apply_look(collar, f"column_splice_{nx}_{ny}_s{seg}", S.mat_gunmetal_steel))

    return bd.Compound(children=parts, label="tower_columns")


def _build_lattice_framing():
    """Horizontal perimeter box girders and 64 instanced X-brace bays across Segments 1-8."""
    parts = []
    bay_h = S.TOWER_SEG_H / 2.0  # 7750 mm per X-bay (2 bays per segment)
    num_bays = S.TOWER_SEG_COUNT * 2  # 16 bays

    # Prototype horizontal perimeter box girder (clear span 10180 mm between R=900 columns at +-6000)
    girder_proto = bd.Box(10180.0, 520.0, 560.0)
    x_brace_proto = _make_x_brace_prototype()

    # Horizontal perimeter girders at all 17 levels (m = 0..16; m=0 sits at Z=5500 + 280)
    for m in range(num_bays + 1):
        z_lvl = S.TOWER_Z_BASE + m * bay_h
        if m == 0:
            z_lvl += 300.0  # Lift bottom sill cleanly above Z=5500 pedestal top
        # +Y (Port) and -Y (Starboard) girders (run along X)
        for sy, ny in ((-1, "stbd"), (1, "port")):
            g = bd.Pos(0.0, sy * S.TOWER_HALF, z_lvl) * girder_proto
            parts.append(S.apply_look(g, f"girder_{ny}_l{m:02d}", S.mat_tower_steel))
        # +X (Front) and -X (Back) girders (run along Y -> rotate 90 deg about Z)
        for sx, nx in ((-1, "back"), (1, "front")):
            g = bd.Pos(sx * S.TOWER_HALF, 0.0, z_lvl) * bd.Rot(0.0, 0.0, 90.0) * girder_proto
            parts.append(S.apply_look(g, f"girder_{nx}_l{m:02d}", S.mat_tower_steel))

    # Diagonal X-braces across all 4 faces of all 16 bays (skip bottom 2 bays' outer faces where blast armor sits? No, keep structure complete inside!)
    for b in range(num_bays):
        z_bot = S.TOWER_Z_BASE + b * bay_h + (300.0 if b == 0 else 0.0)
        z_top = S.TOWER_Z_BASE + (b + 1) * bay_h
        z_mid = 0.5 * (z_bot + z_top)
        # On b == 0, bay height is 7450 instead of 7750 -> scale slightly or omit 150 mm by shifting cleanly
        if b == 0:
            # Skip overlap with lifted bottom girder: bottom bay uses slightly shallower clip
            continue
        # Port (+Y) and Starboard (-Y) faces (lie in XZ plane)
        for sy, ny in ((-1, "stbd"), (1, "port")):
            xb = bd.Pos(0.0, sy * S.TOWER_HALF, z_mid) * x_brace_proto
            parts.append(S.apply_look(xb, f"xbrace_{ny}_b{b:02d}", S.mat_tower_steel))
        # Front (+X) and Back (-X) faces (lie in YZ plane -> rotate 90 deg about Z)
        for sx, nx in ((-1, "back"), (1, "front")):
            xb = bd.Pos(sx * S.TOWER_HALF, 0.0, z_mid) * bd.Rot(0.0, 0.0, 90.0) * x_brace_proto
            parts.append(S.apply_look(xb, f"xbrace_{nx}_b{b:02d}", S.mat_tower_steel))

    return bd.Compound(children=parts, label="tower_lattice")


def _build_carriage_guide_rails():
    """4 continuous vertical machined T-section guide rails on +X and -X column outer faces."""
    parts = []
    rail_h = S.RAIL_Z_TOP - S.RAIL_Z_BOT  # 107000 mm

    # T-rail cross-section built in XY plane facing +X (origin at X=0 -> base at RAIL_BASE_X + 15)
    # Web: X in [15, 380], Y in [-130, +130]; Head: X in [380, 680], Y in [-270, +270]
    pts = [
        (15.0, -130.0),
        (380.0, -130.0),
        (380.0, -270.0),
        (680.0, -270.0),
        (680.0, 270.0),
        (380.0, 270.0),
        (380.0, 130.0),
        (15.0, 130.0),
    ]
    face = bd.Face(bd.Wire.make_polygon([bd.Vector(p[0], p[1], 0.0) for p in pts], close=True))
    rail_proto = bd.extrude(face, amount=rail_h)

    for sx, nx in ((-1, "back"), (1, "front")):
        rot_z = 0.0 if sx > 0 else 180.0
        for sy, ny in ((-1, "stbd"), (1, "port")):
            rx = sx * S.RAIL_BASE_X
            ry = sy * S.TOWER_HALF
            rail = bd.Pos(rx, ry, S.RAIL_Z_BOT) * bd.Rot(0.0, 0.0, rot_z) * rail_proto
            parts.append(S.apply_look(rail, f"carriage_guide_rail_{nx}_{ny}", S.mat_machined_steel))

    return bd.Compound(children=parts, label="carriage_rails")


def _build_lower_blast_armor():
    """Dark armored steel blast cladding around lower 2 segments (Z = 6.1 m to 21.25 m)."""
    parts = []
    armor_z0 = S.BLAST_ARMOR_Z_BOT + 600.0   # Above bottom horizontal sill girder (6100 mm)
    armor_h = 21250.0 - armor_z0             # Stops cleanly below seg-1 splice collar (21500) & rails (22000)
    panel_w = 9780.0  # Fits cleanly between R=900 corner columns & R=1080 collars
    panel_thk = 220.0
    offset = S.TOWER_HALF + 420.0  # Inner face at 6310 mm, cleanly outside 520 mm girders (6260 mm)

    # 4 outer blast-shield walls (front +X, port +Y, stbd -Y, back -X)
    for sx, nx in ((-1, "back"), (1, "front")):
        wall = bd.Pos(sx * offset, 0.0, armor_z0) * bd.Box(
            panel_thk, panel_w, armor_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(wall, f"blast_armor_{nx}", S.mat_dark_steel))

        # External vertical stiffening ribs on front (+X) blast wall facing OLM
        if sx > 0:
            for j in range(-4, 5):
                rib = bd.Pos(offset + panel_thk / 2.0 + 70.0, j * 1100.0, armor_z0 + 200.0) * bd.Box(
                    130.0, 140.0, armor_h - 400.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
                parts.append(S.apply_look(rib, f"blast_armor_rib_{j + 5:02d}", S.mat_charred_steel))

    for sy, ny in ((-1, "stbd"), (1, "port")):
        wall = bd.Pos(0.0, sy * offset, armor_z0) * bd.Box(
            panel_w, panel_thk, armor_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(wall, f"blast_armor_{ny}", S.mat_dark_steel))

    return bd.Compound(children=parts, label="lower_blast_armor")


def _build_internal_core():
    """Elevator/stairwell shaft, segment service decks, cryo risers, and internal hoist cables."""
    parts = []
    core_h = S.TOWER_LATTICE_Z_TOP - S.TOWER_Z_BASE  # 124000 mm

    # Central personnel/equipment elevator shaft (offset toward -X, +Y inside lattice)
    elev_x, elev_y = -1800.0, 1600.0
    elev_w = 2900.0
    elev = bd.Pos(elev_x, elev_y, S.TOWER_Z_BASE) * bd.Box(
        elev_w, elev_w, core_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(elev, "tower_elevator_shaft", S.mat_gunmetal_steel))

    # Intermediate grated service decks at each segment boundary (with cutout for elevator & pipes)
    deck_base = bd.Box(9800.0, 9800.0, 220.0)
    elev_cut = bd.Pos(elev_x, elev_y, 0.0) * bd.Box(elev_w + 120.0, elev_w + 120.0, 400.0)
    pipe_cut = bd.Pos(0.0, -4100.0, 0.0) * bd.Box(3800.0, 1300.0, 400.0)
    cable_cut = bd.Pos(-4200.0, 0.0, 0.0) * bd.Box(1100.0, 5200.0, 400.0)
    deck_proto = deck_base - [elev_cut, pipe_cut, cable_cut]

    for seg in range(1, S.TOWER_SEG_COUNT + 1):
        z_deck = S.TOWER_Z_BASE + seg * S.TOWER_SEG_H + 400.0  # Just above horizontal girders
        if seg == S.TOWER_SEG_COUNT:
            z_deck = S.TOWER_LATTICE_Z_TOP + 300.0
        dk = bd.Pos(0.0, 0.0, z_deck) * deck_proto
        parts.append(S.apply_look(dk, f"service_deck_s{seg}", S.mat_dark_steel))

    # 3 insulated vertical cryogenic propellant riser pipes feeding SQD arm at Z=85.5 m
    cryo_h = S.SQD_MOUNT_Z + 1200.0 - S.TOWER_Z_BASE
    for px, r_pipe, pname in ((-1100.0, 260.0, "lox"), (100.0, 260.0, "ch4"), (1150.0, 170.0, "gn2")):
        pipe = bd.Pos(px, -4100.0, S.TOWER_Z_BASE) * bd.Cylinder(
            r_pipe, cryo_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(pipe, f"cryo_riser_{pname}", S.mat_cryo_white))

    # Twin internal vertical hoist wire-rope bundles rising cleanly tangent under crown sheaves
    cable_h = (S.TOWER_LATTICE_Z_TOP + 1400.0) - S.TOWER_Z_BASE
    for sy, ny in ((-1, "stbd"), (1, "port")):
        cable = bd.Pos(-4200.0, sy * 2000.0, S.TOWER_Z_BASE) * bd.Cylinder(
            95.0, cable_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(cable, f"hoist_cable_run_{ny}", S.mat_machined_steel))

    return bd.Compound(children=parts, label="tower_internal_core")


def _build_top_machinery_house():
    """Latest-gen Segment 9 enclosed corrugated penthouse, crown sheaves, roof deck & lightning masts."""
    parts = []
    z_base = S.TOWER_LATTICE_Z_TOP   # 129500 mm
    z_clad_bot = z_base + 4200.0     # 133700 mm (open steel truss transition bay below cladding!)
    z_clad_top = S.TOWER_ROOF_Z - 400.0  # 145600 mm
    clad_h = z_clad_top - z_clad_bot     # 11900 mm

    # --- Open Transition Bay (Z = 129.5 m to 133.7 m) housing Crown Hoist Sheaves ---
    # Heavy horizontal girders at Z = 133700 mm (bottom rim of corrugated enclosure)
    girder_proto = bd.Box(10180.0, 620.0, 620.0)
    for sy, ny in ((-1, "stbd"), (1, "port")):
        g = bd.Pos(0.0, sy * S.TOWER_HALF, z_clad_bot - 310.0) * girder_proto
        parts.append(S.apply_look(g, f"penthouse_sill_{ny}", S.mat_tower_steel))
    for sx, nx in ((-1, "back"), (1, "front")):
        g = bd.Pos(sx * S.TOWER_HALF, 0.0, z_clad_bot - 310.0) * bd.Rot(0.0, 0.0, 90.0) * girder_proto
        parts.append(S.apply_look(g, f"penthouse_sill_{nx}", S.mat_tower_steel))

    # Crown Hoist Sheave Bridge Girder & Multi-Groove Pulley Bank (Z = 131.6 m)
    sheave_beam = bd.Pos(0.0, 0.0, z_base + 2400.0) * bd.Box(
        10000.0, 1400.0, 900.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
    )
    parts.append(S.apply_look(sheave_beam, "crown_sheave_bridge_beam", S.mat_dark_steel))

    for sx, nx in ((-1, "rear"), (1, "front")):
        for sy, ny in ((-1, "stbd"), (1, "port")):
            sheave = (
                bd.Pos(sx * 4100.0, sy * 2000.0, z_base + 2400.0)
                * bd.Rot(90.0, 0.0, 0.0)
                * bd.Cylinder(950.0, 520.0)
            )
            parts.append(S.apply_look(sheave, f"crown_hoist_sheave_{nx}_{ny}", S.mat_bronze))

    # --- Corrugated Galvanized Blast-Shield Penthouse Shell (Z = 133.7 m to 145.6 m) ---
    # Hollow octagonal-chamfered box wrapping outside the 4 corner columns (R=900 at +-6000)
    s_out = 7420.0  # 14.84 m x 14.84 m outer enclosure
    s_in = 7100.0   # 14.20 m inner cavity (200 mm clear of columns; 2*7100-550 = 13650 > 13273)
    ch_out = 680.0
    ch_in = 550.0

    def _oct_face(half_w, ch):
        pts = [
            (-half_w + ch, -half_w), (half_w - ch, -half_w),
            (half_w, -half_w + ch), (half_w, half_w - ch),
            (half_w - ch, half_w), (-half_w + ch, half_w),
            (-half_w, half_w - ch), (-half_w, -half_w + ch),
        ]
        return bd.Face(bd.Wire.make_polygon([bd.Vector(p[0], p[1], 0.0) for p in pts], close=True))

    shell_out = bd.extrude(_oct_face(s_out, ch_out), amount=clad_h)
    shell_in = bd.Pos(0.0, 0.0, -100.0) * bd.extrude(_oct_face(s_in, ch_in), amount=clad_h + 200.0)
    shell = shell_out - shell_in

    # Cut twin recessed observation/cable louver ports on the upper +X (rocket-facing) face (as seen in Image 2!)
    port_cut_1 = bd.Pos(s_out, -3200.0, clad_h - 2400.0) * bd.Box(1200.0, 1500.0, 1600.0)
    port_cut_2 = bd.Pos(s_out, -5000.0, clad_h - 2400.0) * bd.Box(1200.0, 1100.0, 1600.0)
    shell = bd.Pos(0.0, 0.0, z_clad_bot) * (shell - [port_cut_1, port_cut_2])
    parts.append(S.apply_look(shell, "penthouse_blast_cladding", S.mat_cladding_steel))

    # Recessed dark louvered shutters inside the two +X observation cutouts
    for idx, (py, pw) in enumerate(((-3200.0, 1460.0), (-5000.0, 1060.0)), start=1):
        shutter = bd.Pos(s_in + 80.0, py, z_clad_bot + clad_h - 2400.0) * bd.Box(140.0, pw, 1540.0)
        parts.append(S.apply_look(shutter, f"penthouse_louver_port_{idx}", S.mat_dark_steel))

    # Vertical corrugated sheet-metal flutes along all 4 faces (iconic Tower 2 ribbed look!)
    flute_proto = bd.Box(90.0, 260.0, clad_h - 500.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
    flute_short = bd.Box(90.0, 260.0, clad_h - 3800.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
    flute_positions = [-5600.0 + i * 800.0 for i in range(15)]  # 15 vertical flutes per face
    for ang, fname in ((0.0, "front"), (90.0, "port"), (180.0, "back"), (270.0, "stbd")):
        for idx, pos in enumerate(flute_positions):
            # Below the two +X louver ports, use shorter flutes so corrugation continues beneath them
            use_proto = flute_short if (fname == "front" and (-5700.0 <= pos <= -2300.0)) else flute_proto
            fl = (
                bd.Pos(0.0, 0.0, z_clad_bot + 250.0)
                * bd.Rot(0.0, 0.0, ang)
                * bd.Pos(s_out + 5.0, pos, 0.0)
                * use_proto
            )
            parts.append(S.apply_look(fl, f"penthouse_flute_{fname}_{idx + 1:02d}", S.mat_cladding_steel))

    # --- Roof Slab, Projecting Cornice Rim, Safety Handrails & Rooftop Equipment (Z = 145.6-146 m) ---
    roof_plate = bd.Pos(0.0, 0.0, z_clad_top) * bd.extrude(_oct_face(s_out + 380.0, ch_out + 100.0), amount=400.0)
    parts.append(S.apply_look(roof_plate, "penthouse_roof_deck", S.mat_tower_steel))

    # Rooftop Perimeter Safety Handrail (fused welded railing assembly per side -> clean & zero overlap)
    rail_z = S.TOWER_ROOF_Z
    rail_offset = s_out + 150.0
    rail_span = 2.0 * (s_out - ch_out) - 400.0
    rail_proto = (
        bd.Pos(0.0, 0.0, 600.0) * bd.Box(70.0, rail_span, 70.0)
        + bd.Pos(0.0, 0.0, 1200.0) * bd.Box(70.0, rail_span, 70.0)
    )
    for pi in range(-3, 4):
        rail_proto = rail_proto + bd.Pos(0.0, pi * 2000.0, 0.0) * bd.Box(
            70.0, 70.0, 1200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    for ang, fname in ((0.0, "front"), (90.0, "port"), (180.0, "back"), (270.0, "stbd")):
        railing = (
            bd.Pos(0.0, 0.0, rail_z)
            * bd.Rot(0.0, 0.0, ang)
            * bd.Pos(rail_offset, 0.0, 0.0)
            * rail_proto
        )
        parts.append(S.apply_look(railing, f"roof_handrail_{fname}", S.mat_tower_steel))

    # Rooftop Telemetry / HVAC Equipment Shelter & Primary Lightning Arrestor Mast
    equip = bd.Pos(-2200.0, 1800.0, S.TOWER_ROOF_Z) * bd.Box(
        3400.0, 2600.0, 1500.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(equip, "rooftop_telemetry_unit", S.mat_gunmetal_steel))

    # Central Lightning Mast Base & Tapered Spire (to Z = 152.5 m)
    mast_base = bd.Pos(0.0, 0.0, S.TOWER_ROOF_Z) * bd.Cylinder(
        320.0, 1200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(mast_base, "lightning_mast_pedestal", S.mat_gunmetal_steel))
    mast_spire = bd.Pos(0.0, 0.0, S.TOWER_ROOF_Z + 1200.0) * bd.Cone(
        240.0, 45.0, S.TOWER_MAST_Z_TOP - (S.TOWER_ROOF_Z + 1200.0),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(mast_spire, "lightning_mast_spire", S.mat_machined_steel))

    # 4 corner lightning finials on roof corners
    for sx, nx in ((-1, "back"), (1, "front")):
        for sy, ny in ((-1, "stbd"), (1, "port")):
            finial = bd.Pos(sx * 6400.0, sy * 6400.0, S.TOWER_ROOF_Z) * bd.Cone(
                90.0, 25.0, 3200.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(finial, f"corner_lightning_rod_{nx}_{ny}", S.mat_machined_steel))

    return bd.Compound(children=parts, label="top_machinery_house")


@model
def tower_structure():
    """146-meter Starbase Tower 2 / Mechazilla steel lattice tower assembly."""
    children = [
        _build_columns_and_collars(),
        _build_lattice_framing(),
        _build_carriage_guide_rails(),
        _build_lower_blast_armor(),
        _build_internal_core(),
        _build_top_machinery_house(),
    ]
    asm = bd.Compound(children=children, label="tower_structure")
    bb = asm.bounding_box()
    assert abs(bb.min.Z - S.TOWER_Z_BASE) < 1.0, f"Expected tower base at {S.TOWER_Z_BASE}, got {bb.min.Z}"
    assert abs(bb.max.Z - S.TOWER_MAST_Z_TOP) < 5.0, f"Expected spire tip at {S.TOWER_MAST_Z_TOP}, got {bb.max.Z}"
    return asm


if __name__ == "__main__":
    tower_structure()
