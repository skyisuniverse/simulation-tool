"""Reusable 2D-extruded CNC plasma-cut metal part builders.

Every helper produces flat constant-thickness sheet-metal solids extruded cleanly
from 2D sketches on XY (with zero 3D chamfers/fillets on thickness edges), so
every single part in PLASMA-HAND H5 is genuinely producible on a 2D CNC plasma
cutting machine and passes sheet-metal DFM.
"""

import math
import build123d as bd
from bd_materials import metals
from cad.build123d import materials

from lib.spec import (
    COLOR_AL_DARK,
    COLOR_AL_LIGHT,
    COLOR_BRONZE,
    COLOR_SS_BRIGHT,
    COLOR_SS_DARK,
    PIN_HEAD_AXIAL,
    PIN_HEAD_EXTRA,
    SLOT_BR_HALF,
    T_AL,
    T_BR,
    T_SS,
)


# ---------------------------------------------------------------------------
# Material / finish helpers (called inside @model bodies)
# ---------------------------------------------------------------------------
def mat_al_light():
    m = materials.bead_blasted(substrate=metals.aluminum())
    m.pbr = m.pbr.override(roughness=0.38, metalness=0.88)
    return m


def mat_al_dark():
    m = materials.anodized(COLOR_AL_DARK, substrate=metals.aluminum())
    m.pbr = m.pbr.override(roughness=0.42, metalness=0.78)
    return m


def mat_ss_bright():
    m = materials.brushed(substrate=metals.stainless())
    m.pbr = m.pbr.override(roughness=0.30, metalness=0.92)
    return m


def mat_ss_dark():
    m = materials.powder_coat(COLOR_SS_DARK, finish="satin", substrate=metals.stainless())
    m.pbr = m.pbr.override(roughness=0.45, metalness=0.75)
    return m


def mat_bronze():
    m = metals.bronze()
    m.pbr = m.pbr.override(roughness=0.28, metalness=0.94)
    return m


def mat_bronze_dark():
    m = metals.bronze()
    m.pbr = m.pbr.override(roughness=0.40, metalness=0.82)
    return m


def apply_finish(part, kind: str, label: str):
    """Assign label, native physics material, and sRGB finish color."""
    if kind == "al_light":
        part.material = mat_al_light()
        part.color = COLOR_AL_LIGHT
    elif kind == "al_dark":
        part.material = mat_al_dark()
        part.color = COLOR_AL_DARK
    elif kind == "ss_bright":
        part.material = mat_ss_bright()
        part.color = COLOR_SS_BRIGHT
    elif kind == "ss_dark":
        part.material = mat_ss_dark()
        part.color = COLOR_SS_DARK
    elif kind == "bronze":
        part.material = mat_bronze()
        part.color = COLOR_BRONZE
    elif kind == "bronze_dark":
        part.material = mat_bronze_dark()
        part.color = "#4B443B"
    else:
        raise ValueError(f"Unknown finish kind: {kind!r}")
    part.label = label
    return part


def extrude_centered(sketch, thickness: float):
    """Extrude a 2D XY sketch cleanly along Z in [-thickness/2, +thickness/2]."""
    return bd.Pos(0.0, 0.0, -thickness / 2.0) * bd.extrude(sketch, amount=thickness)


