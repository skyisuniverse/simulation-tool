"""8-lambda CW Comb Laser Module, copper heatpipes, finned rear heatsink, and dual 60 mm exhaust fans."""

from __future__ import annotations

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import params as P


@model
def cw_comb_laser_module():
    """Hermetically sealed 8-channel C-band CW DWDM Comb Laser Module (Left Bay)."""
    parts = []

    # 1. OFHC Copper thermal mounting baseplate (Z: 11.0..13.5 mm)
    base = bd.Pos(P.LASER_X, P.LASER_Y, P.Z_FLOOR_TOP + 1.25) * bd.Box(P.LASER_W + 2.0, P.LASER_D + 2.0, 2.5)
    base = base.fillet(1.5, base.edges().filter_by(bd.Axis.Z))
    base.material = metals.copper()
    base.color = "#c87544"
    base.label = "laser_copper_base"
    parts.append(base)

    # 2. Gold/Champagne-Titanium anodized hermetic DFB laser bank enclosure (Z: 13.5..39.0 mm)
    body_h = P.LASER_H - 2.5
    body = bd.Pos(P.LASER_X, P.LASER_Y, P.Z_FLOOR_TOP + 2.5 + body_h / 2.0) * bd.Box(P.LASER_W, P.LASER_D, body_h)
    body = body.fillet(2.5, body.edges().filter_by(bd.Axis.Z))
    # Subtle top cooling grooves machined across X
    grooves = []
    for i in range(6):
        gy = P.LASER_Y - 22.0 + i * 8.8
        grooves.append(bd.Pos(P.LASER_X, gy, P.Z_FLOOR_TOP + P.LASER_H - 0.8) * bd.Box(P.LASER_W - 8.0, 3.0, 2.0))
    body = body - grooves
    body.material = materials.anodized("gold")
    body.material.pbr = body.material.pbr.override(roughness=0.28)
    body.color = "#b8964c"
    body.label = "cw_comb_laser_housing"
    parts.append(body)

    # 3. Yellow Class-1M/3B Laser Aperture Caution Emblem Plate on top front
    plate = bd.Pos(P.LASER_X, P.LASER_Y - 28.0, P.Z_FLOOR_TOP + P.LASER_H + 0.35) * bd.Box(26.0, 10.0, 0.7)
    plate.material = plastics.abs_()
    plate.color = "#eab308"
    plate.label = "laser_warning_plate"
    parts.append(plate)

    # 4. PM-1550 Optical Output Bulkhead Collar on East-Front face (X = -56, Y = -38, Z = 26)
    out_x = P.LASER_X + P.LASER_W / 2.0
    collar = bd.Pos(out_x + 2.0, P.LASER_Y - 20.0, 26.0) * bd.Rot(0, 90, 0) * bd.Cylinder(3.2, 4.0)
    collar.material = metals.stainless()
    collar.color = "#cbd5e1"
    collar.label = "laser_pm1550_output_port"
    parts.append(collar)

    # 5. Gold SMA RF/Monitor Port on Rear face (Y = +20, Z = 26)
    sma = bd.Pos(P.LASER_X + 12.0, P.LASER_Y + P.LASER_D / 2.0 + 3.5, 26.0) * bd.Rot(90, 0, 0) * bd.Cylinder(3.0, 7.0)
    sma.material = metals.gold()
    sma.color = "#d4af37"
    sma.label = "laser_sma_monitor"
    parts.append(sma)

    # 6. 6-pin electrical control connector housing on Rear face (clear of heatpipe aisle!)
    ctrl = bd.Pos(P.LASER_X - 10.0, P.LASER_Y + P.LASER_D / 2.0 + 2.0, 22.0) * bd.Box(16.0, 4.0, 6.0)
    ctrl.material = materials.connector_housing("black")
    ctrl.color = "#1e232a"
    ctrl.label = "laser_ctrl_connector"
    parts.append(ctrl)

    return bd.Compound(children=parts, label="cw_comb_laser_module")


def _build_axial_fan(cx: float, cy: float, cz: float, idx: int) -> bd.Compound:
    """60x60x15 mm axial exhaust fan (frame + hub + 7 swept blades)."""
    f_parts = []
    # Outer square housing with circular rotor bore
    outer = bd.Pos(cx, cy, cz) * bd.Box(P.FAN_SIZE, P.FAN_DEPTH, P.FAN_SIZE)
    outer = outer.fillet(3.0, outer.edges().filter_by(bd.Axis.Y))
    bore = bd.Pos(cx, cy, cz) * bd.Rot(90, 0, 0) * bd.Cylinder(27.5, P.FAN_DEPTH + 2.0)
    # 4 corner M4 mounting holes
    holes = [bore]
    for sx in (-25.0, 25.0):
        for sz in (-25.0, 25.0):
            holes.append(bd.Pos(cx + sx, cy, cz + sz) * bd.Rot(90, 0, 0) * bd.Cylinder(2.1, P.FAN_DEPTH + 2.0))
    frame = outer - holes
    frame.material = materials.connector_housing("black")
    frame.color = "#22252b"
    frame.label = f"fan_{idx}_frame"
    f_parts.append(frame)

    # Central rotor hub + 7 angled turbine blades
    hub = bd.Pos(cx, cy, cz) * bd.Rot(90, 0, 0) * bd.Cylinder(10.5, P.FAN_DEPTH - 3.0)
    blades = [hub]
    for b in range(7):
        ang = b * (360.0 / 7.0)
        # Pitch-angled blade centered radially from r=10 to r=26 mm
        blade = bd.Pos(0, 0, 18.0) * bd.Rot(0, 28, 0) * bd.Box(7.5, 1.4, 16.0)
        blade = bd.Pos(cx, cy, cz) * bd.Rot(0, ang, 0) * blade
        blades.append(blade)
    rotor = blades[0]
    for bl in blades[1:]:
        rotor = rotor + bl
    rotor.material = plastics.abs_()
    rotor.color = "#4b3832"  # Noctua-inspired warm industrial brown-bronze accent
    rotor.label = f"fan_{idx}_rotor"
    f_parts.append(rotor)

    return bd.Compound(children=f_parts, label=f"axial_fan_60mm_{idx}")


