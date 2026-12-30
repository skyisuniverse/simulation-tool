"""Single-Tile Starship TPS Pin-Attachment Mechanism & Full 6-Layer Thermal Stackup Coupon.

Shows one full-scale hexagonal tile (240 mm flat-to-flat x 33 mm) mated to a curved 9 m
Starship hull coupon with:
- 4 mm 304L stainless steel skin + internal stringer & ring-frame segment
- 2 mm Flight 5+ secondary silicon-based ablative layer (with stud cutouts)
- 5 mm alumina-silica ceramic fiber thermal blanket (with stud/collar cutouts)
- 3 capacitor-discharge welded locking studs + sintered alumina thermal collars
- Articulated LinearJoint ("tile_install") sliding the tile cleanly onto its 3 locking pins
  with named mechanism states ("installed", "engagement", "service_removed") and an
  "install_cycle" configuration sequence.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

import spec
from fastener import stud_cluster
from tile import tile_assembly


def _make_cyl_sector(r_in: float, r_out: float, theta_min: float, theta_max: float, z_min: float, z_max: float):
    """Exact analytic cylindrical shell sector centered on Starship's axis (-HULL_OUTER_R, 0)."""
    return spec.make_cyl_sector(bd, r_in, r_out, theta_min, theta_max, z_min, z_max)


