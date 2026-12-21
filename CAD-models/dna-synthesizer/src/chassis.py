"""Benchtop DNA Synthesizer chassis, optical deck, sloped HMI console, and hinged canopy."""

import math

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import specs as S


def _make_feet():
    """Four elastomer + anodized aluminum benchtop leveling feet (Z: 0 .. 12 mm)."""
    parts = []
    for idx, (fx, fy) in enumerate(S.FOOT_POSITIONS, start=1):
        pad = bd.Pos(fx, fy, 0.0) * bd.Cylinder(
            S.FOOT_DIA / 2.0,
            5.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        pad.material = plastics.rubber()
        pad.color = "#1E2228"
        pad.label = f"foot_pad_{idx}"

        collar = bd.Pos(fx, fy, 5.0) * bd.Cylinder(
            S.FOOT_DIA / 2.0 - 3.0,
            S.FOOT_H - 5.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        collar.material = materials.anodized("silver")
        collar.label = f"foot_collar_{idx}"
        parts.extend([pad, collar])
    return bd.Compound(children=parts, label="leveling_feet")


def _make_lower_subchassis():
    """Lower power supply, controller PCB, and I/O enclosure (Z: 12 .. 56 mm)."""
    d = S.SUBCHASSIS_Y_MAX - S.SUBCHASSIS_Y_MIN
    h = S.SUBCHASSIS_Z1 - S.SUBCHASSIS_Z0
    cy = (S.SUBCHASSIS_Y_MIN + S.SUBCHASSIS_Y_MAX) / 2.0

    body = bd.Pos(0.0, cy, S.SUBCHASSIS_Z0) * bd.Box(
        S.SUBCHASSIS_W,
        d,
        h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Hollow interior bay (5 mm aluminum wall thickness for PSU & controller PCB)
    interior = bd.Pos(0.0, cy, S.SUBCHASSIS_Z0 + 5.0) * bd.Box(
        S.SUBCHASSIS_W - 10.0,
        d - 10.0,
        h - 10.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Side cooling louver cutouts along left and right flanks
    vents = []
    for sx in (-1.0, 1.0):
        vx = sx * (S.SUBCHASSIS_W / 2.0 - 4.0)
        for i in range(9):
            vy = -85.0 + i * 24.0
            vents.append(
                bd.Pos(vx, vy, S.SUBCHASSIS_Z0 + 13.0)
                * bd.Box(12.0, 10.0, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
    body = body - [interior, *vents]
    body.material = materials.powder_coat("#252B34", finish="satin", substrate=metals.aluminum())
    body.label = "lower_subchassis"

    # Rear utility I/O ports (IEC power, Ethernet, USB-C, O2 & N2 quick-connect gas inlets)
    rear_parts = [body]
    y_back = S.SUBCHASSIS_Y_MAX
    z_mid = (S.SUBCHASSIS_Z0 + S.SUBCHASSIS_Z1) / 2.0

    iec = bd.Pos(-210.0, y_back, z_mid) * bd.Box(
        34.0, 10.0, 24.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)
    )
    iec.material = materials.connector_housing("black")
    iec.label = "iec_power_inlet"
    rear_parts.append(iec)

    for lbl, px, bw, bh, col in (
        ("ethernet_rj45", -140.0, 18.0, 16.0, "#1E2228"),
        ("usb_host_port", -105.0, 14.0, 10.0, "#2B313B"),
    ):
        port = bd.Pos(px, y_back, z_mid) * bd.Box(
            bw, 6.0, bh, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)
        )
        port.material = materials.connector_housing("black")
        port.color = col
        port.label = lbl
        rear_parts.append(port)

    # Brass push-to-connect rear gas bulkhead inlets (O2 red ring, N2 blue ring, Vac exhaust)
    for lbl, px, ring_col in (
        ("gas_inlet_O2", 128.0, "#D9383A"),
        ("gas_inlet_N2", 156.0, "#2673C9"),
        ("vacuum_exhaust_port", 216.0, "#8A94A0"),
    ):
        fit = (
            bd.Pos(px, y_back, z_mid)
            * bd.Rot(-90.0, 0.0, 0.0)
            * bd.Cylinder(7.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        fit.material = metals.brass()
        fit.label = f"{lbl}_fitting"
        ring = (
            bd.Pos(px, y_back + 12.0, z_mid)
            * bd.Rot(-90.0, 0.0, 0.0)
            * bd.Cylinder(5.5, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        ring.material = plastics.abs_()
        ring.color = ring_col
        ring.label = f"{lbl}_collar"
        rear_parts.extend([fit, ring])

    return bd.Compound(children=rear_parts, label="subchassis_assembly")


def _make_main_deck():
    """Machined optical-grade anodized aluminum deck plate (Z: 56 .. 64 mm)."""
    d = S.DECK_Y_MAX - S.DECK_Y_MIN
    t = S.DECK_Z1 - S.DECK_Z0
    cy = (S.DECK_Y_MIN + S.DECK_Y_MAX) / 2.0

    deck = bd.Pos(0.0, cy, S.DECK_Z0) * bd.Box(
        S.DECK_W,
        d,
        t,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Subtle 1.0 mm machined zone divider grooves in clear aisles (top Z stays flat at 64.0)
    grooves = [
        bd.Pos(-126.0, -5.0, S.DECK_Z1 - 1.0)
        * bd.Box(1.6, 265.0, 1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
        bd.Pos(106.0, -5.0, S.DECK_Z1 - 1.0)
        * bd.Box(1.6, 265.0, 1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
        bd.Pos(-10.0, 4.0, S.DECK_Z1 - 1.0)
        * bd.Box(224.0, 1.6, 1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
    ]
    deck = deck - grooves
    deck.material = materials.anodized("#464F5B")
    deck.label = "main_optical_deck"
    return deck


def _make_front_console():
    """Sloped ergonomic front HMI console apron with 7-inch touchscreen, E-stop, and LEDs."""
    # Profile in YZ plane (normal along +X), extruded across X from -284 to +284
    y_back = S.FRONT_APRON_Y_BACK     # -154.0
    y_front = S.FRONT_APRON_Y_FRONT   # -216.0
    y_lip = -160.0
    z0 = S.FRONT_APRON_Z0             # 12.0
    z_nose = S.FRONT_APRON_Z_FRONT    # 40.0
    z_top = S.FRONT_APRON_Z_TOP       # 108.0

    pts = [
        (y_back, z0),
        (y_front + 6.0, z0),
        (y_front, z0 + 6.0),
        (y_front, z_nose),
        (y_lip, z_top),
        (y_back, z_top),
    ]
    face = bd.Plane.YZ * bd.make_face(bd.Polygon(*pts, align=None))
    apron = bd.extrude(face, S.SUBCHASSIS_W / 2.0, both=True)

    # Sloped face coordinate frame:
    # From (y_front, z_nose) = (-216, 40) to (y_lip, z_top) = (-160, 108)
    dy = y_lip - y_front              # +56.0
    dz = z_top - z_nose               # +68.0
    slope_len = math.hypot(dy, dz)    # 88.09 mm
    # Unit tangent going UP along the slope (v_dir) and outward NORMAL (n_dir)
    vy, vz = dy / slope_len, dz / slope_len
    ny, nz = -dz / slope_len, dy / slope_len
    mid_y = (y_front + y_lip) / 2.0   # -188.0
    mid_z = (z_nose + z_top) / 2.0    # 74.0

    slope_plane = bd.Plane(
        origin=(0.0, mid_y, mid_z),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, ny, nz),
    )

    # Cut shallow bezel recess for 7-inch capacitive touchscreen HMI (X: -120 .. +40, cx=-40)
    hmi_cx = -40.0
    hmi_w = 164.0
    hmi_h = 68.0
    recess = (
        slope_plane
        * bd.Pos(hmi_cx, 0.0, -3.0)
        * bd.Box(hmi_w, hmi_h, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Recessed front USB-C / MicroSD blueprint slot pocket on right
    port_pocket = (
        slope_plane
        * bd.Pos(230.0, -4.0, -3.0)
        * bd.Box(30.0, 16.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    apron_cav = bd.Pos(0.0, -172.0, z0 + 6.0) * bd.Box(
        S.SUBCHASSIS_W - 14.0, 34.0, 44.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    apron = apron - [recess, port_pocket, apron_cav]
    apron.material = materials.powder_coat("#EAECEF", finish="satin", substrate=metals.aluminum())
    apron.label = "front_console_apron"

    # Dark Obsidian Gorilla-Glass Touchscreen HMI Panel seated cleanly inside recess
    hmi_glass = (
        slope_plane
        * bd.Pos(hmi_cx, 0.0, -2.5)
        * bd.Box(hmi_w - 2.0, hmi_h - 2.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    hmi_glass.material = plastics.abs_()
    hmi_glass.material.pbr = hmi_glass.material.pbr.override(roughness=0.08, clearcoat=0.8)
    hmi_glass.color = "#0F141C"
    hmi_glass.label = "hmi_touchscreen_glass"

    # Illuminated cyan telemetry header bar on HMI top bezel (sits flush at z=0.0..0.6)
    hmi_bar = (
        slope_plane
        * bd.Pos(hmi_cx, hmi_h / 2.0 - 7.0, 0.0)
        * bd.Box(hmi_w - 18.0, 3.0, 0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    hmi_bar.material = materials.led_lens("cyan")
    hmi_bar.label = "hmi_status_bar"

    # Run/Pause Tactile Ring Button (X = +104)
    run_bezel = (
        slope_plane
        * bd.Pos(104.0, 0.0, 0.0)
        * bd.Cylinder(14.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    run_bezel.material = materials.anodized("black")
    run_bezel.label = "run_button_bezel"

    run_ring = (
        slope_plane
        * bd.Pos(104.0, 0.0, 4.0)
        * (
            bd.Cylinder(12.5, 1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(9.5, 1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    )
    run_ring.material = materials.led_lens("green")
    run_ring.label = "run_button_halo"

    run_cap = (
        slope_plane
        * bd.Pos(104.0, 0.0, 4.0)
        * bd.Cylinder(9.2, 3.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    run_cap.material = materials.anodized("silver")
    run_cap.label = "run_button_cap"

    # Industrial Emergency-Stop Mushroom Switch (X = +168)
    estop_base = (
        slope_plane
        * bd.Pos(168.0, 0.0, 0.0)
        * bd.Cylinder(17.0, 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    estop_base.material = plastics.abs_()
    estop_base.color = "#EAB308"
    estop_base.label = "estop_collar"

    estop_stem = (
        slope_plane
        * bd.Pos(168.0, 0.0, 5.0)
        * bd.Cylinder(8.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    estop_stem.material = metals.stainless()
    estop_stem.label = "estop_stem"

    estop_cap = (
        slope_plane
        * bd.Pos(168.0, 0.0, 11.0)
        * bd.Cylinder(15.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    estop_cap.material = plastics.abs_()
    estop_cap.color = "#D92D20"
    estop_cap.label = "estop_mushroom"

    # Front USB-C & MicroSD blueprint input insert
    port_insert = (
        slope_plane
        * bd.Pos(230.0, -4.0, -2.5)
        * bd.Box(28.0, 14.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    port_insert.material = materials.anodized("black")
    port_insert.label = "front_blueprint_io_plate"

    # Left-side Brand Nameplate & 4-Phase Process Status LEDs (Phase 1..4)
    badge = (
        slope_plane
        * bd.Pos(-206.0, 12.0, 0.0)
        * bd.Box(86.0, 20.0, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    badge.material = materials.anodized("#1E242E")
    badge.label = "instrument_nameplate"

    phase_leds = []
    for idx, (lx, col) in enumerate(
        (
            (-236.0, "blue"),
            (-216.0, "cyan"),
            (-196.0, "green"),
            (-176.0, "amber"),
        ),
        start=1,
    ):
        led = (
            slope_plane
            * bd.Pos(lx, -14.0, 0.0)
            * bd.Cylinder(4.0, 2.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        led.material = materials.led_lens(col)
        led.label = f"phase_{idx}_status_led"
        phase_leds.append(led)

    return bd.Compound(
        children=[
            apron,
            hmi_glass,
            hmi_bar,
            run_bezel,
            run_ring,
            run_cap,
            estop_base,
            estop_stem,
            estop_cap,
            port_insert,
            badge,
            *phase_leds,
        ],
        label="front_hmi_console",
    )


def _make_side_shrouds_and_rear_spine():
    """Stepped pearl-white side shrouds, rear structural spine, cooling fans, and hinge knuckles."""
    parts = []

    # Stepped side shroud profile in YZ plane:
    # Low front apron (Z: 56..110, Y: -154..+138) sweeping smoothly up to rear pillar (Z: 56..262, Y: +138..+198)
    side_pts = [
        (S.SIDE_Y_MIN, S.SIDE_Z0),
        (S.SIDE_Y_MAX, S.SIDE_Z0),
        (S.SIDE_Y_MAX, S.SIDE_Z1),
        (S.REAR_SPINE_Y0, S.SIDE_Z1),
        (S.REAR_SPINE_Y0, S.SIDE_SKIRT_Z1),
        (S.SIDE_Y_MIN, S.SIDE_SKIRT_Z1),
    ]
    side_face = bd.Plane.YZ * bd.make_face(bd.Polygon(*side_pts, align=None))

    for label, x0 in (
        ("side_shroud_left", -S.SIDE_X_OUTER),
        ("side_shroud_right", S.SIDE_X_INNER),
    ):
        panel = bd.Pos(x0, 0.0, 0.0) * bd.extrude(side_face, S.SIDE_WALL_T)
        # Recessed ergonomic carry-handle cutout in the lower side skirt
        if x0 < 0:
            grip_x = -S.SIDE_X_OUTER
        else:
            grip_x = S.SIDE_X_OUTER - 5.0
        grip = bd.Pos(grip_x, -10.0, 72.0) * bd.Box(
            5.0, 96.0, 22.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)
        )
        panel = panel - grip
        panel.material = materials.powder_coat("#ECEFF2", finish="satin", substrate=metals.aluminum())
        panel.label = label
        parts.append(panel)

    # Rear Structural Spine (X: -278 .. +278, Y: +138 .. +198, Z: 64 .. 262) — hollow aluminum housing
    spine_d = S.REAR_SPINE_Y1 - S.REAR_SPINE_Y0
    spine_h = S.REAR_SPINE_Z1 - S.REAR_SPINE_Z0
    spine_cy = (S.REAR_SPINE_Y0 + S.REAR_SPINE_Y1) / 2.0

    spine = bd.Pos(0.0, spine_cy, S.REAR_SPINE_Z0) * bd.Box(
        S.DECK_W,
        spine_d,
        spine_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spine_cav = bd.Pos(0.0, spine_cy, S.REAR_SPINE_Z0 + 6.0) * bd.Box(
        S.DECK_W - 12.0,
        spine_d - 12.0,
        spine_h - 12.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Dual circular cooling exhaust fan recesses on back face (Y = +198)
    fan_cuts = []
    for fx in (-155.0, 155.0):
        fan_cuts.append(
            bd.Pos(fx, S.REAR_SPINE_Y1 - 8.0, 172.0)
            * bd.Rot(-90.0, 0.0, 0.0)
            * bd.Cylinder(40.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    spine = spine - [spine_cav, *fan_cuts]
    spine.material = materials.powder_coat("#2C333D", finish="satin", substrate=metals.aluminum())
    spine.label = "rear_structural_spine"
    parts.append(spine)

    # Fan rotor hubs & radial finger-guard grilles seated cleanly inside recesses
    for idx, fx in enumerate((-155.0, 155.0), start=1):
        outer_ring = bd.Cylinder(39.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)) - bd.Cylinder(
            34.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        mid_ring = bd.Cylinder(24.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)) - bd.Cylinder(
            21.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        hub = bd.Cylinder(12.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        spokes = [
            bd.Rot(0.0, 0.0, ang) * bd.Box(74.0, 3.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for ang in (0.0, 45.0, 90.0, 135.0)
        ]
        grille = bd.Pos(fx, S.REAR_SPINE_Y1 - 6.0, 172.0) * bd.Rot(-90.0, 0.0, 0.0) * (
            outer_ring + mid_ring + hub + spokes
        )
        grille.material = materials.anodized("black")
        grille.label = f"exhaust_fan_grille_{idx}"
        parts.append(grille)

    # Internal overhead LED task-light strip mounted along upper front brow of rear spine
    led_housing = bd.Pos(0.0, S.REAR_SPINE_Y0 - 6.0, 246.0) * bd.Box(
        480.0, 6.0, 10.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    led_housing.material = materials.anodized("silver")
    led_housing.label = "task_light_bar_housing"

    led_lens = bd.Pos(0.0, S.REAR_SPINE_Y0 - 7.5, 247.5) * bd.Box(
        468.0, 1.5, 7.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    led_lens.material = materials.led_lens("white", diffused=True)
    led_lens.label = "task_light_diffuser"
    parts.extend([led_housing, led_lens])

    # Twin CNC Stainless Hinge Knuckles on top of rear spine (pin center Y=186, Z=268)
    for idx, hx in enumerate((-210.0, 210.0), start=1):
        knuckle_raw = bd.Pos(hx, S.CANOPY_HINGE_Y, S.REAR_SPINE_Z1) * bd.Box(
            24.0, 16.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        pin_bore = (
            bd.Pos(hx - 14.0, S.CANOPY_HINGE_Y, S.CANOPY_HINGE_Z)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(3.2, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        knuckle = knuckle_raw - pin_bore
        pin = (
            bd.Pos(hx - 20.0, S.CANOPY_HINGE_Y, S.CANOPY_HINGE_Z)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(2.9, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        knuckle.material = metals.stainless()
        knuckle.label = f"canopy_hinge_base_{idx}"
        pin.material = metals.stainless()
        pin.label = f"canopy_hinge_pin_{idx}"
        parts.extend([knuckle, pin])

    return bd.Compound(children=parts, label="enclosure_shrouds")


@model
def chassis_frame():
    """Stationary benchtop chassis, optical deck, sloped HMI console, and rear spine."""
    feet = _make_feet()
    subchassis = _make_lower_subchassis()
    deck = _make_main_deck()
    console = _make_front_console()
    shrouds = _make_side_shrouds_and_rear_spine()
    return bd.Compound(
        children=[feet, subchassis, deck, console, shrouds],
        label="chassis_frame",
    )


@model
def canopy_lid():
    """Articulated 3-sided panoramic smoked polycarbonate canopy hood with anodized frame.

    Built in closed pose (canopy_lid = 0 deg); rotates +68 deg upward about CANOPY_HINGE_AXIS.
    """
    half_w = S.CANOPY_W_OUTER / 2.0      # 288.0 (outer X)
    t_frame = S.CANOPY_FRAME_T           # 10.0 (inner arch clear X = 278.0)
    y_rear_side = S.REAR_SPINE_Y0 - 2.0  # +136.0 (2 mm clear of rear spine at +138)
    y_bend = S.CANOPY_BEND_Y             # -108.0
    y_front = S.CANOPY_FRONT_Y           # -158.0
    z_bot = S.CANOPY_FRONT_Z             # 111.5 (1.5 mm clear above side skirts at 110)
    z_top = S.CANOPY_ROOF_Z              # 266.0
    t_roof = 10.0

    # Side arch outer & inner profile in YZ plane
    outer_pts = [
        (y_rear_side, z_bot),
        (y_rear_side, z_top),
        (y_bend, z_top),
        (y_front, z_bot),
    ]
    inner_pts = [
        (y_rear_side - 12.0, z_bot + 10.0),
        (y_rear_side - 12.0, z_top - t_roof),
        (y_bend + 4.0, z_top - t_roof),
        (y_front + 13.0, z_bot + 10.0),
    ]
    arch_outer = bd.Plane.YZ * bd.make_face(bd.Polygon(*outer_pts, align=None))
    arch_inner = bd.Plane.YZ * bd.make_face(bd.Polygon(*inner_pts, align=None))
    arch_face = arch_outer - arch_inner

    frame_parts = []
    for side_lbl, x0 in (("canopy_arch_left", -half_w), ("canopy_arch_right", half_w - t_frame)):
        arch = bd.Pos(x0, 0.0, 0.0) * bd.extrude(arch_face, t_frame)
        arch.material = materials.anodized("#252C36")
        arch.label = side_lbl
        frame_parts.append(arch)

    # Front lower cross-bar + machined pull handle
    front_bar = bd.Pos(0.0, y_front, z_bot) * bd.Box(
        S.CANOPY_W_OUTER - 2.0 * t_frame,
        12.0,
        10.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
    )
    front_bar.material = materials.anodized("#252C36")
    front_bar.label = "canopy_front_rail"
    frame_parts.append(front_bar)

    # Ergonomic machined aluminum pull handle mounted on front bar
    handle_posts = []
    for hx in (-62.0, 62.0):
        post = bd.Pos(hx, y_front - 14.0, z_bot + 2.0) * bd.Box(
            8.0, 14.0, 6.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
        )
        handle_posts.append(post)
    handle_grip = bd.Pos(0.0, y_front - 20.0, z_bot + 1.5) * bd.Box(
        142.0, 6.0, 7.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    handle = handle_grip + handle_posts
    handle.material = materials.anodized("silver")
    handle.label = "canopy_pull_handle"
    frame_parts.append(handle)

    # Top brow cross-bar at bend & rear roof tie-bar
    brow_bar = bd.Pos(0.0, y_bend - 5.0, z_top - t_roof) * bd.Box(
        S.CANOPY_W_OUTER - 2.0 * t_frame,
        10.0,
        t_roof,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
    )
    brow_bar.material = materials.anodized("#252C36")
    brow_bar.label = "canopy_brow_bar"
    frame_parts.append(brow_bar)

    rear_bar = bd.Pos(0.0, y_rear_side - 12.0, z_top - t_roof) * bd.Box(
        S.CANOPY_W_OUTER - 2.0 * t_frame,
        12.0,
        t_roof,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
    )
    rear_bar.material = materials.anodized("#252C36")
    rear_bar.label = "canopy_rear_tiebar"
    frame_parts.append(rear_bar)

    # Twin CNC hinge clevis straps extending back over rear spine to hinge pins (Y=186, Z=268)
    # Rounded clevis eyes (R=4.5) clear the Z=262 rear spine top at all opening angles 0..90 deg!
    for idx, hx in enumerate((-210.0, 210.0), start=1):
        straps = []
        for dx in (-15.5, 15.5):
            arm = bd.Pos(hx + dx, y_rear_side, 264.0) * bd.Box(
                5.0, S.CANOPY_HINGE_Y - y_rear_side, 8.0,
                align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
            )
            eye = (
                bd.Pos(hx + dx - 2.5, S.CANOPY_HINGE_Y, S.CANOPY_HINGE_Z)
                * bd.Rot(0.0, 90.0, 0.0)
                * bd.Cylinder(4.5, 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            bore = (
                bd.Pos(hx + dx - 3.5, S.CANOPY_HINGE_Y, S.CANOPY_HINGE_Z)
                * bd.Rot(0.0, 90.0, 0.0)
                * bd.Cylinder(3.2, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            straps.append((arm + eye) - bore)
        strap = straps[0] + straps[1]
        strap.material = metals.stainless()
        strap.label = f"canopy_hinge_strap_{idx}"
        frame_parts.append(strap)

    # Smoked Polycarbonate / Glass Viewing Panels (1.5 mm air gap inside frame to avoid z-fighting)
    def _tinted_glass():
        mat = glass.borosilicate()
        mat.pbr = mat.pbr.override(transmission=1.0, roughness=0.06, ior=1.52)
        return mat

    # Top roof viewing window (X: -276.5 .. +276.5, Y: y_bend+6.5 .. y_rear_side-13.5, Z: z_top-6.5 .. z_top-2.5)
    top_glass = bd.Pos(0.0, (y_bend + 6.5 + y_rear_side - 13.5) / 2.0, z_top - 6.5) * bd.Box(
        S.CANOPY_W_OUTER - 2.0 * t_frame - 3.0,
        (y_rear_side - 13.5) - (y_bend + 6.5),
        4.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    top_glass.material = _tinted_glass()
    top_glass.color = "#8AA4BC"
    top_glass.label = "canopy_roof_window"

    # Sloped front viewing window
    fy0, fz0 = y_front + 6.0, z_bot + 11.5
    fy1, fz1 = y_bend - 5.5, z_top - 10.5
    f_dy, f_dz = fy1 - fy0, fz1 - fz0
    f_len = math.hypot(f_dy, f_dz)
    f_ny, f_nz = -f_dz / f_len, f_dy / f_len
    front_plane = bd.Plane(
        origin=(0.0, (fy0 + fy1) / 2.0, (fz0 + fz1) / 2.0),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, f_ny, f_nz),
    )
    front_glass = front_plane * bd.Box(
        S.CANOPY_W_OUTER - 2.0 * t_frame - 3.0,
        f_len - 4.0,
        4.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
    )
    front_glass.material = _tinted_glass()
    front_glass.color = "#8AA4BC"
    front_glass.label = "canopy_front_window"

    # Left & Right trapezoidal side viewing windows (inset 1.5 mm inside inner arch cutout)
    side_win_pts = [
        (y_rear_side - 13.5, z_bot + 11.5),
        (y_rear_side - 13.5, z_top - t_roof - 1.5),
        (y_bend + 5.5, z_top - t_roof - 1.5),
        (y_front + 15.0, z_bot + 11.5),
    ]
    side_win_face = bd.Plane.YZ * bd.make_face(bd.Polygon(*side_win_pts, align=None))
    side_windows = []
    for win_lbl, wx in (
        ("canopy_window_left", -half_w + 3.0),
        ("canopy_window_right", half_w - 7.0),
    ):
        win = bd.Pos(wx, 0.0, 0.0) * bd.extrude(side_win_face, 4.0)
        win.material = _tinted_glass()
        win.color = "#8AA4BC"
        win.label = win_lbl
        side_windows.append(win)

    return bd.Compound(
        children=[*frame_parts, top_glass, front_glass, *side_windows],
        label="canopy_lid",
    )


if __name__ == "__main__":
    chassis_frame()
    canopy_lid()
