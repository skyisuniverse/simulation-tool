"""Zero-emission EV marine powertrain: twin Azipods, swappable battery bays, below-deck vault, and MCS shore chargers.

Sub-models:
  - azipod_pod: steerable electric direct-drive azimuth pod & hydrodynamic strut
  - azipod_propeller: 5-bladed skewed nickel-aluminum-bronze pulling propeller
  - ev_powertrain_static: below-deck structural battery vault, HV inverter room,
    12 on-deck swappable 20-ft marine battery containers, explosion-proof cofferdam
    firewall, twin Megawatt Charging System (MCS) kiosks, and bow thruster impellers
  - ev_powertrain: standalone preview assembly of the complete powertrain
"""

import math

import build123d as bd
from cad import model

from spec import (
    AZIPOD_GAP,
    AZIPOD_POD_LEN,
    AZIPOD_POD_R,
    AZIPOD_PROP_R,
    AZIPOD_PROP_X_OFF,
    BOW_THRUSTER_R,
    BOW_THRUSTER_XS,
    BOW_THRUSTER_Z,
    CAVITY_Y_HALF,
    CAVITY_Z_BOT,
    COL_BATT_DARK,
    COL_BATT_WHITE,
    COL_BRONZE_PROP,
    COL_DECK_SLATE,
    COL_EV_CYAN,
    COL_EV_CYAN_GLOW,
    COL_HULL_NAVY,
    COL_SAFETY_YEL,
    COL_SUPER_WHITE,
    COL_TRIM_DARK,
    X_AFT_MID,
    X_AZIPOD,
    X_BATT_VAULT_AFT,
    X_COFFERDAM_AFT,
    X_EV_ROOM_AFT,
    X_EV_ROOM_Z_BOT,
    Y_AZIPOD,
    Z_AZIPOD_FLANGE_BOT,
    Z_AZIPOD_POD_CTR,
    Z_DECK_TOP,
    Z_MAIN_DECK,
    apply_emissive,
    apply_marine_paint,
    apply_metal,
)

COL_HV_ORANGE = "#E86A17"


def _foil_wire(x_aft: float, x_fwd: float, half_t: float, z: float) -> bd.Wire:
    """Create a smooth symmetric streamlined hydrofoil closed wire in XY at height z."""
    chord = x_fwd - x_aft
    # Symmetric NACA-like foil points
    pts_port = []
    pts_stbd = []
    n = 10
    for i in range(n + 1):
        s = i / n  # 0 at leading edge (+X), 1 at trailing edge (-X)
        x = x_fwd - s * chord
        # Classic NACA 00xx thickness distribution
        yt = (
            5.0
            * (2.0 * half_t / chord)
            * chord
            * (
                0.2969 * math.sqrt(max(0.0, s))
                - 0.1260 * s
                - 0.3516 * (s ** 2)
                + 0.2843 * (s ** 3)
                - 0.1015 * (s ** 4)
            )
        )
        yt = max(0.35, yt) if 0 < i < n else (0.0 if i == 0 else 0.45)
        pts_port.append(bd.Vector(x, yt, z))
        pts_stbd.append(bd.Vector(x, -yt, z))

    e_port = bd.Edge.make_spline(pts_port)
    e_tail = bd.Edge.make_line(pts_port[-1], pts_stbd[-1])
    e_stbd = bd.Edge.make_spline(list(reversed(pts_stbd)))
    return bd.Wire([e_port, e_tail, e_stbd])


