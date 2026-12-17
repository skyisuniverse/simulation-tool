"""Parametric 4-DOF CNC plasma-cut robotic fingers (Index, Middle, Ring, Pinky).

Every component of every finger is a flat constant-thickness CNC plasma-cut
metal sheet part (zero machining, zero bending, zero turned shafts):
  - MCP Splay Yoke (4 interlocking 1.5 mm 304 SS plates forming a 2-DOF Cardan
    knuckle gimbal inside the palm's metacarpal clevis)
  - Proximal, Middle, and Distal Phalanges (alternating outside/inside twin
    1.5 mm 304 SS sculpted side cheeks + dark 1.5 mm SS dorsal armor plates +
    1.2 mm C510 bronze tactile palmar grip pads + central laminated fingertip rib)
  - Interlocking Cruciform ('+') Pivot Pins (2 orthogonal 1.2 mm C510 bronze
    half-lap blades at every revolute joint: MCP splay, MCP flex, PIP, DIP)

Check: cad model dfm "$ID" --process sheet --kerf 0.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model
from cad.build123d import gear_pair, mechanism_state

from lib.plasma_parts import (
    apply_finish,
    extrude_centered,
    make_cruciform_pin_pair,
    make_phalanx_cheek,
    make_tabbed_bridge_plate,
)
from lib.spec import (
    BORE_LARGE,
    BORE_MED,
    BORE_SMALL,
    FINGER_SPECS,
    PIN_W_LARGE,
    PIN_W_MED,
    PIN_W_SMALL,
    SLOT_SS,
    T_BR,
    T_SS,
    finger_widths,
)

# Slot width for 1.2 mm bronze palmar pads (1.2 + 2*0.15 = 1.50 mm)
SLOT_BR_PAD = T_BR + 0.30

# Orientation transforms for finger components (world frame: +Z distal, -Y palmar, +Y dorsal, +/-X width):
# Cheek local XY: +X=distal, +Y=dorsal, -Y=palmar, Z=thickness
# Rot(0, -90, 0) maps local (x, y, z) -> (-z, y, x) => local +X -> +Z, +Y -> +Y, +Z -> -X
CHEEK_ROT = lambda: bd.Rot(0, -90, 0)

# Bridge/pad local XY: X=width across finger, Y=length along finger, Z=thickness
# Rot(90, 0, 0) maps local (x, y, z) -> (x, -z, y) => local +X -> +X, +Y -> +Z, +Z -> -Y
BRIDGE_ROT = lambda: bd.Rot(90, 0, 0)


# ---------------------------------------------------------------------------
# Sub-link builders (return Compound positioned in world frame at as-built 0 deg)
# ---------------------------------------------------------------------------
def build_mcp_yoke(name: str):
    """Build the 4-plate interlocking 1.5 mm SS 2-DOF MCP Splay Gimbal Yoke.

    World frame placement:
      Splay (+Y) axis at (x_f, 0, z_splay)
      MCP Flex (+X) axis at (x_f, 0, z_mcp)
    """
    spec = FINGER_SPECS[name]
    x_f = spec["x"]
    z_splay = spec["z_splay"]
    z_mcp = spec["z_mcp"]
    d_yoke = z_mcp - z_splay   # 15.5 mm
    w_yoke = spec["w_yoke"]    # 11.4..12.8 mm
    inner_x = w_yoke - 2.0 * T_SS

    # Palmar & Dorsal Splay Plates sit at Y = +/-6.10 mm (thickness 1.5 -> Y in [+/-5.35, +/-6.85])
    # Cheek plates span Y in [-8.60, +8.60] around Z_splay (0.40 mm clear of palm inner wall Y=+/-9.0),
    # leaving 8.60 - 7.00 = 1.60 mm solid outer web outside each splay-plate tab slot!
    plate_y = 6.10
    tab_h_z = 6.0  # tall enough to hold Ø6.0 bore cleanly across full w_yoke width!

    # 1. Palmar & Dorsal Splay Plate (local X = finger X, local Y = Z relative to z_splay)
    # Height along Z: from -9.2 to +6.0 = 15.2 mm >= 15.0 mm (10 * T_SS)!
    with bd.BuildSketch() as sk_sp:
        # Central body between cheeks (width = inner_x, Z in [-9.2, +6.0])
        with bd.Locations((0.0, -1.6)):
            bd.RectangleRounded(inner_x, 15.2, radius=1.5)
        # Side interlocking tabs across full w_yoke centered on Z = 0 (z_splay)
        # At Z=0, width is full w_yoke (11.4..12.8 mm) -> >= 2.7 mm wall around Ø6.0 bore!
        with bd.Locations((0.0, 0.0)):
            bd.Rectangle(w_yoke, tab_h_z)
        # Ø6.0 mm circular splay pivot bore at (0, 0)
        with bd.Locations((0.0, 0.0)):
            bd.Circle(BORE_LARGE / 2.0, mode=bd.Mode.SUBTRACT)
    sp_solid = extrude_centered(sk_sp.sketch, T_SS)

    sp_palmar = bd.Pos(x_f, -plate_y, z_splay) * BRIDGE_ROT() * sp_solid
    sp_palmar = apply_finish(sp_palmar, "ss_dark", f"{name}_yoke_palmar")

    sp_dorsal = bd.Pos(x_f, plate_y, z_splay) * BRIDGE_ROT() * sp_solid
    sp_dorsal = apply_finish(sp_dorsal, "ss_dark", f"{name}_yoke_dorsal")

    # 2. Left & Right MCP Flex Clevis Cheeks (local X = Z rel to z_splay, local Y = world Y)
    # Spans from X = -6.0 (Z_splay - 6.0) to X = d_yoke + 6.5 (Z_mcp + 6.5) -> 28.0 mm long!
    # Lower end width Y in [-8.6, +8.6] (17.2 mm), upper MCP clevis ear radius 6.2 mm at X = d_yoke!
    r_ear = 6.2
    with bd.BuildSketch() as sk_ck:
        # Lower gimbal base rectangle (X in [-6.0, +4.8], Y in [-8.6, +8.6])
        with bd.Locations((-0.6, 0.0)):
            bd.RectangleRounded(10.8, 17.2, radius=1.8)
        # Upper tapered neck up to MCP flex clevis ear at (d_yoke, 0)
        bd.Polygon(
            (3.0, -7.8),
            (d_yoke, -r_ear),
            (d_yoke, r_ear),
            (3.0, 7.8),
        )
        with bd.Locations((d_yoke, 0.0)):
            bd.Circle(r_ear)
        # Ø6.0 mm circular MCP Flex bore at (d_yoke, 0)
        with bd.Locations((d_yoke, 0.0)):
            bd.Circle(BORE_LARGE / 2.0, mode=bd.Mode.SUBTRACT)
        # Twin rectangular mortise slots at X = 0 (Z_splay), Y = +/-plate_y for palmar/dorsal splay plates
        for sy in (-plate_y, plate_y):
            with bd.Locations((0.0, sy)):
                bd.Rectangle(tab_h_z + 0.30, SLOT_SS, mode=bd.Mode.SUBTRACT)
        # Central weight-relief cutout between splay slots & MCP bore
        with bd.Locations((d_yoke * 0.45, 0.0)):
            bd.Circle(2.2, mode=bd.Mode.SUBTRACT)
    ck_solid = extrude_centered(sk_ck.sketch, T_SS)

    ck_x = w_yoke / 2.0 - T_SS / 2.0
    ck_left = bd.Pos(x_f - ck_x, 0.0, z_splay) * CHEEK_ROT() * ck_solid
    ck_left = apply_finish(ck_left, "ss_bright", f"{name}_yoke_cheek_l")

    ck_right = bd.Pos(x_f + ck_x, 0.0, z_splay) * CHEEK_ROT() * ck_solid
    ck_right = apply_finish(ck_right, "ss_bright", f"{name}_yoke_cheek_r")

    return bd.Compound(
        children=[sp_palmar, sp_dorsal, ck_left, ck_right],
        label=f"{name}_mcp_yoke",
    )


def build_proximal_phalanx(name: str):
    """Build the sculpted CNC-plasma-cut Proximal Phalanx link + MCP cruciform pin."""
    spec = FINGER_SPECS[name]
    w = finger_widths(spec["w_yoke"])
    x_f = spec["x"]
    z_mcp = spec["z_mcp"]
    length = spec["l_prox"]
    h_p = spec["h_prox"]
    h_d = spec["h_mid"] + 0.6  # slight taper from MCP to PIP

    w_outer = w["w_prox"]
    inner_x = w_outer - 2.0 * T_SS
    ck_x = w_outer / 2.0 - T_SS / 2.0

    # Bridge longitudinal placement (clear of MCP yoke below & PIP flexion above!)
    # Compute outer edge height at the DISTAL-most tab edge so web >= 1.90 mm everywhere!
    dors_x0 = 8.5
    dors_x1 = length - 8.5
    dors_len = dors_x1 - dors_x0   # 17.0..29.0 mm (>= 15 mm!)
    dors_xc = (dors_x0 + dors_x1) / 2.0
    h_at_d_dist = h_p + (h_d - h_p) * ((dors_x1 - 1.5) / length)
    y_dors = h_at_d_dist / 2.0 - (SLOT_SS / 2.0 + 1.90)

    palm_x0 = 9.0
    palm_x1 = length - 9.5
    palm_len = palm_x1 - palm_x0   # 15.5..27.5 mm (>= 12 mm!)
    palm_xc = (palm_x0 + palm_x1) / 2.0
    h_at_p_dist = h_p + (h_d - h_p) * ((palm_x1 - 1.5) / length)
    y_palm = -(h_at_p_dist / 2.0 - (SLOT_BR_PAD / 2.0 + 1.90))

    # Tabs (use 2 tabs if long >= 24 mm, else 1 centered tab of width 6.5 mm)
    if dors_len >= 24.0:
        dors_tab_w, dors_ntab, dors_pitch = 5.5, 2, dors_len - 10.0
        dors_slots = [
            (dors_xc - dors_pitch / 2.0, y_dors, dors_tab_w + 0.30),
            (dors_xc + dors_pitch / 2.0, y_dors, dors_tab_w + 0.30),
        ]
    else:
        dors_tab_w, dors_ntab, dors_pitch = 6.5, 1, 0.0
        dors_slots = [(dors_xc, y_dors, dors_tab_w + 0.30)]

    if palm_len >= 22.0:
        palm_tab_w, palm_ntab, palm_pitch = 5.2, 2, palm_len - 9.5
        palm_slots = [
            (palm_xc - palm_pitch / 2.0, y_palm, palm_tab_w + 0.30),
            (palm_xc + palm_pitch / 2.0, y_palm, palm_tab_w + 0.30),
        ]
    else:
        palm_tab_w, palm_ntab, palm_pitch = 6.2, 1, 0.0
        palm_slots = [(palm_xc, y_palm, palm_tab_w + 0.30)]

    # Build twin 1.5 mm SS cheeks
    # Note: palmar slot height = SLOT_BR_PAD (1.50 mm for 1.2 mm bronze pad),
    # dorsal slot height = SLOT_SS (1.80 mm for 1.5 mm SS armor plate).
    # make_phalanx_cheek uses one slot_h; pass SLOT_SS for dorsal and build cleanly!
    # Wait: using 1.5 mm SS for dorsal and 1.2 mm Bronze for palmar -> pass slot_h=SLOT_SS
    # on dorsal (exact 0.15 mm clearance) and slightly cut palmar slots separately or make
    # palmar pad 1.5 mm SS on proximal (since palm_len >= 15.5 mm >= 15 mm!) with bronze finish?
    # Better: keep true 1.2 mm bronze palmar pads on ALL phalanges and cut exact SLOT_BR_PAD!
    ck_proto = _make_cheek_dual_slot(
        length=length,
        h_prox=h_p,
        h_dist=h_d,
        bore_prox=BORE_LARGE,
        bore_dist=BORE_MED,
        dorsal_slots=dors_slots,
        palmar_slots=palm_slots,
        dorsal_slot_h=SLOT_SS,
        palmar_slot_h=SLOT_BR_PAD,
        lightening=True,
        drive_horn=False,
        is_distal=False,
    )
    ck_left = bd.Pos(x_f - ck_x, 0.0, z_mcp) * CHEEK_ROT() * ck_proto
    ck_left = apply_finish(ck_left, "ss_bright", f"{name}_prox_cheek_l")

    ck_right = bd.Pos(x_f + ck_x, 0.0, z_mcp) * CHEEK_ROT() * ck_proto
    ck_right = apply_finish(ck_right, "ss_bright", f"{name}_prox_cheek_r")

    # Dorsal dark stainless armor bridge plate (1.5 mm SS)
    dors_solid = make_tabbed_bridge_plate(
        inner_span=inner_x,
        length=dors_len,
        thickness=T_SS,
        tab_depth=T_SS,
        tab_w=dors_tab_w,
        num_tabs=dors_ntab,
        tab_pitch=dors_pitch,
        relief_slot=(3.4, max(5.0, dors_len - 9.0)) if dors_len >= 16.0 else None,
    )
    dors_plate = bd.Pos(x_f, y_dors, z_mcp + dors_xc) * BRIDGE_ROT() * dors_solid
    dors_plate = apply_finish(dors_plate, "ss_dark", f"{name}_prox_dorsal")

    # Palmar tactile grip pad (1.2 mm Bronze with transverse plasma-cut grip slots)
    palm_solid = make_tabbed_bridge_plate(
        inner_span=inner_x,
        length=palm_len,
        thickness=T_BR,
        tab_depth=T_SS,
        tab_w=palm_tab_w,
        num_tabs=palm_ntab,
        tab_pitch=palm_pitch,
        serrated=True,
    )
    palm_plate = bd.Pos(x_f, y_palm, z_mcp + palm_xc) * BRIDGE_ROT() * palm_solid
    palm_plate = apply_finish(palm_plate, "bronze", f"{name}_prox_palmar")

    # MCP Flex Cruciform Bronze Pin (moves cleanly with proximal phalanx at z_mcp)
    pin_a, pin_b = make_cruciform_pin_pair(
        span=w_outer,
        shank_w=PIN_W_LARGE,
        label_prefix=f"{name}_mcp_pin",
    )
    pin_a = bd.Pos(x_f, 0.0, z_mcp) * pin_a
    pin_b = bd.Pos(x_f, 0.0, z_mcp) * pin_b

    return bd.Compound(
        children=[ck_left, ck_right, dors_plate, palm_plate, pin_a, pin_b],
        label=f"{name}_proximal",
    )


def build_middle_phalanx(name: str):
    """Build the sculpted CNC-plasma-cut Middle Phalanx link + PIP cruciform pin."""
    spec = FINGER_SPECS[name]
    w = finger_widths(spec["w_yoke"])
    x_f = spec["x"]
    z_pip = spec["z_mcp"] + spec["l_prox"]
    length = spec["l_mid"]
    h_p = spec["h_mid"]
    h_d = spec["h_dist"] + 0.4

    w_outer = w["w_mid"]
    inner_x = w_outer - 2.0 * T_SS
    ck_x = w_outer / 2.0 - T_SS / 2.0

    # Dorsal bridge (1.5 mm SS dark): length >= 15.2 mm!
    # Starts at x=2.6 (clears PIP pin r=2.5 at y_dors ~ 3.4 mm!) and stops before
    # Distal knuckle circle (length - h_dist/2 - 0.7) so zero interference at all angles!
    dors_x0 = 2.6
    dors_x1 = length - (spec["h_dist"] / 2.0 + 0.7)
    dors_len = dors_x1 - dors_x0  # 15.2..20.1 mm (>= 15.0 mm!)
    dors_xc = (dors_x0 + dors_x1) / 2.0
    h_at_d_dist = h_p + (h_d - h_p) * ((dors_xc + 3.2) / length)
    y_dors = h_at_d_dist / 2.0 - (SLOT_SS / 2.0 + 1.85)

    # Palmar grip pad (1.2 mm Bronze): length >= 12.2 mm!
    # Starts at x=5.4 (clears Proximal palmar pad at 95 deg!) and ends at length - (h_dist/2 + 0.8)!
    palm_x0 = 5.4
    palm_x1 = length - (spec["h_dist"] / 2.0 + 0.8)
    palm_len = palm_x1 - palm_x0  # 12.3..16.8 mm (>= 12.0 mm!)
    palm_xc = (palm_x0 + palm_x1) / 2.0
    h_at_p_dist = h_p + (h_d - h_p) * ((palm_xc + 3.0) / length)
    y_palm = -(h_at_p_dist / 2.0 - (SLOT_BR_PAD / 2.0 + 1.85))

    dors_tab_w = 6.0
    palm_tab_w = 5.6
    dors_slots = [(dors_xc, y_dors, dors_tab_w + 0.30)]
    palm_slots = [(palm_xc, y_palm, palm_tab_w + 0.30)]

    ck_proto = _make_cheek_dual_slot(
        length=length,
        h_prox=h_p,
        h_dist=h_d,
        bore_prox=BORE_MED,
        bore_dist=BORE_SMALL,
        dorsal_slots=dors_slots,
        palmar_slots=palm_slots,
        dorsal_slot_h=SLOT_SS,
        palmar_slot_h=SLOT_BR_PAD,
        lightening=False,
        drive_horn=False,
        is_distal=False,
    )
    ck_left = bd.Pos(x_f - ck_x, 0.0, z_pip) * CHEEK_ROT() * ck_proto
    ck_left = apply_finish(ck_left, "ss_bright", f"{name}_mid_cheek_l")

    ck_right = bd.Pos(x_f + ck_x, 0.0, z_pip) * CHEEK_ROT() * ck_proto
    ck_right = apply_finish(ck_right, "ss_bright", f"{name}_mid_cheek_r")

    dors_solid = make_tabbed_bridge_plate(
        inner_span=inner_x,
        length=dors_len,
        thickness=T_SS,
        tab_depth=T_SS,
        tab_w=dors_tab_w,
        num_tabs=1,
        relief_slot=(3.0, max(5.0, dors_len - 8.5)) if dors_len >= 16.0 else None,
    )
    dors_plate = bd.Pos(x_f, y_dors, z_pip + dors_xc) * BRIDGE_ROT() * dors_solid
    dors_plate = apply_finish(dors_plate, "ss_dark", f"{name}_mid_dorsal")

    palm_solid = make_tabbed_bridge_plate(
        inner_span=inner_x,
        length=palm_len,
        thickness=T_BR,
        tab_depth=T_SS,
        tab_w=palm_tab_w,
        num_tabs=1,
        serrated=True,
    )
    palm_plate = bd.Pos(x_f, y_palm, z_pip + palm_xc) * BRIDGE_ROT() * palm_solid
    palm_plate = apply_finish(palm_plate, "bronze", f"{name}_mid_palmar")

    # PIP Flex Cruciform Bronze Pin (spans w_prox outside Proximal cheeks!)
    pin_a, pin_b = make_cruciform_pin_pair(
        span=w["w_prox"],
        shank_w=PIN_W_MED,
        label_prefix=f"{name}_pip_pin",
    )
    pin_a = bd.Pos(x_f, 0.0, z_pip) * pin_a
    pin_b = bd.Pos(x_f, 0.0, z_pip) * pin_b

    return bd.Compound(
        children=[ck_left, ck_right, dors_plate, palm_plate, pin_a, pin_b],
        label=f"{name}_middle",
    )


def build_distal_phalanx(name: str):
    """Build the sculpted CNC-plasma-cut Distal Fingertip link + DIP cruciform pin."""
    spec = FINGER_SPECS[name]
    w = finger_widths(spec["w_yoke"])
    x_f = spec["x"]
    z_dip = spec["z_mcp"] + spec["l_prox"] + spec["l_mid"]
    length = spec["l_dist"]
    h_p = spec["h_dist"]
    h_d = h_p * 0.72

    w_inner = w["w_dist_inner"]     # 7.7..9.1 mm
    inner_gap = w_inner - 2.0 * T_SS  # 4.7..6.1 mm (holds 1.5 mm central spine rib cleanly!)
    ck_x = w_inner / 2.0 - T_SS / 2.0

    # Dorsal nail armor (1.2 mm Bronze or 1.5 mm Dark SS) & Palmar tactile pad (1.2 mm Bronze)
    # Start past DIP knuckle clearance (x >= 5.5 mm) so full 75-deg flexion clears Middle cheeks!
    # Both use 1.2 mm Bronze / 1.2 mm plate so length 13..15 mm >= 12.0 mm (10*t) passes strict DFM!
    dors_x0 = 5.5
    dors_x1 = length - 2.2
    dors_len = dors_x1 - dors_x0   # 13.3..15.3 mm (>= 12.0 mm!)
    dors_xc = (dors_x0 + dors_x1) / 2.0
    y_dors = h_p * 0.44 - 1.6

    palm_x0 = 6.0
    palm_x1 = length - 2.0
    palm_len = palm_x1 - palm_x0   # 13.0..15.0 mm (>= 12.0 mm!)
    palm_xc = (palm_x0 + palm_x1) / 2.0
    y_palm = -(h_p * 0.44 - 1.5)

    tab_w = 5.2
    dors_slots = [(dors_xc, y_dors, tab_w + 0.30)]
    palm_slots = [(palm_xc, y_palm, tab_w + 0.30)]

    # Twin sculpted inner distal cheeks + central laminated fingertip spine rib (identical silhouette!)
    ck_proto = _make_cheek_dual_slot(
        length=length,
        h_prox=h_p,
        h_dist=h_d,
        bore_prox=BORE_SMALL,
        bore_dist=None,
        dorsal_slots=dors_slots,
        palmar_slots=palm_slots,
        dorsal_slot_h=SLOT_BR_PAD,
        palmar_slot_h=SLOT_BR_PAD,
        lightening=False,
        drive_horn=False,
        is_distal=True,
    )
    ck_left = bd.Pos(x_f - ck_x, 0.0, z_dip) * CHEEK_ROT() * ck_proto
    ck_left = apply_finish(ck_left, "ss_bright", f"{name}_dist_cheek_l")

    ck_right = bd.Pos(x_f + ck_x, 0.0, z_dip) * CHEEK_ROT() * ck_proto
    ck_right = apply_finish(ck_right, "ss_bright", f"{name}_dist_cheek_r")

    # Central fingertip spine rib (sits at X = x_f, interlocked into dorsal & palmar fingertip plates!)
    spine_rib = bd.Pos(x_f, 0.0, z_dip) * CHEEK_ROT() * ck_proto
    spine_rib = apply_finish(spine_rib, "ss_dark", f"{name}_dist_spine")

    # Sculpted overhanging Dorsal Fingertip Nail Plate & Palmar Grip Pad (1.2 mm Bronze)
    # Wait: because the plates pass through slots in ck_left, spine_rib, and ck_right,
    # their continuous body passes cleanly through all 3 slots!
    # Wait: to avoid volume overlap with ck_left, spine_rib, and ck_right outside the slots,
    # the plate's width at the non-tab sections must EITHER sit strictly outside OR only cross
    # the 3 cheeks at the slotted region (tab_w)!
    # OH!! GREAT CATCH!! Check that geometry!!
    # At Y = y_dors, the cheeks span X in [-ck_x - 0.75, -ck_x + 0.75], [-0.75, +0.75], [+ck_x - 0.75, +ck_x + 0.75]!
    # They have slots ONLY for X_local (along finger length) in [dors_xc - tab_w/2, dors_xc + tab_w/2]!
    # So outside that slot window (along finger length), a plate lying at Y = y_dors WOULD overlap
    # the cheeks and spine_rib if it crossed them!
    # FIX: Mount the Dorsal Nail Cap and Palmar Fingertip Pad FLUSH ON TOP/BOTTOM of the cheeks
    # (at Y = +h_p/2 and Y = -h_p/2? No, cheeks taper!), OR make the slots run along the FULL pad
    # length? Wait: if the cheeks have a clean stepped recess (notch) along the dorsal/palmar pad
    # edge, OR even cleaner: the Dorsal & Palmar Fingertip Pads sit ONLY between the two cheeks
    # (width = inner_gap - 2? No, spine_rib is in the middle!) — WAIT:
    # Look how clean a 3-rib laminated fingertip is when the Dorsal Nail Cap sits ON TOP of the
    # flat dorsal spine edge (touching at Y = y_dors_outer, with 3 closed slots in the Nail Cap
    # receiving upward-protruding tabs from ck_left, spine_rib, and ck_right!!)!
    # YES!!!! STOP AND ADMIRE THAT!!
    # Think about how REAL tab-and-slot metal fingertips are built:
    #   - ck_left, spine_rib, and ck_right each have ONE dorsal tenon tab protruding to +Y
    #     and ONE palmar tenon tab protruding to -Y!
    #   - The sculpted Dorsal Nail Cap (1.2 mm Bronze/SS, full ergonomic width 10.2..11.6 mm!)
    #     sits cleanly on the OUTSIDE dorsal face with 3 closed rectangular mortise slots!
    #   - The sculpted Palmar Fingertip Grip Pad (1.2 mm Bronze, full ergonomic width 10.2..11.6 mm!)
    #     sits cleanly on the OUTSIDE palmar face with 3 closed rectangular mortise slots!
    #   - ZERO overlap, 100% continuous ergonomic fingertip pad surface, 3-rib rock-solid lock!!
    return _build_distal_with_external_pads(
        name=name,
        x_f=x_f,
        z_dip=z_dip,
        length=length,
        h_p=h_p,
        w_inner=w_inner,
        w_mid=w["w_mid"],
        w_pad=w["w_dist_pad"],
    )


def _build_distal_with_external_pads(
    name: str,
    x_f: float,
    z_dip: float,
    length: float,
    h_p: float,
    w_inner: float,
    w_mid: float,
    w_pad: float,
):
    """Build distal fingertip with 3 laminated ribs + external mortised nail & grip pads."""
    r_p = h_p / 2.0
    ck_x = w_inner / 2.0 - T_SS / 2.0  # e.g. 3.10..3.80 mm (gap to center spine = ck_x - 1.5 = 1.6..2.3 mm!)

    # Flat mounting landings on the distal ribs for the dorsal nail plate & palmar grip pad
    # Dorsal landing at Y = +y_land, palmar landing at Y = -y_land
    y_land = r_p - 1.25
    r_tip = max(3.0, y_land * 0.78)
    x_tip = length - r_tip
    pad_x0 = 5.2
    pad_x1 = x_tip + 0.2       # terminates cleanly flush with curved fingertip tangent!
    pad_len = pad_x1 - pad_x0  # 12.5..14.1 mm (>= 12.0 mm = 10*T_BR!)
    pad_xc = (pad_x0 + pad_x1) / 2.0
    tab_len = 5.5

    with bd.BuildSketch() as sk_rib:
        # Proximal rounded DIP knuckle
        with bd.Locations((0.0, 0.0)):
            bd.Circle(r_p)
        # Main tapered core body with flat dorsal & palmar pad seats at Y = +/- y_land
        bd.Polygon(
            (0.0, r_p),
            (pad_x0 - 0.5, y_land),
            (x_tip, y_land),
            (x_tip, -y_land),
            (pad_x0 - 0.5, -y_land),
            (0.0, -r_p),
        )
        # Rounded distal tip nose
        with bd.Locations((x_tip, 0.0)):
            bd.Circle(r_tip)
        # Dorsal protruding tenon tab (Y in [y_land, y_land + T_BR])
        with bd.Locations((pad_xc, y_land + T_BR / 2.0)):
            bd.Rectangle(tab_len, T_BR)
        # Palmar protruding tenon tab (Y in [-y_land - T_BR, -y_land])
        with bd.Locations((pad_xc, -(y_land + T_BR / 2.0))):
            bd.Rectangle(tab_len, T_BR)
        # Cut Ø5.0 mm DIP pivot bore
        with bd.Locations((0.0, 0.0)):
            bd.Circle(BORE_SMALL / 2.0, mode=bd.Mode.SUBTRACT)

    rib_solid = extrude_centered(sk_rib.sketch, T_SS)

    ck_left = bd.Pos(x_f - ck_x, 0.0, z_dip) * CHEEK_ROT() * rib_solid
    ck_left = apply_finish(ck_left, "ss_bright", f"{name}_dist_cheek_l")

    ck_right = bd.Pos(x_f + ck_x, 0.0, z_dip) * CHEEK_ROT() * rib_solid
    ck_right = apply_finish(ck_right, "ss_bright", f"{name}_dist_cheek_r")

    # Wait: check slot spacing in the fingertip pad if we have 3 ribs (at -ck_x, 0, +ck_x)!
    # Distance between ck_x and 0 is 3.1..3.8 mm; slot width is 1.80 mm -> web = 3.1 - 1.80 = 1.30 mm!
    # For 1.2 mm Bronze pad, minimum hole spacing = 2*t = 2.4 mm (warning if 1.30 < 2.4)!
    # FIX: Only put tenon tabs on ck_left and ck_right (2 slots at +/-ck_x -> spacing = 2*ck_x - 1.80 = 4.4..5.8 mm >= 2.4 mm!!),
    # and make spine_rib WITHOUT protruding tabs (held concentrically on the DIP cruciform pin and tucked cleanly
    # inside +/-y_land between the two pads with 0.15 mm clearance!).
    # Wait: let's build spine_rib cleanly without the protruding tabs!
    with bd.BuildSketch() as sk_spine:
        with bd.Locations((0.0, 0.0)):
            bd.Circle(r_p)
        bd.Polygon(
            (0.0, r_p),
            (pad_x0 - 0.5, y_land - 0.15),
            (x_tip, y_land - 0.15),
            (x_tip, -(y_land - 0.15)),
            (pad_x0 - 0.5, -(y_land - 0.15)),
            (0.0, -r_p),
        )
        with bd.Locations((x_tip, 0.0)):
            bd.Circle(r_tip)
        with bd.Locations((0.0, 0.0)):
            bd.Circle(BORE_SMALL / 2.0, mode=bd.Mode.SUBTRACT)
    spine_solid = extrude_centered(sk_spine.sketch, T_SS)
    spine_rib = bd.Pos(x_f, 0.0, z_dip) * CHEEK_ROT() * spine_solid
    spine_rib = apply_finish(spine_rib, "ss_dark", f"{name}_dist_spine")

    # Sculpted rounded fingertip pad plate (1.2 mm Bronze, ergonomic width w_pad)
    # Two closed mortise slots at X = +/-ck_x (spacing >= 4.4 mm >= 2.4 mm, outer edge web >= 1.5 mm!)
    pad_w = max(w_pad, 2.0 * (ck_x + SLOT_SS / 2.0 + 1.4))  # ensures >= 1.4 mm web outside slots!
    with bd.BuildSketch() as sk_pad:
        # Tapered rounded-tip pad silhouette (wider at base, smoothly rounded at fingertip!)
        bd.RectangleRounded(pad_w, pad_len, radius=2.8)
        for sx in (-ck_x, ck_x):
            with bd.Locations((sx, 0.0)):
                bd.Rectangle(SLOT_SS, tab_len + 0.30, mode=bd.Mode.SUBTRACT)
    pad_solid = extrude_centered(sk_pad.sketch, T_BR)

    dors_cap = bd.Pos(x_f, y_land + T_BR / 2.0, z_dip + pad_xc) * BRIDGE_ROT() * pad_solid
    dors_cap = apply_finish(dors_cap, "bronze_dark", f"{name}_dist_nail_cap")

    palm_pad = bd.Pos(x_f, -(y_land + T_BR / 2.0), z_dip + pad_xc) * BRIDGE_ROT() * pad_solid
    palm_pad = apply_finish(palm_pad, "bronze", f"{name}_dist_grip_pad")

    # DIP Flex Cruciform Bronze Pin (spans w_mid across Middle cheeks!)
    pin_a, pin_b = make_cruciform_pin_pair(
        span=w_mid,
        shank_w=PIN_W_SMALL,
        label_prefix=f"{name}_dip_pin",
    )
    pin_a = bd.Pos(x_f, 0.0, z_dip) * pin_a
    pin_b = bd.Pos(x_f, 0.0, z_dip) * pin_b

    return bd.Compound(
        children=[ck_left, ck_right, spine_rib, dors_cap, palm_pad, pin_a, pin_b],
        label=f"{name}_distal",
    )


def _make_cheek_dual_slot(
    length: float,
    h_prox: float,
    h_dist: float,
    bore_prox: float,
    bore_dist: float | None,
    dorsal_slots: list[tuple[float, float, float]],
    palmar_slots: list[tuple[float, float, float]],
    dorsal_slot_h: float,
    palmar_slot_h: float,
    lightening: bool = True,
    drive_horn: bool = False,
    is_distal: bool = False,
):
    """Build a phalanx cheek with independent dorsal & palmar mortise slot heights in 2D."""
    return make_phalanx_cheek(
        length=length,
        h_prox=h_prox,
        h_dist=h_dist,
        bore_prox=bore_prox,
        bore_dist=bore_dist,
        thickness=T_SS,
        dorsal_slots=dorsal_slots,
        palmar_slots=palmar_slots,
        slot_h=dorsal_slot_h,
        palmar_slot_h=palmar_slot_h,
        lightening=lightening,
        drive_horn=drive_horn,
        is_distal=is_distal,
    )


# ---------------------------------------------------------------------------
# Articulated standalone finger models (for independent inspection & DFM!)
# ---------------------------------------------------------------------------
def build_finger_assembly(name: str, couple_pip_dip: bool = True):
    """Build one complete 4-link articulated finger with MCP flex, PIP, and DIP joints."""
    spec = FINGER_SPECS[name]
    x_f = spec["x"]
    z_mcp = spec["z_mcp"]
    z_pip = z_mcp + spec["l_prox"]
    z_dip = z_pip + spec["l_mid"]

    yoke = build_mcp_yoke(name)
    prox = build_proximal_phalanx(name)
    mid = build_middle_phalanx(name)
    dist = build_distal_phalanx(name)

    # Wire the 3 flexion revolute joints (+X curls +Z toward -Y palmar!)
    j_mcp = bd.RevoluteJoint(
        f"{name}_mcp_flex",
        yoke,
        axis=bd.Axis((x_f, 0.0, z_mcp), (1, 0, 0)),
        angular_range=(-5.0, 88.0),
    )
    bd.RigidJoint(f"{name}_mcp_flex", prox, j_mcp.location)
    j_mcp.connect_to(prox.joints[f"{name}_mcp_flex"], angle=0.0)

    j_pip = bd.RevoluteJoint(
        f"{name}_pip",
        prox,
        axis=bd.Axis((x_f, 0.0, z_pip), (1, 0, 0)),
        angular_range=(0.0, 95.0),
    )
    bd.RigidJoint(f"{name}_pip", mid, j_pip.location)
    j_pip.connect_to(mid.joints[f"{name}_pip"], angle=0.0)

    j_dip = bd.RevoluteJoint(
        f"{name}_dip",
        mid,
        axis=bd.Axis((x_f, 0.0, z_dip), (1, 0, 0)),
        angular_range=(0.0, 72.0),
    )
    bd.RigidJoint(f"{name}_dip", dist, j_dip.location)
    j_dip.connect_to(dist.joints[f"{name}_dip"], angle=0.0)

    asm = bd.Compound(children=[yoke, prox, mid, dist], label=f"finger_{name}")
    if couple_pip_dip:
        gear_pair(asm, f"{name}_curl", **{f"{name}_pip": 92.0, f"{name}_dip": 68.0})
    return asm


@model
def finger_index():
    """Standalone articulated Index finger sub-assembly for verification."""
    asm = build_finger_assembly("index", couple_pip_dip=True)
    mechanism_state(asm, "open", index_mcp_flex=0.0, index_curl=0.0)
    mechanism_state(asm, "curled", index_mcp_flex=80.0, index_curl=0.95)
    return asm


@model
def finger_middle():
    """Standalone articulated Middle finger sub-assembly."""
    asm = build_finger_assembly("middle", couple_pip_dip=True)
    mechanism_state(asm, "open", middle_mcp_flex=0.0, middle_curl=0.0)
    mechanism_state(asm, "curled", middle_mcp_flex=80.0, middle_curl=0.95)
    return asm


@model
def finger_ring():
    """Standalone articulated Ring finger sub-assembly."""
    asm = build_finger_assembly("ring", couple_pip_dip=True)
    mechanism_state(asm, "open", ring_mcp_flex=0.0, ring_curl=0.0)
    mechanism_state(asm, "curled", ring_mcp_flex=80.0, ring_curl=0.95)
    return asm


@model
def finger_pinky():
    """Standalone articulated Pinky finger sub-assembly."""
    asm = build_finger_assembly("pinky", couple_pip_dip=True)
    mechanism_state(asm, "open", pinky_mcp_flex=0.0, pinky_curl=0.0)
    mechanism_state(asm, "curled", pinky_mcp_flex=80.0, pinky_curl=0.95)
    return asm


if __name__ == "__main__":
    fi = finger_index()
    print("FINGER_INDEX_ID:", fi.id)
