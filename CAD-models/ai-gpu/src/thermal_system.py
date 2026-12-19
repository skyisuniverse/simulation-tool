"""130W active thermal assembly: TTP vapor-chamber plate, 4x copper heatpipes, fin array, and axial fan."""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import specs as S

HEATPIPE_Y = (-24.0, -8.0, 8.0, 24.0)
HP_WIDTH = 6.0
HP_HEIGHT = 3.0
HP_Z_BOT = 26.0
HP_Z_TOP = HP_Z_BOT + HP_HEIGHT  # 29.0


def _box_bounds(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _build_ttp_and_pads():
    """Machined Thermal Transfer Plate (TTP) with heatpipe channels and LPDDR5X thermal pads."""
    # Stepped soft thermal pads bridging LPDDR5X DRAMs (Z=23.5) to TTP underside (Z=24.5)
    pads = []
    for idx, sy in enumerate((-32.0, 32.0), 1):
        pad = _box_bounds(S.SOM_X_CENTER - 27.0, S.SOM_X_CENTER + 27.0, sy - 7.0, sy + 7.0, S.Z_DRAM_TOP, S.Z_TTP_BOT)
        pad.label = f"dram_thermal_pad_{idx}"
        pad.material = plastics.tpu()
        pad.color = "#4B86B4"
        pads.append(pad)

    # TTP aluminum coldplate (Z = 24.5..29.0) spanning the SoM
    ttp = _box_bounds(S.SOM_X_MIN + 0.5, S.SOM_X_MAX - 1.0, -44.0, 44.0, S.Z_TTP_BOT, S.Z_TTP_TOP)
    # Four longitudinal channels cradling the flattened copper heatpipes (with 0.1 mm solder clearance)
    channels = [
        _box_bounds(S.SOM_X_MIN - 1.0, S.SOM_X_MAX + 1.0, hy - 3.15, hy + 3.15, HP_Z_BOT - 0.1, HP_Z_TOP + 0.5)
        for hy in HEATPIPE_Y
    ]
    ttp = ttp - channels
    ttp.label = "thermal_transfer_plate"
    ttp.material = metals.aluminum()
    ttp.color = "#9EA5AE"

    return bd.Compound(children=[ttp, *pads], label="ttp_assembly")


def _build_heatpipes():
    """Four flattened copper heatpipes spanning from TTP coldplate into deep -X radiator fins."""
    pipes = []
    x0, x1 = -109.2, 57.5
    length = x1 - x0
    hp_cz = (HP_Z_BOT + HP_Z_TOP) / 2.0
    for idx, hy in enumerate(HEATPIPE_Y, 1):
        with bd.BuildSketch(bd.Plane.YZ.offset(x0)) as sk:
            with bd.Locations((hy, hp_cz)):
                bd.SlotOverall(HP_WIDTH, HP_HEIGHT)
        pipe = bd.extrude(sk.sketch.face(), length)
        # Bevel pipe ends slightly
        end_edges = [
            e for e in pipe.edges()
            if abs(e.bounding_box().center().X - x0) < 0.05
            or abs(e.bounding_box().center().X - x1) < 0.05
        ]
        if end_edges:
            try:
                pipe = pipe.chamfer(0.35, None, end_edges)
            except Exception:
                pass
        pipe.label = f"copper_heatpipe_{idx}"
        pipe.material = metals.copper()
        pipe.color = "#C87544"
        pipes.append(pipe)
    return bd.Compound(children=pipes, label="copper_heatpipes")


def _build_fin_array():
    """Monolithic black-anodized transverse cooling fin array with circular fan pocket and heatpipe bores."""
    fin_y_half = 51.5
    fin_width = fin_y_half * 2.0  # 103.0 mm
    fin_thick = 1.15
    fin_pitch = 3.55
    x_start = -110.2
    num_fins = 49  # spans -110.2 to +60.2

    # Plane.XZ has normal -Y, so offset(+fin_y_half) places it at Y = -51.5.
    # Extrude explicitly along +Y (dir=(0, 1, 0)) from Y = -51.5 to Y = +51.5.
    with bd.BuildSketch(bd.Plane.XZ.offset(fin_y_half)) as sk:
        # Horizontal spine bridge at Z = 29.0..30.6 tying all fins cleanly above heatpipes
        spine_x0 = x_start
        spine_x1 = x_start + (num_fins - 1) * fin_pitch + fin_thick
        with bd.Locations(((spine_x0 + spine_x1) / 2.0, 29.8)):
            bd.Rectangle(spine_x1 - spine_x0, 1.6)
        # Individual vertical fins: deep (17.5..53.0) in -X radiator bay, upper (29.0..53.0) over SoM
        for i in range(num_fins):
            fx = x_start + i * fin_pitch + fin_thick / 2.0
            if fx < -38.5:
                z0, z1 = 17.5, S.Z_FIN_TOP
            else:
                z0, z1 = S.Z_FIN_SOM_BOT, S.Z_FIN_TOP
            with bd.Locations((fx, (z0 + z1) / 2.0)):
                bd.Rectangle(fin_thick, z1 - z0)

    fins = bd.extrude(sk.sketch.face(), amount=fin_width, dir=(0, 1, 0))

    # Cut #1: Cylindrical axial fan recess pocket (R = 42.1 mm, Z = 37.0..54.0)
    fan_pocket = bd.Pos(S.FAN_X_CENTER, S.FAN_Y_CENTER, S.Z_FAN_POCKET_BOT) * bd.Cylinder(
        S.FAN_OUTER_R + 0.6,
        S.Z_FIN_TOP - S.Z_FAN_POCKET_BOT + 2.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Cut #2: Four longitudinal heatpipe pass-through bores in the deep radiator bay
    hp_cuts = []
    hp_cz = (HP_Z_BOT + HP_Z_TOP) / 2.0
    for hy in HEATPIPE_Y:
        with bd.BuildSketch(bd.Plane.YZ.offset(-112.0)) as sk_hp:
            with bd.Locations((hy, hp_cz)):
                bd.SlotOverall(HP_WIDTH + 0.3, HP_HEIGHT + 0.2)
        hp_cuts.append(bd.extrude(sk_hp.sketch.face(), 76.0))

    fins = fins - [fan_pocket, *hp_cuts]
    fins.label = "heatsink_fin_array"
    fins.material = materials.anodized_black()
    fins.color = "#1F2227"
    return fins


def _build_fan_stator():
    """Stationary 83 mm axial cooling fan shroud ring, 4 stator struts, and brushless motor base cup."""
    h = S.Z_FAN_TOP - S.Z_FAN_BOT  # 14.2 mm
    cx, cy = S.FAN_X_CENTER, S.FAN_Y_CENTER

    # Outer cylindrical shroud wall (R_out = 41.5, R_in = 39.0)
    ring = bd.Pos(cx, cy, S.Z_FAN_BOT) * (
        bd.Cylinder(S.FAN_OUTER_R, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(39.0, h + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Central stationary stator motor base cup (R = 11.5, Z = 37.6..43.8)
    stator_cup = bd.Pos(cx, cy, S.Z_FAN_BOT) * bd.Cylinder(
        11.5, 6.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Four stator support struts at bottom (Z = 37.6..39.4)
    struts = []
    for deg in (45.0, 135.0, 225.0, 315.0):
        st = (
            bd.Pos(cx, cy, S.Z_FAN_BOT + 0.9)
            * bd.Rot(0, 0, deg)
            * bd.Pos(25.0, 0, 0)
            * bd.Box(29.0, 3.0, 1.8)
        )
        struts.append(st)

    shroud = ring + stator_cup + struts
    shroud.label = "fan_stator_housing"
    shroud.material = materials.connector_housing("#1D2025")
    return shroud


def _build_single_blade():
    """One sculpted swept-pitch axial fan blade built as a smooth loft from hub to tip."""
    # Stations: (radius_mm, sweep_deg, pitch_deg, chord_mm, thickness_mm)
    stations = [
        (12.6,  0.0, 34.0, 11.2, 1.5),
        (20.5,  6.5, 29.0, 13.4, 1.3),
        (28.5, 14.0, 24.0, 13.6, 1.1),
        (36.2, 22.5, 19.0, 11.4, 0.9),
    ]
    z_mid = 46.2
    faces = []
    for r, sweep_deg, pitch_deg, chord, thick in stations:
        rad = math.radians(sweep_deg)
        px = r * math.cos(rad)
        py = r * math.sin(rad)
        plane = bd.Plane(
            origin=(px, py, z_mid),
            x_dir=(-math.sin(rad), math.cos(rad), 0.0),
            z_dir=(math.cos(rad), math.sin(rad), 0.0),
        ).rotated((0, 0, pitch_deg))
        with bd.BuildSketch(plane) as sk:
            bd.RectangleRounded(chord, thick, thick * 0.42)
        faces.append(sk.sketch.face())
    return bd.loft(faces, ruled=False)


@model
def cooling_fan_rotor():
    """Rotating 9-blade aerodynamic axial fan impeller (built in world position at FAN_X_CENTER)."""
    cx, cy = S.FAN_X_CENTER, S.FAN_Y_CENTER
    # Central rotor hub cup (Z = 44.4..51.1, clears stator cup at Z=43.8 by 0.6 mm)
    hub = bd.Pos(0, 0, 44.4) * bd.Cylinder(
        S.FAN_HUB_R, 6.7, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    top_edge = hub.edges().sort_by(bd.Axis.Z)[-1]
    hub = hub.chamfer(0.6, None, [top_edge])

    base_blade = _build_single_blade()
    blades = [bd.Rot(0, 0, i * (360.0 / 9.0)) * base_blade for i in range(9)]
    impeller = bd.Pos(cx, cy, 0.0) * (hub + blades)
    impeller.label = "fan_impeller"
    impeller.material = plastics.abs_()
    impeller.color = "#22262C"

    # Brushed metal center hub cap
    cap = bd.Pos(cx, cy, 51.1) * bd.Cylinder(
        6.5, 0.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cap.label = "fan_hub_cap"
    cap.material = metals.aluminum()
    cap.color = "#B8BFC8"

    return bd.Compound(children=[impeller, cap], label="cooling_fan_rotor")


@model
def thermal_system():
    """Stationary 130W thermal assembly (TTP, copper heatpipes, fin stack, fan shroud)."""
    return bd.Compound(
        children=[
            _build_ttp_and_pads(),
            _build_heatpipes(),
            _build_fin_array(),
            _build_fan_stator(),
        ],
        label="thermal_system",
    )


if __name__ == "__main__":
    thermal_system()
    cooling_fan_rotor()
