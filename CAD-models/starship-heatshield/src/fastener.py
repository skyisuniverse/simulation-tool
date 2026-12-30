"""Hull-side mechanical attachment hardware for the SpaceX Starship Heatshield.

Parts:
- mounting_stud: Capacitor-discharge welded Inconel/316L stud with dual retention grooves
  and bulleted lead-in tip.
- thermal_collar: Sintered alumina ceramic stand-off and blanket isolation bushing.
- stud_cluster: 3-pin equilateral mounting cluster seated tangentially onto the curved
  9 m Starship hull (and 2-pin half_stud_cluster for leeward boundary half-tiles).
"""

import build123d as bd
from cad import model

import spec


def _make_stud_solid():
    """Revolved profile of the capacitor-discharge welded locking stud (Z = 0..STUD_HEIGHT)."""
    r_flange = spec.STUD_FLANGE_DIA / 2.0  # 7.0
    h_flange = spec.STUD_FLANGE_H  # 1.6
    r_shank = spec.STUD_SHANK_DIA / 2.0  # 3.0
    r_groove = spec.STUD_GROOVE_DIA / 2.0  # 2.2
    z_lock0 = spec.STUD_LOCK_Z0  # 18.5
    z_lock1 = spec.STUD_LOCK_Z1  # 21.8
    h_total = spec.STUD_HEIGHT  # 26.5

    pts = [
        (0.0, 0.0),
        (r_flange, 0.0),
        (r_flange, h_flange - 0.35),
        (r_flange - 0.35, h_flange),
        (r_shank + 0.6, h_flange),
        (r_shank, h_flange + 0.6),  # Weld root fillet
        (r_shank, 13.0),  # Main standoff shank
        (2.45, 13.7),  # Secondary thermal-break neck
        (2.45, 15.6),
        (r_shank, 16.3),  # Lower guide land
        (r_shank, z_lock0 - 0.5),
        (r_groove, z_lock0),  # Primary locking groove entry
        (r_groove, z_lock1),  # Primary locking groove root
        (r_shank, z_lock1 + 1.0),  # 38-deg retention catch shoulder
        (r_shank, z_lock1 + 1.7),  # Head guide band
        (1.1, h_total - 0.6),  # Conical bullet lead-in nose
        (0.0, h_total),  # Rounded tip apex
    ]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(*pts, close=True)
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)

    solid = bp.part.solid()
    assert abs(solid.bounding_box().size.Z - h_total) < 1e-4, solid.bounding_box().size
    solid.label = "mounting_stud"
    solid.material = spec.mat_inconel_stud()
    return solid


def _make_thermal_collar_solid():
    """Revolved sintered alumina ceramic isolation bushing sitting on the stud flange."""
    r_id = spec.COLLAR_ID / 2.0  # 3.2
    r_od = spec.COLLAR_OD / 2.0  # 7.8
    r_lip = spec.COLLAR_LIP_OD / 2.0  # 8.1
    z0 = spec.COLLAR_Z0  # 1.70
    z_step = 5.50
    z1 = spec.COLLAR_Z1  # 7.00

    pts = [
        (r_id + 0.7, z0),  # Bottom ID relief chamfer clearing the stud weld-root fillet
        (r_od - 0.3, z0),
        (r_od, z0 + 0.3),
        (r_od, z_step),
        (r_lip, z_step + 0.25),
        (r_lip, z1 - 0.3),
        (r_lip - 0.3, z1),
        (r_id + 0.3, z1),
        (r_id, z1 - 0.3),
        (r_id, z0 + 0.7),
    ]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(*pts, close=True)
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)

    solid = bp.part.solid()
    solid.label = "thermal_collar"
    solid.material = spec.mat_alumina_collar()
    return solid


@model
def mounting_stud():
    """Capacitor-discharge welded 316L/Inconel TPS mounting stud."""
    return _make_stud_solid()


@model
def thermal_collar():
    """Alumina ceramic thermal isolation collar seated around the mounting stud."""
    return _make_thermal_collar_solid()


def build_pin_cluster(pins, label="stud_cluster", curved_seat=True):
    """Compose a cluster of studs + ceramic thermal collars at local (px, py) positions.

    Local Z = 0 corresponds to the barrel outer radius at the tile center meridian (R = 4500 mm).
    When curved_seat=True, off-center pins drop by stud_seat_z_offset(px) so each circular weld
    flange seats tangentially against the convex 9 m hull skin with zero overlap.
    """
    stud_proto = mounting_stud().shape
    collar_proto = thermal_collar().shape
    children = []
    for idx, (px, py) in enumerate(pins, start=1):
        dz = spec.stud_seat_z_offset(px) if curved_seat else 0.0
        s = bd.Pos(px, py, dz) * stud_proto
        s.label = f"stud_{idx}"
        c = bd.Pos(px, py, dz) * collar_proto
        c.label = f"collar_{idx}"
        children.extend([s, c])
    return bd.Compound(children=children, label=label)


@model
def stud_cluster():
    """3-pin equilateral mounting cluster for a standard hexagonal Starship TPS tile."""
    return build_pin_cluster(spec.FULL_TILE_PINS, label="stud_cluster", curved_seat=True)


@model
def half_stud_cluster():
    """2-pin mounting cluster for a leeward-boundary half-hex Starship TPS tile."""
    return build_pin_cluster(spec.HALF_TILE_PINS, label="half_stud_cluster", curved_seat=True)


if __name__ == "__main__":
    mounting_stud()
    thermal_collar()
    stud_cluster()
    half_stud_cluster()
