"""Autonomous Heavy Logistics, Steel Coil Yard & Cryo-Proof Test Pad.

Models:
  - autonomous_spmt: Electric cabless multi-axle Self-Propelled Modular Transporter
    carrying a 4-ring stainless Starship barrel (or full Ship stage)
  - build_coil_receiving_yard: West 304L steel coil depot, autonomous electric haulers
    & automated rail gantry crane
  - build_cryo_proof_pad: South-West blast-bermed LN2 cryogenic proof-test stand
"""

import math
import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import COIL_OD, COIL_W, CRYO_PAD_CX, CRYO_PAD_CY, M, STARSHIP_OD
from lib.materials import apply_material
from ring_production_cell import build_steel_coil
from starship_vehicles import build_barrel_stack, build_dome_bulkhead, build_starship_upper_stage


def _box_at(dx, dy, dz, x=0.0, y=0.0, z=0.0, mat="structural_steel", label="part"):
    s = bd.Pos(x, y, z + dz / 2.0) * bd.Box(dx, dy, dz)
    apply_material(s, mat)
    s.label = label
    return s


def _cyl_at(r, h, x=0.0, y=0.0, z=0.0, mat="structural_steel", label="part"):
    s = bd.Pos(x, y, z + h / 2.0) * bd.Cylinder(r, h)
    apply_material(s, mat)
    s.label = label
    return s


@memo
def build_autonomous_spmt(payload: str = "barrel"):
    """Build an electric autonomous cabless SPMT heavy transporter (14 m x 11 m, Z=0).

    payload: "barrel" (4-ring stainless section), "ship" (52 m Starship upper stage), or "empty"
    """
    parts = []
    deck_z = 1.25 * M
    deck_h = 0.65 * M

    # 2 side-by-side 6-axle electric SPMT bogie trains coupled by steel cross-bolsters
    wheel_proto = bd.Rot(90, 0, 0) * bd.Cylinder(0.46 * M, 0.38 * M)
    apply_material(wheel_proto, "rubber_tire")
    hub_proto = bd.Rot(90, 0, 0) * bd.Cylinder(0.20 * M, 0.42 * M)
    apply_material(hub_proto, "robot_yellow")

    for side_i, sy in enumerate((-3.6 * M, 3.6 * M)):
        # Longitudinal bogie spine beam
        beam = _box_at(13.6 * M, 2.8 * M, deck_h, 0.0, sy, deck_z, "robot_yellow", f"spmt_module_{side_i + 1}")
        # Autonomous electric battery pack power-pack unit (PPU) at West end
        ppu = _box_at(2.1 * M, 2.4 * M, 1.35 * M, -7.8 * M, sy, deck_z - 0.10 * M, "megapack_white", f"electric_ppu_{side_i + 1}")
        ppu_cap = _box_at(2.15 * M, 2.45 * M, 0.25 * M, -7.8 * M, sy, deck_z + 1.25 * M, "megapack_trim", f"ppu_cap_{side_i + 1}")
        parts.extend([beam, ppu, ppu_cap])

        # 6 axle lines per module (2 wheel pairs per side = 24 tires per module)
        for ax in range(6):
            ax_x = -5.5 * M + ax * 2.2 * M
            strut = _box_at(0.35 * M, 2.4 * M, 0.72 * M, ax_x, sy, 0.52 * M, "structural_steel", f"axle_strut_{side_i}_{ax}")
            parts.append(strut)
            for wy in (-1.05 * M, 1.05 * M):
                w = bd.Pos(ax_x, sy + wy, 0.46 * M) * wheel_proto
                w.label = f"tire_{side_i}_{ax}_{1 if wy > 0 else 0}"
                h = bd.Pos(ax_x, sy + wy, 0.46 * M) * hub_proto
                h.label = f"hub_{side_i}_{ax}_{1 if wy > 0 else 0}"
                parts.extend([w, h])

    # Cross-bolster steel load platform bridging both SPMT trains
    bolster_z = deck_z + deck_h
    for k, bx in enumerate((-4.2 * M, 0.0, 4.2 * M)):
        cb = _box_at(1.25 * M, 10.6 * M, 0.55 * M, bx, 0.0, bolster_z, "structural_steel", f"cross_bolster_{k + 1}")
        parts.append(cb)

    # Starship 9.0 m Circular Transport Stand Adapter seated on bolsters
    stand_z = bolster_z + 0.55 * M
    ring_stand = bd.Pos(0.0, 0.0, stand_z + 0.60 * M) * (
        bd.Cylinder(4.85 * M, 1.20 * M) - bd.Cylinder(4.10 * M, 1.20 * M)
    )
    apply_material(ring_stand, "robot_yellow")
    ring_stand.label = "starship_transport_ring"
    parts.append(ring_stand)

    # 4 Autonomous LiDAR / Vision Guidance Sensor Pods on corners
    for k, (sx, sy) in enumerate(((-6.6 * M, -4.8 * M), (6.6 * M, -4.8 * M), (-6.6 * M, 4.8 * M), (6.6 * M, 4.8 * M))):
        mast = _cyl_at(0.12 * M, 1.2 * M, sx, sy, bolster_z, "robot_dark", f"lidar_mast_{k + 1}")
        beacon = _cyl_at(0.18 * M, 0.25 * M, sx, sy, bolster_z + 1.2 * M, "status_cyan", f"lidar_dome_{k + 1}")
        parts.extend([mast, beacon])

    payload_z = stand_z + 1.20 * M
    if payload == "barrel":
        b = bd.Pos(0.0, 0.0, payload_z) * build_barrel_stack(num_rings=4, with_stringers=False)
        b.label = "spmt_payload_barrel"
        parts.append(b)
    elif payload == "ship":
        ship = bd.Pos(0.0, 0.0, payload_z) * build_starship_upper_stage(with_tps=True, with_flaps=True, with_engines=True)
        ship.label = "spmt_payload_starship"
        parts.append(ship)

    return bd.Compound(children=parts, label=f"autonomous_spmt_{payload}")


