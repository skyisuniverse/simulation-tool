"""Vesper-1 Habitable Cabin Interior: Sub-Floor ECLSS/Battery Bay, Crew Couch, Cockpit & Parachutes."""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model

from lib.spec import (
    CABIN_FLOOR_Z,
    COL_ACCENT_ORANGE,
    COL_ALUMINUM,
    COL_BATTERY,
    COL_CABIN_LINER,
    COL_CARBON,
    COL_DISPLAY_BG,
    COL_DISPLAY_UI,
    COL_FUEL_TANK,
    COL_GOLD_MLI,
    COL_HANDRAIL,
    COL_OX_TANK,
    COL_SEAT_PAD,
    COL_SEAT_SHELL,
    COL_TITANIUM,
    PV_FLOOR_Z,
    pv_inner_radius,
)


def _pill_tank(radius: float, cyl_len: float):
    """Hemispherical-end COPV tank centered at origin along Z."""
    cyl = bd.Cylinder(radius, cyl_len)
    cap_top = bd.Pos(0, 0, cyl_len / 2.0) * bd.Sphere(radius)
    cap_bot = bd.Pos(0, 0, -cyl_len / 2.0) * bd.Sphere(radius)
    return cyl + cap_top + cap_bot


def _build_subfloor_bay():
    """Main cabin floor deck plus sub-floor batteries, O2/N2/water tanks & avionics."""
    parts = []
    z_base = PV_FLOOR_Z + 24.0  # 309 mm (2 mm above inner PV bulkhead)

    # Cabin floor structural honeycomb deck at Z = 542..560 mm
    r_floor = pv_inner_radius(CABIN_FLOOR_Z) - 10.0  # 992 mm, clear inside PV wall
    floor = bd.Pos(0, 0, CABIN_FLOOR_Z - 9.0) * bd.Cylinder(r_floor, 18.0)
    floor.label = "cabin_floor_deck"
    floor.material = metals.aluminum()
    floor.material.pbr = floor.material.pbr.override(roughness=0.52)
    floor.color = COL_CABIN_LINER
    parts.append(floor)

    # 2x CM Li-Ion Battery Packs (12 kWh total) under +Y and -Y floor sectors (Y = +-430, clear of COPVs!)
    for idx, y_pos in enumerate((435.0, -435.0), start=1):
        box = bd.Pos(0, y_pos, z_base + 92.0) * bd.Box(340.0, 200.0, 180.0)
        box.label = f"cm_battery_pack_{idx}"
        box.material = metals.aluminum()
        box.material.pbr = box.material.pbr.override(roughness=0.4)
        box.color = COL_BATTERY
        parts.append(box)

    # 2x 300-bar Oxygen COPV tanks (port sub-floor, Y = 0, total Y span +-228 mm -> 107 mm clear of batteries!)
    for idx, x_pos in enumerate((-485.0, -255.0), start=1):
        tank = (
            bd.Pos(x_pos, 0.0, z_base + 104.0)
            * bd.Rot(90, 0, 0)
            * _pill_tank(88.0, 280.0)
        )
        tank.label = f"eclss_o2_copv_{idx}"
        tank.material = plastics.cfrp()
        tank.material.pbr = tank.material.pbr.override(roughness=0.36)
        tank.color = COL_OX_TANK
        parts.append(tank)

    # 1x 300-bar N2 COPV + 1x Potable Water Tank (starboard sub-floor)
    n2_tank = (
        bd.Pos(255.0, 0.0, z_base + 104.0)
        * bd.Rot(90, 0, 0)
        * _pill_tank(88.0, 280.0)
    )
    n2_tank.label = "eclss_n2_copv"
    n2_tank.material = plastics.cfrp()
    n2_tank.material.pbr = n2_tank.material.pbr.override(roughness=0.36)
    n2_tank.color = COL_FUEL_TANK
    parts.append(n2_tank)

    water_tank = (
        bd.Pos(485.0, 0.0, z_base + 104.0)
        * bd.Rot(90, 0, 0)
        * _pill_tank(90.0, 270.0)
    )
    water_tank.label = "potable_water_tank"
    water_tank.material = metals.titanium()
    water_tank.material.pbr = water_tank.material.pbr.override(roughness=0.32)
    water_tank.color = COL_HANDRAIL
    parts.append(water_tank)

    # Central Flight Computer & GNC Avionics Rack under the seat (X = -120..+120, Y = -180..+180)
    avionics = bd.Pos(0, 0.0, z_base + 82.0) * bd.Box(240.0, 360.0, 160.0)
    avionics.label = "flight_computer_chassis"
    avionics.material = metals.aluminum()
    avionics.material.pbr = avionics.material.pbr.override(roughness=0.32)
    avionics.color = COL_GOLD_MLI
    parts.append(avionics)

    return parts, floor


