"""Internal ED-XRF spectrometer core: X-ray tube, SDD detector, collimator, optical bench, and PCBs.

Packages every functional spectrometer subsystem inside the hollow barrel cavity with
authentic close-coupled ED-XRF geometry aiming directly at SAMPLE_SPOT:
  - Dense tungsten small-spot beam collimator (3 mm primary aperture)
  - Miniature 50 kV / 2.5 W Rhodium-anode X-ray tube (Be exit window, tungsten shield,
    copper anode thermal collar, alumina ceramic HV body)
  - Epoxy-potted Cockcroft-Walton 50 kV high-voltage power supply module
  - High-resolution Peltier-cooled Silicon Drift Detector (SDD) with gold-plated hermetic
    snout, graphene/Be entrance window, TO-8 TEC housing, preamplifier, and copper heat strap
  - Filter-wheel drive stepper motor + brass drive pinion alongside the X-ray tube
  - CNC-machined 6061-T6 aluminum optical bench bridging the tube/SDD thermally to the
    left and right passive external heatsinks
  - Dual-board Digital Pulse Processor (FPGA DPP) & Industrial Android compute PCB stack
  - Internal grip battery power receptacle block
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    BATTERY_STEM_LENGTH,
    COLOR_CERAMIC,
    COLOR_COPPER,
    COLOR_GOLD_PIN,
    COLOR_HV_EPOXY,
    COLOR_OPTICAL_BENCH,
    COLOR_STAINLESS,
    COLOR_TUNGSTEN,
    DISPLAY_NORMAL,
    DISPLAY_UP,
    FILTER_WHEEL_D,
    FILTER_WHEEL_OFFSET_V,
    GRIP_FWD,
    GRIP_UP,
    SDD_ANGLE_DEG,
    TUBE_ANGLE_DEG,
    display_point,
    grip_point,
    nose_ray_dir,
    nose_ray_point,
)


def _ray_plane(angle_deg: float, dist: float, v: float = 0.0) -> bd.Plane:
    """Plane perpendicular to an optical ray at distance `dist` from SAMPLE_SPOT.

    Local +Z points inward along the optical ray (+dist).
    """
    return bd.Plane(
        origin=nose_ray_point(angle_deg, dist, v=v),
        x_dir=(0.0, 1.0, 0.0),
        z_dir=nose_ray_dir(angle_deg),
    )


def _disp_plane(n: float, s: float = 0.0) -> bd.Plane:
    return bd.Plane(origin=display_point(s, 0.0, n), x_dir=DISPLAY_UP, z_dir=DISPLAY_NORMAL)


def build_internals() -> bd.Compound:
    """Build the complete internal ED-XRF analytical and electronic core."""
    # ------------------------------------------------------------------
    # 1. Dense Tungsten Small-Spot Primary Beam Collimator (d = 12.5..20.5)
    # ------------------------------------------------------------------
    tungsten_mat = metals.custom_metal("Tungsten_W", density=19250.0)
    tungsten_mat.pbr = tungsten_mat.pbr.override(roughness=0.35)

    col_outer = bd.extrude(_ray_plane(TUBE_ANGLE_DEG, 12.5) * bd.Circle(4.2), 8.0)
    col_bore = bd.extrude(_ray_plane(TUBE_ANGLE_DEG, 12.0) * bd.Circle(1.5), 9.0)
    collimator = col_outer - col_bore
    collimator.label = "tungsten_collimator"
    collimator.material = tungsten_mat
    collimator.color = COLOR_TUNGSTEN

    # ------------------------------------------------------------------
    # 2. Miniature 50 kV / 2.5 W Rh-Anode X-Ray Tube (d = 26.5..74.5)
    # ------------------------------------------------------------------
    # Front beryllium exit window & brass flange (d = 26.5..29.5)
    be_cap = bd.extrude(_ray_plane(TUBE_ANGLE_DEG, 26.5) * bd.Circle(6.2), 3.0)
    be_cap.label = "xray_tube_be_window_cap"
    be_cap.material = metals.brass()
    be_cap.color = COLOR_GOLD_PIN

    # Dense tungsten radiation shield sleeve (d = 29.5..46.0)
    tube_shield = bd.extrude(_ray_plane(TUBE_ANGLE_DEG, 29.5) * bd.Circle(9.2), 16.5)
    tube_shield.label = "xray_tube_tungsten_shield"
    tube_shield.material = tungsten_mat
    tube_shield.color = COLOR_TUNGSTEN

    # Copper anode cooling collar (d = 46.0..58.0)
    tube_anode = bd.extrude(_ray_plane(TUBE_ANGLE_DEG, 46.0) * bd.Circle(9.0), 12.0)
    tube_anode.label = "xray_tube_copper_anode"
    tube_anode.material = metals.copper()
    tube_anode.color = COLOR_COPPER

    # Alumina ceramic high-voltage insulator barrel (d = 58.0..74.0)
    tube_ceramic = bd.extrude(_ray_plane(TUBE_ANGLE_DEG, 58.0) * bd.Circle(8.4), 16.0)
    tube_ceramic.label = "xray_tube_ceramic_body"
    tube_ceramic.material = materials.ceramic("white")
    tube_ceramic.color = COLOR_CERAMIC

    xray_tube_group = bd.Compound(
        children=[be_cap, tube_shield, tube_anode, tube_ceramic],
        label="xray_tube_50kv",
    )

    # ------------------------------------------------------------------
    # 3. Potted 50 kV Cockcroft-Walton High-Voltage Power Supply Block
    #    Positioned behind X-ray tube (X = 22..64, Y = -18..+18, Z = 172..198)
    # ------------------------------------------------------------------
    hv_block = bd.Pos(43.0, 0.0, 185.0) * bd.Box(42.0, 36.0, 26.0)
    hv_block = hv_block.fillet(2.5, hv_block.edges())
    hv_block.label = "hv_power_supply_50kv"
    hv_block.material = plastics.abs_()
    hv_block.material.pbr = hv_block.material.pbr.override(roughness=0.55)
    hv_block.color = COLOR_HV_EPOXY

    # ------------------------------------------------------------------
    # 4. Filter-Wheel Stepper Motor & Brass Pinion (tangent to R=9.5 wheel rim!)
    #    Wheel center is at (v=-7.5, local_y=0). Pinion sits at (v=-14.2, local_y=-9.5):
    #    center-to-center = 11.62 mm vs R_wheel (9.5) + R_pinion (2.0) = 11.50 mm!
    #    Strictly inside the tapered right nose wall and clear of both tube & SDD.
    # ------------------------------------------------------------------
    stepper_pl = _ray_plane(TUBE_ANGLE_DEG, 26.5, v=0.0) * bd.Pos(-14.2, -9.5)
    stepper_body = bd.extrude(stepper_pl * bd.Circle(4.2), 16.0)
    stepper_body.label = "filter_wheel_stepper"
    stepper_body.material = metals.mild_steel()
    stepper_body.color = "#4B525C"

    pinion_pl = _ray_plane(TUBE_ANGLE_DEG, FILTER_WHEEL_D - 1.1, v=0.0) * bd.Pos(-14.2, -9.5)
    stepper_pinion = bd.extrude(pinion_pl * bd.Circle(2.0), 4.5)
    stepper_pinion.label = "filter_wheel_pinion"
    stepper_pinion.material = metals.brass()
    stepper_pinion.color = COLOR_GOLD_PIN

    # Filter wheel stationary bearing stub shaft in front of wheel (d = 15.0..21.8, v = -7.5)
    wheel_post = bd.extrude(
        _ray_plane(TUBE_ANGLE_DEG, 15.0, v=FILTER_WHEEL_OFFSET_V) * bd.Circle(1.8),
        6.8,
    )
    wheel_post.label = "filter_wheel_axle_post"
    wheel_post.material = metals.stainless()
    wheel_post.color = COLOR_STAINLESS

    # ------------------------------------------------------------------
    # 5. High-Resolution Peltier-Cooled Silicon Drift Detector (SDD)
    #    Along SDD_ANGLE_DEG = +21 deg (aimed directly at SAMPLE_SPOT)
    # ------------------------------------------------------------------
    # Ultra-thin graphene/Be detector entrance window disc (d = 12.2..12.6)
    sdd_window = bd.extrude(_ray_plane(SDD_ANGLE_DEG, 12.2) * bd.Circle(3.4), 0.4)
    sdd_window.label = "sdd_graphene_window"
    sdd_window.material = plastics.abs_()
    sdd_window.color = "#111827"

    # Gold-plated hermetic Kovar detector snout (d = 12.6..24.5, R = 4.4)
    sdd_snout = bd.extrude(_ray_plane(SDD_ANGLE_DEG, 12.6) * bd.Circle(4.4), 11.9)
    sdd_snout.label = "sdd_detector_snout"
    sdd_snout.material = materials.enig()
    sdd_snout.color = COLOR_GOLD_PIN

    # Multi-stage Peltier-cooled TO-8 detector canister (d = 24.5..48.5, R = 8.4)
    sdd_canister = bd.extrude(_ray_plane(SDD_ANGLE_DEG, 24.5) * bd.Circle(8.4), 24.0)
    sdd_canister.label = "sdd_peltier_canister"
    sdd_canister.material = metals.stainless()
    sdd_canister.color = COLOR_STAINLESS

    # Low-noise SDD preamplifier aluminum shield box behind SDD canister
    # Center at X = 74, Z = 224 (well below barrel inner ceiling Z ~ 248 and above HV block Z <= 198!)
    sdd_preamp = bd.Pos(74.0, 0.0, 224.0) * bd.Box(32.0, 28.0, 18.0)
    sdd_preamp = sdd_preamp.fillet(1.5, sdd_preamp.edges())
    sdd_preamp.label = "sdd_preamp_module"
    sdd_preamp.material = materials.bead_blasted(substrate=metals.aluminum())
    sdd_preamp.color = "#A3ABB5"

    # Copper thermal bridge strap linking SDD Peltier hot-side to left/right optical bench rails
    copper_strap = bd.Pos(74.0, 0.0, 211.5) * bd.Box(24.0, 44.0, 5.5)
    copper_strap.label = "sdd_copper_thermal_bridge"
    copper_strap.material = metals.copper()
    copper_strap.color = COLOR_COPPER

    sdd_group = bd.Compound(
        children=[sdd_window, sdd_snout, sdd_canister, sdd_preamp, copper_strap],
        label="sdd_detector_module",
    )

    # ------------------------------------------------------------------
    # 6. CNC-Machined 6061-T6 Aluminum Optical Bench & Side Thermal Rails
    #    Couples internal heat sources straight to external heatsinks at |Y| = 27.6 mm
    # ------------------------------------------------------------------
    rail_left = bd.Pos(54.0, 24.8, 208.0) * bd.Box(50.0, 5.2, 34.0)
    rail_right = bd.Pos(54.0, -24.8, 208.0) * bd.Box(50.0, 5.2, 34.0)

    # Cross-tie bridge beneath copper thermal strap & above HV power supply (Z = 200..207)
    # Stays cleanly between HV block (Z <= 198) and copper strap (Z >= 208.75)
    bench_bridge = bd.Pos(44.0, 0.0, 203.5) * bd.Box(32.0, 44.4, 7.0)
    optical_bench = rail_left + rail_right + bench_bridge

    # Keep clear of X-ray tube, SDD, stepper, and HV block
    tube_keepout = bd.extrude(_ray_plane(TUBE_ANGLE_DEG, 24.0) * bd.Circle(10.5), 54.0)
    sdd_keepout = bd.extrude(_ray_plane(SDD_ANGLE_DEG, 22.0) * bd.Circle(9.8), 32.0)
    stepper_keepout = bd.extrude(
        _ray_plane(TUBE_ANGLE_DEG, 25.0, v=0.0) * bd.Pos(-14.2, -9.5) * bd.Circle(5.2), 20.0
    )
    optical_bench = optical_bench - [tube_keepout, sdd_keepout, stepper_keepout]
    optical_bench.label = "optical_bench_alu"
    optical_bench.material = materials.bead_blasted(substrate=metals.aluminum())
    optical_bench.color = COLOR_OPTICAL_BENCH

    # ------------------------------------------------------------------
    # 7. Dual-Board Digital Pulse Processor (DPP FPGA) & Android Compute Stack
    # ------------------------------------------------------------------
    # Vertical DPP FPGA board behind HV block & optical bench (X = 10..12, Z = 172..242)
    dpp_pcb = bd.Pos(11.0, 0.0, 206.0) * bd.Box(2.0, 48.0, 66.0)
    dpp_pcb.label = "dpp_fpga_pcb"
    dpp_pcb.material = materials.soldermask_green()

    # Main FPGA IC package & RF shielding can on forward face of DPP PCB (X = 12..15.5)
    fpga_ic = bd.Pos(13.5, 8.0, 218.0) * bd.Box(2.8, 16.0, 16.0)
    fpga_ic.label = "dpp_fpga_ic"
    fpga_ic.material = materials.mold_compound()

    rf_shield = bd.Pos(13.8, -11.0, 194.0) * bd.Box(3.4, 18.0, 24.0)
    rf_shield.label = "dpp_adc_rf_shield"
    rf_shield.material = metals.stainless()
    rf_shield.color = "#C4CBD4"

    # Inclined Industrial Android SoC / Wi-Fi / BT / GPS Compute PCB behind display LCD
    # Sits cleanly at n = -14.5..-12.7 mm (well behind LCD carrier at n = -8.5 mm!)
    android_pcb = bd.extrude(
        _disp_plane(-14.5, s=66.0) * bd.RectangleRounded(76.0, 48.0, 3.0),
        1.8,
    )
    android_pcb.label = "android_compute_pcb"
    android_pcb.material = materials.soldermask_matte_black()

    soc_ic = bd.extrude(
        _disp_plane(-17.0, s=74.0) * bd.Pos(0.0, 6.0) * bd.Rectangle(14.0, 14.0),
        2.4,
    )
    soc_ic.label = "android_soc_ic"
    soc_ic.material = materials.mold_compound()

    wifi_can = bd.extrude(
        _disp_plane(-17.4, s=46.0) * bd.Pos(0.0, -8.0) * bd.Rectangle(16.0, 14.0),
        2.8,
    )
    wifi_can.label = "wifi_gps_rf_shield"
    wifi_can.material = metals.stainless()
    wifi_can.color = "#B8C0CA"

    pcb_stack = bd.Compound(
        children=[dpp_pcb, fpga_ic, rf_shield, android_pcb, soc_ic, wifi_can],
        label="electronics_pcb_stack",
    )

    # ------------------------------------------------------------------
    # 8. Internal Battery Power Receptacle Header (at top of grip battery well)
    #    Fits cleanly inside 22 x 18 mm wire_channel & above battery pins (s <= 72.4)
    # ------------------------------------------------------------------
    rcp_plane = bd.Plane(
        origin=grip_point(BATTERY_STEM_LENGTH + 4.8),
        x_dir=GRIP_FWD,
        z_dir=GRIP_UP,
    )
    batt_receptacle = bd.extrude(rcp_plane * bd.RectangleRounded(14.0, 16.5, 2.0), 4.0)
    batt_receptacle.label = "battery_receptacle_header"
    batt_receptacle.material = materials.connector_housing("black")

    return bd.Compound(
        children=[
            collimator,
            xray_tube_group,
            hv_block,
            stepper_body,
            stepper_pinion,
            wheel_post,
            sdd_group,
            optical_bench,
            pcb_stack,
            batt_receptacle,
        ],
        label="internals_core",
    )


@model
def internals():
    """Internal ED-XRF spectrometer core (tube, SDD, collimator, optical bench, PCBs)."""
    return build_internals()


if __name__ == "__main__":
    internals()