@memo
def build_autonomous_coil_truck():
    """Cabless electric autonomous heavy flatbed carrier transporting 2x 304L steel coils."""
    parts = []
    # Sleek cabless autonomous electric tractor front unit (+X forward)
    chassis = _box_at(14.5 * M, 2.6 * M, 0.55 * M, 0.0, 0.0, 0.95 * M, "structural_steel", "truck_chassis")
    auto_nose = _box_at(3.4 * M, 2.65 * M, 1.95 * M, 5.6 * M, 0.0, 1.45 * M, "robot_white", "autonomous_tractor_pod")
    sensor_bar = _box_at(0.25 * M, 2.4 * M, 0.35 * M, 7.35 * M, 0.0, 2.85 * M, "status_cyan", "tractor_lidar_bar")
    parts.extend([chassis, auto_nose, sensor_bar])

    wheel_proto = bd.Rot(90, 0, 0) * bd.Cylinder(0.48 * M, 0.35 * M)
    apply_material(wheel_proto, "rubber_tire")
    for k, wx in enumerate((-5.8 * M, -4.4 * M, -3.0 * M, 3.6 * M, 5.8 * M)):
        for sy in (-1.25 * M, 1.25 * M):
            w = bd.Pos(wx, sy, 0.48 * M) * wheel_proto
            w.label = f"truck_wheel_{k}_{1 if sy > 0 else 0}"
            parts.append(w)

    # 2 gleaming 304L stainless steel coils seated on wooden/steel cradle chocks
    coil_proto = build_steel_coil(horizontal=True)
    for k, cx in enumerate((-3.5 * M, 0.5 * M)):
        cradle = _box_at(2.1 * M, 2.2 * M, 0.35 * M, cx, 0.0, 1.50 * M, "robot_yellow", f"coil_cradle_{k + 1}")
        c = bd.Pos(cx, 0.0, 1.85 * M) * coil_proto
        c.label = f"delivered_coil_{k + 1}"
        parts.extend([cradle, c])

    return bd.Compound(children=parts, label="autonomous_coil_truck")


