"""Station 5: Closed-Cycle Brayton Power Conversion, RMF RF PPU & 20 K Cryocooler Bay.

Positioned immediately aft of the neutron shadow shield (Z = 3,340..4,340 mm).
Harvests Bremsstrahlung/first-wall blanket heat via 3x hollow-cased He-Xe Brayton
turbo-alternators (~12 MWe), powers the Rotating Magnetic Field (RMF) antennas
through 3x solid-state GaN/SiC RF Power Processing Units, and refrigerates the
REBCO HTS magnet stack via 3x 20 K Reverse-Brayton cryocooler coldheads.
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import spec


def _make_equipment_bulkhead(
    z_bot: float,
    z_top: float,
    r_in: float,
    label: str,
    solid_deck: bool = False,
):
    """Machined Ti-6Al-4V bulkhead ring/deck with 6 precision axial column bores."""
    h = z_top - z_bot
    z_mid = (z_bot + z_top) / 2.0

    with bd.BuildPart() as bp:
        if solid_deck:
            # Continuous circular structural deck from spine OD to outer column flange
            with bd.BuildSketch(bd.Plane.XZ):
                pts = [
                    (spec.SPINE_R_OUT, z_bot),
                    (spec.POWER_RING_R_OUT, z_bot),
                    (spec.POWER_RING_R_OUT, z_top),
                    (spec.SPINE_R_OUT, z_top),
                ]
                bd.Polygon(*pts, align=None)
            bd.revolve(axis=bd.Axis.Z)

            # 6x weight-saving cable/cooling routing cutouts at column spoke angles
            for ang in spec.COLUMN_ANGLES_DEG:
                with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(1260.0, 0, z_mid)):
                    bd.Cylinder(115.0, h + 10.0, mode=bd.Mode.SUBTRACT)
        else:
            # Open-spoked upper bulkhead ring matching shadow shield & column interface
            with bd.BuildSketch(bd.Plane.XZ):
                pts = [
                    (r_in, z_bot),
                    (spec.POWER_RING_R_OUT, z_bot),
                    (spec.POWER_RING_R_OUT, z_top),
                    (r_in, z_top),
                ]
                bd.Polygon(*pts, align=None)
            bd.revolve(axis=bd.Axis.Z)

            # Central hub collar strictly outside SPINE_R_OUT (zero overlap with central spine)
            hub_r_out = spec.SPINE_R_OUT + 55.0
            with bd.BuildSketch(bd.Plane.XZ):
                hub_pts = [
                    (spec.SPINE_R_OUT, z_bot),
                    (hub_r_out, z_bot),
                    (hub_r_out, z_top),
                    (spec.SPINE_R_OUT, z_top),
                ]
                bd.Polygon(*hub_pts, align=None)
            bd.revolve(axis=bd.Axis.Z)

            # 6x radial load spokes strictly spanning from hub collar (R=540) to outer ring (R=990)
            r_s0 = hub_r_out - 15.0
            r_s1 = r_in + 15.0
            spoke_len = r_s1 - r_s0
            spoke_r = (r_s0 + r_s1) / 2.0
            for ang in spec.COLUMN_ANGLES_DEG:
                with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(spoke_r, 0, z_mid)):
                    bd.Box(spoke_len, 86.0, h)

        # 6x precision through-bores (OD + 1.0 mm clearance) for continuous axial load columns
        for ang in spec.COLUMN_ANGLES_DEG:
            cx, cy = spec.polar_xy(spec.COLUMN_PITCH_R, ang)
            with bd.Locations(bd.Pos(cx, cy, z_mid)):
                bd.Cylinder(spec.COLUMN_OD / 2.0 + 0.5, h + 10.0, mode=bd.Mode.SUBTRACT)

    part = bp.part
    part.material = metals.titanium()
    part.color = spec.COLOR_TITANIUM
    part.label = label
    return part


def _make_central_spine():
    """Thin-walled Inconel-718 cryo-propellant conditioning spine & torque tube (Z = 3340..4340)."""
    z0 = spec.SPINE_Z_BOT
    z1 = spec.SPINE_Z_TOP
    # 22 mm aerospace pressure-tube wall (R_in = 478, R_out = 500) with end flanges
    r_inner = spec.SPINE_R_OUT - 22.0
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (r_inner, z0),
                (spec.SPINE_R_OUT, z0),
                (spec.SPINE_R_OUT, z1),
                (r_inner, z1),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)

        # 4x external thermal-conditioning & stiffening hoop rings along spine mid-span
        for rz in (3560.0, 3740.0, 3920.0, 4100.0):
            with bd.BuildSketch(bd.Plane.XZ):
                r_pts = [
                    (spec.SPINE_R_OUT - 5.0, rz - 18.0),
                    (spec.SPINE_R_OUT + 28.0, rz - 14.0),
                    (spec.SPINE_R_OUT + 28.0, rz + 14.0),
                    (spec.SPINE_R_OUT - 5.0, rz + 18.0),
                ]
                bd.Polygon(*r_pts, align=None)
            bd.revolve(axis=bd.Axis.Z)

    part = bp.part
    part.material = metals.stainless()
    part.color = spec.COLOR_INCONEL
    part.label = "central_propellant_spine"
    return part


def _make_brayton_pod(idx: int, angle_deg: float):
    """Hollow-cased Closed-Cycle He-Xe Brayton turbo-alternator + plate-fin recuperator."""
    z_floor = spec.Z_POWER_BOT_RING_TOP   # 3,400 mm (sits directly on lower bulkhead)
    tx, ty = spec.polar_xy(spec.EQUIPMENT_RING_R, angle_deg)
    rx, ry = spec.polar_xy(spec.EQUIPMENT_RING_R, angle_deg - 18.0)

    with bd.BuildPart() as bp:
        # Turbo-alternator base mounting pedestal & pressure vessel seated on Z = 3,400
        with bd.Locations(bd.Pos(tx, ty, z_floor)):
            bd.Cylinder(175.0, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            bd.Cylinder(148.0, 740.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(tx, ty, z_floor + 740.0)):
            bd.Cone(
                148.0,
                92.0,
                85.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 4x bolted interstage casing flanges on turbo-alternator
        for fz in (z_floor + 140.0, z_floor + 320.0, z_floor + 510.0, z_floor + 690.0):
            with bd.Locations(bd.Pos(tx, ty, fz)):
                bd.Cylinder(176.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))

        # Paired plate-fin Recuperator Heat Exchanger at angle_deg - 18 deg
        with bd.Locations(bd.Pos(rx, ry, z_floor) * bd.Rot(0, 0, angle_deg - 18.0)):
            bd.Box(230.0, 175.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(rx, ry, z_floor + 32.0) * bd.Rot(0, 0, angle_deg - 18.0)):
            bd.Box(210.0, 155.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(rx, ry, z_floor + 652.0) * bd.Rot(0, 0, angle_deg - 18.0)):
            bd.Box(185.0, 130.0, 65.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

        # Twin cross-over helium transfer ducts bridging turbine and recuperator
        mid_x, mid_y = spec.polar_xy(spec.EQUIPMENT_RING_R, angle_deg - 9.0)
        for dz in (z_floor + 220.0, z_floor + 580.0):
            with bd.Locations(bd.Pos(mid_x, mid_y, dz) * bd.Rot(0, 0, angle_deg - 9.0)):
                bd.Box(80.0, 290.0, 72.0)

        # Hollow out turbine rotor bay & recuperator core cavity (18 mm aerospace casing wall)
        with bd.Locations(bd.Pos(tx, ty, z_floor + 42.0)):
            bd.Cylinder(
                130.0,
                680.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )
        with bd.Locations(bd.Pos(rx, ry, z_floor + 50.0) * bd.Rot(0, 0, angle_deg - 18.0)):
            bd.Box(
                176.0,
                120.0,
                585.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

    part = bp.part
    part.material = metals.stainless()
    part.color = spec.COLOR_INCONEL
    part.label = f"brayton_turbo_alternator_{idx}"
    return part


def _make_rf_ppu_module(idx: int, angle_deg: float):
    """Hollow-chassis Solid-State GaN/SiC RMF RF Power Processing Unit (PPU)."""
    z_floor = spec.Z_POWER_BOT_RING_TOP   # 3,400 mm
    px, py = spec.polar_xy(spec.EQUIPMENT_RING_R, angle_deg)

    with bd.BuildPart() as bp:
        base_loc = bd.Pos(px, py, z_floor) * bd.Rot(0, 0, angle_deg)
        with bd.Locations(base_loc):
            bd.Box(310.0, 360.0, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(base_loc * bd.Pos(0, 0, 30.0)):
            bd.Box(280.0, 330.0, 730.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(base_loc * bd.Pos(0, 0, 760.0)):
            bd.Box(240.0, 290.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        # 7x vertical exterior cold-plate cooling fins facing radially outward (+X local)
        for fy in (-135.0, -90.0, -45.0, 0.0, 45.0, 90.0, 135.0):
            with bd.Locations(base_loc * bd.Pos(155.0, fy, 395.0)):
                bd.Box(36.0, 14.0, 660.0)
        # Hollow electronics bay interior (14 mm EMI-shielded chassis wall)
        with bd.Locations(base_loc * bd.Pos(0, 0, 46.0)):
            bd.Box(
                250.0,
                300.0,
                695.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

    part = bp.part
    part.material = materials.anodized(spec.COLOR_PPU_SLATE)
    part.color = spec.COLOR_PPU_SLATE
    part.label = f"rf_ppu_module_{idx}"
    return part


def _make_cryocooler_unit(idx: int, angle_deg: float):
    """20 K Reverse-Brayton Superconducting Magnet Cryocooler Coldhead."""
    z_floor = spec.Z_POWER_BOT_RING_TOP   # 3,400 mm
    cx, cy = spec.polar_xy(spec.EQUIPMENT_RING_R + 30.0, angle_deg - 20.0)

    with bd.BuildPart() as bp:
        with bd.Locations(bd.Pos(cx, cy, z_floor)):
            bd.Cylinder(115.0, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(cx, cy, z_floor + 30.0)):
            bd.Cylinder(98.0, 340.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(cx, cy, z_floor + 370.0)):
            bd.Cylinder(62.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(cx, cy, z_floor + 510.0)):
            bd.Cylinder(84.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.Locations(bd.Pos(cx, cy, z_floor + 730.0)):
            bd.Cylinder(52.0, 60.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        # Hollow compressor cavity
        with bd.Locations(bd.Pos(cx, cy, z_floor + 44.0)):
            bd.Cylinder(
                82.0,
                310.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

    part = bp.part
    part.material = metals.aluminum()
    part.color = spec.COLOR_CRYO_BLUE
    part.label = f"hts_cryocooler_{idx}"
    return part


@model
def power_core():
    """Complete Station 5 Power Conversion, RMF RF PPU & Cryocooler Equipment Bay."""
    top_ring = _make_equipment_bulkhead(
        spec.Z_POWER_TOP_RING_BOT,
        spec.Z_POWER_TOP_RING_TOP,
        spec.POWER_RING_R_IN,
        "power_top_bulkhead",
        solid_deck=False,
    )
    bot_ring = _make_equipment_bulkhead(
        spec.Z_POWER_BOT_RING_BOT,
        spec.Z_POWER_BOT_RING_TOP,
        spec.SPINE_R_OUT,
        "power_bot_bulkhead",
        solid_deck=True,
    )
    spine = _make_central_spine()

    brayton_pods = [
        _make_brayton_pod(i, ang)
        for i, ang in enumerate(spec.BRAYTON_ANGLES_DEG, start=1)
    ]
    ppu_modules = [
        _make_rf_ppu_module(i, ang)
        for i, ang in enumerate(spec.PPU_ANGLES_DEG, start=1)
    ]
    cryocoolers = [
        _make_cryocooler_unit(i, ang)
        for i, ang in enumerate(spec.PPU_ANGLES_DEG, start=1)
    ]

    assy = bd.Compound(
        children=[
            top_ring,
            bot_ring,
            spine,
            bd.Compound(children=brayton_pods, label="brayton_turbomachinery"),
            bd.Compound(children=ppu_modules, label="rf_ppu_array"),
            bd.Compound(children=cryocoolers, label="cryocooler_array"),
        ],
        label="power_core",
    )
    bb = assy.bounding_box()
    assert abs(bb.max.Z - spec.Z_POWER_TOP_RING_TOP) < 1e-3, bb
    assert abs(bb.min.Z - spec.Z_POWER_BOT_RING_BOT) < 1e-3, bb
    return assy


if __name__ == "__main__":
    power_core()
