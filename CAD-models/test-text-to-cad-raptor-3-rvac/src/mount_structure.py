"""SpaceX Raptor 3 Vacuum (RVac) — Fixed Starship Mount, Sway Braces & Valve Actuators.

Unlike Sea-Level Raptor 3 (which gimbals via a central spherical bearing and twin TVC
actuators), the Raptor 3 Vacuum (RVac) engine is rigidly fixed-mounted to Starship's
outer aft thrust structure and laterally braced to the 9 m aft skirt.

Features:
- Monolithic forged Ti-6Al-4V Starship Fixed Thrust Spider Frame (Z = 4,195..4,265 mm,
  OD 1,630 mm) with 24-bolt bulkhead ring, 4 weight-relieved primary radial thrust arms
  mating flush onto the LOX pump pads (45/135/225/315 deg), and a heavy +X CH4 pump
  stabilizer beam
- Three Ti-6Al-4V Aft-Skirt Nozzle Sway-Brace Clevises & Tie-Strut Assemblies mounted
  at 75/195/315 deg onto Stiffening Hoop 5 (Z = 1,940 mm) to stabilize the 2.4 m bell
- Raptor 3 Integrated Armored Valve Actuators & Igniter Modules:
    * MOV / ORP electric actuator pod bolted flush to LOX turbine pad (-Y)
    * MFV / FRP electric actuator pod bolted flush to CH4 turbine pad (+Y)
    * Twin flush chamber torch-igniter / pressure-transducer pods (-135 / +135 deg)
"""

import math

import build123d as bd
from cad import model

import combustion_chamber as cc
import powerhead as ph
from lib import materials as mat
from lib import specs as s


def _revolve_polygon_xz(pts: list[tuple[float, float]], arc_deg: float = 360.0) -> bd.Solid:
    """Revolve a closed polyline of (r, z) points about +Z."""
    edges = [
        bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1]))
        for a, b in zip(pts, pts[1:] + pts[:1])
    ]
    return bd.revolve(bd.Face(bd.Wire(edges)), axis=bd.Axis.Z, revolution_arc=arc_deg)


def _hoop5_crown_geom() -> tuple[float, float, float]:
    """Return exact (z_center, crown_r, flat_half_h) of Stiffening Hoop 5 on vac extension."""
    zc = s.HOOP_Z_LIST[-1]  # 1940.0 mm
    scale = 1.0 + 0.18 * (1.0 - zc / s.Z_JOINT)
    base_h = 44.0 * scale
    crown_h = 20.0 * scale
    proj = 34.0 * scale
    r_bot = s.vac_outer_r_at_z(zc - base_h / 2.0)
    r_mid = s.vac_outer_r_at_z(zc)
    r_crown = max(r_bot, r_mid) + proj
    flat_half_h = crown_h / 2.0 - 3.0  # Flat cylindrical land between top/bottom 3 mm chamfers
    return zc, r_crown, flat_half_h