@memo
def build_coil_receiving_yard():
    """West 304L Steel Coil Receiving & Automated Gantry Yard (X: -182 to -134 m, Y: +18 to +102 m)."""
    parts = []
    coil_proto = build_steel_coil(horizontal=True)

    # 3 rows x 6 stainless steel coils in outdoor automated buffer yard (X: -168 to -142 m, Y: +40 to +92 m)
    idx = 1
    for ix, cx in enumerate((-166.0 * M, -155.0 * M, -144.0 * M)):
        for iy in range(6):
            cy = 44.0 * M + iy * 8.5 * M
            chock = _box_at(2.4 * M, 2.3 * M, 0.32 * M, cx, cy, 0.0, "structural_steel", f"coil_chock_{idx:02d}")
            coil = bd.Pos(cx, cy, 0.32 * M) * coil_proto
            coil.label = f"buffer_coil_{idx:02d}"
            parts.extend([chock, coil])
            idx += 1

    # Automated Outdoor Rail Gantry Crane spanning the coil buffer yard
    for rx_i, rx in enumerate((-172.0 * M, -138.0 * M)):
        rail = _box_at(0.60 * M, 62.0 * M, 0.45 * M, rx, 66.0 * M, 0.0, "structural_steel", f"coil_crane_rail_{rx_i + 1}")
        parts.append(rail)

    # Mobile Portal Gantry Crane at Y = 68 m lifting coils toward Starfactory intake
    gy = 68.0 * M
    for sx_i, sx in enumerate((-172.0 * M, -138.0 * M)):
        leg = _box_at(1.2 * M, 1.8 * M, 13.5 * M, sx, gy, 0.45 * M, "robot_yellow", f"gantry_leg_{sx_i + 1}")
        parts.append(leg)
    bridge = _box_at(36.0 * M, 2.2 * M, 1.8 * M, -155.0 * M, gy, 13.5 * M, "robot_yellow", "coil_gantry_bridge")
    trolley = _box_at(3.2 * M, 2.6 * M, 1.2 * M, -144.0 * M, gy, 15.1 * M, "robot_blue", "coil_hoist_trolley")
    parts.extend([bridge, trolley])

    # 2 Autonomous Electric Coil Delivery Trucks staged in unloading lane (Y = +26 m)
    truck_proto = build_autonomous_coil_truck()
    t1 = bd.Pos(-164.0 * M, 26.0 * M, 0.0) * truck_proto
    t1.label = "autonomous_coil_truck_1"
    t2 = bd.Pos(-145.0 * M, 26.0 * M, 0.0) * truck_proto
    t2.label = "autonomous_coil_truck_2"
    parts.extend([t1, t2])

    return bd.Compound(children=parts, label="coil_receiving_yard")