def _build_crew_couch(floor):
    """Ergonomic reclined single-pilot carbon-composite couch with cushions & controllers."""
    parts = []
    xc = -20.0

    shell_pts = [
        (560.0, 1080.0),
        (420.0, 960.0),
        (140.0, 815.0),
        (-90.0, 745.0),
        (-360.0, 885.0),
        (-545.0, 695.0),
        (-575.0, 718.0),
        (-370.0, 922.0),
        (-95.0, 782.0),
        (155.0, 852.0),
        (445.0, 998.0),
        (586.0, 1106.0),
    ]
    with bd.BuildSketch() as sk_shell:
        with bd.BuildLine():
            bd.Polyline(*shell_pts, close=True)
        bd.make_face()
    shell_yz = bd.Plane.YZ.offset(xc - 260.0) * sk_shell.face()
    couch_shell = bd.extrude(shell_yz, 520.0, dir=(1, 0, 0))

    for x_sign in (-1.0, 1.0):
        bolster = (
            bd.Pos(xc + x_sign * 255.0, 120.0, 875.0)
            * bd.Rot(28.0, 0, 0)
            * bd.Box(28.0, 560.0, 120.0)
        )
        couch_shell = couch_shell + bolster
    couch_shell.label = "crew_couch_shell"
    couch_shell.material = plastics.cfrp()
    couch_shell.material.pbr = couch_shell.material.pbr.override(roughness=0.42, metalness=0.08)
    couch_shell.color = COL_SEAT_SHELL
    parts.append(couch_shell)

    # Contoured Nomex cushions trimmed cleanly to the upper face of the carbon shell (0 overlap!)
    pad_specs = [
        ("headrest_pad", 460.0, 1058.0, 38.0, 360.0, 180.0, 44.0),
        ("backrest_pad", 200.0, 895.0, 29.0, 440.0, 370.0, 44.0),
        ("seatpan_pad", -185.0, 845.0, -26.0, 440.0, 280.0, 44.0),
        ("calf_pad", -432.0, 842.0, 46.0, 410.0, 220.0, 38.0),
    ]
    for pname, yp, zp, rx, wx, ly, tz in pad_specs:
        pad = (
            bd.Pos(xc, yp, zp)
            * bd.Rot(rx, 0, 0)
            * bd.Box(wx, ly, tz)
        ) - couch_shell
        pad.label = pname
        pad.material = plastics.tpu()
        pad.material.pbr = pad.material.pbr.override(roughness=0.82)
        pad.color = COL_SEAT_PAD
        parts.append(pad)

    # 4x Shock-attenuating titanium seat struts trimmed cleanly between floor top and shell underside
    struts = []
    for x_off in (-185.0, 185.0):
        s_rear = bd.Pos(xc + x_off, 340.0, 740.0) * bd.Cylinder(22.0, 360.0)
        s_front = bd.Pos(xc + x_off, -240.0, 690.0) * bd.Cylinder(22.0, 260.0)
        struts.extend([s_rear, s_front])
    footbar = bd.Pos(xc, -565.0, 635.0) * bd.Rot(0, 90, 0) * bd.Cylinder(18.0, 440.0)
    foot_posts = [
        bd.Pos(xc + sx * 190.0, -565.0, 598.0) * bd.Cylinder(15.0, 76.0)
        for sx in (-1.0, 1.0)
    ]
    seat_frame = struts[0]
    for st in struts[1:] + [footbar] + foot_posts:
        seat_frame = seat_frame + st
    seat_frame = seat_frame - couch_shell - floor
    seat_frame.label = "couch_shock_struts"
    seat_frame.material = metals.titanium()
    seat_frame.material.pbr = seat_frame.material.pbr.override(roughness=0.35)
    seat_frame.color = COL_TITANIUM
    parts.append(seat_frame)

    # Twin armrests + 3-DOF hand controllers (shifted cleanly outside bolster wings, trimmed to shell)
    for side, x_sign in (("port", -1.0), ("stbd", 1.0)):
        arm_x = xc + x_sign * 304.0
        armrest = bd.Pos(arm_x, -40.0, 940.0) * bd.Box(64.0, 310.0, 32.0)
        support = bd.Pos(arm_x, -20.0, 865.0) * bd.Box(28.0, 70.0, 130.0)
        stick_base = bd.Pos(arm_x, -175.0, 975.0) * bd.Cylinder(22.0, 42.0)
        stick_grip = (
            bd.Pos(arm_x, -185.0, 1045.0)
            * bd.Rot(-16.0, 0, 0)
            * bd.Cylinder(15.0, 110.0)
        )
        ctrl = (armrest + support + stick_base + stick_grip) - couch_shell
        ctrl.label = f"hand_controller_{side}"
        ctrl.material = plastics.abs_()
        ctrl.material.pbr = ctrl.material.pbr.override(roughness=0.45)
        ctrl.color = COL_CARBON
        parts.append(ctrl)

    return parts