def _build_fixed_thrust_frame() -> bd.Solid:
    """Build the monolithic forged Ti-6Al-4V Starship Fixed Thrust Spider Frame."""
    z0 = s.MOUNT_RING_Z_BOT  # 4195.0 mm
    z1 = s.MOUNT_RING_Z_TOP  # 4265.0 mm
    zm = 0.5 * (z0 + z1)     # 4230.0 mm (matches LOX pump mount pad Z center)
    r_ir = s.MOUNT_RING_IR   # 695.0 mm
    r_or = s.MOUNT_RING_OR   # 815.0 mm (1,630 mm OD)

    # Outer structural bulkhead mounting ring with chamfered aerospace lips & weight-saving web
    ring_pts = [
        (r_ir, z0 + 4.0),
        (r_ir + 4.0, z0),
        (r_or - 4.0, z0),
        (r_or, z0 + 4.0),
        (r_or, z1 - 4.0),
        (r_or - 4.0, z1),
        (r_ir + 4.0, z1),
        (r_ir, z1 - 4.0),
    ]
    ring = _revolve_polygon_xz(ring_pts)

    # 4 primary weight-relieved radial thrust arms mating flush onto LOX pump pads (R = 220 mm)
    # Arm spans from R = 220.0 mm (flat face!) into ring body (R = r_ir + 30 mm -> fused cleanly)
    r_pad = 220.0
    arm_len = (r_ir + 30.0) - r_pad
    arm_h = 62.0   # Fits cleanly inside 68 mm pad height (Z = 4199..4261)
    arm_w = 56.0   # Fits cleanly inside 72 mm pad width

    arm_body = bd.Pos(r_pad, 0.0, zm) * bd.Box(
        arm_len,
        arm_w,
        arm_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    # Sculpted weight-relief side pockets machined through the neutral axis of each arm
    pocket_cutters = []
    for px in (r_pad + 85.0, r_pad + 205.0, r_pad + 325.0):
        pocket_cutters.append(
            bd.Pos(px, 0.0, zm)
            * bd.Box(
                82.0,
                arm_w + 10.0,
                28.0,
                align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
            )
        )
    # Bolted end-flange collar right at R = 220 mm pad interface
    inner_flange = bd.Pos(r_pad, 0.0, zm) * bd.Box(
        18.0,
        70.0,
        66.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    arm_proto = (arm_body + inner_flange) - pocket_cutters

    arms = [bd.Rot(0, 0, az) * arm_proto for az in (45.0, 135.0, 225.0, 315.0)]

    # +X CH4 pump stabilizer beam mating flush onto CH4 pump pad (X = 625.0 mm, Z = 4215 mm)
    x_ch4_pad = s.CH4_TP_X + 126.0 + 34.0  # 625.0 mm
    ch4_beam = bd.Pos(x_ch4_pad, 0.0, 4220.0) * bd.Box(
        (r_ir + 30.0) - x_ch4_pad,
        56.0,
        46.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )

    frame = ring + arms + ch4_beam

    # 24 Starship aft-bulkhead mounting bolt holes around R_bc = 762 mm
    r_bc = 762.0
    holes = []
    for k in range(24):
        ang = math.radians(k * 15.0)
        holes.append(
            bd.Pos(r_bc * math.cos(ang), r_bc * math.sin(ang), z0 - 6.0)
            * bd.Cylinder(
                9.0,
                (z1 - z0) + 12.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    frame = frame - holes
    frame.label = "starship_fixed_thrust_frame"
    return mat.apply_material(frame, *mat.mat_titanium_mount())


def _build_skirt_sway_braces() -> bd.Compound:
    """Build 3 aft-skirt sway-brace clevis brackets & tie-struts on Stiffening Hoop 5."""
    zc, r_crown, flat_half_h = _hoop5_crown_geom()
    saddle_half_h = min(flat_half_h - 0.5, 6.5)  # Fits strictly on Hoop 5 flat cylindrical crown

    # Contoured cylindrical saddle plate hugging r_crown cleanly (+0.0 mm gap, 0.0 mm overlap)
    saddle_arc = 7.0  # degrees circumferential wrap
    saddle_pts = [
        (r_crown, zc - saddle_half_h),
        (r_crown + 18.0, zc - saddle_half_h),
        (r_crown + 18.0, zc + saddle_half_h),
        (r_crown, zc + saddle_half_h),
    ]
    saddle = bd.Rot(0, 0, -saddle_arc / 2.0) * _revolve_polygon_xz(saddle_pts, arc_deg=saddle_arc)

    # Twin forged clevis ears protruding radially from the saddle plate
    r_clevis_pin = r_crown + 64.0
    ear_thick = 14.0
    ear_gap = 26.0
    ear_y_off = (ear_gap + ear_thick) / 2.0
    ears = []
    for sy in (-1.0, 1.0):
        ear = bd.Pos(r_crown + 10.0, sy * ear_y_off, zc) * bd.Box(
            74.0,
            ear_thick,
            34.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
        )
        ears.append(ear)
    pin_hole = (
        bd.Pos(r_clevis_pin, 0.0, zc)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(11.0, 72.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    clevis_proto = (saddle + ears) - pin_hole
    ti_mat, ti_col = mat.mat_titanium_mount()
    mat.apply_material(clevis_proto, ti_mat, ti_col)

    # Clevis pin + dark aerospace retaining collars
    pin_proto = (
        bd.Pos(r_clevis_pin, 0.0, zc)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(10.5, 66.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    dark_mat, dark_col = mat.mat_actuator_dark()
    mat.apply_material(pin_proto, dark_mat, dark_col)

    # Diagonal aft-skirt tie-strut rod extending outward & slightly upward toward Starship's skirt
    strut_len = 265.0
    strut_tilt_deg = -18.0  # Tilts +Z upward as it goes outward (+X)
    inner_eye = (
        bd.Rot(90, 0, 0)
        * bd.Cylinder(20.0, ear_gap - 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    ) - (
        bd.Rot(90, 0, 0)
        * bd.Cylinder(11.2, ear_gap + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    rod = bd.Pos(16.0, 0.0, 0.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        13.0,
        strut_len - 32.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    outer_eye = (
        bd.Pos(strut_len, 0.0, 0.0)
        * bd.Rot(90, 0, 0)
        * (
            bd.Cylinder(22.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            - bd.Cylinder(11.0, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
    )
    strut_proto = (
        bd.Pos(r_clevis_pin, 0.0, zc)
        * bd.Rot(0, strut_tilt_deg, 0)
        * (inner_eye + rod + outer_eye)
    )
    cryo_mat, cryo_col = mat.mat_cryo_stainless()
    mat.apply_material(strut_proto, cryo_mat, cryo_col)

    children = []
    for idx, az in enumerate(s.SWAY_BRACE_ANGLES_DEG, start=1):
        rot = bd.Rot(0, 0, az)
        c = rot * clevis_proto
        c.label = f"sway_clevis_{idx}"
        p = rot * pin_proto
        p.label = f"sway_pin_{idx}"
        st = rot * strut_proto
        st.label = f"sway_tie_strut_{idx}"
        children.extend([c, p, st])

    return bd.Compound(children=children, label="skirt_sway_braces")


def _build_armored_actuator_pod(w: float, depth: float, h: float) -> bd.Solid:
    """Build a compact Raptor 3 armored electric valve actuator housing (local -Y/+Y along +X)."""
    base = bd.Box(depth * 0.22, w, h, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    body = bd.Pos(depth * 0.22, 0.0, 0.0) * bd.Box(
        depth * 0.62,
        w * 0.84,
        h * 0.84,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    cap = (
        bd.Pos(depth * 0.84, 0.0, 0.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            min(w, h) * 0.36,
            depth * 0.16,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Integrated cooling fins along the armored actuator sides
    fins = []
    for fz in (-h * 0.26, 0.0, h * 0.26):
        fins.append(
            bd.Pos(depth * 0.28, 0.0, fz)
            * bd.Box(
                depth * 0.48,
                w * 0.94,
                7.0,
                align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
            )
        )
    return base + body + cap + fins


def _build_integrated_actuators() -> bd.Compound:
    """Build Raptor 3 armored MOV/MFV electric actuator pods and flush chamber igniters."""
    dark_mat, dark_col = mat.mat_actuator_dark()
    gold_mat, gold_col = mat.mat_cryo_gold_seal()

    # 1. MOV / ORP Armored Actuator Pod bolted flush on LOX turbine -Y pad (Y = -256.0 mm)
    y_mov_pad = -(ph.LOX_TURB_OR + 24.0)  # -256.0 mm
    z_mov_pad = s.Z_ORP_TOP + 110.0       # 3820.0 mm
    mov_pod = (
        bd.Pos(0.0, y_mov_pad, z_mov_pad)
        * bd.Rot(0, 0, -90)
        * _build_armored_actuator_pod(w=88.0, depth=104.0, h=88.0)
    )
    mov_pod.label = "mov_actuator_pod"
    mat.apply_material(mov_pod, dark_mat, dark_col)

    # 2. MFV / FRP Armored Actuator Pod bolted flush on CH4 turbine +Y pad (Y = +176.0 mm)
    y_mfv_pad = ph.CH4_TURB_OR + 14.0     # +176.0 mm
    z_mfv_pad = s.FRP_Z_TOP + 104.0       # 3864.0 mm
    mfv_pod = (
        bd.Pos(s.CH4_TP_X, y_mfv_pad, z_mfv_pad)
        * bd.Rot(0, 0, 90)
        * _build_armored_actuator_pod(w=74.0, depth=92.0, h=76.0)
    )
    mfv_pod.label = "mfv_actuator_pod"
    mat.apply_material(mfv_pod, dark_mat, dark_col)

    # 3. Twin Flush Chamber Torch-Igniter / Sensor Caps on chamber collar (-135 / +135 deg)
    r_ign_face = cc.CHAMBER_COLLAR_OR + 17.0  # 299.0 mm (flat end of igniter boss on jacket)
    ign_cap_proto = (
        bd.Rot(0, 90, 0)
        * bd.Cylinder(22.0, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    ) + (
        bd.Pos(28.0, 0.0, 0.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(14.0, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    mat.apply_material(ign_cap_proto, dark_mat, dark_col)

    ign_ring_proto = bd.Rot(0, 90, 0) * (
        bd.Cylinder(25.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(22.2, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    mat.apply_material(ign_ring_proto, gold_mat, gold_col)

    ign_parts = []
    for name, az in (("left", 135.0), ("right", -135.0)):
        loc = bd.Rot(0, 0, az) * bd.Pos(r_ign_face, 0.0, 3295.0)
        cap = loc * ign_cap_proto
        cap.label = f"chamber_igniter_pod_{name}"
        ring = loc * ign_ring_proto
        ring.label = f"chamber_igniter_collar_{name}"
        ign_parts.extend([cap, ring])

    return bd.Compound(
        children=[mov_pod, mfv_pod] + ign_parts,
        label="integrated_actuators",
    )


@model
def mount_structure() -> bd.Compound:
    """Starship RVac Fixed Thrust Frame, Aft-Skirt Sway Braces & Integrated Actuators."""
    frame = _build_fixed_thrust_frame()
    braces = _build_skirt_sway_braces()
    actuators = _build_integrated_actuators()

    return bd.Compound(
        children=[frame, braces, actuators],
        label="mount_structure",
    )


if __name__ == "__main__":
    mount_structure()
