"""Curved laminated smoked front visor glass, optical inner mask, and 6-camera sensor array."""

import math
import build123d as bd
from bd_materials import glass, plastics
from cad import model
from cad.build123d import materials

import dims
import lib_shapes


def _make_smoked_glass_material():
    """Smoked optical glass: transmission=1 with mid-slate tint so both snapshot & PBR render cleanly."""
    mat = glass.borosilicate()
    mat.pbr = mat.pbr.override(
        transmission=1.0,
        roughness=0.04,
        ior=1.52,
        clearcoat=1.0,
        clearcoat_roughness=0.02,
    )
    return mat


def _make_clear_lens_material():
    """Anti-reflective clear optical glass for camera lenses."""
    mat = glass.borosilicate()
    mat.pbr = mat.pbr.override(
        transmission=1.0,
        roughness=0.02,
        ior=1.54,
    )
    return mat


def _camera_pod(
    label: str,
    x: float,
    z: float,
    barrel_r: float,
    barrel_len: float,
    angle_out_deg: float = 0.0,
    angle_down_deg: float = 0.0,
) -> bd.Compound:
    """Build a multi-piece camera module (anodized barrel + metallic ring + dark sensor + curved lens).

    Placed cleanly behind the front visor glass, seated through the inner optical mask.
    """
    # Compute position on inner bezel outer surface, recessed 0.4 mm behind bezel front so it never touches glass
    y_bezel = dims.visor_front_y(x, z, radius=dims.R_BEZEL_OUTER) + 0.4

    # Outward pointing vector (generally toward -Y, rotated slightly out/down)
    sx = 1.0 if x >= 0 else -1.0
    ang_h = math.radians(angle_out_deg * sx)
    ang_v = math.radians(angle_down_deg)
    # Local +Z of camera points forward along optical viewing axis
    dx = math.sin(ang_h) * math.cos(ang_v)
    dy = -math.cos(ang_h) * math.cos(ang_v)
    dz = -math.sin(ang_v)

    plane = lib_shapes.orientation_from_z_axis((dx, dy, dz))
    loc = bd.Location(bd.Vector(x, y_bezel, z)) * plane.location

    # Outer stepped anodized barrel (extends rearward into -Z local = inside headset)
    barrel_outer = bd.Cylinder(
        barrel_r,
        barrel_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    # Hollow front lens pocket
    lens_r = barrel_r - 1.3
    pocket = bd.Cylinder(
        lens_r + 0.15,
        2.6,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    barrel = barrel_outer - pocket
    barrel = loc * barrel
    barrel.label = f"{label}_barrel"
    barrel.material = materials.anodized_black()
    barrel.color = dims.COL_BEZEL_BLACK

    # Precision machined metallic trim ring seated cleanly around outer barrel with 0.05 mm clearance
    ring_outer = bd.Cylinder(
        barrel_r + 0.45,
        1.1,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    ring_inner = bd.Cylinder(
        barrel_r + 0.05,
        1.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    trim_ring = loc * bd.Pos(0, 0, -0.05) * (ring_outer - ring_inner)
    trim_ring.label = f"{label}_ring"
    trim_ring.material = materials.anodized("silver")
    trim_ring.color = dims.COL_TITANIUM_DARK

    # Dark optical aperture / CMOS sensor backing disc (with 0.5 mm air gap behind glass lens!)
    sensor_disc = loc * bd.Pos(0, 0, -2.55) * bd.Cylinder(
        lens_r - 0.1,
        0.5,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    sensor_disc.label = f"{label}_sensor"
    sensor_disc.material = materials.anodized_black()
    sensor_disc.color = "#0d1016"

    # Convex sapphire front camera lens sitting cleanly inside the front pocket
    # Sphere cap intersected with cylinder for crisp curved lens surface
    lens_base = bd.Cylinder(
        lens_r - 0.1,
        1.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    lens_dome = bd.Pos(0, 0, -lens_r * 1.4) * bd.Sphere(lens_r * 1.65)
    lens = lens_base & lens_dome
    if not lens.solids():
        lens = lens_base
    lens = loc * bd.Pos(0, 0, -0.25) * lens
    lens.label = f"{label}_lens"
    lens.material = _make_clear_lens_material()
    lens.color = dims.COL_OPTICAL_GLASS

    return bd.Compound(children=[barrel, trim_ring, sensor_disc, lens], label=label)


def _tof_depth_module() -> bd.Compound:
    """Central ToF LiDAR depth sensor + IR flood illuminator above the nose bridge."""
    x, z = 0.0, 20.0
    y_bezel = dims.visor_front_y(x, z, radius=dims.R_BEZEL_OUTER) + 0.5
    loc = bd.Location(bd.Vector(x, y_bezel, z)) * lib_shapes.orientation_from_z_axis((0.0, -1.0, 0.08)).location

    # Sleek pill housing behind optical mask
    housing = bd.Box(20.0, 7.0, 6.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    housing = housing.fillet(2.6, housing.edges().filter_by(bd.Axis.Z))
    # Two window cutouts (left emitter, right receiver)
    cut_l = bd.Pos(-4.8, 0, 0) * bd.Cylinder(2.1, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    cut_r = bd.Pos(4.8, 0, 0) * bd.Box(4.2, 4.2, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    housing = loc * (housing - [cut_l, cut_r])
    housing.label = "tof_housing"
    housing.material = materials.anodized_black()
    housing.color = dims.COL_BEZEL_BLACK

    # Receiver glass lens + IR emitter window
    rx_lens = loc * bd.Pos(-4.8, 0, -0.3) * bd.Cylinder(1.9, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    rx_lens.label = "tof_receiver_lens"
    rx_lens.material = _make_clear_lens_material()
    rx_lens.color = dims.COL_OPTICAL_GLASS

    tx_win = loc * bd.Pos(4.8, 0, -0.3) * bd.Box(3.8, 3.8, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    tx_win.label = "tof_ir_emitter"
    tx_win.material = _make_clear_lens_material()
    tx_win.color = "#4b1f32"

    return bd.Compound(children=[housing, rx_lens, tx_win], label="tof_depth_sensor")


def _sensor_cutout_tools() -> list[bd.Solid]:
    """Generate cylindrical clearance tools to punch camera & ToF apertures through the inner optical mask."""
    tools = []
    # Camera aperture locations matching _build_sensors() (+0.75 mm radial clearance past barrel & trim ring)
    cam_specs = [
        (33.0, -11.0, 6.55, 8.0, 5.0),
        (-33.0, -11.0, 6.55, 8.0, 5.0),
        (63.0, 16.0, 5.15, 28.0, -6.0),
        (-63.0, 16.0, 5.15, 28.0, -6.0),
        (56.0, -20.0, 5.15, 24.0, 14.0),
        (-56.0, -20.0, 5.15, 24.0, 14.0),
    ]
    for (x, z, r_cut, ang_out, ang_down) in cam_specs:
        y_b = dims.visor_front_y(x, z, radius=dims.R_BEZEL_OUTER)
        sx = 1.0 if x >= 0 else -1.0
        ah = math.radians(ang_out * sx)
        av = math.radians(ang_down)
        dx = math.sin(ah) * math.cos(av)
        dy = -math.cos(ah) * math.cos(av)
        dz = -math.sin(av)
        loc = bd.Location(bd.Vector(x, y_b, z)) * lib_shapes.orientation_from_z_axis((dx, dy, dz)).location
        tools.append(loc * bd.Cylinder(r_cut, 16.0))

    # Central ToF cutout
    y_tof = dims.visor_front_y(0.0, 20.0, radius=dims.R_BEZEL_OUTER)
    tof_loc = bd.Location(bd.Vector(0.0, y_tof, 20.0)) * lib_shapes.orientation_from_z_axis((0.0, -1.0, 0.08)).location
    tof_cut = bd.Box(20.6, 7.6, 16.0)
    tof_cut = tof_cut.fillet(2.8, tof_cut.edges().filter_by(bd.Axis.Z))
    tools.append(tof_loc * tof_cut)
    return tools


@model
def front_glass_assembly():
    """Curved laminated smoked front visor glass, gasket, inner optical mask, and sensor array."""
    # 1. Double-curved laminated smoked borosilicate front visor glass
    glass_dome = lib_shapes.toroidal_dome_shell(dims.R_GLASS_OUTER, dims.R_GLASS_INNER)
    glass_prism = lib_shapes.silhouette_prism(inset=3.45, y_start=-58.0, y_end=0.0)
    visor_glass = glass_dome & glass_prism
    assert visor_glass.solids(), "Front visor glass intersection produced empty shape"
    visor_glass = visor_glass.solids()[0]
    visor_glass.label = "front_visor_glass"
    visor_glass.material = _make_smoked_glass_material()
    visor_glass.color = dims.COL_GLASS_TINT

    # 2. Elastomer perimeter gasket sealing the 0.35 mm perimeter seam between glass and titanium bezel
    gasket_dome = lib_shapes.toroidal_dome_shell(dims.R_GLASS_OUTER - 0.35, dims.R_GLASS_INNER + 0.15)
    gasket_outer = lib_shapes.silhouette_prism(inset=3.12, y_start=-58.0, y_end=0.0)
    gasket_inner = lib_shapes.silhouette_prism(inset=3.43, y_start=-59.0, y_end=1.0)
    gasket = (gasket_dome & gasket_outer) - gasket_inner
    assert gasket.solids(), "Visor gasket produced empty shape"
    gasket.label = "visor_glass_gasket"
    gasket.material = plastics.tpu()
    gasket.color = dims.COL_VENT_DARK

    # 3. Inner optical dark sensor bezel (0.8 mm air gap behind front glass; inset 6.0 clears cavity loft)
    bezel_dome = lib_shapes.toroidal_dome_shell(dims.R_BEZEL_OUTER, dims.R_BEZEL_INNER)
    bezel_prism = lib_shapes.silhouette_prism(inset=6.0, y_start=-58.0, y_end=2.0)
    inner_bezel = (bezel_dome & bezel_prism) - _sensor_cutout_tools()
    assert inner_bezel.solids(), "Inner optical bezel produced empty shape"
    inner_bezel.label = "inner_optical_bezel"
    inner_bezel.material = materials.anodized_black()
    inner_bezel.color = dims.COL_BEZEL_BLACK

    # 4. Subtle brow LED status light bar seated cleanly along the upper inner optical mask
    led_dome = lib_shapes.toroidal_dome_shell(dims.R_BEZEL_OUTER + 0.35, dims.R_BEZEL_OUTER + 0.05)
    led_bar_prism = bd.Pos(0.0, -35.0, 30.2) * bd.Box(44.0, 30.0, 1.8)
    led_bar = led_dome & led_bar_prism
    assert led_bar.solids(), "Brow status LED bar produced empty shape"
    led_bar.label = "brow_status_led"
    led_bar.material = materials.led_lens("cyan", diffused=True)
    led_bar.color = dims.COL_LED_ACCENT

    # 5. 6-camera spatial tracking & RGB passthrough array + central ToF depth module
    cam_pt_l = _camera_pod("cam_passthrough_left", 33.0, -11.0, barrel_r=5.8, barrel_len=8.5, angle_out_deg=8.0, angle_down_deg=5.0)
    cam_pt_r = _camera_pod("cam_passthrough_right", -33.0, -11.0, barrel_r=5.8, barrel_len=8.5, angle_out_deg=8.0, angle_down_deg=5.0)

    cam_ul = _camera_pod("cam_slam_upper_left", 63.0, 16.0, barrel_r=4.4, barrel_len=7.0, angle_out_deg=28.0, angle_down_deg=-6.0)
    cam_ur = _camera_pod("cam_slam_upper_right", -63.0, 16.0, barrel_r=4.4, barrel_len=7.0, angle_out_deg=28.0, angle_down_deg=-6.0)

    cam_ll = _camera_pod("cam_slam_lower_left", 56.0, -20.0, barrel_r=4.4, barrel_len=7.0, angle_out_deg=24.0, angle_down_deg=14.0)
    cam_lr = _camera_pod("cam_slam_lower_right", -56.0, -20.0, barrel_r=4.4, barrel_len=7.0, angle_out_deg=24.0, angle_down_deg=14.0)

    tof = _tof_depth_module()

    sensors = bd.Compound(
        children=[cam_pt_l, cam_pt_r, cam_ul, cam_ur, cam_ll, cam_lr, tof],
        label="tracking_sensor_array",
    )

    return bd.Compound(
        children=[visor_glass, gasket, inner_bezel, led_bar, sensors],
        label="front_visor_optics",
    )


if __name__ == "__main__":
    front_glass_assembly()
