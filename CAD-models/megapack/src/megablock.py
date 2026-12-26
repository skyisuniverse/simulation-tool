"""Complete 20 MWh Tesla Megablock site assembly (4 x Megapack 3 + MV Transformer & Bus Connectors).

Recreates the iconic Tesla Megablock deployment from https://www.tesla.com/megapack:
- Left back-to-back pair of 2 x Megapack 3 units (10 MWh)
- Central factory-integrated Medium-Voltage Transformer, Switchgear & Tesla Field Communicator skid
- Right back-to-back pair of 2 x Megapack 3 units (10 MWh)
- Pre-assembled insulated MV flexible busbar cables & back-to-back inter-unit bus bridges
"""

import build123d as bd
from cad import model
from cad.build123d import materials

import spec
from megapack3 import megapack3_static_unit
from transformer_skid import mv_transformer_skid


def _build_curved_bus_cable(p0: tuple[float, float, float], p_mid: tuple[float, float, float], p1: tuple[float, float, float], radius: float, label: str) -> bd.Solid:
    """Sweep a smooth heavy insulated black MV bus cable with purely horizontal gland exits."""
    spline = bd.Edge.make_spline(
        [bd.Vector(*p0), bd.Vector(*p_mid), bd.Vector(*p1)],
        tangents=(bd.Vector(1, 0, 0), bd.Vector(1, 0, 0)),
    )
    path = bd.Wire([spline])
    plane = bd.Plane(origin=p0, z_dir=(1, 0, 0))
    profile = bd.Face(bd.Wire.make_circle(radius, plane))
    cable = bd.sweep(profile, path).solid()
    cable.label = label
    cable.material = materials.powder_coat(spec.COLOR_CABLE_BLACK, finish="matte")
    return cable


def _build_megablock_bus_connectors() -> bd.Compound:
    """Pre-engineered flexible MV bus cables & inter-pair collector busways (zero overlap)."""
    parts = []
    # 1. Swept flexible black MV power cable linking Left-Rear Megapack 3 gland (-1515, +515, 580)
    #    to Transformer left gland (-1350, +515, 580) with horizontal exits & smooth sag
    parts.append(
        _build_curved_bus_cable(
            (-1514.0, 515.0, 580.0),
            (-1432.5, 515.0, 545.0),
            (-1351.0, 515.0, 580.0),
            32.0,
            "mv_bus_cable_left",
        )
    )
    # 2. Swept flexible black MV power cable linking Right-Front Megapack 3 gland (+1515, -515, 580)
    #    to Switchgear right gland (+1390, -515, 580)
    parts.append(
        _build_curved_bus_cable(
            (1391.0, -515.0, 580.0),
            (1452.5, -515.0, 555.0),
            (1514.0, -515.0, 580.0),
            32.0,
            "mv_bus_cable_right",
        )
    )

    # 3. Clean under-skid/ground-level steel armored AC collector busway raceways linking
    #    the opposite units of each back-to-back pair cleanly into the central transformer skid
    #    (Placed inside the 160 mm back-to-back corridor, Y in [-68, +68], Z in [20, 140])
    for side, x0, x1 in (("left", -1590.0, -1325.0), ("right", 1325.0, 1590.0)):
        duct = bd.Pos((x0 + x1) / 2.0, 0.0, 80.0) * bd.Box(x1 - x0, 110.0, 110.0)
        duct.label = f"inter_unit_busway_{side}"
        duct.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
        parts.append(duct)

    return bd.Compound(children=parts, label="megablock_bus_connectors")


@model
def megablock():
    """Complete 4-unit (20 MWh AC) Tesla Megablock site assembly."""
    unit = megapack3_static_unit()
    xfmr = mv_transformer_skid().shape
    bus = _build_megablock_bus_connectors()

    # Half-spacing in Y so back-to-back units sit with exact BACK_TO_BACK_GAP (160 mm) between rear walls
    yc = spec.HALF_D + spec.BACK_TO_BACK_GAP / 2.0   # 825 + 80 = 905.0 mm
    xc = spec.PAIR_CENTER_X                          # 5850.0 mm

    u_lf = bd.Pos(-xc, -yc, 0.0) * unit
    u_lf.label = "megapack3_left_front"

    u_lr = bd.Pos(-xc, yc, 0.0) * bd.Rot(0, 0, 180) * unit
    u_lr.label = "megapack3_left_rear"

    u_rf = bd.Pos(xc, -yc, 0.0) * unit
    u_rf.label = "megapack3_right_front"

    u_rr = bd.Pos(xc, yc, 0.0) * bd.Rot(0, 0, 180) * unit
    u_rr.label = "megapack3_right_rear"

    assembly = bd.Compound(
        children=[u_lf, u_lr, xfmr, bus, u_rf, u_rr],
        label="tesla_megablock_20mwh",
    )

    bb = assembly.bounding_box()
    assert 20100.0 <= bb.size.X <= 20500.0, f"Unexpected Megablock length X: {bb.size.X}"
    assert 3400.0 <= bb.size.Y <= 3600.0, f"Unexpected Megablock depth Y: {bb.size.Y}"
    assert 2800.0 <= bb.size.Z <= 2860.0, f"Unexpected Megablock height Z: {bb.size.Z}"
    return assembly


if __name__ == "__main__":
    megablock()
