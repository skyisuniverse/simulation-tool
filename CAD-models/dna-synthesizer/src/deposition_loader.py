"""Station 3: Wet Deposition & Metallization Flow Cell, Inline Optical QC Microscope, and Robotic Wafer Shuttle."""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import specs as S


def _make_deposition_base():
    """Stationary wet deposition & wire metallization flow cell base (rim Z = 108 mm)."""
    cx, cy = S.DEPOSITION_CX, S.DEPOSITION_CY      # 22.0, -68.0
    r_out = S.DEPOSITION_OUTER_DIA / 2.0           # 39.0
    h_base = S.DEPOSITION_RIM_Z - S.DECK_Z1        # 44.0 (Z: 64 .. 108)

    # Outer cylindrical wet chamber housing with recessed deposition basin (floor Z = 94)
    body_raw = bd.Pos(cx, cy, S.DECK_Z1) * bd.Cylinder(
        r_out, h_base, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    basin_cut = bd.Pos(cx, cy, S.DECK_Z1 + 30.0) * bd.Cylinder(
        30.5, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Recessed O-ring groove on top sealing rim (R = 34.5)
    oring_groove = bd.Pos(cx, cy, S.DEPOSITION_RIM_Z - 1.4) * (
        bd.Cylinder(35.8, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(33.2, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Mounting flange feet on bottom (Z: 64 .. 70)
    flange = bd.Pos(cx, cy, S.DECK_Z1) * bd.Box(
        76.0, 76.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    flange = flange.fillet(8.0, flange.edges().filter_by(bd.Axis.Z))
    body = (body_raw + flange) - [basin_cut, oring_groove]
    body.material = plastics.peek()
    body.color = "#323A45"
    body.label = "deposition_chamber_base"

    # Black Viton perimeter seal ring seated inside O-ring groove (Z: 106.7 .. 108.1)
    oring = bd.Pos(cx, cy, S.DEPOSITION_RIM_Z - 1.3) * (
        bd.Cylinder(35.5, 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(33.5, 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    oring.material = plastics.rubber()
    oring.color = "#1A1D22"
    oring.label = "flowcell_viton_seal"

    # Central ceramic wafer chuck pedestal inside basin (Z: 94.2 .. 110.5, 2.5 mm below wafer fork!)
    chuck = bd.Pos(cx, cy, S.DECK_Z1 + 30.2) * bd.Cylinder(
        18.0, 16.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    chuck.material = materials.ceramic("white")
    chuck.label = "deposition_wafer_chuck"

    # Rear twin hinge clevis ears anchored cleanly behind chamber wall (Y = -24 ± 3.5 = -27.5 .. -20.5)
    clevis_parts = []
    for dx in (-16.5, 16.5):
        ear = bd.Pos(cx + dx, S.FLOWCELL_HINGE_Y, S.DECK_Z1) * bd.Box(
            5.5, 7.0, 50.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        bore = (
            bd.Pos(cx + dx - 4.0, S.FLOWCELL_HINGE_Y, S.FLOWCELL_HINGE_Z)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(2.2, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        clevis_parts.append(ear - bore)
    clevis = clevis_parts[0] + clevis_parts[1]
    clevis.material = metals.stainless()
    clevis.label = "flowcell_hinge_clevis"

    pin = (
        bd.Pos(cx - 21.0, S.FLOWCELL_HINGE_Y, S.FLOWCELL_HINGE_Z)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(1.9, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    pin.material = metals.stainless()
    pin.label = "flowcell_hinge_pin"

    # Side stainless fluidic inlet fitting + PTFE delivery capillary from Thermal Cycler outlet
    side_port = (
        bd.Pos(cx + r_out + 0.2, cy + 12.0, S.DECK_Z1 + 22.0)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(2.8, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    side_port.material = metals.brass()
    side_port.label = "deposition_fluid_inlet"

    # Smooth PTFE capillary running from Thermal Cycler front outlet (40, 27.6, 102.6)
    # gracefully around the right of the flowcell hinge (X=70) into side_port (68.5, -56, 86)
    path = bd.Spline(
        (S.THERMAL_CYCLER_CX - 12.0, S.THERMAL_CYCLER_CY - 41.4, S.DECK_Z1 + 38.6),
        (S.THERMAL_CYCLER_CX - 12.0, 12.0, 98.0),
        (72.0, -10.0, 90.0),
        (72.0, cy + 12.0, S.DECK_Z1 + 22.0),
        (cx + r_out + 7.6, cy + 12.0, S.DECK_Z1 + 22.0),
    )
    plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
    tube = bd.sweep(plane * bd.Circle(0.95), path)
    tube.material = plastics.ptfe()
    tube.color = "#E8EEF2"
    tube.label = "cycler_to_deposition_tube"

    # Nitrogen (N2) dry-blow purge port on front-right skirt of deposition chamber (Z = 81.0, 5 mm below fluid line!)
    n2_port = (
        bd.Pos(cx + r_out + 0.2, cy - 12.0, S.DECK_Z1 + 17.0)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(2.8, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    n2_port.material = metals.stainless()
    n2_port.label = "deposition_n2_purge_port"

    return bd.Compound(
        children=[body, oring, chuck, clevis, pin, side_port, tube, n2_port],
        label="wet_deposition_base",
    )


def _make_optical_qc_microscope():
    """Inline automated optical quality-control microscope overhanging transfer corridor."""
    qx, qy = S.QC_SCOPE_X, S.QC_SCOPE_Y           # 88.0, -68.0
    col_y = S.QC_SCOPE_COL_Y                      # -12.0

    # Base flange + vertical C-arm column behind wafer corridor (Y: -20 .. -4, Z: 64 .. 196)
    base_pad = bd.Pos(qx, col_y, S.DECK_Z1) * bd.Box(
        26.0, 22.0, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    column = bd.Pos(qx, col_y, S.DECK_Z1 + 8.0) * bd.Box(
        16.0, 16.0, 124.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    boom = bd.Pos(qx, (col_y + qy) / 2.0 - 4.0, 182.0) * bd.Box(
        18.0, abs(col_y - qy) + 22.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    arm = base_pad + column + boom
    arm.material = materials.anodized("#28303B")
    arm.label = "qc_microscope_c_arm"

    # CMOS Vision Camera Housing (Z: 156.5 .. 181.8)
    cam_body = bd.Pos(qx, qy, 156.5) * bd.Box(
        24.0, 24.0, 25.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cam_body.material = materials.anodized("#1C222B")
    cam_body.label = "qc_vision_camera"

    # Cobalt-blue anodized optical status collar (Z: 152.5 .. 156.3)
    collar = bd.Pos(qx, qy, 152.5) * bd.Cylinder(
        10.5, 3.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    collar.material = materials.anodized("#1F6FD4")
    collar.label = "qc_lens_collar"

    # Stepped metallurgical objective lens barrel descending to Z = 136.0 (18 mm above wafer!)
    barrel = bd.Pos(qx, qy, 141.0) * bd.Cylinder(
        8.5, 11.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ) + bd.Pos(qx, qy, S.QC_SCOPE_LENS_Z) * bd.Cone(
        5.2, 8.5, 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    barrel.material = metals.stainless()
    barrel.label = "qc_objective_barrel"

    # Coaxial LED ring-light illuminator collar (Z: 138.0 .. 140.8)
    ring_light = bd.Pos(qx, qy, 138.0) * (
        bd.Cylinder(11.5, 2.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(8.8, 2.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    ring_light.material = materials.led_lens("white", diffused=True)
    ring_light.label = "qc_coaxial_ring_light"

    return bd.Compound(
        children=[arm, cam_body, collar, barrel, ring_light],
        label="inline_optical_qc_microscope",
    )


def _make_wafer_rail_base():
    """Stationary linear actuator rail, hardened guide rods, leadscrew, and NEMA stepper motor."""
    ry = S.LOADER_RAIL_Y                           # -128.0
    x0, x1 = S.LOADER_RAIL_X_MIN, S.LOADER_RAIL_X_MAX   # -98.0 .. +104.0
    rail_len = x1 - x0                             # 202.0
    rail_cx = (x0 + x1) / 2.0                      # +3.0

    # Machined anodized rail bed plate (Z: 64 .. 75)
    bed = bd.Pos(rail_cx, ry, S.DECK_Z1) * bd.Box(
        rail_len, 24.0, 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Left & Right precision end-support blocks (X: -98..-90 and +96..+104, Z: 75 .. 95)
    end_l = bd.Pos(x0 + 4.0, ry, S.DECK_Z1 + 11.0) * bd.Box(
        8.0, 24.0, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    end_r = bd.Pos(x1 - 4.0, ry, S.DECK_Z1 + 11.0) * bd.Box(
        8.0, 24.0, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rail_frame = bed + end_l + end_r
    rail_frame.material = materials.anodized("#2B333E")
    rail_frame.label = "loader_rail_chassis"

    # Dual hardened stainless linear guide rods (X: -89.8 .. +95.8, Y: ry ± 7.5, Z = 84.0)
    rod_len = (x1 - 8.2) - (x0 + 8.2)
    rods = []
    for idx, dy in enumerate((-7.5, 7.5), start=1):
        rod = (
            bd.Pos(x0 + 8.2, ry + dy, 84.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(2.5, rod_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        rod.material = metals.stainless()
        rod.label = f"loader_guide_rod_{idx}"
        rods.append(rod)

    # Central precision trapezoidal stainless leadscrew (Z = 84.0, Y = ry)
    leadscrew = (
        bd.Pos(x0 + 8.2, ry, 84.0)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(3.0, rod_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    leadscrew.material = metals.brass()
    leadscrew.label = "loader_leadscrew"

    # Compact NEMA-14 Stepper Motor on -X end (X: -126.5 .. -102.5, Y = ry, Z = 71 .. 97)
    motor_body = bd.Pos(x0 - 13.0, ry, 84.0) * bd.Box(
        23.0, 26.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    motor_body.material = materials.powder_coat("#1E232A", finish="matte", substrate=metals.aluminum())
    motor_body.label = "loader_stepper_motor"

    motor_flange = bd.Pos(x0 - 0.6, ry, 84.0) * bd.Box(
        0.8, 26.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    motor_flange.material = materials.anodized("silver")
    motor_flange.label = "loader_stepper_flange"

    return bd.Compound(
        children=[rail_frame, *rods, leadscrew, motor_body, motor_flange],
        label="wafer_loader_rail",
    )


@model
def deposition_station():
    """Station 3 fixed assemblies: Wet Deposition Base, Optical QC Microscope, and Wafer Rail."""
    dep_base = _make_deposition_base()
    qc_scope = _make_optical_qc_microscope()
    rail = _make_wafer_rail_base()
    return bd.Compound(
        children=[dep_base, qc_scope, rail],
        label="deposition_station",
    )


@model
def flowcell_lid():
    """Articulated Wet Deposition & N2 Dry-Blow Chamber Seal Hood (built closed at 0 deg).

    Rotates +75 deg upward around FLOWCELL_HINGE_AXIS to clear wafer transfer.
    """
    cx, cy = S.DEPOSITION_CX, S.DEPOSITION_CY      # 22.0, -68.0
    r_out = S.DEPOSITION_OUTER_DIA / 2.0           # 39.0
    z0 = S.DEPOSITION_RIM_Z + 0.5                  # 108.5 (0.5 mm nominal gasket gap)
    h_bell = 22.5                                  # Top at Z = 131.0 (21.5 mm above hinge)

    # Machined anodized bell housing with hollow interior cavity & top viewport cutout
    outer = bd.Pos(cx, cy, z0) * bd.Cylinder(
        r_out, h_bell, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Rear hinge tongue reaching cleanly between the base's outer clevis ears (X: cx ± 11.2)
    tongue = bd.Pos(cx, (cy + r_out - 4.0 + S.FLOWCELL_HINGE_Y + 4.0) / 2.0, z0) * bd.Box(
        22.0,
        (S.FLOWCELL_HINGE_Y + 4.0) - (cy + r_out - 4.0),
        10.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Interior hollow cavity + top circular window opening (Ø48 mm)
    inner_cav = bd.Pos(cx, cy, z0 - 1.0) * bd.Cylinder(
        32.5, h_bell - 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    top_win_cut = bd.Pos(cx, cy, z0 + h_bell - 7.0) * bd.Cylinder(
        24.5, 9.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Precision -X transfer-shaft pass-through seal notch (clears 12 mm fork neck at Z=113..115.8)
    fork_notch = bd.Pos(cx - r_out + 4.0, cy, z0 - 0.5) * bd.Box(
        14.0, 20.0, 10.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Hinge pin clearance bore (Ø4.4 mm at Y=-26, Z=109.5)
    pin_bore = (
        bd.Pos(cx - 13.0, S.FLOWCELL_HINGE_Y, S.FLOWCELL_HINGE_Z)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(2.2, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    bell = (outer + tongue) - [inner_cav, top_win_cut, fork_notch, pin_bore]
    bell.material = materials.anodized("#2E3744")
    bell.label = "flowcell_seal_hood"

    # Crystal-clear top borosilicate observation window (Ø47 mm, Z: 127.0 .. 130.0)
    window = bd.Pos(cx, cy, z0 + h_bell - 4.0) * bd.Cylinder(
        23.5, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    window.material = glass.borosilicate()
    window.material.pbr = window.material.pbr.override(transmission=1.0, roughness=0.04, ior=1.47)
    window.color = "#D0E8F8"
    window.label = "flowcell_quartz_viewport"

    # Top anodized clamping bezel ring + N2 air-knife nozzle bar along outer rim
    bezel = bd.Pos(cx, cy, z0 + h_bell + 0.1) * (
        bd.Cylinder(29.0, 2.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(23.2, 2.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    bezel.material = materials.anodized("silver")
    bezel.label = "flowcell_viewport_bezel"

    # Overhead N2 dry-blow manifold bar along rear-top rim (clear of R=29 bezel, total Z <= 133.5 mm!)
    air_knife = bd.Pos(cx, cy + 32.5, z0 + h_bell + 0.1) * bd.Box(
        26.0, 5.0, 2.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    air_knife.material = metals.stainless()
    air_knife.label = "n2_air_knife_manifold"

    return bd.Compound(
        children=[bell, window, bezel, air_knife],
        label="flowcell_lid",
    )


@model
def wafer_shuttle():
    """Articulated Robotic Wafer Shuttle, Titanium Fork, and 50 mm Silicon Wafer with Nanocircuit Dies.

    Built at home pose (loader_x = 0 mm): carriage at X = -82 mm, wafer centered at Deposition (22, -68).
    Slides +160 mm along +X directly into the Vacuum Furnace center (182, -68).
    """
    x_car = S.LOADER_CARRIAGE_X0                   # -82.0
    ry = S.LOADER_RAIL_Y                           # -128.0
    wx = S.DEPOSITION_CX                           # +22.0
    wy = S.TRANSFER_AXIS_Y                         # -68.0

    # 1. Precision linear ball-bushing carriage block (X: -91..-73, clears rail end_l at -94!)
    car_raw = bd.Pos(x_car, ry, 76.0) * bd.Box(
        18.0, 22.0, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Clearance bores for dual Ø5 guide rods and Ø6 central leadscrew
    rod_cuts = [
        bd.Pos(x_car - 13.0, ry + dy, 84.0)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(2.8, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for dy in (-7.5, 7.5)
    ]
    screw_cut = (
        bd.Pos(x_car - 13.0, ry, 84.0)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(3.4, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    carriage = car_raw - [*rod_cuts, screw_cut]
    carriage.material = materials.anodized("#1F6FD4")
    carriage.label = "shuttle_linear_carriage"

    # 2. Vertical riser pillar + horizontal Y-bridge arm extending cleanly at Z = 113.0 .. 116.8
    # (5.0 mm clear above deposition chamber rim at Z = 108.0!)
    riser = bd.Pos(x_car, ry, 94.0) * bd.Box(
        14.0, 14.0, 19.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    y_bridge = bd.Pos(x_car, (ry + wy) / 2.0, S.FORK_Z0) * bd.Box(
        12.0, abs(wy - ry) + 12.0, 3.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    arm_bracket = riser + y_bridge
    arm_bracket.material = materials.anodized("silver")
    arm_bracket.label = "shuttle_bridge_arm"

    # 3. Cantilevered Titanium End-Effector Wafer Fork (Z: 113.0 .. 115.8)
    # Slender 12 mm neck along +X from X = -76 to X = -2, opening into a semicircular C-fork cradle
    neck = bd.Pos((x_car + 6.0 + wx - 24.0) / 2.0, wy, S.FORK_Z0) * bd.Box(
        (wx - 24.0) - (x_car + 6.0),
        12.0,
        S.FORK_THICK,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ring_outer = bd.Pos(wx, wy, S.FORK_Z0) * bd.Cylinder(
        27.0, S.FORK_THICK, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ring_inner = bd.Pos(wx, wy, S.FORK_Z0 - 0.5) * bd.Cylinder(
        19.5, S.FORK_THICK + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Open the +X front tip of the C-fork like an authentic semiconductor wafer robot blade
    front_slot = bd.Pos(wx + 22.0, wy, S.FORK_Z0 - 0.5) * bd.Box(
        16.0, 24.0, S.FORK_THICK + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    fork = (neck + (ring_outer - ring_inner)) - front_slot
    fork.material = metals.titanium()
    fork.label = "titanium_wafer_fork"

    # 4. 50 mm (2-inch) Monocrystalline Silicon Wafer with SEMI orientation flat (Z: 116.0 .. 117.6)
    wafer_raw = bd.Pos(wx, wy, S.WAFER_Z0) * bd.Cylinder(
        S.WAFER_DIA / 2.0, S.WAFER_THICK, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    flat_cut = bd.Pos(wx, wy - S.WAFER_DIA / 2.0 - 2.0, S.WAFER_Z0 - 0.5) * bd.Box(
        30.0, 6.5, S.WAFER_THICK + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    wafer = wafer_raw - flat_cut
    wafer.material = materials.anodized("#1B2432")
    wafer.material.pbr = wafer.material.pbr.override(metalness=0.88, roughness=0.10)
    wafer.color = "#263348"
    wafer.label = "silicon_wafer_50mm"

    # 5. DNA-Assembled Gold/Copper Metallized Nanocircuit Die Array (3x3 postage-stamp CNT cores)
    die_parts = []
    for row in (-1, 0, 1):
        for col in (-1, 0, 1):
            dx = col * 11.5
            dy = row * 11.5
            # Skip corner dies near wafer perimeter / SEMI flat
            if abs(dx) > 10.0 and abs(dy) > 10.0:
                continue
            pad = bd.Pos(wx + dx, wy + dy, S.WAFER_Z0 + S.WAFER_THICK + 0.05) * bd.Box(
                8.8, 8.8, 0.35, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            pad.material = metals.gold()
            pad.label = f"dna_nanocircuit_die_{row + 2}_{col + 2}"
            die_parts.append(pad)

    return bd.Compound(
        children=[carriage, arm_bracket, fork, wafer, *die_parts],
        label="wafer_shuttle",
    )


if __name__ == "__main__":
    deposition_station()
    flowcell_lid()
    wafer_shuttle()