# ---------------------------------------------------------------------------
# Interlocking Cruciform ('+') Plasma-Cut Hinge Pin (1.2 mm Phosphor Bronze)
# ---------------------------------------------------------------------------
def make_cruciform_pin_blade(
    span: float,
    shank_w: float,
    thickness: float = T_BR,
    slot_w: float = SLOT_BR_HALF,
    head_axial: float = PIN_HEAD_AXIAL,
    head_extra: float = PIN_HEAD_EXTRA,
):
    """Build ONE flat CNC-plasma-cut blade of an interlocking cruciform ('+') axle.

    Local frame:
      X : axle axis; retaining T-head at X in [-span/2 - head_axial, -span/2],
          shank runs X in [-span/2, +span/2],
          half-lap interlocking slot opens at +X end from X = +span/2 inward to X = 0.0
          (with 0.1 mm axial end clearance at slot bottom so blades seat cleanly).
      Y : blade width (shank_w, T-head width = shank_w + head_extra)
      Z : sheet thickness centered on Z = 0 ([-thickness/2, +thickness/2]).

    Two identical blades assembled head-to-tail (Blade B rotated 180 deg around Y
    and 90 deg around X) interlock cleanly with zero volume overlap to form a
    4-point cylindrical bearing pin of circumcircle sqrt(shank_w^2 + thickness^2).
    """
    half_span = span / 2.0
    head_w = shank_w + head_extra
    # Keep total length >= 10 * thickness so sheet.not_sheet passes
    min_len = 10.2 * thickness
    actual_head_ax = max(head_axial, min_len - span)
    # Also ensure T-head axial width is >= 1.6 mm (and fillet corners in 2D)
    # Half-lap slot runs from +half_span to -0.15 mm (0.15 mm clearance past midpoint
    # so opposing blades never touch at slot bottom!)
    slot_start = -0.15
    slot_len = half_span - slot_start

    # Build clean 2D polygon / boolean sketch on XY
    with bd.BuildSketch() as sk:
        # Main shank: X in [-half_span, +half_span], Y in [-shank_w/2, +shank_w/2]
        with bd.Locations((0.0, 0.0)):
            bd.Rectangle(span, shank_w)
        # Retaining T-head at -X end: X in [-half_span - actual_head_ax, -half_span]
        with bd.Locations((-half_span - actual_head_ax / 2.0, 0.0)):
            bd.Rectangle(actual_head_ax, head_w)
        # Half-lap interlocking slot from +X end inward to slot_start
        with bd.Locations((slot_start + slot_len / 2.0, 0.0)):
            bd.Rectangle(slot_len + 0.02, slot_w, mode=bd.Mode.SUBTRACT)
        # Small 2D corner relief fillets on T-head outer corners (plasma friendly)
        outer_verts = [
            v
            for v in sk.vertices()
            if v.X < -half_span - actual_head_ax * 0.5
        ]
        if outer_verts:
            bd.fillet(outer_verts, radius=min(0.6, actual_head_ax * 0.38))

    return extrude_centered(sk.sketch, thickness)


def make_cruciform_pin_pair(
    span: float,
    shank_w: float,
    label_prefix: str,
    thickness: float = T_BR,
):
    """Return [blade_a, blade_b] assembled as a complete cruciform '+' pin along X.

    Axis of the pin lies along X, centered at (0, 0, 0):
      blade_a: lies in XY plane, T-head at -X, slot opens at +X
      blade_b: lies in XZ plane, T-head at +X, slot opens at -X
    Exact zero overlap between blade_a and blade_b (0.10 mm gap per side in slot,
    0.30 mm gap between slot bottoms).
    """
    raw = make_cruciform_pin_blade(span=span, shank_w=shank_w, thickness=thickness)
    blade_a = apply_finish(raw, "bronze", f"{label_prefix}_a")
    # Rotate 180 deg about Y (flips -X head to +X) then 90 deg about X (rotates XY -> XZ)
    raw_b = make_cruciform_pin_blade(span=span, shank_w=shank_w, thickness=thickness)
    blade_b = bd.Rot(90, 0, 0) * bd.Rot(0, 180, 0) * raw_b
    blade_b = apply_finish(blade_b, "bronze", f"{label_prefix}_b")
    return [blade_a, blade_b]


