"""Starship 9m payload bay barrel, forward tank dome, TPS heatshield, and Pez slot surround.

Provides two configurations:
    - payload_bay_hull_cutaway : 124 deg port-windward architectural cutaway exposing the internal rack
    - payload_bay_hull_full    : Complete 360 deg Starship payload bay barrel with windward TPS tiles
"""

import math

import build123d as bd
from cad import model

from lib.spec import (
    BAY_Z_BOT,
    BAY_Z_TOP,
    CUTAWAY_END_DEG,
    CUTAWAY_START_DEG,
    CUTAWAY_Z_BOT,
    CUTAWAY_Z_TOP,
    DOME_Z_BOT,
    HULL_R_IN,
    HULL_R_OUT,
    RING_HEIGHT,
    RING_R_IN,
    RING_Z_LEVELS,
    SLOT_CORNER_R,
    SLOT_H,
    SLOT_W,
    SLOT_Z_BOT,
    SLOT_Z_CENTER,
    SLOT_Z_TOP,
    STRINGER_COUNT,
    STRINGER_R_IN,
    STRINGER_W,
    TPS_R_OUT,
    apply_material,
    mat_rubber_seal,
    mat_stainless_hull,
    mat_titanium_frame,
    mat_tps_ceramic,
)


def _sector_prism(r_in, r_out, z_bot, z_top, deg_start, deg_end):
    """Build a cylindrical arc sector solid from deg_start to deg_end (CCW from +X)."""
    span = deg_end - deg_start
    a0 = math.radians(deg_start)
    a1 = math.radians(deg_end)
    am = math.radians(deg_start + span / 2.0)

    p_in0 = (r_in * math.cos(a0), r_in * math.sin(a0))
    p_out0 = (r_out * math.cos(a0), r_out * math.sin(a0))
    p_outm = (r_out * math.cos(am), r_out * math.sin(am))
    p_out1 = (r_out * math.cos(a1), r_out * math.sin(a1))
    p_in1 = (r_in * math.cos(a1), r_in * math.sin(a1))
    p_inm = (r_in * math.cos(am), r_in * math.sin(am))

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z_bot)):
            with bd.BuildLine():
                bd.Line(p_in0, p_out0)
                bd.ThreePointArc(p_out0, p_outm, p_out1)
                bd.Line(p_out1, p_in1)
                bd.ThreePointArc(p_in1, p_inm, p_in0)
            bd.make_face()
        bd.extrude(amount=z_top - z_bot)
    return bp.part


