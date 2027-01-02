"""Internal XR electronics & thermal core: T-shaped main PCB, dual SoCs, twin blowers, copper vapor chamber & heatsinks."""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials, paint

import dims


def _build_blower_fan(side: str) -> bd.Compound:
    """Ultra-thin centrifugal blower fan with dark scroll housing and visible curved rotor blades."""
    sx = 1.0 if side == "left" else -1.0
    # Positioned in upper outer brow pocket, strictly clear of PCB, bezel, IPD rails, and roof
    bx = sx * 39.5
    by_front = -27.2
    thick = 4.6  # Y = -27.2 to -22.6 mm (2.2 mm clear in front of front IPD rail at -21.35)
    bz = 21.5
    r_out = 9.0
    r_in = 7.4

    rot_y = bd.Rotation(-90, 0, 0)

    # Outer scroll housing ring + medial exhaust duct pointing inward toward aluminum exhaust heatsink
    outer_cyl = (
        bd.Pos(bx, by_front, bz)
        * rot_y
        * bd.Cylinder(r_out, thick, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Exhaust nozzle extending medially toward heatsink at X = ±24, Z = +28
    nozzle = bd.Pos(bx - sx * 6.5, by_front + thick / 2.0, bz + 5.0) * bd.Box(7.5, thick, 4.4)
    scroll = outer_cyl + nozzle

    # Hollow impeller chamber + front circular intake aperture
    chamber = (
        bd.Pos(bx, by_front + 0.6, bz)
        * rot_y
        * bd.Cylinder(r_in, thick - 1.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    intake = (
        bd.Pos(bx, by_front - 0.5, bz)
        * rot_y
        * bd.Cylinder(5.4, thick + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    scroll = scroll - [chamber, intake]
    scroll.label = f"blower_housing_{side}"
    scroll.material = materials.anodized_black()
    scroll.color = "#282c34"

    # Rotor hub + 14 radial impeller blades sitting inside chamber with 0.3 mm clearance
    hub = (
        bd.Pos(bx, by_front + 0.85, bz)
        * rot_y
        * bd.Cylinder(2.6, thick - 1.7, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    blades = [hub]
    n_blades = 14
    for i in range(n_blades):
        ang_deg = 360.0 * i / n_blades
        rad = math.radians(ang_deg)
        mx = bx + 4.7 * math.cos(rad)
        mz = bz + 4.7 * math.sin(rad)
        blade = (
            bd.Pos(mx, by_front + thick / 2.0, mz)
            * bd.Rotation(0, -ang_deg - 18.0, 0)
            * bd.Box(4.2, thick - 1.9, 0.55)
        )
        blades.append(blade)

    rotor = blades[0]
    for b in blades[1:]:
        rotor = rotor + b
    rotor.label = f"blower_impeller_{side}"
    rotor.material = plastics.abs_()
    rotor.color = "#545b68"

    return bd.Compound(children=[scroll, rotor], label=f"cooling_blower_{side}")


def _build_exhaust_heatsink(side: str) -> bd.Compound:
    """Finned brushed-aluminum exhaust micro-heatsink positioned directly under top brow vent slots."""
    sx = 1.0 if side == "left" else -1.0
    # X spans ±[5.0, 26.0] -> centered at ±15.5, width 21 mm; Y = -28.2 to -22.2 (depth 6 mm); Z = +28.0 to +33.0
    hx = sx * 15.5
    hy = -25.2
    hz_base = 28.0

    # Bottom baseplate
    base = bd.Pos(hx, hy, hz_base) * bd.Box(
        21.0, 6.0, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # 11 thin vertical aluminum cooling fins rising to Z = +32.8 (cleanly beneath brow roof ~35.5)
    fins = [base]
    for i in range(11):
        fx = hx - 9.5 + i * 1.9
        fin = bd.Pos(fx, hy, hz_base + 1.0) * bd.Box(
            0.55, 5.8, 3.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        fins.append(fin)

    sink = fins[0]
    for f in fins[1:]:
        sink = sink + f
    sink.label = f"exhaust_heatsink_{side}"
    sink.material = metals.aluminum()
    sink.color = "#c8cfd8"
    return sink


@model
def internal_electronics_core():
    """T-shaped XR logic PCB, dual custom SoCs, copper vapor chamber heatpipes, blowers & heatsinks."""
    parts = []

    # 1. T-shaped Main XR Compute PCB (Y = -27.2 to -25.6 mm, thickness 1.6 mm)
    # Lower horizontal wing: X in [-46, +46], Z in [-5.0, +10.5]
    # Upper central bridge: X in [-25, +25], Z in [+8.0, +22.0]
    pcb_y = -26.4
    pcb_thick = 1.6
    wing = bd.Pos(0.0, pcb_y, 2.75) * bd.Box(92.0, pcb_thick, 15.5)
    bridge = bd.Pos(0.0, pcb_y, 15.0) * bd.Box(50.0, pcb_thick, 14.0)
    pcb = (wing + bridge).fillet(2.0, (wing + bridge).edges().filter_by(bd.Axis.Y))
    pcb.label = "main_xr_pcb"
    pcb.material = materials.soldermask_matte_black()
    pcb.color = "#1b1f26"
    parts.append(pcb)

    # 2. Primary XR Compute SoC (left of center, X = -12, Z = +5.5, facing forward -Y)
    soc_main = bd.Pos(-11.5, -28.05, 5.5) * bd.Box(15.0, 1.5, 15.0)
    soc_main.label = "xr_compute_soc"
    soc_main.material = materials.mold_compound()
    soc_main.color = "#262a32"
    parts.append(soc_main)

    # Brushed nickel/aluminum EMI shield lid on main SoC
    soc_lid = bd.Pos(-11.5, -29.05, 5.5) * bd.Box(13.2, 0.45, 13.2)
    soc_lid.label = "xr_soc_emi_lid"
    soc_lid.material = metals.stainless()
    soc_lid.color = "#aeb5bf"
    parts.append(soc_lid)

    # 3. R1 Sensor Fusion Co-Processor (right of center, X = +12.5, Z = +5.5)
    soc_r1 = bd.Pos(12.5, -28.0, 5.5) * bd.Box(12.0, 1.4, 12.0)
    soc_r1.label = "r1_sensor_coprocessor"
    soc_r1.material = materials.mold_compound()
    soc_r1.color = "#262a32"
    parts.append(soc_r1)

    r1_lid = bd.Pos(12.5, -28.95, 5.5) * bd.Box(10.4, 0.45, 10.4)
    r1_lid.label = "r1_emi_lid"
    r1_lid.material = metals.stainless()
    r1_lid.color = "#aeb5bf"
    parts.append(r1_lid)

    # 4. Dual LPDDR5X RAM & PMIC packages + gold ENIG board-to-board FPC connectors on wings
    for idx, (rx, rz) in enumerate(((-30.0, 3.0), (30.0, 3.0))):
        ram = bd.Pos(rx, -27.8, rz) * bd.Box(10.5, 1.1, 8.5)
        ram.label = f"lpddr5x_ram_{idx + 1}"
        ram.material = materials.mold_compound()
        ram.color = "#20242c"
        parts.append(ram)

    for idx, (fx, fz) in enumerate(((-41.0, 3.0), (41.0, 3.0))):
        conn = bd.Pos(fx, -27.85, fz) * bd.Box(3.2, 1.2, 9.5)
        conn.label = f"fpc_connector_{idx + 1}"
        conn.material = materials.enig()
        conn.color = "#d6b05c"
        parts.append(conn)

    # 5. Copper Vapor-Chamber Cold Plate & Dual Curved Heatpipes routing up to exhaust heatsinks
    # Cold plate sits cleanly at Y = -30.5..-29.4 across both SoC lids (0.15 mm thermal pad gap!)
    cold_plate = bd.Pos(0.5, -30.0, 5.5) * bd.Box(40.0, 1.1, 10.0)
    cold_plate = cold_plate.fillet(1.8, cold_plate.edges().filter_by(bd.Axis.Y))
    cold_plate.label = "copper_vapor_chamber"
    cold_plate.material = metals.copper()
    cold_plate.color = "#cf7848"
    parts.append(cold_plate)

    # Left & right swept copper heatpipes rising cleanly from top of cold plate (Z = +10.65)
    # up to underside of each exhaust heatsink (Z = +27.85), staying forward of EMI lids (Y <= -29.55).
    for side, sx in (("left", 1.0), ("right", -1.0)):
        p0 = bd.Vector(sx * 12.0, -30.7, 10.65)
        p1 = bd.Vector(sx * 14.5, -30.4, 22.8)
        p2 = bd.Vector(sx * 15.5, -26.2, 27.85)
        path = bd.Spline(p0, p1, p2, tangents=[(0, 0, 1), (0, 0, 1)])
        start_plane = bd.Plane(origin=p0, z_dir=(0, 0, 1))
        profile = start_plane * bd.Circle(1.15)
        pipe = bd.sweep(profile, path)
        assert pipe.solids(), f"Copper heatpipe {side} sweep produced empty shape"
        pipe.label = f"copper_heatpipe_{side}"
        pipe.material = metals.copper()
        pipe.color = "#cf7848"
        parts.append(pipe)

    # 6. Dual Finned Exhaust Heatsinks & Twin Centrifugal Blower Fans
    parts.append(_build_exhaust_heatsink("left"))
    parts.append(_build_exhaust_heatsink("right"))
    parts.append(_build_blower_fan("left"))
    parts.append(_build_blower_fan("right"))

    return bd.Compound(children=parts, label="internal_electronics_core")


if __name__ == "__main__":
    internal_electronics_core()