@memo
def build_cryo_proof_pad():
    """South-West Automated Cryo-Proof & Structural Pressure Test Pad (centered at CRYO_PAD_CX, CY)."""
    parts = []
    # Concrete raised blast pad (48 m x 68 m)
    pad = _box_at(48.0 * M, 68.0 * M, 0.55 * M, 0.0, 0.0, 0.0, "concrete_dark", "cryo_pad_deck")
    parts.append(pad)

    # Reinforced concrete L-shaped protective blast wall shielding North & East factory zones
    wall_n = _box_at(48.0 * M, 1.8 * M, 11.0 * M, 0.0, 33.0 * M, 0.55 * M, "concrete_light", "blast_wall_north")
    wall_e = _box_at(1.8 * M, 68.0 * M, 11.0 * M, 23.0 * M, 0.0, 0.55 * M, "concrete_light", "blast_wall_east")
    parts.extend([wall_n, wall_e])

    # Cryo-Proof Thrust Simulator & Hydraulic Hold-Down Test Stand (South-West corner of pad)
    stand_x, stand_y = -6.0 * M, -10.0 * M
    plinth = _cyl_at(6.4 * M, 2.4 * M, stand_x, stand_y, 0.55 * M, "concrete_light", "proof_stand_plinth")
    clamp_ring = bd.Pos(stand_x, stand_y, 3.55 * M) * (bd.Cylinder(5.2 * M, 1.2 * M) - bd.Cylinder(4.3 * M, 1.2 * M))
    apply_material(clamp_ring, "robot_yellow")
    clamp_ring.label = "hydraulic_holddown_ring"

    # Test Article: 4-ring Cryogenic Test Tank capped with Ellipsoidal Bulkhead Dome
    test_barrel = bd.Pos(stand_x, stand_y, 3.0 * M) * build_barrel_stack(num_rings=4, with_stringers=False)
    test_barrel.label = "cryo_test_tank_barrel"
    test_dome = bd.Pos(stand_x, stand_y, 3.0 * M + 4 * 1.83 * M) * build_dome_bulkhead(inverted=False)
    test_dome.label = "cryo_test_tank_dome"
    parts.extend([plinth, clamp_ring, test_barrel, test_dome])

    # Automated Cryogenic Umbilical Tower beside the test article
    umb_tower = _box_at(2.4 * M, 2.4 * M, 15.5 * M, stand_x + 8.5 * M, stand_y, 0.55 * M, "structural_steel", "cryo_umbilical_tower")
    umb_arm = _box_at(4.5 * M, 0.65 * M, 0.65 * M, stand_x + 6.2 * M, stand_y, 8.2 * M, "robot_orange", "cryo_umbilical_arm")
    parts.extend([umb_tower, umb_arm])

    # 3 Vertical Insulated White LN2 Cryogenic Storage Tanks + Subcooler Skid (North side of pad)
    for k, tx in enumerate((-13.0 * M, -4.5 * M, 4.0 * M)):
        t_skirt = _cyl_at(2.7 * M, 2.2 * M, tx, 18.0 * M, 0.55 * M, "structural_steel", f"ln2_skirt_{k + 1}")
        t_body = _cyl_at(2.6 * M, 15.0 * M, tx, 18.0 * M, 2.75 * M, "cryo_white", f"ln2_tank_{k + 1}")
        t_cap = bd.Pos(tx, 18.0 * M, 17.75 * M) * bd.Sphere(2.6 * M)
        apply_material(t_cap, "cryo_white")
        t_cap.label = f"ln2_dome_{k + 1}"
        parts.extend([t_skirt, t_body, t_cap])

    # Horizontal LN2 subcooler & high-pressure cryo pump skid
    subcooler = bd.Pos(13.5 * M, 15.0 * M, 2.6 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(1.65 * M, 12.0 * M)
    apply_material(subcooler, "cryo_white")
    subcooler.label = "ln2_subcooler_vessel"
    pipe_rack = _box_at(1.2 * M, 24.0 * M, 0.85 * M, 10.5 * M, 2.0 * M, 1.8 * M, "aluminum_frame", "cryo_transfer_piperack")
    parts.extend([subcooler, pipe_rack])

    pad_comp = bd.Compound(children=parts, label="cryo_proof_pad_local")
    placed = bd.Pos(CRYO_PAD_CX, CRYO_PAD_CY, 0.0) * pad_comp
    placed.label = "cryo_proof_pad"
    return placed


@model
def autonomous_spmt():
    """Standalone electric autonomous cabless SPMT carrying a 4-ring Starship barrel."""
    return build_autonomous_spmt(payload="barrel")


if __name__ == "__main__":
    autonomous_spmt()