def _build_instrument_console(floor):
    """Overhead/knee-level curved dual-screen glass cockpit console on -Y side."""
    parts = []
    console_loc = bd.Pos(-20.0, -575.0, 1135.0) * bd.Rot(-42.0, 0, 0)

    housing = console_loc * bd.Box(680.0, 120.0, 260.0)
    ped_l = bd.Pos(-280.0, -640.0, 840.0) * bd.Box(38.0, 56.0, 560.0)
    ped_r = bd.Pos(240.0, -640.0, 840.0) * bd.Box(38.0, 56.0, 560.0)
    body = (housing + ped_l + ped_r) - floor
    body.label = "instrument_console_housing"
    body.material = plastics.cfrp()
    body.material.pbr = body.material.pbr.override(roughness=0.44)
    body.color = COL_SEAT_SHELL
    parts.append(body)

    # Twin 12-inch OLED glass cockpit screens mounted 1 mm proud of housing front face (Y_local = +60)
    for idx, dx in enumerate((-165.0, 165.0), start=1):
        screen = console_loc * bd.Pos(dx, 65.0, 12.0) * bd.Box(265.0, 8.0, 175.0)
        screen.label = f"cockpit_display_{idx}"
        screen.material = plastics.pmma()
        screen.material.pbr = screen.material.pbr.override(roughness=0.12)
        screen.color = COL_DISPLAY_BG
        parts.append(screen)

        # Glowing cyan status header strip 1 mm proud of display front face (Y_local = +69)
        header = console_loc * bd.Pos(dx, 71.5, 72.0) * bd.Box(245.0, 3.0, 18.0)
        header.label = f"display_telemetry_bar_{idx}"
        header.material = plastics.pmma()
        header.material.pbr = header.material.pbr.override(
            roughness=0.2, emissive="#38c6f4", emissive_intensity=0.8
        )
        header.color = COL_DISPLAY_UI
        parts.append(header)

    # Center manual Launch Abort T-Handle starting cleanly at Y_local = +61 mm (zero overlap!)
    stem = console_loc * bd.Pos(0, 79.0, -52.0) * bd.Rot(90, 0, 0) * bd.Cylinder(12.0, 36.0)
    bar = console_loc * bd.Pos(0, 99.0, -52.0) * bd.Rot(0, 90, 0) * bd.Cylinder(13.0, 105.0)
    abort_handle = stem + bar
    abort_handle.label = "manual_abort_handle"
    abort_handle.material = metals.aluminum()
    abort_handle.material.pbr = abort_handle.material.pbr.override(roughness=0.35)
    abort_handle.color = COL_ACCENT_ORANGE
    parts.append(abort_handle)

    return parts


