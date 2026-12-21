"""Station 4: Benchtop Vacuum Furnace, RF O2 Plasma Chamber, Load-Lock Gate Valve, Dual MFCs, and Vacuum Pump."""

import math

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import specs as S


def _make_vacuum_furnace_body():
    """Double-wall stainless vacuum furnace with alumina liner, RF O2 plasma ring, and quartz viewport."""
    cx, cy = S.FURNACE_CX, S.FURNACE_CY            # 182.0, -68.0
    r_vessel = S.FURNACE_OD / 2.0                  # 59.0 (body OD 118)
    r_fin = S.FURNACE_FIN_OD / 2.0                 # 62.0 (fin OD 124)
    r_bore = S.FURNACE_ID / 2.0                    # 42.0 (ID 84)
    r_liner_in = S.FURNACE_LINER_ID / 2.0          # 38.0 (ID 76)
    z0, z1 = S.FURNACE_VESSEL_Z0, S.FURNACE_VESSEL_Z1   # 82.0 .. 196.0

    # 1. Thermal-break stainless mounting flange + 4 alumina ceramic isolation standoffs (Z: 64 .. 82)
    base_plate = bd.Pos(cx, cy, S.DECK_Z1) * bd.Cylinder(
        59.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    base_plate.material = metals.stainless()
    base_plate.label = "furnace_deck_flange"

    standoffs = []
    for idx, ang_deg in enumerate((45.0, 135.0, 225.0, 315.0), start=1):
        rad = math.radians(ang_deg)
        sx = cx + 44.0 * math.cos(rad)
        sy = cy + 44.0 * math.sin(rad)
        post = bd.Pos(sx, sy, S.DECK_Z1 + 6.1) * bd.Cylinder(
            7.0, z0 - (S.DECK_Z1 + 6.2), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        post.material = materials.ceramic("white")
        post.label = f"furnace_thermal_standoff_{idx}"
        standoffs.append(post)

    # 2. Main Double-Wall Stainless Vacuum Vessel + Radial Cooling Fins + Left Load-Lock Portal
    vessel_outer = bd.Pos(cx, cy, z0) * bd.Cylinder(
        r_vessel, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # 7 annular cooling fins (leaving smooth middle zone Z = 104 .. 138 around load-lock portal)
    fin_zs = (90.0, 97.0, 144.0, 154.0, 164.0, 174.0, 184.0)
    fins = [
        bd.Pos(cx, cy, fz)
        * bd.Cylinder(r_fin, 3.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for fz in fin_zs
    ]
    # Left load-lock transition collar extending cleanly to X = 116.5 (0.4 mm clear of gate Viton seal!)
    portal_collar = bd.Pos((116.5 + (cx - r_vessel + 12.0)) / 2.0, cy, 102.0) * bd.Box(
        (cx - r_vessel + 12.0) - 116.5,
        72.0,
        34.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Rear KF-25 vacuum port stub extending toward vacuum pump (Y: -9 .. +2, Z = 136)
    vac_stub = (
        bd.Pos(cx, cy + r_vessel - 4.0, 136.0)
        * bd.Rot(-90.0, 0.0, 0.0)
        * bd.Cylinder(13.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Cut interior vacuum cavity + horizontal load-lock wafer transfer slot (Y: -100..-36, Z: 109..129)
    inner_bore = bd.Pos(cx, cy, z0 + 10.0) * bd.Cylinder(
        r_bore, (z1 - z0) - 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    load_slot = bd.Pos(138.0, cy, S.GATE_SLOT_Z0) * bd.Box(
        52.0,
        S.GATE_SLOT_W_Y,
        S.GATE_SLOT_Z1 - S.GATE_SLOT_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    vac_bore = (
        bd.Pos(cx, cy + r_bore - 2.0, 136.0)
        * bd.Rot(-90.0, 0.0, 0.0)
        * bd.Cylinder(9.5, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    vessel = (vessel_outer + fins + portal_collar + vac_stub) - [inner_bore, load_slot, vac_bore]
    vessel.material = materials.brushed()
    vessel.label = "vacuum_furnace_vessel"

    # 3. Internal Alumina Ceramic Thermal Liner Sleeve (with matching -X wafer slot!)
    liner_raw = bd.Pos(cx, cy, z0 + 10.5) * (
        bd.Cylinder(r_bore - 0.5, (z1 - z0) - 13.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(r_liner_in, (z1 - z0) - 13.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    liner = liner_raw - [load_slot, vac_bore]
    liner.material = materials.ceramic("white")
    liner.label = "furnace_alumina_liner"

    # 4. Internal Quartz/Ceramic Wafer Hearth Pedestal (Z: 92.5 .. 110.0, 3 mm below wafer fork!)
    hearth = bd.Pos(cx, cy, z0 + 10.5) * bd.Cylinder(
        29.0, S.FURNACE_HEARTH_Z - (z0 + 10.5), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hearth.material = materials.ceramic("tan")
    hearth.label = "furnace_wafer_hearth"

    # Radiant copper/kanthal heater coil ring around hearth base (Z: 97 .. 104)
    heater_coil = bd.Pos(cx, cy, z0 + 15.0) * (
        bd.Cylinder(35.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(31.2, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    heater_coil.material = materials.bare_copper()
    heater_coil.label = "furnace_radiant_heater_ring"

    # 5. Upper RF Inductively-Coupled O2 Plasma Electrode Ring (Z: 152 .. 159, glowing violet-magenta!)
    plasma_ring = bd.Pos(cx, cy, 152.0) * (
        bd.Cylinder(35.5, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(31.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    plasma_ring.material = materials.led_lens("purple")
    plasma_ring.color = "#C048E8"
    plasma_ring.label = "rf_o2_plasma_electrode_ring"

    # 6. Top Bolted ConFlat-Style Vacuum Flange + 8 Socket Head Cap Bolts + Quartz Viewport Disc
    flange = bd.Pos(cx, cy, z1 + 0.2) * (
        bd.Cylinder(62.0, 11.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(33.5, 11.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    flange.material = metals.stainless()
    flange.label = "furnace_cf_viewport_flange"

    bolts = []
    for idx in range(8):
        ang = math.radians(idx * 45.0 + 22.5)
        bx = cx + 50.0 * math.cos(ang)
        by = cy + 50.0 * math.sin(ang)
        bolt = bd.Pos(bx, by, z1 + 11.8) * bd.Cylinder(
            4.2, 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        bolt.material = materials.anodized("#20262E")
        bolt.label = f"cf_flange_bolt_{idx + 1}"
        bolts.append(bolt)

    viewport = bd.Pos(cx, cy, z1 + 2.5) * bd.Cylinder(
        32.5, 5.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    viewport.material = glass.borosilicate()
    viewport.material.pbr = viewport.material.pbr.override(transmission=1.0, roughness=0.04, ior=1.46)
    viewport.color = "#DCD0F2"
    viewport.label = "furnace_quartz_viewport"

    # Glowing amber-purple thermal status ring LED just below top flange
    status_ring = bd.Pos(cx, cy, z1 - 5.5) * (
        bd.Cylinder(61.5, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(59.3, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    status_ring.material = materials.led_lens("amber")
    status_ring.label = "furnace_thermal_status_ring"

    # 7. Stationary Load-Lock Gate Valve Guide Frame & Hollow Overhead Actuator Bonnet (X = 109..117)
    gx = S.GATE_X_CENTER                           # 113.0
    rail_f = bd.Pos(gx, cy - 36.5, S.DECK_Z1) * bd.Box(
        8.5, 6.5, 112.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rail_b = bd.Pos(gx, cy + 36.5, S.DECK_Z1) * bd.Box(
        8.5, 6.5, 112.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    crossbar = bd.Pos(gx, cy, S.DECK_Z1 + 112.0) * bd.Box(
        10.0, 80.0, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Hollow pneumatic/stepper actuator cylinder housing above crossbar (Z: 184 .. 214, OD 13 clears CF flange!)
    act_outer = bd.Pos(gx, cy, S.DECK_Z1 + 120.0) * bd.Cylinder(
        6.5, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Continuous Ø7.0 mm bore through crossbar and actuator body so gate shaft slides freely 0..+32 mm!
    shaft_bore = bd.Pos(gx, cy, S.DECK_Z1 + 110.0) * bd.Cylinder(
        3.5, 38.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    gate_frame = (rail_f + rail_b + crossbar + act_outer) - shaft_bore
    gate_frame.material = materials.anodized("#28303B")
    gate_frame.label = "gate_valve_guide_frame"

    return bd.Compound(
        children=[
            base_plate,
            *standoffs,
            vessel,
            liner,
            hearth,
            heater_coil,
            plasma_ring,
            flange,
            *bolts,
            viewport,
            status_ring,
            gate_frame,
        ],
        label="vacuum_furnace_assembly",
    )


def _make_gas_mfc_and_vacuum_pump():
    """Dual Mass Flow Controllers (O2 plasma, N2 purge) and Compact Benchtop Vacuum Pump."""
    parts = []

    # 1. Dual Digital Mass Flow Controllers (O2 at X=128, N2 at X=156, Y: 26 .. 114)
    mfc_cx = (S.MFC_O2_X + S.MFC_N2_X) / 2.0       # 142.0
    mfc_cy = (S.MFC_Y0 + S.MFC_Y1) / 2.0           # 70.0
    mfc_base = bd.Pos(mfc_cx, mfc_cy, S.DECK_Z1) * bd.Box(
        58.0, 86.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    mfc_base.material = materials.anodized("#252B34")
    mfc_base.label = "mfc_manifold_base"
    parts.append(mfc_base)

    for lbl, mx, accent_col in (
        ("mfc_O2_plasma", S.MFC_O2_X, "#D9383A"),
        ("mfc_N2_purge", S.MFC_N2_X, "#2673C9"),
    ):
        body = bd.Pos(mx, mfc_cy, S.DECK_Z1 + 12.2) * bd.Box(
            22.0, 74.0, 52.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        body.material = metals.stainless()
        body.label = f"{lbl}_body"

        # Color-coded top identification bezel + recessed digital OLED readout strip
        cap = bd.Pos(mx, mfc_cy, S.DECK_Z1 + 64.4) * bd.Box(
            22.0, 74.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cap.material = materials.anodized(accent_col)
        cap.label = f"{lbl}_cap"

        oled = bd.Pos(mx, mfc_cy - 10.0, S.DECK_Z1 + 70.5) * bd.Box(
            14.0, 26.0, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        oled.material = plastics.abs_()
        oled.color = "#10161E"
        oled.label = f"{lbl}_display"

        # Front stainless VCR compression fitting (O2 at Z=92, N2 at Z=81 matching N2 purge port!)
        z_fit = S.DECK_Z1 + 28.0 if mx == S.MFC_O2_X else S.DECK_Z1 + 17.0
        front_fit = (
            bd.Pos(mx, S.MFC_Y0 - 2.0, z_fit)
            * bd.Rot(-90.0, 0.0, 0.0)
            * bd.Cylinder(4.0, 8.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        front_fit.material = metals.brass()
        front_fit.label = f"{lbl}_outlet_fitting"

        parts.extend([body, cap, oled, front_fit])

    # Stainless O2 gas supply line routing from O2 MFC front port to Furnace upper outer gas wall
    o2_path = bd.Spline(
        (S.MFC_O2_X, S.MFC_Y0 - 2.8, S.DECK_Z1 + 28.0),
        (S.MFC_O2_X, 6.0, S.DECK_Z1 + 38.0),
        (134.0, -14.0, 146.0),
        (140.0, -19.0, 150.0),
        tangents=[(0.0, -1.0, 0.0), (0.5, -0.5, 0.3)],
    )
    o2_plane = bd.Plane(origin=o2_path @ 0, z_dir=o2_path % 0)
    o2_line = bd.sweep(o2_plane * bd.Circle(1.4), o2_path)
    o2_line.material = metals.stainless()
    o2_line.label = "o2_plasma_feed_tube"
    parts.append(o2_line)

    # Blue PTFE N2 purge / dry-blow gas line routing in a single clean horizontal plane (Z = 81.0)
    # 5 mm below cycler_to_deposition_tube, cleanly into Deposition Chamber N2 purge port (68.8, -80, 81)
    z_n2 = S.DECK_Z1 + 17.0
    n2_pts = [
        (S.MFC_N2_X, S.MFC_Y0 - 2.8, z_n2),
        (S.MFC_N2_X, 10.0, z_n2),
        (76.5, 10.0, z_n2),
        (76.5, S.DEPOSITION_CY - 12.0, z_n2),
        (S.DEPOSITION_CX + S.DEPOSITION_OUTER_DIA / 2.0 + 7.8, S.DEPOSITION_CY - 12.0, z_n2),
    ]
    n2_wire = bd.Wire([bd.Line(a, b) for a, b in zip(n2_pts[:-1], n2_pts[1:])])
    n2_wire = bd.fillet(n2_wire.vertices(), 3.0)
    n2_plane = bd.Plane(origin=n2_pts[0], x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, -1.0, 0.0))
    n2_line = bd.sweep(n2_plane * bd.Circle(1.1), n2_wire)
    n2_line.material = plastics.ptfe()
    n2_line.color = "#3B82D6"
    n2_line.label = "n2_dry_blow_supply_tube"
    parts.append(n2_line)

    # 2. Compact Benchtop Dual-Stage Vacuum Pump (X = 216, Y = 68, Z = 64 .. 166)
    px, py = S.VAC_PUMP_CX, S.VAC_PUMP_CY          # 216.0, 68.0
    pump_cradle = bd.Pos(px, py, S.DECK_Z1) * bd.Box(
        68.0, 92.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pump_cradle.material = plastics.rubber()
    pump_cradle.color = "#1E2228"
    pump_cradle.label = "vacuum_pump_isolator_pad"

    # Horizontal finned pump motor barrel (Y: 42 .. 114, center Z = 108 -> fin bottom 75.5 > pad top 74.0)
    motor_cyl = (
        bd.Pos(px, 42.0, 108.0)
        * bd.Rot(-90.0, 0.0, 0.0)
        * bd.Cylinder(30.0, 72.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    motor_fins = [
        bd.Pos(px, 50.0 + i * 7.5, 108.0)
        * bd.Rot(-90.0, 0.0, 0.0)
        * bd.Cylinder(32.5, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for i in range(8)
    ]
    motor_foot = bd.Pos(px, 78.0, S.DECK_Z1 + 10.2) * bd.Box(
        46.0, 62.0, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    motor = motor_cyl + motor_fins + motor_foot
    motor.material = materials.anodized("#222832")
    motor.label = "vacuum_pump_motor"

    # Silver machined micro-turbo / dual-stage diaphragm pump head on front of motor (Y: 24.5 .. 42.0)
    head = bd.Pos(px, 33.25, S.DECK_Z1 + 10.2) * bd.Box(
        56.0, 17.5, 80.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    head = head.fillet(4.0, head.edges().filter_by(bd.Axis.Y))
    head.material = materials.anodized("silver")
    head.label = "vacuum_pump_head"

    # KF-25 intake flange on front of pump head (Y: 18.5 .. 24.5, Z = 136)
    kf_flange = (
        bd.Pos(px, 18.5, 136.0)
        * bd.Rot(-90.0, 0.0, 0.0)
        * bd.Cylinder(13.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    kf_flange.material = metals.stainless()
    kf_flange.label = "vacuum_pump_kf25_flange"

    # Stainless vacuum manifold pipe sweeping cleanly across 19 mm gap (Y = 18.2 -> -0.7)
    vac_wire = bd.Wire(
        [
            bd.Line((px, 18.2, 136.0), (px, 10.0, 136.0)),
            bd.Line((px, 10.0, 136.0), (S.FURNACE_CX, 10.0, 136.0)),
            bd.Line((S.FURNACE_CX, 10.0, 136.0), (S.FURNACE_CX, -0.7, 136.0)),
        ]
    )
    vac_wire = bd.fillet(vac_wire.vertices(), 7.5)
    vac_plane = bd.Plane(origin=(px, 18.2, 136.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, -1.0, 0.0))
    vac_pipe = bd.sweep(vac_plane * bd.Circle(6.5), vac_wire)
    vac_pipe.material = metals.stainless()
    vac_pipe.label = "vacuum_manifold_bellows"

    parts.extend([pump_cradle, motor, head, kf_flange, vac_pipe])
    return bd.Compound(children=parts, label="gas_and_vacuum_plant")


@model
def vacuum_furnace_station():
    """Station 4 fixed assembly: Vacuum Furnace & O2 Plasma Chamber, Dual MFCs, and Vacuum Pump."""
    furnace = _make_vacuum_furnace_body()
    support = _make_gas_mfc_and_vacuum_pump()
    return bd.Compound(
        children=[furnace, support],
        label="vacuum_furnace_station",
    )


@model
def furnace_gate():
    """Articulated Motorized Load-Lock Vacuum Gate Valve Blade (built closed at 0 mm).

    Slides +32 mm along +Z inside gate_valve_guide_frame to admit the 50 mm silicon wafer.
    """
    gx = S.GATE_X_CENTER                           # 113.0
    cy = S.FURNACE_CY                              # -68.0

    # Machined stainless steel gate valve plate (X: 110 .. 116, Y: -100.5 .. -35.5, Z: 103 .. 135)
    plate = bd.Pos(gx, cy, 103.0) * bd.Box(
        6.0, 65.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    plate.material = metals.stainless()
    plate.label = "gate_valve_blade"

    # Recessed black Viton vacuum seal face pad on +X side (X: 116.1 .. 117.1, 0.4 mm clear of collar!)
    seal = bd.Pos(gx + 3.6, cy, 106.0) * bd.Box(
        1.0, 58.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    seal.material = plastics.rubber()
    seal.color = "#1A1D22"
    seal.label = "gate_valve_viton_seal"

    # Central stainless vertical lift shaft (Ø5 mm, Z: 135.1 .. 176.0 -> slides cleanly inside Ø7 bore!)
    shaft = bd.Pos(gx, cy, 135.1) * bd.Cylinder(
        2.5, 40.9, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    shaft.material = metals.stainless()
    shaft.label = "gate_valve_actuator_rod"

    return bd.Compound(
        children=[plate, seal, shaft],
        label="furnace_gate",
    )


if __name__ == "__main__":
    vacuum_furnace_station()
    furnace_gate()
