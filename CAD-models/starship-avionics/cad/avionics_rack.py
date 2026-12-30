"""
Starship Forward Avionics Bay Rack Assembly (9.0 m Stainless Hull Segment).

Parametric build123d assembly showing:
- Curved 304L stainless-steel 9.0 m diameter Starship hull segment + welded ring frames & stringers
- 8x Stainless wire-rope shock/vibration isolators (isolates 14.1 g_rms ascent vibration)
- CNC Al 6061-T6 Glycol-Water / 5.5 kg Paraffin PCM Cold Plate (1180 x 720 x 26 mm)
- 3x TMR Flight Computer Units (FCU-A, FCU-B, FCU-C)
- 2x TTEthernet 1000BASE-T1 Core Switches (SW-A, SW-B)
- 2x 48V Smart PDUs (PDU-A, PDU-B)
- Precision Optical IMU Bench with 3x Tactical FOG IMUs + 1x Dissimilar MEMS IMU
- Leeward Starlink Phased-Array RF Modem / Beamformer Unit
- 2x Physically Segregated Red-Anodized AFTS Vaults (AFTS-A, AFTS-B) mounted off-plate on hull frames
- Dual Physically Split Port/Starboard Harness Raceways (400V HV Orange, Bus A/B Data, AFTS Red)
"""

from __future__ import annotations

import math
import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import common as C
from fcu_chassis import fcu_chassis_body, make_mil38999_connector
from pdu_enclosure import pdu_enclosure_body


def make_curved_hull_segment() -> bd.Compound:
    """Curved 304L stainless-steel hull bay segment: 9.0 m OD, centered at Y=0, inner skin tangent to Y=0 at X=0.
    Coordinate system for the bay assembly:
      X: horizontal circumferential chord (-800..+800 mm)
      Y: radial inward from hull skin (+Y points toward vehicle centerline!)
      Z: vehicle axial vertical (+Z points toward nosecone!)
    """
    R_in = C.HULL_INNER_RADIUS
    R_out = C.HULL_OUTER_RADIUS
    arc_half_deg = 11.5  # ~1,800 mm chord span
    bay_h = 1180.0

    # Hull curved skin centered at (0, R_in, 0) so inner surface passes through (0, 0, Z)
    def arc_shell(r_inner: float, r_outer: float, z_bot: float, z_top: float, half_deg: float) -> bd.Solid:
        # Build 2D annular sector in XY plane centered at (0, R_in)
        # Angle -90 deg points toward (0, 0)
        a1 = math.radians(-90.0 - half_deg)
        a2 = math.radians(-90.0 + half_deg)
        n_seg = 24
        pts = []
        for i in range(n_seg + 1):
            a = a1 + (a2 - a1) * i / n_seg
            pts.append((r_outer * math.cos(a), R_in + r_outer * math.sin(a)))
        for i in range(n_seg, -1, -1):
            a = a1 + (a2 - a1) * i / n_seg
            pts.append((r_inner * math.cos(a), R_in + r_inner * math.sin(a)))
        face = bd.make_face(bd.Wire.make_polygon([bd.Vector(x, y, z_bot) for x, y in pts], close=True))
        return bd.extrude(face, z_top - z_bot, dir=(0, 0, 1))

    skin = arc_shell(R_in, R_out, -bay_h / 2.0, bay_h / 2.0, arc_half_deg)
    skin.material = metals.stainless()
    skin.label = "hull_304l_skin"

    # Three circumferential Z-ring frames protruding radially inward (+Y) by 70 mm
    ring_frames = []
    for rz in (-470.0, 0.0, 470.0):
        rf = arc_shell(R_in - 70.0, R_in, rz - 18.0, rz + 18.0, arc_half_deg)
        rf.material = metals.stainless()
        rf.label = "ring_frame"
        ring_frames.append(rf)

    # Vertical stringers at X = -640, -320, 0, 320, 640 mm (between ring frames, clear of overlap)
    stringers = []
    for deg in (-7.8, -3.9, 0.0, 3.9, 7.8):
        rad = math.radians(-90.0 + deg)
        # Place two vertical segments between the 3 ring frames so zero overlap with ring frames
        for z0, z1 in ((-452.0, -18.0), (18.0, 452.0)):
            r_mid = R_in - 18.0
            sx = r_mid * math.cos(rad)
            sy = R_in + r_mid * math.sin(rad)
            st = (
                bd.Pos(sx, sy, (z0 + z1) / 2.0)
                * bd.Rot(0, 0, deg)
                * bd.Box(16.0, 34.0, z1 - z0)
            )
            st.material = metals.stainless()
            st.label = "hull_stringer"
            stringers.append(st)

    return bd.Compound(children=[skin] + ring_frames + stringers, label="starship_hull_segment")