def _build_eclss_and_handrails():
    """Port-side (-X) ECLSS/galley/stowage cabinet and cobalt-blue IVA mobility handrails."""
    parts = []
    # Modular ECLSS / galley locker hugging port wall (Z = 562..1116 mm)
    rack_box = bd.Pos(-680.0, 50.0, 839.0) * bd.Box(340.0, 620.0, 554.0)
    with bd.BuildSketch() as sk_pv:
        with bd.BuildLine():
            bd.Polyline(
                (0.0, CABIN_FLOOR_Z + 1.0),
                (pv_inner_radius(CABIN_FLOOR_Z) - 14.0, CABIN_FLOOR_Z + 1.0),
                (pv_inner_radius(1200.0) - 14.0, 1200.0),
                (0.0, 1200.0),
                close=True,
            )
        bd.make_face()
    cabin_env = bd.revolve(bd.Plane.XZ * sk_pv.face(), bd.Axis.Z, 360.0)
    rack = rack_box & cabin_env
    rack.label = "port_eclss_galley_rack"
    rack.material = metals.aluminum()
    rack.material.pbr = rack.material.pbr.override(roughness=0.48)
    rack.color = COL_CABIN_LINER
    parts.append(rack)

    # Dual-bed amine CO2 scrubber canisters seated cleanly ON TOP of rack deck (Z = 1117..1227)
    for idx, dy in enumerate((-110.0, 110.0), start=1):
        scrubber = bd.Pos(-600.0, dy, 1172.0) * bd.Cylinder(58.0, 108.0)
        scrubber.label = f"co2_scrubber_bed_{idx}"
        scrubber.material = metals.titanium()
        scrubber.material.pbr = scrubber.material.pbr.override(roughness=0.35)
        scrubber.color = COL_TITANIUM
        parts.append(scrubber)

    # Cobalt-blue anodized IVA mobility handrails
    rails = []
    ring_bar = bd.Pos(0, 0, 2005.0) * bd.Torus(455.0, 14.0)
    rails.append(ring_bar)
    for x_sign in (-1.0, 1.0):
        r_b = pv_inner_radius(1200.0) - 55.0
        r_t = pv_inner_radius(1900.0) - 55.0
        ang_rad = math.radians(90.0 + x_sign * 26.0)
        p0 = bd.Vector(r_b * math.cos(ang_rad), r_b * math.sin(ang_rad), 1200.0)
        p1 = bd.Vector(r_t * math.cos(ang_rad), r_t * math.sin(ang_rad), 1900.0)
        mid = (p0 + p1) * 0.5
        length = (p1 - p0).length
        rail = (
            bd.Pos(mid.X, mid.Y, mid.Z)
            * bd.Rot(13.0, -x_sign * 6.0, 0)
            * bd.Cylinder(13.0, length)
        )
        rails.append(rail)

    handrail_assy = rails[0]
    for r in rails[1:]:
        handrail_assy = handrail_assy + r
    handrail_assy.label = "iva_mobility_handrails"
    handrail_assy.material = metals.aluminum()
    handrail_assy.material.pbr = handrail_assy.material.pbr.override(roughness=0.32)
    handrail_assy.color = COL_HANDRAIL
    parts.append(handrail_assy)

    return parts


def _build_parachute_bay():
    """3x Main ringsail parachute packs + 2x drogue mortars in upper annular recovery bay."""
    parts = []
    # Annular pocket between PV dome (R~520 at Z=2150) and aeroshell inner wall (R~648 at Z=2150)
    for idx, ang in enumerate((25.0, 145.0, 265.0), start=1):
        pack = (
            bd.Rot(0, 0, ang)
            * bd.Pos(594.0, 0, 2150.0)
            * bd.Rot(0, -14.0, 0)
            * _pill_tank(32.0, 68.0)
        )
        pack.label = f"main_parachute_pack_{idx}"
        pack.material = plastics.nylon()
        pack.material.pbr = pack.material.pbr.override(roughness=0.75)
        pack.color = COL_ACCENT_ORANGE
        parts.append(pack)

    for idx, ang in enumerate((85.0, 205.0), start=1):
        mortar = (
            bd.Rot(0, 0, ang)
            * bd.Pos(596.0, 0, 2152.0)
            * bd.Rot(0, -14.0, 0)
            * bd.Cylinder(24.0, 104.0)
        )
        mortar.label = f"drogue_mortar_{idx}"
        mortar.material = metals.titanium()
        mortar.material.pbr = mortar.material.pbr.override(roughness=0.35)
        mortar.color = COL_TITANIUM
        parts.append(mortar)

    return parts


def build_cabin_interior():
    """Assemble full pressurized cabin interior & upper recovery bay."""
    subfloor, floor = _build_subfloor_bay()
    children = [
        *subfloor,
        *_build_crew_couch(floor),
        *_build_instrument_console(floor),
        *_build_eclss_and_handrails(),
        *_build_parachute_bay(),
    ]
    return bd.Compound(children=children, label="cabin_interior")


@model
def cabin_interior():
    return build_cabin_interior()


if __name__ == "__main__":
    cabin_interior()
