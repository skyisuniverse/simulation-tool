"""Twin-Column Heavy Welding Gantry, Overhead Twin Box-Girder Portal Bridge,
Fume Extraction Plenum, OSHA Maintenance Catwalk & Handrails, and Caged Ladder.
"""

import build123d as bd
from cad import model

from lib import spec


def _gantry_column(side: int, tag: str):
    """Build one massive structural box-section tower column at side = +1 (+X) or -1 (-X)."""
    parts = []
    xc = side * spec.COL_X_CENTER

    # Heavy bolted floor anchor baseplate (Z = 0..COL_BASE_H)
    base_xc = side * (spec.COL_X_CENTER + 60.0)
    base = bd.Pos(base_xc, 0, 0.0) * bd.Box(
        1300.0, 1700.0, spec.COL_BASE_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(base, spec.mat_frame_dark(), label=f"col_base_{tag}"))

    # 8 Heavy anchor bolts around baseplate perimeter
    bolts = []
    for bx in (-540.0, 540.0):
        for by in (-720.0, -240.0, 240.0, 720.0):
            bolt = bd.Pos(base_xc + bx, by, spec.COL_BASE_H + 0.5) * bd.Cylinder(
                32.0, 48.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            bolts.append(spec.apply_look(bolt, spec.mat_chrome_rod(), label=f"bolt_{bx:.0f}_{by:.0f}"))
    parts.append(bd.Compound(children=bolts, label=f"col_bolts_{tag}"))

    # Main box-section structural tower shaft (Z = COL_BASE_H+0.5 .. COL_Z_TOP)
    shaft_w = spec.COL_X_OUTER - spec.COL_X_INNER  # 840 mm
    shaft_h = spec.COL_Z_TOP - (spec.COL_BASE_H + 0.5)
    shaft = bd.Pos(xc, 0, spec.COL_BASE_H + 0.5) * bd.Box(
        shaft_w, spec.COL_Y_DEPTH, shaft_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(shaft, spec.mat_frame_dark(), label=f"col_shaft_{tag}"))

    # Architectural horizontal rib stiffener bands along column exterior (every 1100 mm)
    ribs = []
    for k, zr in enumerate((900.0, 2000.0, 3100.0, 4200.0, 5300.0)):
        # Front (+Y), Back (-Y), and Outer (+side*X) stiffener collars (inner face stays clean for rails!)
        for face_tag, dy in (("front", -spec.COL_Y_DEPTH / 2.0 - 22.0), ("back", spec.COL_Y_DEPTH / 2.0 + 22.0)):
            r = bd.Pos(xc, dy, zr) * bd.Box(
                shaft_w - 40.0, 42.0, 65.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            ribs.append(spec.apply_look(r, spec.mat_frame_mid(), label=f"rib_{k}_{face_tag}"))
    parts.append(bd.Compound(children=ribs, label=f"col_ribs_{tag}"))

    # Heavy base-to-column triangular corner gussets (front & back sides, clear of inner rails)
    gussets = []
    for face_tag, sy in (("front", -1.0), ("back", 1.0)):
        for gx in (-260.0, 260.0):
            gus = bd.Pos(xc + gx, sy * (spec.COL_Y_DEPTH / 2.0 + 135.0), spec.COL_BASE_H + 0.5) * bd.Box(
                45.0, 268.0, 460.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            gussets.append(spec.apply_look(gus, spec.mat_frame_mid(), label=f"gusset_{face_tag}_{gx:.0f}"))
    parts.append(bd.Compound(children=gussets, label=f"col_gussets_{tag}"))

    # Dual Precision Profile Linear Guide Rails on inner face (X = side*(5340..5399.5))
    # Stop at Z = 5520 mm (clears knee brace starting at 5599 mm, well above max carriage Z = 4819 mm!)
    rail_xc = side * (spec.COL_X_INNER - 30.0)
    rail_z_top = 5520.0
    rail_h = rail_z_top - spec.RAIL_Z_BOT
    for rtag, ry in (("front", -360.0), ("back", 360.0)):
        rail = bd.Pos(rail_xc, ry, spec.RAIL_Z_BOT) * bd.Box(
            58.0, 68.0, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(rail, spec.mat_chrome_rod(), label=f"z_rail_{tag}_{rtag}"))

    # Central vertical helical drive rack / ball-screw housing along inner face (Y = 0)
    rack = bd.Pos(side * (spec.COL_X_INNER - 24.0), 0.0, spec.RAIL_Z_BOT) * bd.Box(
        46.0, 84.0, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(rack, spec.mat_machined_steel(), color="#858F9A", label=f"z_rack_{tag}"))

    # Vertical Cable Energy Drag-Chain Trough mounted clear of rear column ribs (Y = 602..718)
    chain = bd.Pos(xc + side * 120.0, spec.COL_Y_DEPTH / 2.0 + 110.0, 650.0) * bd.Box(
        170.0, 114.0, 5400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(chain, spec.mat_polymer_dark(), color="#1E2226", label=f"drag_chain_{tag}"))

    # Upper Z-Axis Servo Gearmotor Drive Unit atop column (above bridge top? Put beside girder at Y=0!)
    z_motor = bd.Pos(xc, 0.0, spec.BRIDGE_Z_TOP + 28.0) * bd.Cylinder(
        165.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(z_motor, spec.mat_servo_teal(), label=f"z_servo_motor_{tag}"))

    # Warning stripe accent collar near bottom of column (Z = 560..720)
    accent = bd.Pos(xc + side * (shaft_w / 2.0 + 12.0), 0.0, 640.0) * bd.Box(
        22.0, spec.COL_Y_DEPTH - 80.0, 150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(accent, spec.mat_safety_yellow(), label=f"col_stripe_{tag}"))

    return bd.Compound(children=parts, label=f"gantry_column_{tag}")


def _overhead_bridge():
    """Twin box-girder overhead portal bridge, fume plenum, maintenance catwalk, and OSHA handrails."""
    parts = []
    span = 2.0 * spec.BRIDGE_SPAN_HALF  # 12,700 mm
    girder_h = spec.BRIDGE_Z_TOP - spec.BRIDGE_Z_BOT  # 700 mm

    # Front (-Y) and Rear (+Y) heavy structural box girders spanning OUTSIDE column shaft?
    # Note: columns reach Z = COL_Z_TOP = 6950 and span X = +/-5400..6240, Y = -550..+550!
    # So to avoid ANY overlap with the columns, span the bridge girders between the columns
    # (X = -5399..+5399) AND add outer cantilever end-caps outside X = +/-6241..6480!
    inner_span = 2.0 * (spec.COL_X_INNER - 1.0)  # 10,798 mm
    for tag, gy in (("front", -380.0), ("rear", 380.0)):
        girder = bd.Pos(0.0, gy, spec.BRIDGE_Z_BOT) * bd.Box(
            inner_span, 280.0, girder_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(girder, spec.mat_frame_dark(), label=f"bridge_girder_{tag}"))

        # Bold safety/aerospace horizontal trim fascia plate along outer faces of girders
        trim_y = gy + (-152.0 if gy < 0 else 152.0)
        trim = bd.Pos(0.0, trim_y, spec.BRIDGE_Z_BOT + girder_h * 0.5) * bd.Box(
            inner_span - 200.0, 22.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(trim, spec.mat_carriage_light(), label=f"bridge_fascia_{tag}"))

    # 9 Internal cross-diaphragm tie beams joining front and rear girders
    ties = []
    for i in range(9):
        tx = -4800.0 + i * 1200.0
        tie = bd.Pos(tx, 0.0, spec.BRIDGE_Z_BOT + 120.0) * bd.Box(
            140.0, 478.0, 460.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        ties.append(spec.apply_look(tie, spec.mat_frame_mid(), label=f"bridge_tie_{i}"))
    parts.append(bd.Compound(children=ties, label="bridge_cross_ties"))

    # Column-to-bridge heavy haunch knee braces (X = +/-4650..5399, Z = 5550..6249)
    # Well above the 2-ring Starship top (Z = 4478 mm) AND outside R = 4500 mm!
    for side, tag in ((1, "pos_x"), (-1, "neg_x")):
        for ytag, gy in (("front", -380.0), ("rear", 380.0)):
            pts = [(0.0, 0.0), (side * 650.0, 0.0), (side * 650.0, -650.0)]
            if side < 0:
                pts = list(reversed(pts))
            face = bd.Face(bd.Wire(bd.Polyline(*pts, close=True)))
            brace = (
                bd.Pos(side * (spec.COL_X_INNER - 651.0), gy + 90.0, spec.BRIDGE_Z_BOT - 1.0)
                * bd.Rot(90, 0, 0)
                * bd.extrude(face, 180.0, dir=(0, 0, 1))
            )
            parts.append(spec.apply_look(brace, spec.mat_frame_mid(), label=f"knee_brace_{tag}_{ytag}"))

    # Overhead Fume Extraction Trunk Duct clear behind rear girder & columns (Y = 820, R = 185 -> Y in [635..1005])
    # Runs from X = -6230 to +5400 and meets vertical collector box on outer rear corner of -X column!
    duct = (
        bd.Pos(-415.0, 820.0, spec.BRIDGE_Z_BOT + 360.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(185.0, 11630.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(duct, spec.mat_machined_steel(), color="#8A949E", label="fume_header_duct"))

    # Fume collector elbow box at outer rear of -X column (X = -6660..-6242, Y = 620..1020, Z = 6390..6830)
    elbow_box = bd.Pos(-6450.0, 820.0, spec.BRIDGE_Z_BOT + 360.0) * bd.Box(
        416.0, 410.0, 420.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(elbow_box, spec.mat_frame_mid(), label="fume_elbow_plenum"))

    # Vertical fume riser dropping from elbow box down to intake elbow at Z = 1520 mm
    riser = bd.Pos(-6450.0, 820.0, 1732.0) * bd.Cylinder(
        180.0, (spec.BRIDGE_Z_BOT + 148.0) - 1732.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(riser, spec.mat_machined_steel(), color="#8A949E", label="fume_vertical_riser"))

    # Lower fume transition manifold box + floor support pedestal + horizontal stub into HEPA chiller unit!
    lower_elbow = bd.Pos(-6450.0, 820.0, 1520.0) * bd.Box(
        420.0, 420.0, 420.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(lower_elbow, spec.mat_frame_mid(), label="fume_lower_elbow"))

    riser_leg = bd.Pos(-6450.0, 940.0, 0.0) * bd.Box(
        220.0, 140.0, 1308.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(riser_leg, spec.mat_frame_dark(), label="fume_riser_pedestal"))

    # Horizontal exhaust connection duct from lower_elbow (X = -6662) straight into chiller (+X face at X = -6865)
    chiller_stub = (
        bd.Pos(-6763.0, 820.0, 1520.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(175.0, 198.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(chiller_stub, spec.mat_machined_steel(), color="#8A949E", label="fume_chiller_duct"))

    # Overhead Maintenance Catwalk Deck (Z = BRIDGE_Z_TOP+1 .. +26, spanning X = -5380..+5380)
    deck = bd.Pos(0.0, 0.0, spec.BRIDGE_Z_TOP + 1.0) * bd.Box(
        inner_span - 20.0, 1120.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(deck, spec.mat_frame_mid(), label="catwalk_deck"))

    # OSHA 1,100 mm Safety Yellow Handrails along front & rear edges of the overhead catwalk
    # Mid rail and toe board mount cleanly on the outer face of vertical stanchion posts (zero overlap!)
    rails = []
    rail_span = inner_span - 140.0
    for rtag, ry, sgn in (("front", -530.0, -1.0), ("rear", 530.0, 1.0)):
        # Top rail sits directly atop the stanchion posts
        top_r = bd.Pos(0.0, ry, spec.CATWALK_Z + spec.HANDRAIL_H) * bd.Box(
            rail_span + 44.0, 44.0, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        # Mid rail mounted along outer face of posts (post half-depth 21 + 1 mm gap + rail half-depth 16 = 38)
        mid_r = bd.Pos(0.0, ry + sgn * 38.0, spec.CATWALK_Z + spec.HANDRAIL_H * 0.5) * bd.Box(
            rail_span + 44.0, 30.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        # Toe kickboard mounted along outer face of posts (21 + 1 + 9 = 31)
        toe = bd.Pos(0.0, ry + sgn * 31.0, spec.CATWALK_Z + 70.0) * bd.Box(
            rail_span + 44.0, 18.0, 130.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        rails.append(spec.apply_look(top_r, spec.mat_safety_yellow(), label=f"handrail_top_{rtag}"))
        rails.append(spec.apply_look(mid_r, spec.mat_safety_yellow(), label=f"handrail_mid_{rtag}"))
        rails.append(spec.apply_look(toe, spec.mat_safety_yellow(), label=f"handrail_toe_{rtag}"))

        # 9 vertical stanchion posts per side (stop cleanly below top rail at HANDRAIL_H - 22)
        for p in range(9):
            px = -rail_span / 2.0 + p * (rail_span / 8.0)
            post = bd.Pos(px, ry, spec.CATWALK_Z + 1.0) * bd.Box(
                42.0, 42.0, spec.HANDRAIL_H - 23.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            rails.append(spec.apply_look(post, spec.mat_safety_yellow(), label=f"post_{rtag}_{p}"))

    parts.append(bd.Compound(children=rails, label="catwalk_handrails"))

    # Status beacon light bar centered on front bridge fascia
    beacon_box = bd.Pos(0.0, -565.0, spec.BRIDGE_Z_TOP - 90.0) * bd.Box(
        900.0, 75.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(beacon_box, spec.mat_laser_orange(), label="laser_warning_sign"))

    return bd.Compound(children=parts, label="overhead_bridge")


def _caged_access_ladder():
    """OSHA caged vertical access ladder mounted on outer face of +X gantry column."""
    parts = []
    # Mounted outside +X column outer face (X = COL_X_OUTER = 6240 -> ladder at X = 6420)
    lx = spec.COL_X_OUTER + 180.0
    ly_c = -120.0
    lad_h = spec.CATWALK_Z + 950.0 - 80.0

    # Twin side stringer rails
    for tag, dy in (("left", -210.0), ("right", 210.0)):
        rail = bd.Pos(lx, ly_c + dy, 80.0) * bd.Box(
            48.0, 24.0, lad_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(rail, spec.mat_safety_yellow(), label=f"ladder_rail_{tag}"))

    # Standoff wall brackets tying ladder to +X column (clear of cage hoops at 2500, 3500, ...)
    for k, zb in enumerate((900.0, 2200.0, 3900.0, 5750.0, 6850.0)):
        for tag, dy in (("left", -210.0), ("right", 210.0)):
            brk = bd.Pos(spec.COL_X_OUTER + 78.0, ly_c + dy, zb) * bd.Box(
                154.0, 24.0, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            parts.append(spec.apply_look(brk, spec.mat_frame_mid(), label=f"ladder_brk_{k}_{tag}"))

    # Rungs spaced every 300 mm from Z = 300 to Z = 6900 (23 rungs)
    rungs = []
    for k in range(23):
        zr = 300.0 + k * 300.0
        rung = (
            bd.Pos(lx, ly_c, zr)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(14.0, 394.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        rungs.append(spec.apply_look(rung, spec.mat_safety_yellow(), label=f"rung_{k}"))
    parts.append(bd.Compound(children=rungs, label="ladder_rungs"))

    # Safety cage hoops from Z = 2500 to Z = 7600 (6 semicircular hoops protruding +X)
    hoops = []
    cage_r = 380.0
    for k in range(6):
        zh = 2500.0 + k * 1000.0
        outer_arc = bd.Cylinder(cage_r + 14.0, 42.0, arc_size=180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        inner_arc = bd.Cylinder(cage_r - 14.0, 42.0, arc_size=180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        hoop = bd.Pos(lx + 26.0, ly_c, zh) * bd.Rot(0, 0, -90) * (outer_arc - inner_arc)
        hoops.append(spec.apply_look(hoop, spec.mat_safety_yellow(), label=f"cage_hoop_{k}"))

    # 3 Vertical cage spine bars joining the hoops outside X
    for j, ang in enumerate((-55.0, 0.0, 55.0)):
        import math

        rad = math.radians(ang)
        bx = lx + 26.0 + (cage_r + 22.0) * math.cos(rad)
        by = ly_c + (cage_r + 22.0) * math.sin(rad)
        bar = bd.Pos(bx, by, 2480.0) * bd.Box(
            14.0, 32.0, 5040.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        hoops.append(spec.apply_look(bar, spec.mat_safety_yellow(), label=f"cage_spine_{j}"))

    parts.append(bd.Compound(children=hoops, label="ladder_safety_cage"))

    return bd.Compound(children=parts, label="caged_access_ladder")


@model
def gantry_structure():
    """Complete fixed Twin-Column Heavy Welding Gantry, Overhead Bridge, Catwalk & Ladder."""
    col_pos = _gantry_column(+1, "weld_side")
    col_neg = _gantry_column(-1, "planish_side")
    bridge = _overhead_bridge()
    ladder = _caged_access_ladder()
    return bd.Compound(children=[col_pos, col_neg, bridge, ladder], label="gantry_structure")


if __name__ == "__main__":
    gantry_structure()