@model
def azipod_pod():
    """Steerable permanent-magnet electric Azipod housing, strut, skeg fin, and steering collar.

    Centered on the steering axis (X=0, Y=0) at world Z heights so it places directly at (X_AZIPOD, +-Y_AZIPOD, 0).
    """
    z_collar_top = Z_AZIPOD_FLANGE_BOT - AZIPOD_GAP  # 70.4 mm (0.6 mm below hull boss)
    z_collar_bot = z_collar_top - 5.4                # 65.0 mm

    # 1. Rotating azimuth bearing collar
    collar = bd.Pos(0, 0, z_collar_bot) * bd.Cylinder(
        radius=13.5,
        height=5.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 2. Streamlined vertical hydrodynamic strut (nested cleanly inside R=13.5 bearing collar)
    strut_bot = bd.Face(_foil_wire(-14.5, 13.5, 5.2, Z_AZIPOD_POD_CTR + 3.0))
    strut_top = bd.Face(_foil_wire(-12.2, 12.2, 4.8, z_collar_bot + 0.8))
    strut = bd.loft([strut_bot, strut_top], ruled=True)

    # 3. Permanent-magnet electric motor torpedo housing (true cylindrical stator + tangent spline cones)
    x_tail = -AZIPOD_POD_LEN / 2.0        # -28.0
    x_nose = AZIPOD_PROP_X_OFF - 4.8      # +25.2 (0.8 mm clear of prop hub at +26.0)
    r_pod = AZIPOD_POD_R                  # 9.0
    with bd.BuildSketch(bd.Plane.XZ) as pod_sk:
        with bd.BuildLine():
            bd.Spline(
                [(x_tail, 0.0), (-23.0, 4.4), (-14.0, r_pod)],
                tangents=((0, 1), (1, 0)),
            )
            bd.Line((-14.0, r_pod), (13.0, r_pod))
            bd.Spline(
                [(13.0, r_pod), (20.5, 7.8), (x_nose, 6.2)],
                tangents=((1, 0), (1, -0.35)),
            )
            bd.Line((x_nose, 6.2), (x_nose, 0.0))
            bd.Line((x_nose, 0.0), (x_tail, 0.0))
        bd.make_face()
    torpedo = bd.Pos(0, 0, Z_AZIPOD_POD_CTR) * bd.revolve(
        pod_sk.face(), axis=bd.Axis.X, revolution_arc=360
    )

    # 4. External seawater cooling ribs on cylindrical motor barrel (port & stbd)
    ribs = []
    for side in (1, -1):
        for dz in (-2.8, 0.0, 2.8):
            rib = (
                bd.Pos(-0.5, side * (r_pod + 0.1), Z_AZIPOD_POD_CTR + dz)
                * bd.Box(22.0, 1.8, 0.9)
            )
            ribs.append(rib)

    # 5. Lower directional fin beneath motor pod (bottom at Z=16.5, well above keel Z=0)
    fin_face = bd.Face(_foil_wire(-22.0, 10.0, 2.2, 16.5))
    lower_fin = bd.extrude(fin_face, amount=(Z_AZIPOD_POD_CTR - 5.0 - 16.5), dir=(0, 0, 1))

    pod_body = collar + strut + torpedo + lower_fin
    for r in ribs:
        pod_body = pod_body + r
    pod_body.label = "azipod_housing"
    apply_marine_paint(pod_body, COL_HULL_NAVY, roughness=0.35, metalness=0.18)

    # Signature EV cyan accent collar ring around the rotating bearing drum
    cyan_ring = bd.Pos(0, 0, z_collar_bot + 1.2) * (
        bd.Cylinder(radius=13.9, height=2.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(radius=13.55, height=2.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    cyan_ring.label = "azipod_ev_ring"
    apply_marine_paint(cyan_ring, COL_EV_CYAN, roughness=0.22, metalness=0.12)

    return bd.Compound(children=[pod_body, cyan_ring], label="azipod_pod")


@model
def azipod_propeller():
    """5-bladed skewed bronze pulling propeller centered at (AZIPOD_PROP_X_OFF, 0, Z_AZIPOD_POD_CTR)."""
    x_hub_aft = AZIPOD_PROP_X_OFF - 4.0   # +26.0 (0.8 mm forward of pod face at +25.2)
    x_hub_fwd = AZIPOD_PROP_X_OFF + 4.0   # +34.0
    x_tip = AZIPOD_PROP_X_OFF + 10.5      # +40.5

    # Streamlined hub & nose spinner cone
    hub_pts = [
        (x_hub_aft, 0.0),
        (x_hub_aft, 6.0),
        (AZIPOD_PROP_X_OFF, 5.8),
        (x_hub_fwd, 4.8),
        (x_tip - 2.0, 2.3),
        (x_tip, 0.0),
    ]
    with bd.BuildSketch(bd.Plane.XZ) as hub_sk:
        with bd.BuildLine():
            bd.Line(hub_pts[0], hub_pts[1])
            bd.Spline(hub_pts[1:], tangents=((1, 0), (0, -1)))
            bd.Line(hub_pts[-1], hub_pts[0])
        bd.make_face()
    hub = bd.Pos(0, 0, Z_AZIPOD_POD_CTR) * bd.revolve(
        hub_sk.face(), axis=bd.Axis.X, revolution_arc=360
    )

    # 5 twisted, lofted skewed blades
    n_blades = 5
    # Build one master blade extending along +Z from Z=4.8 to AZIPOD_PROP_R (22.5)
    blade_stations = [
        # (radius, chord, thickness, pitch_deg, skew_x)
        (4.5, 6.2, 1.5, 42.0, 0.0),
        (9.5, 9.6, 1.35, 34.0, -0.6),
        (14.8, 11.4, 1.1, 27.0, -1.6),
        (19.5, 9.2, 0.85, 22.0, -2.5),
        (AZIPOD_PROP_R, 3.2, 0.55, 19.0, -3.2),
    ]
    sec_faces = []
    for r, chord, thk, pitch_deg, skew_x in blade_stations:
        # Elliptical blade section centered at (skew_x, 0) in local XZ rotated by pitch about radial Z
        a = chord / 2.0
        b = thk / 2.0
        ang_rad = math.radians(pitch_deg)
        ca, sa = math.cos(ang_rad), math.sin(ang_rad)
        pts = []
        n_seg = 12
        for k in range(n_seg):
            th = 2.0 * math.pi * k / n_seg
            u = a * math.cos(th)
            v = b * math.sin(th)
            # Rotate (u, v) in XY plane by pitch angle
            lx = skew_x + u * ca - v * sa
            ly = u * sa + v * ca
            pts.append(bd.Vector(lx, ly, r))
        sec_faces.append(bd.Face(bd.Wire([bd.Edge.make_spline(pts, periodic=True)])))
    master_blade = bd.loft(sec_faces, ruled=False)

    prop = hub
    for i in range(n_blades):
        deg = i * (360.0 / n_blades)
        blade_i = bd.Pos(AZIPOD_PROP_X_OFF, 0, Z_AZIPOD_POD_CTR) * bd.Rot(deg, 0, 0) * master_blade
        prop = prop + blade_i

    prop.label = "azipod_propeller"
    apply_metal(prop, "bronze", COL_BRONZE_PROP, roughness=0.22)
    return prop


def _build_single_battery_container(idx_label: str) -> bd.Compound:
    """Build one swappable 20-ft ISO marine battery container (58 x 25 x 26 mm at 1:100).

    Local frame: centered in X and Y, bottom resting at Z=0.
    """
    L, W, H = 58.0, 25.0, 26.0

    # Main insulated composite container body with chamfered top shoulders
    body_pts = [
        bd.Vector(-L / 2.0, -W / 2.0, 0.0),
        bd.Vector(-L / 2.0, W / 2.0, 0.0),
        bd.Vector(-L / 2.0, W / 2.0, H - 2.4),
        bd.Vector(-L / 2.0, W / 2.0 - 2.4, H),
        bd.Vector(-L / 2.0, -W / 2.0 + 2.4, H),
        bd.Vector(-L / 2.0, -W / 2.0, H - 2.4),
    ]
    shell = bd.extrude(bd.Face(bd.Wire.make_polygon(body_pts)), amount=L, dir=(1, 0, 0))
    # Corner ISO twist-lock castings integrated cleanly on the roof & base corners
    shell.label = f"{idx_label}_shell"
    apply_marine_paint(shell, COL_BATT_WHITE, roughness=0.28, metalness=0.10)

    # Dark thermal-management louver panel + corner pillar trim
    louver_parts = []
    for side in (1, -1):
        # Side intake louver strip
        lv = bd.Pos(0, side * (W / 2.0 + 0.35), 11.0) * bd.Box(42.0, 0.7, 9.0)
        louver_parts.append(lv)
    # Top twin thermal chiller pods (resting cleanly on Z = H)
    for dx in (-15.0, 15.0):
        pod = (
            bd.Pos(dx, 0, H)
            * bd.Box(16.0, 15.0, 3.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        louver_parts.append(pod)
    # Aft & forward end-frame collars (clear of shell by starting outside X = +-L/2)
    for ex in (-1, 1):
        end_plug = bd.Pos(ex * (L / 2.0 + 0.5), 0, 13.0) * bd.Box(1.0, 18.0, 18.0)
        louver_parts.append(end_plug)

    trim = louver_parts[0]
    for p in louver_parts[1:]:
        trim = trim + p
    trim.label = f"{idx_label}_cooling_trim"
    apply_marine_paint(trim, COL_BATT_DARK, roughness=0.45, metalness=0.22)

    # Glowing EV State-of-Charge (SOC) cyan status strips on both upper flanks
    soc_port = bd.Pos(0, W / 2.0 + 0.35, 19.2) * bd.Box(44.0, 0.7, 2.2)
    soc_stbd = bd.Pos(0, -(W / 2.0 + 0.35), 19.2) * bd.Box(44.0, 0.7, 2.2)
    soc = soc_port + soc_stbd
    soc.label = f"{idx_label}_soc_bar"
    apply_emissive(soc, COL_EV_CYAN_GLOW, intensity=1.1)

    return bd.Compound(children=[shell, trim, soc], label=idx_label)


def _build_below_deck_ev_rooms() -> list[bd.Shape]:
    """Build fixed below-deck structural EV battery vault & aft HV propulsion inverter room."""
    parts: list[bd.Shape] = []

    # 1. Below-deck Fixed Structural Battery Vault (X = -435..-310, Y = -114..+114, Z = 20..150)
    # 2 tiers (lower Z=22..76, upper Z=82..136) x 2 rows x 6 racks across (leaving central aisle)
    rack_xs = (-405.0, -342.0)
    rack_ys = (-88.0, -56.0, -26.0, 26.0, 56.0, 88.0)
    rack_zs = (22.0, 82.0)

    racks = []
    for rz in rack_zs:
        for rx in rack_xs:
            for ry in rack_ys:
                racks.append(
                    bd.Pos(rx, ry, rz)
                    * bd.Box(
                        52.0,
                        22.0,
                        52.0,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    )
                )
    vault_racks = racks[0]
    for r in racks[1:]:
        vault_racks = vault_racks + r
    vault_racks.label = "structural_battery_racks"
    apply_marine_paint(vault_racks, COL_BATT_DARK, roughness=0.45, metalness=0.25)
    parts.append(vault_racks)

    # Vault mezzanine floor separating lower & upper battery tiers
    for side, sname in ((1, "port"), (-1, "stbd")):
        mezz = (
            bd.Pos((X_BATT_VAULT_AFT + X_COFFERDAM_AFT) / 2.0, side * 62.0, 79.0)
            * bd.Box(118.0, 96.0, 2.2)
        )
        mezz.label = f"battery_vault_mezzanine_{sname}"
        apply_marine_paint(mezz, COL_DECK_SLATE, roughness=0.55)
        parts.append(mezz)

    # HV orange DC combiner busbars running through vault corridor
    for side, sname in ((1, "port"), (-1, "stbd")):
        bus = (
            bd.Pos((X_BATT_VAULT_AFT + X_COFFERDAM_AFT) / 2.0, side * 9.0, 140.5)
            * bd.Box(116.0, 3.2, 3.2)
        )
        bus.label = f"vault_hv_busbar_{sname}"
        apply_marine_paint(bus, COL_HV_ORANGE, roughness=0.32, metalness=0.15)
        parts.append(bus)

    # 2. Aft HV Propulsion Inverter & Switchgear Room (X = -575..-440, Y = -72..+72, Z = 65..150)
    x_room_mid = (X_EV_ROOM_AFT + X_AFT_MID) / 2.0  # -507.5
    for side, sname in ((1, "port"), (-1, "stbd")):
        # Main liquid-cooled VFD propulsion inverter cabinet
        inv = (
            bd.Pos(x_room_mid - 16.0, side * 42.0, X_EV_ROOM_Z_BOT + 1.0)
            * bd.Box(
                62.0,
                38.0,
                68.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        inv.label = f"hv_inverter_cabinet_{sname}"
        apply_marine_paint(inv, COL_BATT_WHITE, roughness=0.35, metalness=0.18)
        parts.append(inv)

        # HV Power Distribution Switchboard
        swb = (
            bd.Pos(x_room_mid + 34.0, side * 42.0, X_EV_ROOM_Z_BOT + 1.0)
            * bd.Box(
                32.0,
                36.0,
                64.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        swb.label = f"hv_switchboard_{sname}"
        apply_marine_paint(swb, COL_BATT_DARK, roughness=0.42, metalness=0.22)
        parts.append(swb)

        # HV Orange power feeder conduit linking switchboard & inverter
        feeder = (
            bd.Pos(x_room_mid + 12.0, side * 42.0, X_EV_ROOM_Z_BOT + 71.0)
            * bd.Box(86.0, 5.0, 4.0)
        )
        feeder.label = f"hv_feeder_bus_{sname}"
        apply_marine_paint(feeder, COL_HV_ORANGE, roughness=0.30, metalness=0.15)
        parts.append(feeder)

    return parts


def _build_on_deck_battery_bay() -> list[bd.Shape]:
    """Build on-deck swappable containerized EV battery bay, cofferdam firewall, and MCS shore chargers."""
    parts: list[bd.Shape] = []

    # 1. Explosion-proof transverse Cofferdam Firewall Bulkhead (X = -309..-303, Z = 153..184)
    # Separates hazardous crude oil Zone 1 cargo deck from aft EV battery deck
    # Split Port & Starboard with a raised portal pass-through for the central catwalk (Y = -12..+12)
    fw_left = (
        bd.Pos(-306.0, 69.0, Z_DECK_TOP)
        * bd.Box(6.0, 114.0, 31.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    fw_right = (
        bd.Pos(-306.0, -69.0, Z_DECK_TOP)
        * bd.Box(6.0, 114.0, 31.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    fw_lower_ctr = (
        bd.Pos(-306.0, 0.0, Z_DECK_TOP)
        * bd.Box(6.0, 24.0, 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    firewall = fw_left + fw_right + fw_lower_ctr
    firewall.label = "cofferdam_firewall"
    apply_marine_paint(firewall, COL_SUPER_WHITE, roughness=0.32, metalness=0.12)
    parts.append(firewall)

    # Signature EV Cyan hazard-boundary stripe along the firewall top edge
    for side, sname in ((1, "port"), (-1, "stbd")):
        stripe = (
            bd.Pos(-306.0, side * 69.0, Z_DECK_TOP + 31.0)
            * bd.Box(6.4, 114.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        stripe.label = f"firewall_ev_cap_{sname}"
        apply_marine_paint(stripe, COL_EV_CYAN, roughness=0.22, metalness=0.14)
        parts.append(stripe)

    # 2. Raised Insulated Swappable Battery Mezzanine Deck (X = -444..-312, Z = 153..160)
    batt_platform = (
        bd.Pos(-378.0, 0.0, Z_DECK_TOP)
        * bd.Box(132.0, 232.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    batt_platform.label = "battery_bay_platform"
    apply_marine_paint(batt_platform, COL_DECK_SLATE, roughness=0.52, metalness=0.12)
    parts.append(batt_platform)

    # Side thermal cooling duct cowls flanking the battery bay
    for side, sname in ((1, "port"), (-1, "stbd")):
        cowl = (
            bd.Pos(-378.0, side * 112.0, Z_DECK_TOP + 7.0)
            * bd.Box(128.0, 7.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        cowl.label = f"battery_cooling_plenum_{sname}"
        apply_marine_paint(cowl, COL_HULL_NAVY, roughness=0.38, metalness=0.16)
        parts.append(cowl)

    # 3. 12 Swappable 20-ft Marine Battery Containers (2 rows x 6 columns, central inspection aisle)
    z_pack_base = Z_DECK_TOP + 7.0  # 160.0 mm
    pack_xs = (-410.0, -346.0)
    pack_ys = (-90.0, -58.0, -26.0, 26.0, 58.0, 90.0)
    for r_idx, px in enumerate(pack_xs, start=1):
        for c_idx, py in enumerate(pack_ys, start=1):
            pack = _build_single_battery_container(f"battery_pack_r{r_idx}_c{c_idx}")
            placed = bd.Pos(px, py, z_pack_base) * pack
            parts.append(placed)

    # Central transverse HV DC busbar collector spines connecting rows to aft switchgear
    for dx in (-378.0, -442.5):
        spine = (
            bd.Pos(dx, 0.0, z_pack_base + 5.0)
            * bd.Box(2.8, 206.0, 3.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        spine.label = f"battery_hv_bus_{int(abs(dx))}"
        apply_marine_paint(spine, COL_HV_ORANGE, roughness=0.30, metalness=0.16)
        parts.append(spine)

    # 4. Twin Megawatt Shore-Charging Connection Stations (MCS Kiosks, Port & Starboard at X=-470)
    for side, sname in ((1, "port"), (-1, "stbd")):
        # Main angled kiosk enclosure sitting cleanly on Z_DECK_TOP
        kiosk_pts = [
            bd.Vector(-486.0, 0.0, Z_DECK_TOP),
            bd.Vector(-454.0, 0.0, Z_DECK_TOP),
            bd.Vector(-454.0, 0.0, Z_DECK_TOP + 28.0),
            bd.Vector(-462.0, 0.0, Z_DECK_TOP + 33.0),
            bd.Vector(-486.0, 0.0, Z_DECK_TOP + 33.0),
        ]
        kiosk = bd.Pos(0, side * 118.0, 0) * bd.extrude(
            bd.Face(bd.Wire.make_polygon(kiosk_pts)), amount=11.0, dir=(0, 1, 0), both=True
        )
        kiosk.label = f"mcs_shore_charger_{sname}"
        apply_marine_paint(kiosk, COL_SUPER_WHITE, roughness=0.26, metalness=0.12)
        parts.append(kiosk)

        # Glowing EV cyan charging status beacon bar on outboard face
        beacon = (
            bd.Pos(-470.0, side * 129.4, Z_DECK_TOP + 24.5)
            * bd.Box(24.0, 0.8, 3.0)
        )
        beacon.label = f"mcs_beacon_{sname}"
        apply_emissive(beacon, COL_EV_CYAN_GLOW, intensity=1.3)
        parts.append(beacon)

        # Dual Megawatt DC charging plug receptacles & cable-boom cradle (flush at Y=+-129)
        plug_a = (
            bd.Pos(-464.0, side * 131.0, Z_DECK_TOP + 13.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=3.2, height=4.0)
        )
        plug_b = (
            bd.Pos(-476.0, side * 131.0, Z_DECK_TOP + 13.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=3.2, height=4.0)
        )
        plugs = plug_a + plug_b
        plugs.label = f"mcs_receptacles_{sname}"
        apply_marine_paint(plugs, COL_HV_ORANGE, roughness=0.30, metalness=0.22)
        parts.append(plugs)

    return parts


def _build_bow_thrusters() -> list[bd.Shape]:
    """Build electric motor hubs and 4-blade impellers inside both bow thruster tunnels."""
    parts: list[bd.Shape] = []
    for idx, bx in enumerate(BOW_THRUSTER_XS, start=1):
        # Streamlined horizontal electric motor pod along Y inside tunnel
        hub = (
            bd.Pos(bx, 0, BOW_THRUSTER_Z)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=2.6, height=16.0)
        )
        # Support vertical strut stopping cleanly inside tunnel wall (R = 8.4 < BOW_THRUSTER_R 9.0)
        strut = (
            bd.Pos(bx, 0, BOW_THRUSTER_Z + 4.8)
            * bd.Box(3.5, 4.0, 6.2)
        )
        # 4 pitched impeller blades (radius 7.6 < 9.0 tunnel)
        blade_base = bd.Box(2.2, 0.9, 5.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        imp = hub + strut
        for k in range(4):
            deg = k * 90.0
            bl = (
                bd.Pos(bx, 0, BOW_THRUSTER_Z)
                * bd.Rot(0, deg, 0)
                * bd.Pos(0, 0, 2.2)
                * bd.Rot(0, 0, 28.0)
                * blade_base
            )
            imp = imp + bl
        imp.label = f"bow_thruster_{idx}"
        apply_metal(imp, "bronze", COL_BRONZE_PROP, roughness=0.25)
        parts.append(imp)
    return parts


@model
def ev_powertrain_static():
    """All fixed EV energy storage, HV power electronics, shore chargers, and bow thrusters."""
    children = [
        *_build_below_deck_ev_rooms(),
        *_build_on_deck_battery_bay(),
        *_build_bow_thrusters(),
    ]
    return bd.Compound(children=children, label="ev_powertrain_static")


@model
def ev_powertrain():
    """Standalone preview assembly of the complete EV powertrain including twin Azipods."""
    static = ev_powertrain_static().shape
    pod_shape = azipod_pod().shape
    prop_shape = azipod_propeller().shape

    children = [static]
    for side, sname in ((1, "port"), (-1, "stbd")):
        p_pod = bd.Pos(X_AZIPOD, side * Y_AZIPOD, 0) * pod_shape
        p_pod.label = f"azipod_pod_{sname}"
        p_prop = bd.Pos(X_AZIPOD, side * Y_AZIPOD, 0) * prop_shape
        p_prop.label = f"azipod_prop_{sname}"
        children.extend([p_pod, p_prop])

    return bd.Compound(children=children, label="ev_powertrain")


if __name__ == "__main__":
    azipod_pod()
    azipod_propeller()
    ev_powertrain_static()
    ev_powertrain()