def make_switch_chassis(label_name: str) -> bd.Compound:
    L, W, H = C.SW_LENGTH, C.SW_WIDTH, C.SW_HEIGHT
    body = bd.Pos(0, 0, H / 2.0) * bd.Box(L, W, H)
    body.material = materials.anodized("#1f3a52")
    body.label = "switch_body"

    c1 = bd.Pos(L / 2.0, -28.0, H / 2.0) * make_mil38999_connector(radius=9.5, length=18.0, color="#2d4c6e")
    c1.label = "port_bank_a"
    c2 = bd.Pos(L / 2.0, 28.0, H / 2.0) * make_mil38999_connector(radius=9.5, length=18.0, color="#2d4c6e")
    c2.label = "port_bank_b"
    return bd.Compound(children=[body, c1, c2], label=label_name)


def make_imu_optical_bench() -> bd.Compound:
    """Precision Invar/Al optical metrology bench holding 3x Tactical FOG IMUs + 1x Dissimilar MEMS IMU."""
    L, W, H = C.IMU_BENCH_L, C.IMU_BENCH_W, C.IMU_BENCH_H
    plate = bd.Pos(0, 0, H / 2.0) * bd.Box(L, W, H)
    plate.material = materials.bead_blasted()
    plate.label = "optical_bench_plate"

    children = [plate]
    # 3x FOG IMUs arranged in orthogonal/skew triad
    fog_coords = [(-62.0, -48.0), (62.0, -48.0), (-62.0, 52.0)]
    for i, (fx, fy) in enumerate(fog_coords, start=1):
        fog = bd.Pos(fx, fy, H + C.FOG_HEIGHT / 2.0) * bd.Box(C.FOG_SIZE, C.FOG_SIZE, C.FOG_HEIGHT)
        fog.material = materials.anodized("#b8860b")  # Gold-anodized precision optical housing
        fog.label = f"fog_imu_{i}"
        children.append(fog)

    # 1x Dissimilar High-G MEMS IMU
    mems = bd.Pos(62.0, 52.0, H + 20.0) * bd.Box(58.0, 58.0, 40.0)
    mems.material = materials.anodized("#5c6b73")
    mems.label = "mems_imu_dissimilar"
    children.append(mems)

    return bd.Compound(children=children, label="quad_imu_optical_bench")


def make_starlink_modem() -> bd.Compound:
    L, W, H = C.STARLINK_BOX_L, C.STARLINK_BOX_W, C.STARLINK_BOX_H
    body = bd.Pos(0, 0, H / 2.0) * bd.Box(L, W, H)
    body.material = materials.powder_coat("#d8dde2", finish="satin")
    body.label = "starlink_modem_body"
    # Twin Ka/Ku RF waveguide / SMP coax ports on +X face
    rf1 = bd.Pos(L / 2.0 + 10.0, -35.0, H / 2.0) * bd.Cylinder(8.0, 20.0, rotation=(0, 90, 0))
    rf1.material = metals.brass()
    rf1.label = "rf_port_a"
    rf2 = bd.Pos(L / 2.0 + 10.0, 35.0, H / 2.0) * bd.Cylinder(8.0, 20.0, rotation=(0, 90, 0))
    rf2.material = metals.brass()
    rf2.label = "rf_port_b"
    return bd.Compound(children=[body, rf1, rf2], label="starlink_rf_modem")


def make_afts_vault(label_name: str) -> bd.Compound:
    """Hermetically segregated AFTS Vault (Red-anodized titanium/Al blast housing, zero shared primary bus)."""
    L, W, H = C.AFTS_L, C.AFTS_W, C.AFTS_H
    vault = bd.Pos(0, 0, H / 2.0) * bd.Box(L, W, H)
    vault.material = materials.anodized("#a61c1c")
    vault.label = "afts_blast_housing"

    # Dedicated keyed EBW firing connector (top face)
    ebw = bd.Pos(0, 0, H + 12.0) * bd.Cylinder(14.0, 24.0)
    ebw.material = metals.stainless()
    ebw.label = "ebw_firing_connector"
    return bd.Compound(children=[vault, ebw], label=label_name)