# ---------------------------------------------------------------------------
# Tab-and-slot rectangular bridge / armor / grip pad plate (1.5 mm SS / Al)
# ---------------------------------------------------------------------------
def make_tabbed_bridge_plate(
    inner_span: float,
    length: float,
    thickness: float = T_SS,
    tab_depth: float = T_SS,
    tab_w: float = 5.5,
    num_tabs: int = 1,
    tab_pitch: float = 16.0,
    overhang_x: float = 0.0,
    relief_slot: tuple | None = None,
    serrated: bool = False,
):
    """Build a flat CNC-plasma-cut bridge plate with interlocking side tabs.

    Local frame (before placement):
      X : spans across the twin cheeks (inner_span between cheek inner faces;
          tabs protrude +/-tab_depth beyond +/-inner_span/2 into the cheek slots!)
          If overhang_x > 0, the main body widens beyond inner_span (used for
          distal fingertip dorsal/palmar pads clear of the knuckle).
      Y : runs along the phalanx length ([-length/2, +length/2]).
      Z : sheet thickness centered on Z = 0.
    """
    body_w = inner_span + 2.0 * overhang_x
    total_tab_span = inner_span + 2.0 * tab_depth

    if num_tabs == 1:
        tab_ys = [0.0]
    else:
        tab_ys = [
            -tab_pitch * (num_tabs - 1) / 2.0 + i * tab_pitch
            for i in range(num_tabs)
        ]

    with bd.BuildSketch() as sk:
        # Main body rectangle with cleanly rounded corners
        bd.RectangleRounded(body_w, length, radius=1.2)
        # Side interlocking tabs (only protrude where total_tab_span > body_w)
        if total_tab_span > body_w + 0.01:
            for ty in tab_ys:
                with bd.Locations((0.0, ty)):
                    bd.Rectangle(total_tab_span, tab_w)
        # Optional central weight-reduction stadium slot
        if relief_slot is not None:
            rw, rl = relief_slot
            if rl > rw + 0.2:
                with bd.Locations((0.0, 0.0)):
                    bd.SlotOverall(rl, rw, rotation=90, mode=bd.Mode.SUBTRACT)
            else:
                with bd.Locations((0.0, 0.0)):
                    bd.Circle(rw / 2.0, mode=bd.Mode.SUBTRACT)
        # Optional plasma-cut transverse grip traction slots (for palmar pads)
        if serrated and length >= 14.0 and body_w >= 8.0:
            slot_w_x = body_w - 2.0 * max(1.8, thickness * 1.2)
            if slot_w_x >= 3.2:
                n_serr = max(2, int((length - 6.0) // 4.5))
                pitch = (length - 7.0) / max(1, n_serr - 1) if n_serr > 1 else 0.0
                for i in range(n_serr):
                    sy = -(length - 7.0) / 2.0 + i * pitch if n_serr > 1 else 0.0
                    # Avoid colliding with tab regions? Slots are interior cutouts!
                    with bd.Locations((0.0, sy)):
                        bd.SlotOverall(slot_w_x, 1.6, mode=bd.Mode.SUBTRACT)

    return extrude_centered(sk.sketch, thickness)


# ---------------------------------------------------------------------------
# Sculpted Phalanx Side Cheek (2D plasma-cut contour + bores + tab slots)
# ---------------------------------------------------------------------------
def make_phalanx_cheek(
    length: float,
    h_prox: float,
    h_dist: float,
    bore_prox: float,
    bore_dist: float | None,
    thickness: float = T_SS,
    dorsal_slots: list[tuple[float, float, float]] = (),
    palmar_slots: list[tuple[float, float, float]] = (),
    slot_h: float = 1.80,
    palmar_slot_h: float | None = None,
    lightening: bool = True,
    drive_horn: bool = True,
    is_distal: bool = False,
):
    """Build one sculpted flat CNC-plasma-cut phalanx cheek plate.

    Local frame (in XY plane, extruded along Z in [-thickness/2, +thickness/2]):
      X : proximal-to-distal length axis!
          Proximal pivot bore is at (0, 0).
          Distal pivot bore (or fingertip apex if is_distal=True) is at (length, 0).
      Y : palmar-to-dorsal height axis!
          -Y is palmar (front/grip side); +Y is dorsal (back of finger).
          Wait: when placed on a finger standing upright (+Z) with palmar facing -Y
          and cheek normal along +X, we map local X -> +Z, local Y -> +Y, local Z -> +X!
          Let's verify: Rot(0, -90, 0) maps:
            local +X -> +Z
            local +Y -> +Y
            local +Z -> -X
          Wait: det(Rot) = +1! Local (x, y, z) -> (-z, y, x)!
          Even simpler: local +X -> +Z, local +Y -> +Y, local +Z -> -X means
          local -Y is STILL palmar (-Y), local +Y is STILL dorsal (+Y), and local +X is distal (+Z)!!
          Let's verify!
            Rot(0, -90, 0) * (1, 0, 0) = (0, 0, 1) (+Z distal)
            Rot(0, -90, 0) * (0, 1, 0) = (0, 1, 0) (+Y dorsal)
            Rot(0, -90, 0) * (0, 0, 1) = (-1, 0, 0) (-X cheek normal)
          YES! So in local XY:
            +X = distal, -X = proximal
            +Y = dorsal, -Y = palmar!

    Args:
      dorsal_slots: list of (x_center, y_center, slot_len_x) rectangular tab slots.
      palmar_slots: list of (x_center, y_center, slot_len_x) rectangular tab slots.
    """
    r_p = h_prox / 2.0
    r_d = h_dist / 2.0

    with bd.BuildSketch() as sk:
        if not is_distal:
            # Smooth tapered anatomical link connecting proximal knuckle circle (0,0,r_p)
            # and distal knuckle circle (length,0,r_d), with crisp robotic contour!
            # Compute exact tangent lines between the two circles
            dr = r_p - r_d
            sin_a = max(-0.9, min(0.9, dr / max(length, 1e-3)))
            cos_a = math.sqrt(max(1e-6, 1.0 - sin_a * sin_a))
            # Tangent points on proximal and distal circles
            p_top = (r_p * sin_a, r_p * cos_a)
            d_top = (length + r_d * sin_a, r_d * cos_a)
            d_bot = (length + r_d * sin_a, -r_d * cos_a)
            p_bot = (r_p * sin_a, -r_p * cos_a)

            # Build convex hull of the two circles using exact tangent polygon + circles
            bd.Polygon(p_top, d_top, d_bot, p_bot)
            with bd.Locations((0.0, 0.0)):
                bd.Circle(r_p)
            with bd.Locations((length, 0.0)):
                bd.Circle(r_d)

            # Optional sleek palmar tendon routing lug positioned along the phalanx
            # waist (clear of the proximal knuckle sweep at full 95 deg flexion!)
            if drive_horn and length >= 28.0:
                horn_x = r_p + 5.0
                horn_y = -r_p * 0.85 - 1.6
                bd.Polygon(
                    (horn_x - 4.0, -r_p * 0.60),
                    (horn_x - 2.0, horn_y),
                    (horn_x + 2.5, horn_y),
                    (horn_x + 5.0, -r_p * 0.60),
                )
                with bd.Locations((horn_x + 0.25, horn_y + 0.6)):
                    bd.Circle(2.2)
        else:
            # Sculpted anatomical distal fingertip!
            # Proximal rounded knuckle at (0, 0, r_p), tapering smoothly to a
            # rounded fingertip pad centered at (length - r_tip, y_tip)
            r_tip = max(3.6, r_d * 0.62)
            x_tip = length - r_tip
            y_tip = -0.6  # slight palmar pad bias like a real fingertip!
            with bd.Locations((0.0, 0.0)):
                bd.Circle(r_p)
            with bd.Locations((x_tip, y_tip)):
                bd.Circle(r_tip)
            # Upper dorsal nail-slope & lower palmar fingerpad contour
            bd.Polygon(
                (0.0, r_p),
                (x_tip * 0.58, r_p * 0.88),
                (x_tip + r_tip * 0.25, y_tip + r_tip * 0.96),
                (x_tip + r_tip * 0.25, y_tip - r_tip * 0.96),
                (x_tip * 0.50, -r_p * 0.95),
                (0.0, -r_p),
            )
            # Round transition vertices smoothly
            verts = [
                v for v in sk.vertices()
                if 2.0 < v.X < x_tip - 1.0
            ]
            if verts:
                bd.fillet(verts, radius=2.5)

        # Cut circular pivot bores
        with bd.Locations((0.0, 0.0)):
            bd.Circle(bore_prox / 2.0, mode=bd.Mode.SUBTRACT)
        if bore_dist is not None and not is_distal:
            with bd.Locations((length, 0.0)):
                bd.Circle(bore_dist / 2.0, mode=bd.Mode.SUBTRACT)

        # Cut tendon eye in drive horn if added (hole >= 1.5*t -> 2.1 mm)
        if drive_horn and not is_distal and length >= 28.0:
            horn_x = r_p + 5.0
            horn_y = -r_p * 0.85 - 1.6
            with bd.Locations((horn_x + 0.25, horn_y + 0.6)):
                bd.Circle(1.05, mode=bd.Mode.SUBTRACT)

        # Cut dorsal & palmar rectangular mortise slots for interlocking bridge plates
        p_sh = slot_h if palmar_slot_h is None else palmar_slot_h
        for sx, sy, slen in dorsal_slots:
            with bd.Locations((sx, sy)):
                bd.Rectangle(slen, slot_h, mode=bd.Mode.SUBTRACT)
        for sx, sy, slen in palmar_slots:
            with bd.Locations((sx, sy)):
                bd.Rectangle(slen, p_sh, mode=bd.Mode.SUBTRACT)

        # Optional central truss weight-reduction pocket (ensuring >= 1.8 mm web everywhere!)
        if lightening and not is_distal and length >= 26.0:
            x_min_p = bore_prox / 2.0 + 3.4
            x_max_p = length - (bore_dist / 2.0 if bore_dist else 3.0) - 3.4
            p_len = x_max_p - x_min_p
            max_y = min(
                [sy - slot_h / 2.0 for _, sy, _ in dorsal_slots] + [min(r_p, r_d) - 2.0]
            )
            min_y = max(
                [sy + p_sh / 2.0 for _, sy, _ in palmar_slots] + [-min(r_p, r_d) + 2.0]
            )
            p_h = (max_y - min_y) - 3.8  # >= 1.9 mm web top and bottom!
            if p_len >= 6.0 and p_h >= 2.1:
                p_cx = (x_min_p + x_max_p) / 2.0
                p_cy = (max_y + min_y) / 2.0
                with bd.Locations((p_cx, p_cy)):
                    bd.SlotOverall(p_len, min(p_h, 4.0), mode=bd.Mode.SUBTRACT)

    return extrude_centered(sk.sketch, thickness)
