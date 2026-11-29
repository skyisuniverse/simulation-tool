"""Zero-emission EV marine powertrain: steerable Azipods, bow thrusters, 48 MWh LFP battery vaults,
Megawatt Shore-Charging (MCS) bay, and Weather-Deck Marine Solar PV Array.

Exports:
  - azipod_unit(): Single steerable 6.5 MW pulling electric pod thruster, built with its
    steering slewing-ring top face at Z = 0 (mounts at ship Z = 4.95 m on a RevoluteJoint).
  - powertrain_static(): Hull-fixed bow thrusters, twin 24 MWh LFP battery banks, VFD
    switchboards, HV orange DC busbars, starboard MCS charging bay, and weather-deck PV array.
  - ev_powertrain(): Full combined EV powertrain preview model.
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import memo

import spec as S

M = S.M

# World Z elevation where the Azipod slewing collar meets the hull stern mounting boss
AZIPOD_MOUNT_Z = 4.95 * M


def _set_mat(shape, label: str, mat, color_hex: str, roughness: float = 0.40, metalness: float = 0.25):
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    shape.label = label
    shape.material = mat
    shape.color = color_hex
    return shape


def _build_propeller(diameter: float, num_blades: int, hub_len: float, hub_r: float, label: str) -> bd.Solid:
    """Build a pitched multi-bladed marine propeller centered on the X axis (+X forward)."""
    # Streamlined conical/ogive hub from X = -hub_len/2 to +hub_len/2
    pts = [
        (-hub_len * 0.45, 0.0),
        (-hub_len * 0.45, hub_r),
        (0.0, hub_r * 0.92),
        (hub_len * 0.35, hub_r * 0.55),
        (hub_len * 0.55, 0.0),
    ]
    e_back = bd.Edge.make_line(bd.Vector(pts[0][0], 0, 0), bd.Vector(pts[1][0], pts[1][1], 0))
    e_prof = bd.Edge.make_spline(
        [bd.Vector(x, r, 0) for x, r in pts[1:]],
        tangents=(bd.Vector(1, 0, 0), bd.Vector(0, -1, 0)),
    )
    e_axis = bd.Edge.make_line(bd.Vector(pts[-1][0], 0, 0), bd.Vector(pts[0][0], 0, 0))
    hub = bd.revolve(bd.Face(bd.Wire([e_back, e_prof, e_axis])), axis=bd.Axis.X, revolution_arc=360)

    # Skewed airfoil-like blade built in radial Z direction (Z = hub_r*0.7 -> R)
    # Using a clean loft of 3 hydrofoil ellipse sections with progressive twist/pitch!
    r_tip = diameter / 2.0
    r0 = hub_r * 0.65
    r_mid = r0 + (r_tip - r0) * 0.55
    r_end = r_tip * 0.98

    def _blade_sec(r_pos: float, chord: float, thick: float, pitch_deg: float, skew_x: float):
        # Ellipse in XY plane at Z = r_pos, rotated around Z by pitch_deg, shifted in X by skew
        w = bd.Wire.make_ellipse(chord / 2.0, thick / 2.0)
        f = bd.Face(w)
        f = bd.Pos(skew_x, 0, r_pos) * bd.Rot(0, 0, pitch_deg) * f
        return f

    sec0 = _blade_sec(r0, diameter * 0.17, diameter * 0.038, 42.0, 0.0)
    sec1 = _blade_sec(r_mid, diameter * 0.28, diameter * 0.028, 30.0, -diameter * 0.04)
    sec2 = _blade_sec(r_end, diameter * 0.11, diameter * 0.014, 22.0, -diameter * 0.08)
    one_blade = bd.loft([sec0, sec1, sec2], ruled=False)

    prop = hub
    for i in range(num_blades):
        ang = i * (360.0 / num_blades)
        prop = prop + (bd.Rot(ang, 0, 0) * one_blade)

    _set_mat(prop, label, metals.bronze(), S.COLOR_BRONZE, roughness=0.25, metalness=0.88)
    return prop


@memo
def _build_azipod_parts():
    """Construct a single steerable electric Azipod thruster (top flange at Z = 0)."""
    z_hub = S.AZIPOD_Z - AZIPOD_MOUNT_Z  # -2.35 m below slewing ring face

    # 1. Slewing ring flange & upper bearing collar (Z = -0.35 -> 0.0 m)
    collar = bd.Pos(0, 0, -0.35 * M) * bd.Cylinder(
        radius=1.12 * M, height=0.35 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    _set_mat(collar, "azipod_collar", metals.mild_steel(), S.COLOR_HULL_NAVY, roughness=0.42, metalness=0.35)

    # 2. Streamlined hydrofoil strut (Z = z_hub + 0.45 m -> -0.35 m), trimmed cleanly to nacelle
    strut_h = (-0.35 * M) - (z_hub + 0.45 * M)
    strut_wire = bd.Wire.make_ellipse(1.04 * M, 0.38 * M)
    strut_raw = bd.Pos(0.0, 0, z_hub + 0.45 * M) * bd.extrude(bd.Face(strut_wire), amount=strut_h)

    # 3. Torpedo Permanent-Magnet Electric Motor Nacelle (centerline at Z = z_hub)
    # Revolved streamlined pod from X = -3.3 m (aft tailcone) to X = +2.35 m (fwd shaft boss)
    pod_pts = [
        (-3.30 * M, 0.0),
        (-2.50 * M, 0.46 * M),
        (-1.20 * M, 0.78 * M),
        (0.60 * M, 0.82 * M),
        (1.85 * M, 0.74 * M),
        (2.35 * M, 0.46 * M),
        (2.35 * M, 0.0),
    ]
    e_pod = bd.Edge.make_spline([bd.Vector(x, r, 0) for x, r in pod_pts[:-1]])
    e_fwd = bd.Edge.make_line(bd.Vector(pod_pts[-2][0], pod_pts[-2][1], 0), bd.Vector(pod_pts[-1][0], 0, 0))
    e_ax = bd.Edge.make_line(bd.Vector(pod_pts[-1][0], 0, 0), bd.Vector(pod_pts[0][0], 0, 0))
    pod = bd.revolve(bd.Face(bd.Wire([e_pod, e_fwd, e_ax])), axis=bd.Axis.X, revolution_arc=360)
    pod = bd.Pos(0, 0, z_hub) * pod

    # Lower hydrodynamic anti-vortex fin under nacelle (Z = z_hub - 1.45 -> z_hub - 0.65)
    fin_pts = [
        (-2.2 * M, z_hub - 0.55 * M),
        (-2.6 * M, z_hub - 1.38 * M),
        (-0.8 * M, z_hub - 1.38 * M),
        (0.3 * M, z_hub - 0.60 * M),
    ]
    fin_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in fin_pts]))
    fin = bd.extrude(fin_face, amount=0.14 * M, both=True)
    nacelle = pod + fin
    _set_mat(nacelle, "azipod_nacelle", metals.mild_steel(), S.COLOR_EV_CYAN, roughness=0.35, metalness=0.25)

    # Trim strut to sit exact-surface-flush on nacelle with zero shared volume
    strut = strut_raw - nacelle
    _set_mat(strut, "azipod_strut", metals.mild_steel(), S.COLOR_HULL_NAVY, roughness=0.38, metalness=0.25)

    # 4. Pulling 5-bladed bronze propeller mounted cleanly at forward shaft boss (X = +2.92 m)
    prop = _build_propeller(
        diameter=S.AZIPOD_PROP_D,
        num_blades=5,
        hub_len=1.25 * M,
        hub_r=0.45 * M,
        label="azipod_propeller",
    )
    prop = bd.Pos(2.92 * M, 0.0, z_hub) * prop

    return [collar, strut, nacelle, prop]


@model
def azipod_unit():
    """Single steerable 6.5 MW electric Azipod thruster (top flange at Z = 0)."""
    parts = _build_azipod_parts()
    return bd.Compound(children=parts, label="azipod_unit")


@memo
def _build_bow_thrusters():
    """Twin transverse tunnel electric bow thrusters inside forward underwater hull tunnels."""
    items = []
    # Base 4-blade thruster propeller aligned along Y (transverse tunnel axis)
    base_prop = _build_propeller(
        diameter=S.BOW_THRUSTER_D - 0.24 * M,
        num_blades=4,
        hub_len=0.75 * M,
        hub_r=0.24 * M,
        label="bow_thruster_prop",
    )
    # Rotate from +X axis to +Y axis
    prop_y = bd.Rot(0, 0, 90) * base_prop

    for idx, bx in enumerate((S.BOW_THRUSTER_X1, S.BOW_THRUSTER_X2), start=1):
        # Electric drive pod centered at (bx, -0.20, BOW_THRUSTER_Z), ends at Y = +0.15 m clear of prop hub
        pod = (
            bd.Pos(bx, -0.55 * M, S.BOW_THRUSTER_Z)
            * bd.Rot(-90, 0, 0)
            * bd.Cylinder(radius=0.28 * M, height=0.70 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Vertical support strut up to tunnel crown (Z = BOW_THRUSTER_Z + 0.25 -> +0.96, clears tunnel bore)
        strut = bd.Pos(bx, -0.20 * M, S.BOW_THRUSTER_Z + 0.58 * M) * bd.Box(0.30 * M, 0.38 * M, 0.70 * M)
        gear_pod = pod + strut
        _set_mat(gear_pod, f"bow_thruster_pod_{idx}", metals.mild_steel(), S.COLOR_HULL_NAVY, roughness=0.45)

        p = bd.Pos(bx, 0.50 * M, S.BOW_THRUSTER_Z) * prop_y
        p.label = f"bow_thruster_prop_{idx}"
        items.extend([gear_pod, p])
    return items


@memo
def _build_battery_vaults():
    """Twin 24 MWh (48 MWh total) modular liquid-cooled marine LFP battery banks on Deck 1,
    HV DC busbar trunks, cooling headers, aft VFD inverters, and starboard MCS charging bay."""
    items = []

    # Base battery rack module (4.2 m L x 3.8 m W x 3.85 m H)
    rack_body = bd.Box(4.2 * M, 3.8 * M, 3.85 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    _set_mat(rack_body, "battery_rack", metals.mild_steel(), S.COLOR_BATT_RACK, roughness=0.45, metalness=0.35)

    # Top glowing cyan SoC status bar on each rack (sits cleanly on top of rack, zero overlap)
    led_bar = bd.Box(3.6 * M, 0.28 * M, 0.14 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    _set_mat(led_bar, "battery_soc_bar", plastics.pc(), S.COLOR_EV_GLOW, roughness=0.18, metalness=0.05)

    # Place 11 modules per side (22 modules total = 48 MWh) from X = -33 m to +22 m (5.5 m pitch)
    xs = [-33.0 + i * 5.2 for i in range(11)]
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        yc = y_sign * 6.8 * M
        for i, xm in enumerate(xs):
            r = bd.Pos(xm * M, yc, S.DECK1_Z) * rack_body
            r.label = f"batt_module_{side}_{i:02d}"
            led = bd.Pos(xm * M, yc - y_sign * 1.45 * M, S.DECK1_Z + 3.85 * M) * led_bar
            led.label = f"batt_led_{side}_{i:02d}"
            items.extend([r, led])

        # Longitudinal High-Voltage Orange DC Busbar Trunk running above battery bank (X = -35.8 -> +21.5 m)
        bus = bd.Pos(-7.15 * M, yc + y_sign * 0.70 * M, S.DECK1_Z + 4.10 * M) * bd.Box(
            57.3 * M, 0.42 * M, 0.36 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        _set_mat(bus, f"hv_dc_busbar_{side}", metals.copper(), S.COLOR_HV_ORANGE, roughness=0.38, metalness=0.35)

        # Parallel Thermal-Management Liquid Cooling Header Pipe (X = -35.8 -> +21.5 m)
        cool_pipe = (
            bd.Pos(-35.8 * M, yc - y_sign * 0.40 * M, S.DECK1_Z + 4.25 * M)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(radius=0.18 * M, height=57.3 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        _set_mat(cool_pipe, f"cooling_header_{side}", metals.aluminum(), S.COLOR_EV_CYAN, roughness=0.32, metalness=0.65)
        items.extend([bus, cool_pipe])

        # Aft Bidirectional Propulsion VFD Inverter & Switchboard Cabinet (X = -40.5 m)
        vfd = bd.Pos(-40.5 * M, y_sign * 5.2 * M, S.DECK1_Z) * bd.Box(
            4.8 * M, 4.2 * M, 4.2 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        _set_mat(vfd, f"vfd_inverter_{side}", metals.mild_steel(), S.COLOR_DECK_GREY, roughness=0.40, metalness=0.40)

        # HV orange feeder bar connecting aft VFD cabinet (X=-40.5..-36.0) cleanly up to busbar
        feeder = bd.Pos(-38.25 * M, y_sign * 6.0 * M, S.DECK1_Z + 4.22 * M) * bd.Box(
            4.4 * M, 0.42 * M, 0.32 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        _set_mat(feeder, f"hv_vfd_feeder_{side}", metals.copper(), S.COLOR_HV_ORANGE, roughness=0.38, metalness=0.35)
        items.extend([vfd, feeder])

    # Starboard Megawatt Shore-Charging System (MCS 12 MW) Bay at X = -40.0 m, Z = 13.5 m
    # Seated neatly inside hull's starboard MCS pocket (X=-43..-37, Y=-12.20..-11.555, Z=12.2..14.8)
    mcs_back = bd.Pos(-40.0 * M, -S.HALF_BEAM + 0.28 * M, 13.5 * M) * bd.Box(5.6 * M, 0.24 * M, 2.35 * M)
    _set_mat(mcs_back, "mcs_bay_backing", metals.mild_steel(), S.COLOR_BATT_RACK, roughness=0.48, metalness=0.35)

    # Twin HV orange automated charging connector drums inside MCS bay (flush on mcs_back outer face Y=-11.84)
    for k, dx in enumerate((-1.4 * M, 1.4 * M), start=1):
        drum = (
            bd.Pos(-40.0 * M + dx, -S.HALF_BEAM + 0.02 * M, 13.5 * M)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=0.72 * M, height=0.28 * M)
        )
        _set_mat(drum, f"mcs_connector_drum_{k}", plastics.abs_(), S.COLOR_HV_ORANGE, roughness=0.32, metalness=0.15)
        items.append(drum)

    # Cyan illuminated MCS status accent strip along top of pocket
    mcs_led = bd.Pos(-40.0 * M, -S.HALF_BEAM + 0.05 * M, 14.55 * M) * bd.Box(5.2 * M, 0.14 * M, 0.18 * M)
    _set_mat(mcs_led, "mcs_status_led", plastics.pc(), S.COLOR_EV_GLOW, roughness=0.18, metalness=0.05)

    items.extend([mcs_back, mcs_led])
    return items


@memo
def _build_solar_weather_deck():
    """Weather deck dark slate non-slip overlay and modular Marine Solar PV Array (~1,850 m^2)."""
    items = []

    # 1. Dark slate weather-deck plating covering mid/aft weather deck (X = -67.5 -> +33.5 m)
    # Inset cleanly inside the weather deck roof perimeter (half-beam at Z=22.8 is ~11.46 m, transom ~10.5 m)
    wd_pts = [
        (-67.2 * M, -9.8 * M),
        (-44.0 * M, -10.8 * M),
        (33.6 * M, -10.8 * M),
        (33.6 * M, 10.8 * M),
        (-44.0 * M, 10.8 * M),
        (-67.2 * M, 9.8 * M),
    ]
    wd_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, S.WEATHER_DECK_Z) for x, y in wd_pts]))
    wd_plate = bd.extrude(wd_face, amount=0.10 * M)
    _set_mat(wd_plate, "weather_deck_plating", metals.mild_steel(), S.COLOR_WEATHER_DECK, roughness=0.78, metalness=0.12)
    items.append(wd_plate)

    # 2. Modular Marine Solar PV Panel Arrays (X = -50.0 m -> +29.0 m, Port & Starboard banks)
    # Each array bank has 8 rows along X (9.4 m long x 7.8 m wide per panel bank)
    z_base = S.WEATHER_DECK_Z + 0.10 * M

    # Build reusable single anodized aluminum PV frame + monocrystalline PV glass top
    frame_len = 8.6 * M
    frame_wid = 7.6 * M
    ped_h = 0.28 * M

    # Mounting rails under one module bank
    rail_l = bd.Pos(0, -frame_wid * 0.36, 0) * bd.Box(
        frame_len * 0.92, 0.22 * M, ped_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rail_r = bd.Pos(0, frame_wid * 0.36, 0) * bd.Box(
        frame_len * 0.92, 0.22 * M, ped_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pv_frame = rail_l + rail_r + bd.Pos(0, 0, ped_h) * bd.Box(
        frame_len, frame_wid, 0.14 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    _set_mat(pv_frame, "solar_frame", metals.aluminum(), S.COLOR_SOLAR_FRAME, roughness=0.30, metalness=0.80)

    # Deep blue-black solar cell surface sitting cleanly on top of aluminum frame (inset 0.18 m perimeter)
    pv_glass = bd.Pos(0, 0, ped_h + 0.14 * M) * bd.Box(
        frame_len - 0.36 * M, frame_wid - 0.36 * M, 0.06 * M,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    _set_mat(pv_glass, "solar_cells", plastics.pc(), S.COLOR_SOLAR_CELL, roughness=0.14, metalness=0.35)

    # Place 8 longitudinal rows x 2 sides (Port Y = +5.3 m, Stbd Y = -5.3 m)
    # Leaves 3.0 m center solar service walkway + 1.6 m outer perimeter walkways!
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        yc = y_sign * 5.3 * M
        for row in range(8):
            xc = (-46.5 + row * 9.8) * M
            f = bd.Pos(xc, yc, z_base) * pv_frame
            f.label = f"solar_frame_{side}_{row}"
            g = bd.Pos(xc, yc, z_base) * pv_glass
            g.label = f"solar_panel_{side}_{row}"
            items.extend([f, g])

    # Central Solar HV DC Combiner Trunk along Y = 0 (X = -51 -> +27 m)
    trunk = bd.Pos(-12.0 * M, 0.0, z_base) * bd.Box(
        78.0 * M, 0.55 * M, 0.24 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    _set_mat(trunk, "solar_hv_trunk", metals.aluminum(), S.COLOR_HV_ORANGE, roughness=0.38, metalness=0.40)
    items.append(trunk)

    return items


@model
def powertrain_static():
    """Hull-fixed EV powertrain: bow thrusters, 48 MWh battery vaults, MCS bay, and solar weather deck."""
    parts = _build_bow_thrusters() + _build_battery_vaults() + _build_solar_weather_deck()
    return bd.Compound(children=parts, label="powertrain_static")


@model
def ev_powertrain():
    """Full EV marine powertrain preview (static systems + twin steerable Azipods)."""
    static = powertrain_static().shape
    pod_shape = azipod_unit().shape
    port_pod = bd.Pos(S.AZIPOD_X, S.AZIPOD_Y, AZIPOD_MOUNT_Z) * pod_shape
    stbd_pod = bd.Pos(S.AZIPOD_X, -S.AZIPOD_Y, AZIPOD_MOUNT_Z) * pod_shape
    port_pod.label = "azipod_port"
    stbd_pod.label = "azipod_stbd"
    return bd.Compound(children=[static, port_pod, stbd_pod], label="ev_powertrain")


if __name__ == "__main__":
    azipod_unit()
    ev_powertrain()