def _pez_slot_cutter(w, h, corner_r, y_start=2800.0, y_end=4800.0):
    """Horizontal pill/rounded-rectangle prism extruded along +Y to cut the Pez slot."""
    with bd.BuildPart() as bp:
        plane = bd.Plane(origin=(0, y_start, SLOT_Z_CENTER), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
        with bd.BuildSketch(plane):
            bd.RectangleRounded(w, h, corner_r)
        bd.extrude(amount=y_end - y_start)
    return bp.part


def _build_forward_dome():
    """Smooth elliptical stainless-steel forward LOX dome crown below Z=0."""
    dome_h = abs(DOME_Z_BOT) - 40.0  # 580 mm crown rise from Z=-620 to Z=-40
    # Revolved smooth elliptical dome shell (24 mm thick) + outer skirt ring
    r_outer_arc = HULL_R_IN
    r_inner_arc = HULL_R_IN - 24.0
    h_inner = dome_h - 24.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                # Outer dome curve from (0, -40) to (r_outer_arc, -620)
                bd.EllipticalCenterArc(
                    (0, DOME_Z_BOT), r_outer_arc, dome_h, start_angle=0, arc_size=90
                )
                bd.Line((0, DOME_Z_BOT + dome_h), (0, DOME_Z_BOT + h_inner))
                bd.EllipticalCenterArc(
                    (0, DOME_Z_BOT), r_inner_arc, h_inner, start_angle=90, arc_size=-90
                )
                bd.Line((r_inner_arc, DOME_Z_BOT), (r_outer_arc, DOME_Z_BOT))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    # Outer cylindrical skirt below Z=0 joining smoothly to payload bay barrel
    skirt = (
        bd.Pos(0, 0, DOME_Z_BOT / 2.0)
        * (
            bd.Cylinder(HULL_R_OUT, abs(DOME_Z_BOT))
            - bd.Cylinder(HULL_R_IN, abs(DOME_Z_BOT) + 2.0)
        )
    )
    dome = bp.part.fuse(skirt)
    dome.label = "forward_tank_dome"
    apply_material(dome, mat_stainless_hull)
    return dome


def _build_tps_heatshield(cutaway=True):
    """Windward ceramic TPS heatshield blanket with axial tile-band seam grooves."""
    # Windward side centered on -Y (270 deg).
    # On full hull: 164 deg arc (188 to 352 deg).
    # On cutaway hull: starboard-windward slice (282 to 352 deg) + lower 164 deg skirt below cutaway.
    band_h = 440.0
    seam_gap = 12.0
    z_cursor = DOME_Z_BOT + 40.0
    bands = []

    while z_cursor < BAY_Z_TOP - 80.0:
        z_top = min(z_cursor + band_h - seam_gap, BAY_Z_TOP - 40.0)
        if z_top - z_cursor < 60.0:
            break
        if cutaway and z_cursor >= CUTAWAY_Z_BOT - 20.0 and z_cursor < CUTAWAY_Z_TOP:
            deg_s, deg_e = CUTAWAY_END_DEG, 354.0
        else:
            deg_s, deg_e = 186.0, 354.0
        bands.append(_sector_prism(HULL_R_OUT + 2.0, TPS_R_OUT, z_cursor, z_top, deg_s, deg_e))
        z_cursor += band_h

    tps = bands[0].fuse(*bands[1:])
    tps.label = "windward_tps_heatshield"
    apply_material(tps, mat_tps_ceramic)
    return tps


def build_payload_bay_hull(cutaway=True, label="payload_bay_hull"):
    """Build Starship 9m payload bay barrel, ring frames, stringers, slot frame, dome & TPS."""
    bay_h = BAY_Z_TOP - BAY_Z_BOT

    # 1. Main 304L stainless steel cylindrical skin
    skin = bd.Pos(0, 0, bay_h / 2.0) * (
        bd.Cylinder(HULL_R_OUT, bay_h) - bd.Cylinder(HULL_R_IN, bay_h + 2.0)
    )
    slot_cut = _pez_slot_cutter(SLOT_W, SLOT_H, SLOT_CORNER_R)

    cut_tools = [slot_cut]
    if cutaway:
        cut_window = _sector_prism(
            RING_R_IN - 40.0,
            HULL_R_OUT + 40.0,
            CUTAWAY_Z_BOT,
            CUTAWAY_Z_TOP,
            CUTAWAY_START_DEG,
            CUTAWAY_END_DEG,
        )
        cut_tools.append(cut_window)

    skin = skin - cut_tools
    skin.label = "hull_skin"
    apply_material(skin, mat_stainless_hull)

    # 2. Internal circumferential ring frames + longitudinal stringers
    rings = []
    for rz in RING_Z_LEVELS:
        rh = RING_HEIGHT if rz not in (0.0, 7340.0) else 100.0
        z_mid = rh / 2.0 if rz == 0.0 else (BAY_Z_TOP - rh / 2.0 if rz == 7340.0 else rz)
        ring = bd.Pos(0, 0, z_mid) * (
            bd.Cylinder(HULL_R_IN - 0.5, rh) - bd.Cylinder(RING_R_IN, rh + 2.0)
        )
        rings.append(ring)

    stringers = []
    r_mid = (HULL_R_IN - 0.5 + STRINGER_R_IN) / 2.0
    st_depth = (HULL_R_IN - 0.5) - STRINGER_R_IN
    for i in range(STRINGER_COUNT):
        deg = i * (360.0 / STRINGER_COUNT)
        rad = math.radians(deg)
        sx = r_mid * math.cos(rad)
        sy = r_mid * math.sin(rad)
        st = (
            bd.Pos(sx, sy, bay_h / 2.0)
            * bd.Rot(0, 0, deg)
            * bd.Box(st_depth, STRINGER_W, bay_h - 140.0)
        )
        stringers.append(st)

    # Cut slot surround clearance & cutaway window out of internal structure
    struct_slot_clear = _pez_slot_cutter(
        SLOT_W + 308.0, SLOT_H + 308.0, SLOT_CORNER_R + 124.0, y_start=2600.0, y_end=4800.0
    )
    struct_cuts = [struct_slot_clear]
    if cutaway:
        struct_cuts.append(cut_window)

    # Fuse rings first, then stringers (keep boolean clean and fast)
    ring_solid = rings[0].fuse(*rings[1:])
    stringer_solid = stringers[0].fuse(*stringers[1:])
    structure = (ring_solid.fuse(stringer_solid)) - struct_cuts
    structure.label = "hull_ring_frames_and_stringers"
    apply_material(structure, mat_stainless_hull)

    # 3. Reinforced machined titanium Pez slot surround doubler frame (R = 4360..4487.5)
    surround_shell = bd.Pos(0, 0, SLOT_Z_CENTER) * (
        bd.Cylinder(HULL_R_IN - 0.5, SLOT_H + 340.0)
        - bd.Cylinder(RING_R_IN, SLOT_H + 344.0)
    )
    surround_outer = _pez_slot_cutter(
        SLOT_W + 300.0, SLOT_H + 300.0, SLOT_CORNER_R + 120.0, y_start=3200.0, y_end=4600.0
    )
    surround_inner = _pez_slot_cutter(
        SLOT_W, SLOT_H, SLOT_CORNER_R, y_start=3000.0, y_end=4700.0
    )
    surround_frame = (surround_shell & surround_outer) - surround_inner
    surround_frame.label = "pez_slot_surround_frame"
    apply_material(surround_frame, mat_titanium_frame)

    # 4. Perimeter dark elastomeric thermal seal strip on inner face of slot frame (R = 4342..4359)
    seal_outer = _pez_slot_cutter(
        SLOT_W + 52.0, SLOT_H + 52.0, SLOT_CORNER_R + 26.0, y_start=3400.0, y_end=4600.0
    )
    seal_shell_in = bd.Pos(0, 0, SLOT_Z_CENTER) * (
        bd.Cylinder(RING_R_IN - 1.0, SLOT_H + 100.0)
        - bd.Cylinder(RING_R_IN - 18.0, SLOT_H + 104.0)
    )
    seal_strip = (seal_shell_in & seal_outer) - surround_inner
    seal_strip.label = "pez_slot_thermal_seal"
    apply_material(seal_strip, mat_rubber_seal)

    # 5. Forward dome & windward TPS ceramic heatshield
    dome = _build_forward_dome()
    tps = _build_tps_heatshield(cutaway=cutaway)

    hull = bd.Compound(
        children=[skin, structure, surround_frame, seal_strip, dome, tps],
        label=label,
    )
    bb = hull.bounding_box()
    assert abs(bb.max.Z - BAY_Z_TOP) < 2.0, f"Hull height mismatch: {bb.max.Z}"
    return hull


@model
def payload_bay_hull_cutaway():
    return build_payload_bay_hull(cutaway=True, label="payload_bay_hull_cutaway")


@model
def payload_bay_hull_full():
    return build_payload_bay_hull(cutaway=False, label="payload_bay_hull_full")


if __name__ == "__main__":
    payload_bay_hull_cutaway()
    payload_bay_hull_full()
