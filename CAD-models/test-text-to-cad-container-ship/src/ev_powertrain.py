"""EV Powertrain, Propulsion & Swappable Containerized Battery System (1:100 scale).

Models the zero-emission all-electric propulsion and energy architecture of the VOLTA FEEDER 700:
  - Twin articulated 360-degree Electric Azimuthing Podded Thrusters (ABB Azipod-style puller pods
    with 5-bladed pitched manganese-bronze propellers and RevoluteJoint steering)
  - Twin transverse electric bow tunnel thrusters with 4-blade bronze impellers
  - Dedicated Swappable EV Battery Bay: 22 standardized 20-ft containerized LFP battery packs
    (~44 MWh total: 12 visible on deck in 6x2 layout + 10 recessed below deck in 5x2 layout),
    complete with thermal louver housings, EV cyan/green status accents, HV orange bus headers,
    and ventilated mezzanine quick-swap deck cradles
  - Below-deck aft SiC propulsion inverter & DC-link switchgear machinery room
  - Articulated Megawatt Charging System (MCS) shore-power pedestal, HV cable reel, and slewing boom
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import mechanism_state, memo

from ship_spec import (
    AZIPOD_HULL_MOUNT_Z,
    AZIPOD_POD_Z,
    AZIPOD_X,
    AZIPOD_Y,
    BATT_DECK_TIERS,
    BATT_ROWS_Y,
    BOW_THRUSTER_DIAM,
    BOW_THRUSTER_XS,
    BOW_THRUSTER_Z,
    COL_BRONZE,
    COL_DARK_STEEL,
    COL_EV_CYAN,
    COL_EV_GREEN,
    COL_HULL_UPPER,
    COL_HV_ORANGE,
    COL_SAFETY_YELLOW,
    COL_SUPER_WHITE,
    CONTAINER_PITCH_Y,
    HATCH_COVER_THK,
    ISO_20_LEN,
    ISO_HEIGHT,
    ISO_WIDTH,
    X_BATT_BAY_AFT,
    X_BATT_BAY_FWD,
    X_BATT_CENTER,
    X_SUPER_AFT,
    X_SUPER_FWD,
    Z_COAMING_TOP,
    Z_HATCH_TOP,
    Z_MAIN_DECK,
    m,
)


def _painted_steel(hex_color: str, roughness: float = 0.38, metalness: float = 0.25):
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    return mat, hex_color


def _painted_alu(hex_color: str, roughness: float = 0.32, metalness: float = 0.35):
    mat = metals.aluminum()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    return mat, hex_color


def _bronze_prop_mat():
    mat = metals.bronze()
    mat.pbr = mat.pbr.override(roughness=0.22, metalness=0.92)
    return mat, COL_BRONZE


@memo
def _azipod_unit_geometry() -> tuple[bd.Solid, bd.Solid]:
    """Build one local-origin Azipod movable assembly (pod + strut + fin) and its 5-blade propeller.

    Local frame:
      Origin (0, 0, 0) at the top of the movable azimuth strut (slewing interface, Z = 33.2 mm).
      Pod centerline lies at Z = AZIPOD_POD_Z - (AZIPOD_HULL_MOUNT_Z - 1.3) = -14.7 mm.
      +X is forward (puller propeller end).
    """
    z_top = 0.0
    z_pod = AZIPOD_POD_Z - (AZIPOD_HULL_MOUNT_Z - m(0.13))  # -14.7 mm
    r_pod = m(0.54)       # 5.4 mm torpedo motor housing radius
    pod_len = m(3.0)      # 30.0 mm cylindrical motor barrel

    # 1. Hydrofoil azimuth strut descending from slewing ring (z=0) into motor pod (z=z_pod)
    strut_pts = [
        (m(1.05), 0.0),
        (m(0.45), m(0.38)),
        (m(-0.65), m(0.32)),
        (m(-1.35), 0.0),
        (m(-0.65), m(-0.32)),
        (m(0.45), m(-0.38)),
    ]
    strut_face = bd.Face(bd.Wire.make_polygon([(x, y, z_top) for (x, y) in strut_pts]))
    strut = bd.extrude(strut_face, amount=abs(z_pod), dir=(0, 0, -1))

    # Top circular slewing flange on the strut head
    flange = bd.Cylinder(
        radius=m(1.18),
        height=m(0.16),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )

    # 2. Streamlined torpedo permanent-magnet electric motor pod (puller configuration)
    rot_x = bd.Rot(0.0, 90.0, 0.0)
    barrel = bd.Pos(m(-1.5), 0.0, z_pod) * rot_x * bd.Cylinder(
        radius=r_pod,
        height=pod_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Forward tapered nose fairing into propeller hub (+X)
    fwd_cone = bd.Pos(m(1.5), 0.0, z_pod) * rot_x * bd.Cone(
        bottom_radius=r_pod,
        top_radius=m(0.34),
        height=m(0.45),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Aft streamlined tail cone (-X)
    aft_cone = bd.Pos(m(-1.5), 0.0, z_pod) * bd.Rot(0.0, -90.0, 0.0) * bd.Cone(
        bottom_radius=r_pod,
        top_radius=m(0.14),
        height=m(1.05),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    aft_cap = bd.Pos(m(-2.55), 0.0, z_pod) * bd.Sphere(radius=m(0.14))

    # Lower hydrodynamic anti-swirl stabilizing fin under the pod (keeps Z > 4.5 mm above keel!)
    fin_pts = [
        (m(0.75), 0.0, z_pod - r_pod + m(0.1)),
        (m(-1.25), 0.0, z_pod - r_pod + m(0.1)),
        (m(-1.45), 0.0, z_pod - r_pod - m(0.42)),
        (m(0.35), 0.0, z_pod - r_pod - m(0.42)),
    ]
    fin = bd.extrude(bd.Face(bd.Wire.make_polygon(fin_pts)), amount=m(0.14), dir=(0, 1, 0), both=True)

    pod_solid = (strut + flange + barrel + fwd_cone + aft_cone + aft_cap + fin).solid()

    # 3. 5-Bladed Pitched Manganese-Bronze Marine Propeller (at forward puller end X = +19.5 mm)
    x_hub_aft = m(1.95)   # Flush against fwd_cone front face (15.0 + 4.5 = 19.5 mm)
    r_hub = m(0.34)
    r_prop = m(1.30)      # 26.0 mm diameter -> sweeps Z = 5.5..31.5 mm (generous keel & hull clearance!)

    hub_cyl = bd.Pos(x_hub_aft, 0.0, z_pod) * rot_x * bd.Cylinder(
        radius=r_hub,
        height=m(0.55),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    hub_cap = bd.Pos(x_hub_aft + m(0.55), 0.0, z_pod) * rot_x * bd.Cone(
        bottom_radius=r_hub,
        top_radius=m(0.12),
        height=m(0.42),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    hub_tip = bd.Pos(x_hub_aft + m(0.97), 0.0, z_pod) * bd.Sphere(radius=m(0.12))
    prop = (hub_cyl + hub_cap + hub_tip).solid()

    # Build one sculpted pitched marine blade (2-section twisted airfoil loft from root to tip)
    # Local blade radial axis = +Z from r=r_hub*0.75 to r=r_prop
    def _blade_section(r_frac: float, chord: float, thick: float, pitch_deg: float, skew_x: float):
        rr = r_hub * 0.72 + (r_prop - r_hub * 0.72) * r_frac
        # Airfoil-like symmetrical 6-point lenticular blade section in XY plane, pitched around Z
        pts_2d = [
            ( chord * 0.50,  0.0),
            ( chord * 0.15,  thick * 0.50),
            (-chord * 0.25,  thick * 0.42),
            (-chord * 0.50,  0.0),
            (-chord * 0.25, -thick * 0.42),
            ( chord * 0.15, -thick * 0.50),
        ]
        rad = math.radians(pitch_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        pts_3d = []
        for (u, v) in pts_2d:
            # Rotate around radial axis (+Z): u along chord, v normal -> maps into (X, Y)
            px = skew_x + u * sa - v * ca
            py = u * ca + v * sa
            pts_3d.append((px, py, rr))
        return bd.Face(bd.Wire.make_polygon(pts_3d))

    blade_faces = [
        _blade_section(0.00, m(0.36), m(0.14), 48.0,  0.0),
        _blade_section(0.35, m(0.62), m(0.13), 38.0, m(-0.04)),
        _blade_section(0.72, m(0.74), m(0.10), 28.0, m(-0.10)),
        _blade_section(0.94, m(0.46), m(0.07), 22.0, m(-0.14)),
        _blade_section(1.00, m(0.18), m(0.04), 20.0, m(-0.15)),
    ]
    blade = bd.loft(blade_faces, ruled=True).solid()

    x_blade_center = x_hub_aft + m(0.28)
    for k in range(5):
        ang = k * 72.0
        placed_blade = bd.Pos(x_blade_center, 0.0, z_pod) * bd.Rot(ang, 0.0, 0.0) * blade
        prop = (prop + placed_blade).solid()

    return pod_solid, prop


@memo
def _bow_thruster_unit() -> tuple[bd.Solid, bd.Solid]:
    """Single transverse bow tunnel thruster unit centered at local (0, 0, 0), thrust axis along Y."""
    r_tunnel = BOW_THRUSTER_DIAM / 2.0  # 9.0 mm
    r_imp = r_tunnel - m(0.09)          # 8.1 mm (0.9 mm tip clearance inside hull tunnel)

    # Gearbox pod sits on Y in [-4.8, +1.5], vertical strut on [-4.0, +0.8] touching tunnel top (+Z=r_tunnel)
    pod = bd.Pos(0.0, m(-0.165), 0.0) * bd.Rot(90.0, 0.0, 0.0) * bd.Cylinder(radius=m(0.24), height=m(0.63))
    cap_s = bd.Pos(0.0, m(-0.48), 0.0) * bd.Sphere(radius=m(0.24))
    # Strut height matches exact chord height sqrt(r_tunnel^2 - (w/2)^2) inside circular tunnel!
    strut_w = m(0.28)
    strut_h = math.sqrt(r_tunnel * r_tunnel - (strut_w / 2.0) ** 2) - 0.02
    strut = bd.Pos(0.0, m(-0.165), 0.0) * bd.Box(
        strut_w, m(0.32), strut_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    housing = (pod + cap_s + strut).solid()

    # 4-bladed pitched bronze impeller seated flush against pod +Y face (Y = +1.5 to +4.5 mm)
    y_hub_start = m(0.15)
    hub = bd.Pos(0.0, y_hub_start + m(0.15), 0.0) * bd.Rot(90.0, 0.0, 0.0) * bd.Cylinder(
        radius=m(0.24), height=m(0.30)
    )
    cap_p = bd.Pos(0.0, y_hub_start + m(0.30), 0.0) * bd.Sphere(radius=m(0.24))
    b_box = bd.Pos(0.0, y_hub_start + m(0.15), m(0.16)) * bd.Rot(0.0, 0.0, 32.0) * bd.Box(
        m(0.30), m(0.07), r_imp - m(0.16),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    imp = (hub + cap_p).solid()
    for k in range(4):
        imp = (imp + (bd.Pos(0.0, y_hub_start + m(0.15), 0.0) * bd.Rot(0.0, k * 90.0, 0.0) * bd.Pos(0.0, -(y_hub_start + m(0.15)), 0.0) * b_box)).solid()

    return housing, imp


@memo
def _battery_container_parts() -> tuple[bd.Solid, list[bd.Solid], list[bd.Solid], list[bd.Solid], bd.Solid]:
    """Prototype 20-ft Swappable EV LFP Battery Container (60.58 x 24.38 x 25.91 mm).

    Local origin at bottom-center (X=0, Y=0, Z=0..ISO_HEIGHT).
    All insert plates sit strictly inside recessed pockets with zero volumetric overlap.
    Returns (body_shell, cooler_solids, cyan_solids, green_solids, hv_plug_solid).
    """
    L = ISO_20_LEN    # 60.58 mm
    W = ISO_WIDTH     # 24.38 mm
    H = ISO_HEIGHT    # 25.91 mm

    shell = bd.Box(L, W, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

    recess = m(0.06)  # 0.6 mm recess depth
    louver_len = L - m(1.2)
    louver_h = m(1.15)
    louver_z = m(0.75)

    cut_boxes = []
    for side in (-1.0, 1.0):
        # Cut slightly beyond outer face so boolean cleanly opens the side pocket
        y_cut_in = side * (W / 2.0 - recess)
        y_cut_c = y_cut_in + side * (recess / 2.0 + 0.1)
        cut_boxes.append(
            bd.Pos(0.0, y_cut_c, louver_z)
            * bd.Box(louver_len, recess + 0.2, louver_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        cut_boxes.append(
            bd.Pos(0.0, y_cut_c, H - m(0.48))
            * bd.Box(L - m(0.6), recess + 0.2, m(0.24), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        cut_boxes.append(
            bd.Pos(m(0.4), y_cut_c, m(0.28))
            * bd.Box(m(2.4), recess + 0.2, m(0.22), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Aft HV blind-mate docking bay recess on -X end
    cut_boxes.append(
        bd.Pos(-L / 2.0 + recess / 2.0 - 0.1, 0.0, m(0.55))
        * bd.Box(recess + 0.2, m(1.25), m(1.35), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Top recessed thermal exhaust louver pocket & cyan roof trim (visible from aerial views!)
    cut_boxes.append(
        bd.Pos(0.0, 0.0, H - recess)
        * bd.Box(L - m(1.0), W - m(0.7), recess + 0.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    body_shell = (shell - cut_boxes).solid()

    # 2. Fused dark thermal-management louver panels (1 solid per side + 1 roof exhaust grate)
    cooler_solids = []
    for side in (-1.0, 1.0):
        y_in = side * (W / 2.0 - recess)
        backing = bd.Pos(0.0, y_in + side * m(0.022), louver_z + 0.06) * bd.Box(
            louver_len - 0.12, m(0.036), louver_h - 0.12,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        panel = backing
        for r_idx in range(4):
            fz = louver_z + 0.55 + r_idx * (louver_h - 1.10) / 3.0
            fin = bd.Pos(0.0, y_in + side * m(0.044), fz) * bd.Box(
                louver_len - 0.40, m(0.028), m(0.07),
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
            )
            panel = (panel + fin).solid()
        cooler_solids.append(panel)

    # Roof thermal vent unit seated inside top recess (with clean margins for twin cyan roof bands)
    roof_vent = bd.Pos(0.0, 0.0, H - recess) * bd.Box(
        L - m(1.4), W - m(1.35), recess - 0.04,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cooler_solids.append(roof_vent)

    # 3. Signature Electric-Cyan EV Accent Stripes (side + roof edges, strictly clear inside pockets)
    cyan_solids = []
    for side in (-1.0, 1.0):
        y_c = side * (W / 2.0 - recess / 2.0)
        stripe = bd.Pos(0.0, y_c, H - m(0.47)) * bd.Box(
            L - m(0.66), recess - 0.06, m(0.21),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cyan_solids.append(stripe)
        # Roof cyan edge rail beside the central roof thermal vent
        roof_rail = bd.Pos(0.0, side * (W / 2.0 - m(0.51)), H - recess) * bd.Box(
            L - m(1.15), m(0.24), recess - 0.04,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cyan_solids.append(roof_rail)

    # 4. EV Charge-Status Green Bars (flush inside lower side pockets)
    green_solids = []
    for side in (-1.0, 1.0):
        y_c = side * (W / 2.0 - recess / 2.0)
        bar = bd.Pos(m(0.4), y_c, m(0.29)) * bd.Box(
            m(2.34), recess - 0.06, m(0.19),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        green_solids.append(bar)

    # 5. Aft HV orange quick-mate coupler block seated inside -X end recess
    hv_plug = bd.Pos(-L / 2.0 + recess / 2.0, 0.0, m(0.56)) * bd.Box(
        recess - 0.06, m(1.18), m(1.28),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    return body_shell, cooler_solids, cyan_solids, green_solids, hv_plug


def _build_battery_bay_system() -> bd.Compound:
    """Dedicated Swappable EV Battery Bay (22 containerized LFP modules = ~44 MWh),
    mezzanine quick-swap deck, and Aft HV Busbar & Liquid-Cooling Distribution Header Wall."""
    parts = []

    m_white, c_white = _painted_alu(COL_SUPER_WHITE, roughness=0.28, metalness=0.22)
    m_dark, c_dark = _painted_steel(COL_DARK_STEEL, roughness=0.52, metalness=0.35)
    m_cyan, c_cyan = _painted_alu(COL_EV_CYAN, roughness=0.22, metalness=0.28)
    m_hv, c_hv = _painted_alu(COL_HV_ORANGE, roughness=0.32, metalness=0.15)
    m_green = plastics.pc()
    m_green.pbr = m_green.pbr.override(roughness=0.18, emissive=COL_EV_GREEN, emissive_intensity=0.35)

    # 1. Ventilated Battery Bay Mezzanine Quick-Swap Deck sitting flush on coaming_battery_bay (Z=114..118.5)
    batt_cx = 0.5 * (X_BATT_BAY_AFT + X_BATT_BAY_FWD)
    batt_span_x = (X_BATT_BAY_FWD - X_BATT_BAY_AFT) + m(0.4)  # 84.0 mm
    mezz_w = m(16.4)  # Supports all 6 upper battery columns (6*24.38 + 5*2.0 = 156.28 mm) cleanly!
    mezz = bd.Pos(batt_cx, 0.0, Z_COAMING_TOP) * bd.Box(
        batt_span_x, mezz_w, HATCH_COVER_THK,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    mezz.label = "battery_mezzanine_deck"
    mezz.material = m_dark
    mezz.color = c_dark
    parts.append(mezz)

    # 2. Aft HV Power Busbar & Liquid-Cooling Distribution Header Wall (X = -393..-384 mm, Z = 118.5..172)
    header_x = m(-38.85)
    header_frame = bd.Pos(header_x, 0.0, Z_HATCH_TOP) * bd.Box(
        m(0.85), m(16.0), m(5.35),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    header_frame.label = "battery_hv_header_wall"
    header_frame.material = m_dark
    header_frame.color = c_dark
    parts.append(header_frame)

    # Vibrant HV Orange horizontal main DC bus ducts + vertical feeder stubs connecting to battery modules
    bus_solids = []
    for tier in range(BATT_DECK_TIERS):
        z_bus = Z_HATCH_TOP + tier * ISO_HEIGHT + m(1.22)
        main_bar = bd.Pos(header_x + m(0.55), 0.0, z_bus) * bd.Box(
            m(0.24), m(15.6), m(0.32),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
        bus_solids.append(main_bar)
        # Individual horizontal bus-dock plugs touching each of the 6 battery modules flush at X = -381.29
        x_batt_aft = X_BATT_CENTER - ISO_20_LEN / 2.0  # -381.29 mm
        x_bus_front = header_x + m(0.67)               # -381.8 mm -> bridge to -381.29!
        stub_len = x_batt_aft - x_bus_front
        if stub_len > 0.05:
            for col_i in range(BATT_ROWS_Y):
                y_col = (col_i - (BATT_ROWS_Y - 1) / 2.0) * CONTAINER_PITCH_Y
                stub = bd.Pos(x_bus_front, y_col, z_bus) * bd.Box(
                    stub_len, m(0.75), m(0.42),
                    align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
                )
                bus_solids.append(stub)
    hv_bus_comp = bd.Compound(children=bus_solids, label="battery_hv_busbars")
    for ch in hv_bus_comp.children:
        ch.material = m_hv
        ch.color = c_hv
    parts.append(hv_bus_comp)

    # Cyan liquid-cooling header manifold tangent flush on top of header wall (Z = 118.5 + 53.5 + 1.8)
    cool_pipe = (
        bd.Pos(header_x, 0.0, Z_HATCH_TOP + m(5.35) + m(0.18))
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(radius=m(0.18), height=m(15.8))
    )
    cool_pipe.label = "battery_cooling_header"
    cool_pipe.material = m_cyan
    cool_pipe.color = c_cyan
    parts.append(cool_pipe)

    # 3. Place the 12 visible upper-deck swappable LFP battery modules (6 abreast x 2 tiers)
    shell_proto, cooler_list, cyan_list, green_list, hv_proto = _battery_container_parts()

    shell_proto.label = "battery_shell"
    shell_proto.material, shell_proto.color = m_white, c_white

    batt_children = [shell_proto]
    for idx_c, cs in enumerate(cooler_list):
        cs.label = f"battery_cooler_{idx_c + 1}"
        cs.material, cs.color = m_dark, c_dark
        batt_children.append(cs)
    for idx_cy, cys in enumerate(cyan_list):
        cys.label = f"battery_cyan_{idx_cy + 1}"
        cys.material, cys.color = m_cyan, c_cyan
        batt_children.append(cys)
    for idx_g, gs in enumerate(green_list):
        gs.label = f"battery_status_{idx_g + 1}"
        gs.material, gs.color = m_green, COL_EV_GREEN
        batt_children.append(gs)
    hv_proto.label = "battery_hv_plug"
    hv_proto.material, hv_proto.color = m_hv, c_hv
    batt_children.append(hv_proto)

    batt_unit = bd.Compound(children=batt_children, label="lfp_battery_20ft")

    upper_modules = []
    for tier in range(BATT_DECK_TIERS):
        z_base = Z_HATCH_TOP + tier * ISO_HEIGHT
        for col_i in range(BATT_ROWS_Y):
            y_col = (col_i - (BATT_ROWS_Y - 1) / 2.0) * CONTAINER_PITCH_Y
            mod = bd.Pos(X_BATT_CENTER, y_col, z_base) * batt_unit
            mod.label = f"battery_deck_t{tier + 1}_c{col_i + 1}"
            upper_modules.append(mod)
    parts.append(bd.Compound(children=upper_modules, label="deck_battery_modules"))

    # 4. Place 10 recessed below-deck swappable battery modules (5 abreast x 2 tiers on Z=42.0 mm)
    hold_modules = []
    for tier in range(2):
        z_base = m(4.2) + tier * ISO_HEIGHT  # 42.0 .. 93.82 mm (< Z_MAIN_DECK 100 mm!)
        for col_i in range(5):
            y_col = (col_i - 2.0) * CONTAINER_PITCH_Y
            mod = bd.Pos(X_BATT_CENTER, y_col, z_base) * batt_unit
            mod.label = f"battery_hold_t{tier + 1}_c{col_i + 1}"
            hold_modules.append(mod)
    parts.append(bd.Compound(children=hold_modules, label="hold_battery_modules"))

    return bd.Compound(children=parts, label="swappable_battery_bay")


def _build_inverter_machinery_room() -> bd.Compound:
    """Below-deck SiC propulsion inverters & DC-link switchgear seated flush at Z = 56.0 mm."""
    mach_cx = 0.5 * (X_SUPER_AFT + X_SUPER_FWD)
    z_floor = m(5.6)

    m_cab, c_cab = _painted_steel("#323B46", roughness=0.45, metalness=0.35)
    m_hv, c_hv = _painted_alu(COL_HV_ORANGE, roughness=0.30, metalness=0.15)
    m_cyan, c_cyan = _painted_alu(COL_EV_CYAN, roughness=0.25, metalness=0.25)

    items = []
    # 4 main SiC traction inverter cabinets (2 port, 2 starboard)
    for idx_x, dx in enumerate((-m(2.6), m(2.6))):
        for side_name, sy in (("port", m(3.2)), ("stbd", -m(3.2))):
            cab = bd.Pos(mach_cx + dx, sy, z_floor) * bd.Box(
                m(3.6), m(2.2), m(2.8),
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            cab.label = f"sic_inverter_{side_name}_{idx_x + 1}"
            cab.material, cab.color = m_cab, c_cab
            items.append(cab)

            # HV DC bus duct on top of cabinet
            duct = bd.Pos(mach_cx + dx, sy, z_floor + m(2.8)) * bd.Box(
                m(3.2), m(0.55), m(0.35),
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            duct.label = f"dc_bus_{side_name}_{idx_x + 1}"
            duct.material, duct.color = m_hv, c_hv
            items.append(duct)

    # Central liquid-cooling heat-exchanger skid
    hx = bd.Pos(mach_cx, 0.0, z_floor) * bd.Box(
        m(5.8), m(1.8), m(2.2),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    hx.label = "propulsion_cooling_skid"
    hx.material, hx.color = m_cyan, c_cyan
    items.append(hx)

    return bd.Compound(children=items, label="aft_ev_machinery_room")


def _build_shore_charging_station() -> tuple[bd.Compound, bd.Compound, tuple[float, float, float]]:
    """Megawatt Charging System (MCS) shore-power pedestal, HV cable reel, and articulated boom.

    Seated flush on deck_aft_mooring top (Z = 100.5 mm) on aft starboard deck (X = -568, Y = -60).
    Returns (fixed_pedestal, movable_arm, slew_joint_origin).
    """
    x0, y0, z0 = m(-56.8), m(-6.0), Z_MAIN_DECK + m(0.05)  # 100.5 mm flush on aft deck pad!

    m_white, c_white = _painted_alu(COL_SUPER_WHITE, roughness=0.30, metalness=0.25)
    m_cyan, c_cyan = _painted_alu(COL_EV_CYAN, roughness=0.24, metalness=0.28)
    m_hv, c_hv = _painted_alu(COL_HV_ORANGE, roughness=0.32, metalness=0.15)
    m_dark, c_dark = _painted_steel(COL_DARK_STEEL, roughness=0.50, metalness=0.35)

    # 1. Fixed MCS shore-power cabinet + HV umbilical cable reel drum + slewing pedestal base
    cabinet = bd.Pos(x0 + m(0.8), y0 + m(1.6), z0) * bd.Box(
        m(1.8), m(1.4), m(2.2),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cabinet.label = "mcs_shore_cabinet"
    cabinet.material, cabinet.color = m_white, c_white

    cab_band = bd.Pos(x0 + m(0.8), y0 + m(1.6), z0 + m(2.2)) * bd.Box(
        m(1.8), m(1.4), m(0.28),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cab_band.label = "mcs_cabinet_cap"
    cab_band.material, cab_band.color = m_cyan, c_cyan

    # HV Orange Shore-Power Cable Reel Drum (aft of pedestal)
    reel_stand = bd.Pos(x0 - m(1.3), y0 + m(1.5), z0) * bd.Box(
        m(1.1), m(1.5), m(0.95),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    reel_stand.label = "mcs_reel_stand"
    reel_stand.material, reel_stand.color = m_dark, c_dark

    reel_drum = (
        bd.Pos(x0 - m(1.3), y0 + m(1.5), z0 + m(1.55))
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(radius=m(0.60), height=m(1.05))
    )
    reel_drum.label = "mcs_hv_cable_reel"
    reel_drum.material, reel_drum.color = m_hv, c_hv

    # Slewing crane base column at (x0, y0) rising cleanly above cabinet top (24.8 mm -> column 25.5 mm)
    base_col = bd.Pos(x0, y0, z0) * bd.Cylinder(
        radius=m(0.55),
        height=m(2.55),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    base_col.label = "mcs_arm_pedestal"
    base_col.material, base_col.color = m_dark, c_dark

    fixed_station = bd.Compound(
        children=[cabinet, cab_band, reel_stand, reel_drum, base_col],
        label="mcs_shore_station_fixed",
    )

    # 2. Movable Articulated MCS Shore-Charging Boom (slew pivot at top of column, cleanly clears cabinet!)
    z_slew = z0 + m(2.55)
    turret = bd.Pos(x0, y0, z_slew) * bd.Cylinder(
        radius=m(0.50),
        height=m(0.65),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    turret.label = "mcs_slew_turret"
    turret.material, turret.color = m_white, c_white

    # Boom seated flush on top of turret (Z = z_slew + 6.5 mm -> zero overlap with turret or cabinet!)
    z_boom = z_slew + m(0.65)
    boom_pts = [
        (0.0, m(-0.25), m(0.0)),
        (0.0, m(3.8),   m(1.25)),
        (0.0, m(4.6),   m(1.05)),
        (0.0, m(4.6),   m(0.65)),
        (0.0, m(3.6),   m(0.82)),
        (0.0, m(0.25),  m(0.0)),
    ]
    boom_solid = bd.Pos(x0, y0, z_boom) * bd.extrude(
        bd.Face(bd.Wire.make_polygon(boom_pts)),
        amount=m(0.22), dir=(1, 0, 0), both=True,
    ).solid()
    boom_solid.label = "mcs_charging_boom"
    boom_solid.material, boom_solid.color = m_cyan, c_cyan

    # HV Orange Megawatt Plug Head hanging flush below tip of boom (Z = z_boom + 6.5 mm down to +0.5 mm)
    plug_head = bd.Pos(x0, y0 + m(4.45), z_boom + m(0.05)) * bd.Box(
        m(0.52), m(0.48), m(0.60),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    plug_head.label = "mcs_megawatt_coupler"
    plug_head.material, plug_head.color = m_hv, c_hv

    movable_arm = bd.Compound(
        children=[turret, boom_solid, plug_head],
        label="mcs_charging_arm",
    )
    return fixed_station, movable_arm, (x0, y0, z_slew)


@model
def ev_powertrain():
    """Complete EV Propulsion, Powertrain & Swappable Battery System assembly with kinematics."""
    m_pod, c_pod = _painted_steel(COL_HULL_UPPER, roughness=0.35, metalness=0.30)
    m_ring, c_ring = _painted_steel(COL_DARK_STEEL, roughness=0.45, metalness=0.40)
    m_prop, c_prop = _bronze_prop_mat()

    pod_proto, prop_proto = _azipod_unit_geometry()

    # Build twin articulated Azipods (Port & Starboard) with RevoluteJoint azimuth steering
    z_slew_if = AZIPOD_HULL_MOUNT_Z - m(0.13)  # 33.2 mm (top of strut, bottom of fixed slewing ring)
    azipod_children = []

    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        y_pod = side * AZIPOD_Y

        # Fixed slewing foundation ring bolted flush to hull boss bottom (Z = 34.5 down to 33.2 mm)
        ring = bd.Pos(AZIPOD_X, y_pod, z_slew_if) * bd.Cylinder(
            radius=m(1.32),
            height=m(0.13),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        ring.label = f"azipod_ring_{side_name}"
        ring.material, ring.color = m_ring, c_ring

        # Movable pod + 5-blade bronze propeller positioned cleanly at (AZIPOD_X, y_pod, z_slew_if)
        pod_part = bd.Pos(AZIPOD_X, y_pod, z_slew_if) * pod_proto
        pod_part.label = f"azipod_pod_{side_name}"
        pod_part.material, pod_part.color = m_pod, c_pod

        prop_part = bd.Pos(AZIPOD_X, y_pod, z_slew_if) * prop_proto
        prop_part.label = f"azipod_prop_{side_name}"
        prop_part.material, prop_part.color = m_prop, c_prop

        pod_unit = bd.Compound(children=[pod_part, prop_part], label=f"azipod_unit_{side_name}")

        # RevoluteJoint for azimuth steering (+-45 deg, as-built = 0 deg straight ahead)
        steer_joint = bd.RevoluteJoint(
            f"azipod_steer_{side_name}",
            ring,
            axis=bd.Axis((AZIPOD_X, y_pod, z_slew_if), (0, 0, 1)),
            angular_range=(-45.0, 45.0),
        )
        bd.RigidJoint(f"azipod_steer_{side_name}", pod_unit, steer_joint.location)
        steer_joint.connect_to(pod_unit.joints[f"azipod_steer_{side_name}"], angle=0.0)

        azipod_children.extend([ring, pod_unit])

    # Build twin transverse bow tunnel thrusters
    bt_housing_proto, bt_imp_proto = _bow_thruster_unit()
    bow_thruster_parts = []
    for idx, tx in enumerate(BOW_THRUSTER_XS):
        h_part = bd.Pos(tx, 0.0, BOW_THRUSTER_Z) * bt_housing_proto
        h_part.label = f"bow_thruster_pod_{idx + 1}"
        h_part.material, h_part.color = m_ring, c_ring

        imp_part = bd.Pos(tx, 0.0, BOW_THRUSTER_Z) * bt_imp_proto
        imp_part.label = f"bow_thruster_impeller_{idx + 1}"
        imp_part.material, imp_part.color = m_prop, c_prop

        bow_thruster_parts.extend([h_part, imp_part])

    # Dedicated swappable battery bay + below-deck SiC inverter room + MCS shore charging station
    batt_bay = _build_battery_bay_system()
    mach_room = _build_inverter_machinery_room()
    mcs_fixed, mcs_arm, mcs_pivot = _build_shore_charging_station()

    # Articulated RevoluteJoint for MCS Shore-Charging Boom:
    # 0 deg stowed inboard (+Y); sweeps CCW aft over open transom (+90 deg = -X)
    # to +165 deg deployed cleanly outboard over starboard quay (-Y), avoiding deckhouse!
    mcs_joint = bd.RevoluteJoint(
        "shore_charge_slew",
        mcs_fixed,
        axis=bd.Axis(mcs_pivot, (0, 0, 1)),
        angular_range=(-10.0, 180.0),
    )
    bd.RigidJoint("shore_charge_slew", mcs_arm, mcs_joint.location)
    mcs_joint.connect_to(mcs_arm.joints["shore_charge_slew"], angle=0.0)

    assembly = bd.Compound(
        children=[
            *azipod_children,
            *bow_thruster_parts,
            batt_bay,
            mach_room,
            mcs_fixed,
            mcs_arm,
        ],
        label="ev_powertrain",
    )

    mechanism_state(
        assembly, "underway",
        azipod_steer_port=0.0, azipod_steer_stbd=0.0, shore_charge_slew=0.0,
    )
    mechanism_state(
        assembly, "harbor_maneuver",
        azipod_steer_port=35.0, azipod_steer_stbd=35.0, shore_charge_slew=0.0,
    )
    mechanism_state(
        assembly, "dock_charging",
        azipod_steer_port=0.0, azipod_steer_stbd=0.0, shore_charge_slew=165.0,
    )
    return assembly


if __name__ == "__main__":
    ev_powertrain()