def _make_pin_hole_cutters(theta: float, z_center: float, pins):
    """Cylindrical clearance hole tools coaxial with every stud in a tile's cluster."""
    tile_base_loc = spec.tile_frame_location(bd, spec.HULL_OUTER_R, theta, z_center)
    hole_r = spec.LAYER_STUD_HOLE_DIA / 2.0
    cutter_proto = bd.Pos(0, 0, -4.0) * bd.Cylinder(
        hole_r, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    return [tile_base_loc * bd.Pos(px, py, 0.0) * cutter_proto for px, py in pins]


def _make_coupon_internal_frame(theta_min: float, theta_max: float, z_min: float, z_max: float):
    """Short interior longitudinal hat-stringer + circumferential ring-frame segment on hull inner face."""
    # Circumferential ring frame at Z = 0, radial depth 36 mm inward from HULL_INNER_R
    web_t = 3.0
    flange_w = 18.0
    r_inner_face = spec.HULL_INNER_R
    r_web_in = r_inner_face - 34.0
    r_flange_in = r_web_in - web_t

    ring_web = _make_cyl_sector(r_web_in, r_inner_face, theta_min, theta_max, -web_t / 2.0, web_t / 2.0)
    ring_cap = _make_cyl_sector(r_flange_in, r_web_in, theta_min, theta_max, -flange_w / 2.0, flange_w / 2.0)
    ring = (ring_web + ring_cap).solid()

    # Longitudinal T-stringer at theta = 0 (vertical along Z), notched through the ring frame cleanly
    str_t = 3.0
    str_dtheta = str_t / r_inner_face
    cap_dtheta = 16.0 / r_inner_face
    r_str_web = r_inner_face - 22.0
    r_str_cap = r_str_web - str_t

    # Split stringer above & below ring frame with 1.0 mm mousehole clearance on ring frame
    notch_dtheta = 20.0 / r_inner_face
    notch_cut = _make_cyl_sector(r_str_cap - 2.0, r_inner_face + 1.0, -notch_dtheta / 2.0, notch_dtheta / 2.0, -20.0, 20.0)
    ring = (ring - notch_cut).solid()
    ring.label = "coupon_ring_frame"
    ring.material = spec.mat_stainless_304l()

    s_web = _make_cyl_sector(r_str_web, r_inner_face, -str_dtheta / 2.0, str_dtheta / 2.0, z_min, z_max)
    s_cap = _make_cyl_sector(r_str_cap, r_str_web, -cap_dtheta / 2.0, cap_dtheta / 2.0, z_min, z_max)
    stringer = (s_web + s_cap).solid()
    stringer.label = "coupon_stringer"
    stringer.material = spec.mat_stainless_304l()

    return [ring, stringer]


@model
def tile_pin_mechanism():
    """Full-scale 1-tile Starship TPS attachment mechanism and 6-layer curved thermal stackup."""
    half_arc = 165.0 / spec.HULL_OUTER_R  # ~330 mm curved coupon width
    z_half = 160.0  # 320 mm tall

    # 1. Curved 304L stainless steel hull skin (R = 4496..4500 mm)
    hull_skin = _make_cyl_sector(
        spec.HULL_INNER_R, spec.HULL_OUTER_R, -half_arc, half_arc, -z_half, z_half
    )
    hull_skin.label = "hull_skin_304l"
    hull_skin.material = spec.mat_stainless_304l()

    # 2. Internal structural stiffeners (ring frame + notched longitudinal stringer)
    internal_frames = _make_coupon_internal_frame(-half_arc, half_arc, -z_half, z_half)

    # 3. Secondary silicon-based ablative layer (R = 4500..4502 mm) with stud cutouts
    hole_tools = _make_pin_hole_cutters(0.0, 0.0, spec.FULL_TILE_PINS)
    ablative = _make_cyl_sector(
        spec.HULL_OUTER_R, spec.ABLATIVE_OUTER_R, -half_arc, half_arc, -z_half, z_half
    )
    ablative = (ablative - hole_tools).solid()
    ablative.label = "ablative_layer"
    ablative.material = spec.mat_ablative_layer()

    # 4. Alumina-silica ceramic fiber thermal blanket (R = 4502..4507 mm) with stud/collar cutouts
    blanket = _make_cyl_sector(
        spec.ABLATIVE_OUTER_R, spec.BLANKET_OUTER_R, -half_arc, half_arc, -z_half, z_half
    )
    blanket = (blanket - hole_tools).solid()
    blanket.label = "thermal_blanket"
    blanket.material = spec.mat_ceramic_felt()

    # 5. 3-pin welded mounting stud cluster seated at (R = 4500, theta = 0, z = 0)
    hull_loc = spec.tile_frame_location(bd, spec.HULL_OUTER_R, 0.0, 0.0)
    pins = hull_loc * stud_cluster().shape
    pins.label = "stud_cluster"

    # 6. Complete hexagonal TPS tile assembly on a radial LinearJoint (tile_install)
    tile_origin_x = spec.TILE_BACK_R - spec.HULL_OUTER_R  # +9.0 mm
    tile_loc = spec.tile_frame_location(bd, spec.TILE_BACK_R, 0.0, 0.0)
    tile_sub = tile_loc * tile_assembly().shape
    tile_sub.label = "tps_tile"

    # LinearJoint along windward +X normal; RigidJoint at slide position with identity orientation
    slide_axis = bd.Axis((tile_origin_x, 0.0, 0.0), (1.0, 0.0, 0.0))
    install_joint = bd.LinearJoint(
        "tile_install", hull_skin, axis=slide_axis, linear_range=(0.0, 140.0)
    )
    bd.RigidJoint("tile_install", tile_sub, bd.Location((tile_origin_x, 0.0, 0.0)))
    install_joint.connect_to(tile_sub.joints["tile_install"], position=0.0)

    assembly = bd.Compound(
        children=[hull_skin, *internal_frames, ablative, blanket, pins, tile_sub],
        label="tile_pin_mechanism",
    )

    # Named mechanism states & installation sequence
    mechanism_state(assembly, "installed", tile_install=0.0)
    mechanism_state(assembly, "engagement", tile_install=15.0)
    mechanism_state(assembly, "service_removed", tile_install=110.0)
    return configuration_sequence(
        assembly,
        "install_cycle",
        [(0.0, "service_removed"), (1.8, "engagement"), (3.0, "installed"), (4.5, "installed"), (6.5, "service_removed")],
    )


if __name__ == "__main__":
    tile_pin_mechanism()
