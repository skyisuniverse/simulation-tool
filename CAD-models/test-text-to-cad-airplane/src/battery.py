"""Structural underfloor EV solid-state battery pack & high-voltage power electronics.

Seated cleanly inside the fuselage belly bay between the retracted main landing
gear wells and beneath the cabin floor, with anodized aluminum battery modules,
thermal cold plate, dual SiC motor inverters, and high-voltage orange busbars.
"""

import build123d as bd
from cad import model
from cad.build123d import memo

import spec


@memo
def _battery_parts():
    parts = []

    x_front = spec.BATTERY_X_FRONT
    x_aft = spec.BATTERY_X_AFT
    pack_len = x_front - x_aft  # 1970 mm
    x_mid = 0.5 * (x_front + x_aft)
    half_w = spec.BATTERY_HALF_W  # 410 mm -> 820 mm wide
    z_bot = spec.BATTERY_Z_BOT    # 695 mm

    # 1. Structural anodized aluminum base tray / liquid thermal cold plate (Z = 695..717)
    tray = bd.Pos(x_mid, 0.0, z_bot + 11.0) * bd.Box(pack_len, 2.0 * half_w, 22.0)
    spec.apply_finish(tray, spec.mat_titanium, "battery_cold_plate")
    parts.append(tray)

    # 2. 10 Modular solid-state battery cell blocks (2 rows x 5 columns, Z = 720..832)
    n_cols = 5
    gap_x = 18.0
    margin_x = 30.0
    mod_len = (pack_len - 2.0 * margin_x - (n_cols - 1) * gap_x) / n_cols
    mod_w = half_w - 34.0  # leaves central spine gap for HV busbars
    mod_h = 112.0
    z_mod_c = z_bot + 25.0 + mod_h / 2.0

    for col in range(n_cols):
        cx = x_aft + margin_x + mod_len / 2.0 + col * (mod_len + gap_x)
        for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
            cy = y_sign * (24.0 + mod_w / 2.0)
            mod = bd.Pos(cx, cy, z_mod_c) * bd.Box(mod_len, mod_w, mod_h)
            spec.apply_finish(mod, spec.mat_battery, f"battery_module_{col + 1}_{side}")
            parts.append(mod)

    # 3. High-voltage central orange spine busbars (stopping cleanly 4 mm before PDU front face)
    pdu_x = x_front + 135.0
    pdu_aft_x = pdu_x - 95.0  # PDU is 190 mm long
    bus_x_aft = x_aft + 20.0
    bus_x_front = pdu_aft_x - 4.0
    bus_len = bus_x_front - bus_x_aft
    bus_x_mid = 0.5 * (bus_x_front + bus_x_aft)
    for side, y_pos in (("pos", 10.0), ("neg", -10.0)):
        bus = bd.Pos(bus_x_mid, y_pos, z_bot + 118.0) * bd.Box(bus_len, 10.0, 14.0)
        spec.apply_finish(bus, spec.mat_hv_orange, f"hv_busbar_{side}")
        parts.append(bus)

    # 4. Forward Dual Silicon-Carbide (SiC) Inverter & BMS Power Distribution Unit
    # Slightly narrower (450 mm) and seated cleanly above the curved belly pod floor
    pdu = bd.Pos(pdu_x, 0.0, z_bot + 72.0) * bd.Box(185.0, 450.0, 96.0)
    spec.apply_finish(pdu, spec.mat_carbon_dark, "sic_inverter_pdu")
    parts.append(pdu)

    # 5. Lateral high-voltage orange wing-feed conduits sitting 6 mm above module tops (zero overlap!)
    # Module tops are at z_bot + 25 + 112 = z_bot + 137; busbar top is z_bot + 125.
    # Place feed cylinders at Z = z_bot + 148 (radius 8 mm -> Z = z_bot + 140..156, still well below cabin floor 855!)
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        feed = (
            bd.Pos(240.0, y_sign * 220.0, z_bot + 147.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(8.0, 380.0)
        )
        spec.apply_finish(feed, spec.mat_hv_orange, f"hv_wing_feed_{side}")
        parts.append(feed)

    return bd.Compound(children=parts, label="battery_pack")


@model
def battery_pack():
    return _battery_parts()


if __name__ == "__main__":
    battery_pack()