def make_wire_rope_isolator(label_name: str) -> bd.Compound:
    """Wire-rope shock/vibration isolator connecting hull mounting beam (Y=0) to cold-plate back (Y=ISOLATOR_HEIGHT)."""
    h = C.ISOLATOR_HEIGHT
    base = bd.Pos(0, 5.0, 0) * bd.Box(64.0, 10.0, 28.0)
    top = bd.Pos(0, h - 5.0, 0) * bd.Box(64.0, 10.0, 28.0)
    coil_l = bd.Pos(-18.0, h / 2.0, 0) * bd.Cylinder(11.0, h - 20.0, rotation=(90, 0, 0))
    coil_r = bd.Pos(18.0, h / 2.0, 0) * bd.Cylinder(11.0, h - 20.0, rotation=(90, 0, 0))
    iso = base + top + coil_l + coil_r
    iso.material = metals.stainless()
    iso.label = label_name
    return iso


@model
def avionics_rack():
    """Complete Starship Forward Avionics Bay Rack Assembly."""
    hull = make_curved_hull_segment()

    # Structural mounting standoffs bridging curved ring frames to flat isolator datum plane at Y = 118 mm
    datum_y = 118.0
    cp_back_y = datum_y + C.ISOLATOR_HEIGHT
    cp_front_y = cp_back_y + C.COLD_PLATE_Z

    # Sub-frame vertical rails spanning between ring frames at Z = -470..+470
    # At outer edge of rail X=+/-495, curved ring frame inner face reaches Y = 4496 - sqrt(4426^2 - 495^2) = 97.76 mm.
    # Starting rail at Y = 100.0..118.0 clears ring frames cleanly with zero overlap!
    subframe_parts = []
    for sx in (-460.0, 460.0):
        beam = bd.Pos(sx, 109.0, 0.0) * bd.Box(70.0, 18.0, 976.0)
        beam.material = materials.anodized("#495057")
        beam.label = "rack_mounting_rail"
        subframe_parts.append(beam)

    # 8x Wire-rope vibration isolators (4 per vertical rail)
    isolators = []
    for sx in (-460.0, 460.0):
        for iz in (-320.0, -110.0, 110.0, 320.0):
            iso = bd.Pos(sx, datum_y, iz) * make_wire_rope_isolator("wire_rope_isolator")
            isolators.append(iso)

    # Glycol-Water + 5.5 kg Paraffin PCM Cold Plate (centered in X/Z, spans Y = cp_back_y .. cp_front_y)
    cp = bd.Pos(0.0, cp_back_y + C.COLD_PLATE_Z / 2.0, 0.0) * bd.Box(
        C.COLD_PLATE_X, C.COLD_PLATE_Z, C.COLD_PLATE_Y
    )
    cp.material = metals.aluminum()
    cp.color = "#9aa6b2"
    cp.label = "glycol_pcm_cold_plate"

    # Coolant quick-disconnect inlet/outlet manifolds on right edge of cold plate
    qd_in = bd.Pos(C.COLD_PLATE_X / 2.0 + 22.0, cp_back_y + C.COLD_PLATE_Z / 2.0, -180.0) * bd.Cylinder(
        11.0, 44.0, rotation=(0, 90, 0)
    )
    qd_in.material = materials.anodized("#1f6feb")
    qd_in.label = "coolant_supply_qd"
    qd_out = bd.Pos(C.COLD_PLATE_X / 2.0 + 22.0, cp_back_y + C.COLD_PLATE_Z / 2.0, -120.0) * bd.Cylinder(
        11.0, 44.0, rotation=(0, 90, 0)
    )
    qd_out.material = materials.anodized("#d9531e")
    qd_out.label = "coolant_return_qd"

    # Helper: mount an LRU whose local bottom face is Z=0 flat onto the cold-plate front face (Y = cp_front_y, local +Z -> +Y)
    # Rot(-90, 0, 0) maps local (x, y, z) -> (x, z, -y) so local +Z points along +Y (out from cold plate)!
    def mount_on_coldplate(part: bd.Shape, x: float, z: float, rot_in_plane: float = 0.0) -> bd.Shape:
        return bd.Pos(x, cp_front_y, z) * bd.Rot(-90, 0, 0) * bd.Rot(0, 0, rot_in_plane) * part

    # TOP ROW (Z = +200 mm): 3x TMR Flight Computers (FCU-A, FCU-B, FCU-C) + Starlink Modem
    # With rot_in_plane=90: local +X (connectors) points downward (-Z) toward central harness channel!
    fcu_a = mount_on_coldplate(fcu_chassis_body("fcu_lane_a", "#263238"), x=-440.0, z=215.0, rot_in_plane=90.0)
    fcu_b = mount_on_coldplate(fcu_chassis_body("fcu_lane_b", "#263238"), x=-250.0, z=215.0, rot_in_plane=90.0)
    fcu_c = mount_on_coldplate(fcu_chassis_body("fcu_lane_c", "#263238"), x=-60.0, z=215.0, rot_in_plane=90.0)

    # Top-Right: Quad-Redundant Optical IMU Bench (centered at X = +270, Z = +210)
    imu_bench = mount_on_coldplate(make_imu_optical_bench(), x=270.0, z=210.0, rot_in_plane=0.0)

    # BOTTOM ROW (Z = -200 mm): 2x 48V Smart PDUs + 2x TTEthernet Core Switches + Starlink Modem
    # With rot_in_plane=-90: local +X (connectors) points upward (+Z) toward central harness channel!
    pdu_a = mount_on_coldplate(pdu_enclosure_body("pdu_lv_a"), x=-440.0, z=-195.0, rot_in_plane=-90.0)
    pdu_b = mount_on_coldplate(pdu_enclosure_body("pdu_lv_b"), x=-240.0, z=-195.0, rot_in_plane=-90.0)

    sw_a = mount_on_coldplate(make_switch_chassis("ttethernet_switch_a"), x=-40.0, z=-200.0, rot_in_plane=-90.0)
    sw_b = mount_on_coldplate(make_switch_chassis("ttethernet_switch_b"), x=125.0, z=-200.0, rot_in_plane=-90.0)

    starlink = mount_on_coldplate(make_starlink_modem(), x=385.0, z=-195.0, rot_in_plane=0.0)

    # Central Inter-Row Shielded Harness Cable Tray along Z = 0 on the cold plate
    tray = bd.Pos(-30.0, cp_front_y + 18.0, 0.0) * bd.Box(1080.0, 36.0, 44.0)
    tray.material = materials.anodized("#22272e")
    tray.label = "central_harness_raceway"

    # SEGREGATED AFTS VAULTS A & B mounted independently outside the primary cold plate on dedicated hull standoffs
    # Placed at X = +/-745 mm so inner edge (+/-640 mm) has >= 50 mm strict physical air-gap segregation from Cold Plate (+/-590 mm)!
    # At X = +/-745, ring frame inner face is at Y = 4496 - sqrt(4426^2 - 745^2) = 133 mm; vault back sits at Y = 220 mm.
    afts_a = bd.Pos(-745.0, 220.0, 220.0) * bd.Rot(-90, 0, 0) * make_afts_vault("afts_vault_a")
    afts_b = bd.Pos(745.0, 220.0, -220.0) * bd.Rot(-90, 0, 0) * make_afts_vault("afts_vault_b")

    afts_mount_a = bd.Pos(-745.0, 180.0, 220.0) * bd.Box(150.0, 80.0, 110.0)
    afts_mount_a.material = materials.anodized("#495057")
    afts_mount_a.label = "afts_vault_a_standoff"

    afts_mount_b = bd.Pos(745.0, 180.0, -220.0) * bd.Box(150.0, 80.0, 110.0)
    afts_mount_b.material = materials.anodized("#495057")
    afts_mount_b.label = "afts_vault_b_standoff"

    # Vertical Split Hull Raceways (Bus A Port Blue, Bus B Starboard Grey, 400V HV Orange Conduit)
    race_a = bd.Pos(-720.0, 185.0, -210.0) * bd.Box(42.0, 42.0, 520.0)
    race_a.material = materials.anodized("#1f6feb")
    race_a.label = "port_raceway_bus_a"

    race_b = bd.Pos(720.0, 185.0, 210.0) * bd.Box(42.0, 42.0, 520.0)
    race_b.material = materials.anodized("#57606a")
    race_b.label = "starboard_raceway_bus_b"

    hv_conduit = bd.Pos(-862.0, 200.0, 0.0) * bd.Cylinder(22.0, 1020.0)
    hv_conduit.material = materials.powder_coat("#e8590c", finish="satin")
    hv_conduit.label = "hv_400v_conduit"

    # Rotate 180 deg around Z so the concave inner hull & full avionics bay face toward the default front (-Y) camera!
    bay_raw = bd.Compound(
        children=[
            hull,
            bd.Compound(children=subframe_parts, label="rack_subframe"),
            bd.Compound(children=isolators, label="vibration_isolators"),
            cp,
            qd_in,
            qd_out,
            fcu_a,
            fcu_b,
            fcu_c,
            imu_bench,
            pdu_a,
            pdu_b,
            sw_a,
            sw_b,
            starlink,
            tray,
            afts_a,
            afts_mount_a,
            afts_b,
            afts_mount_b,
            race_a,
            race_b,
            hv_conduit,
        ],
        label="starship_forward_avionics_bay",
    )
    bay = bd.Rot(0, 0, 180) * bay_raw
    bay.label = "starship_forward_avionics_bay"
    return bay


if __name__ == "__main__":
    avionics_rack()