@model
def rear_thermal_cooling_assembly():
    """Elevated CNC finned aluminum rear heatsink, twin Ø5 mm copper heatpipes, and dual 60 mm exhaust fans."""
    parts = []

    # 1. Rear Finned Aluminum Heatsink (X: -108..+22, Y: +48..+76, Z: 38..71 mm)
    hs_w = P.HEATSINK_X1 - P.HEATSINK_X0
    hs_d = P.HEATSINK_Y1 - P.HEATSINK_Y0
    hs_cx = 0.5 * (P.HEATSINK_X0 + P.HEATSINK_X1)
    hs_cy = 0.5 * (P.HEATSINK_Y0 + P.HEATSINK_Y1)

    base_bar = bd.Pos(hs_cx, hs_cy, P.HEATSINK_Z0 + 2.0) * bd.Box(hs_w, hs_d, 4.0)
    fin_h = P.HEATSINK_Z1 - (P.HEATSINK_Z0 + 4.0)
    n_fins = 25
    fin_pitch = (hs_w - 2.0) / (n_fins - 1)
    fins = [base_bar]
    for i in range(n_fins):
        fx = P.HEATSINK_X0 + 1.0 + i * fin_pitch
        fins.append(bd.Pos(fx, hs_cy, P.HEATSINK_Z0 + 4.0 + fin_h / 2.0) * bd.Box(1.5, hs_d, fin_h))

    heatsink = fins[0]
    for f in fins[1:]:
        heatsink = heatsink + f
    heatsink.material = materials.anodized("silver")
    heatsink.color = "#b8c2cc"
    heatsink.label = "rear_finned_heatsink"
    parts.append(heatsink)

    # 2. Twin Ø3.5 mm Sintered Copper Heatpipes routing from PIC TEC Coldplate -> Open Center-Left Aisle -> Rear Heatsink
    # Horizontally separated in X (-48.5 vs -52.8 = 4.3 mm center-to-center > 3.5 mm OD) AND vertically separated in Z -> ZERO overlap!
    hp_specs = [
        ("copper_heatpipe_lower", P.PIC_Y + 6.0, -48.5, 14.0, P.HEATSINK_Y0 + 6.0),
        ("copper_heatpipe_upper", P.PIC_Y - 6.0, -52.8, 19.2, P.HEATSINK_Y0 + 18.0),
    ]
    r_hp = 1.75
    for label, start_y, aisle_x, aisle_z, end_y in hp_specs:
        pts = [
            (P.PIC_X - P.COLDPLATE_W / 2.0 - 0.25, start_y, aisle_z),
            (aisle_x, start_y, aisle_z),
            (aisle_x, end_y, aisle_z),
            (aisle_x, end_y, P.HEATSINK_Z0 - 0.25),
        ]
        segs = []
        for a, b in zip(pts, pts[1:]):
            va, vb = bd.Vector(*a), bd.Vector(*b)
            dv = vb - va
            seg_len = dv.length
            mid = (va + vb) * 0.5
            plane = bd.Plane(origin=mid, z_dir=dv.normalized())
            segs.append(plane * bd.Cylinder(r_hp, seg_len))
        for p in pts[1:-1]:
            segs.append(bd.Pos(*p) * bd.Sphere(r_hp))
        pipe = segs[0]
        for s in segs[1:]:
            pipe = pipe + s
        pipe.material = metals.copper()
        pipe.material.pbr = pipe.material.pbr.override(roughness=0.22)
        pipe.color = "#d07c48"
        pipe.label = label
        parts.append(pipe)

    # 3. Dual 60x60x15 mm Axial Exhaust Fans mounted cleanly behind the finned heatsink
    for idx, fx in enumerate(P.FAN_XS, start=1):
        parts.append(_build_axial_fan(fx, P.FAN_Y_CENTER, P.FAN_Z_CENTER, idx))

    return bd.Compound(children=parts, label="rear_thermal_cooling")


if __name__ == "__main__":
    cw_comb_laser_module()
    rear_thermal_cooling_assembly()
