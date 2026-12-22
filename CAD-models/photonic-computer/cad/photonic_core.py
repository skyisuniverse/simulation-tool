"""Hero Optical Core assembly: Coldplate, 40x40 TEC, OFHC Copper Pedestal, 2.5D Interposer,
16x16 SiPh PIC Die with gold Clements MZI Mesh, 16-ch Quartz FAU, Spool & PM-1550 Fiber Harness."""

from __future__ import annotations

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import params as P


@model
def tec_thermal_stack():
    """Coldplate + 40x40 ceramic Peltier TEC + lapped OFHC Copper pedestal beneath the PIC die."""
    parts = []

    # 1. Aluminum TEC Hot-Side Base Coldplate (Z: 11.0..21.0 mm)
    cp = bd.Pos(P.PIC_X, P.PIC_Y, P.Z_COLDPLATE_BOT + P.COLDPLATE_H / 2.0) * bd.Box(
        P.COLDPLATE_W, P.COLDPLATE_D, P.COLDPLATE_H
    )
    cp = cp.fillet(2.0, cp.edges().filter_by(bd.Axis.Z))
    cp.material = metals.aluminum()
    cp.color = "#adb5bd"
    cp.label = "tec_coldplate"
    parts.append(cp)

    # 2. White Alumina Ceramic 40x40x3.8 mm Peltier TEC Module (Z: 21.0..24.8 mm)
    tec = bd.Pos(P.PIC_X, P.PIC_Y, P.Z_TEC_BOT + P.TEC_H / 2.0) * bd.Box(P.TEC_W, P.TEC_D, P.TEC_H)
    tec.material = materials.ceramic("white")
    tec.color = "#f3f4f6"
    tec.label = "peltier_tec_40x40"
    parts.append(tec)

    # 3. CNC OFHC C10100 Copper Thermal Pedestal (Z: 24.8..40.8 mm) with stepped flange
    base_step = bd.Pos(P.PIC_X, P.PIC_Y, P.Z_PEDESTAL_BOT + 3.0) * bd.Box(P.PEDESTAL_W, P.PEDESTAL_D, 6.0)
    upper_plinth = bd.Pos(P.PIC_X, P.PIC_Y, P.Z_PEDESTAL_BOT + 11.0) * bd.Box(
        P.INTERPOSER_W, P.INTERPOSER_D, 10.0
    )
    ped = base_step + upper_plinth
    ped = ped.fillet(1.2, ped.edges().filter_by(bd.Axis.Z))
    ped.material = metals.copper()
    ped.material.pbr = ped.material.pbr.override(roughness=0.22)
    ped.color = "#c87544"
    ped.label = "ofhc_copper_pedestal"
    parts.append(ped)

    # 4x M2.5 stainless corner tie-down screws seated cleanly on the outer copper flange shoulder!
    for i, (sx, sy) in enumerate([(-19.5, -19.5), (19.5, -19.5), (-19.5, 19.5), (19.5, 19.5)], start=1):
        scr = bd.Pos(P.PIC_X + sx, P.PIC_Y + sy, P.Z_PEDESTAL_BOT + 7.25) * bd.Cylinder(1.25, 2.4)
        scr.material = metals.stainless()
        scr.color = "#4b5563"
        scr.label = f"pedestal_screw_{i}"
        parts.append(scr)

    return bd.Compound(children=parts, label="tec_thermal_stack")


@model
def siph_pic_assembly():
    """2.5D Photonic Interposer + 16x16 mm Silicon Photonics PIC Die + Gold Clements MZI Mesh + Quartz FAU."""
    parts = []

    # 1. 2.5D Matte-Black Photonic Interposer Substrate (36 x 36 x 1.6 mm, Z: 40.8..42.4 mm)
    interposer = bd.Pos(P.PIC_X, P.PIC_Y, P.Z_INTERPOSER_BOT + P.INTERPOSER_H / 2.0) * bd.Box(
        P.INTERPOSER_W, P.INTERPOSER_D, P.INTERPOSER_H
    )
    interposer.material = materials.soldermask_matte_black()
    interposer.color = "#181c22"
    interposer.label = "photonic_interposer_2p5d"
    parts.append(interposer)

    # 2. Gold ENIG perimeter bond-pad frames on top of interposer (North & South CMOS driver strips)
    for name, dy in (("driver_chiplet_north", 12.2), ("driver_chiplet_south", -12.2)):
        chip = bd.Pos(P.PIC_X, P.PIC_Y + dy, P.Z_PIC_BOT + 0.5) * bd.Box(18.0, 4.2, 1.0)
        chip.material = materials.mold_compound()
        chip.color = "#22262e"
        chip.label = name
        parts.append(chip)

    # Perimeter ceramic bypass capacitors flanking East & North/South edges of interposer
    cap_idx = 0
    for dx in (-11.0, -5.5, 0.0, 5.5, 11.0):
        for dy in (-16.2, 16.2):
            cap_idx += 1
            cap = bd.Pos(P.PIC_X + dx, P.PIC_Y + dy, P.Z_PIC_BOT + 0.4) * bd.Box(1.6, 0.9, 0.8)
            cap.material = materials.ceramic("tan")
            cap.color = "#b89060"
            cap.label = f"interposer_cap_{cap_idx}"
            parts.append(cap)

    # 3. 16.0 x 16.0 mm SOI Silicon Photonics PIC Die (Z: 42.4..43.4 mm)
    pic_die = bd.Pos(P.PIC_X, P.PIC_Y, P.Z_PIC_BOT + P.PIC_DIE_H / 2.0) * bd.Box(
        P.PIC_DIE_W, P.PIC_DIE_D, P.PIC_DIE_H
    )
    pic_die.material = metals.stainless()
    pic_die.material.pbr = pic_die.material.pbr.override(roughness=0.10, metalness=0.88)
    pic_die.color = "#3b4c6b"  # Silicon mirror blue-grey iridescence
    pic_die.label = "siph_pic_die_16x16"
    parts.append(pic_die)

    # 4. Precision Gold Micro-Features on top of PIC Die (Z: 43.4..43.75 mm)
    # Represents the 8x8 Clements MZI mesh (V† + Sigma + U), 1x8 MMI input tree, and AWG output bank!
    z_gold = P.Z_PIC_TOP + 0.18
    gold_features = []

    # 8 parallel horizontal silicon/gold-heater waveguide tracks across the die
    for lane in range(8):
        ly = P.PIC_Y - 5.25 + lane * 1.50
        gold_features.append(bd.Pos(P.PIC_X, ly, z_gold) * bd.Box(13.8, 0.28, 0.36))

    # Clements MZI rectangular mesh heater islands (V† left 4 cols, Sigma mid col, U right 4 cols)
    for col_x in (-4.4, -3.2, -2.0, -0.8, 0.6, 2.0, 3.2, 4.4, 5.6):
        stagger = 0.75 if int(round(col_x * 10)) % 2 == 0 else 0.0
        for row in range(4):
            my = P.PIC_Y - 4.8 + row * 3.0 + stagger
            if abs(my - P.PIC_Y) < 6.5:
                gold_features.append(bd.Pos(P.PIC_X + col_x, my, z_gold + 0.05) * bd.Box(0.70, 0.85, 0.40))

    # Perimeter gold bond pad busbars along North & South die edges
    for dy in (-7.2, 7.2):
        gold_features.append(bd.Pos(P.PIC_X, P.PIC_Y + dy, z_gold) * bd.Box(14.0, 0.65, 0.35))

    mesh_compound = bd.Compound(children=gold_features)
    # Fuse cleanly into one visually striking gold metallic layer
    mesh_solid = gold_features[0]
    for g in gold_features[1:]:
        mesh_solid = mesh_solid + g
    mesh_solid.material = metals.gold()
    mesh_solid.material.pbr = mesh_solid.material.pbr.override(roughness=0.18)
    mesh_solid.color = "#e5b842"
    mesh_solid.label = "pic_clements_mzi_gold_mesh"
    parts.append(mesh_solid)

    # 5. 16-Channel Quartz V-Groove Fiber Array Unit (FAU) edge-coupled to West (-X) die facet!
    fau_x = P.PIC_X - P.PIC_DIE_W / 2.0 - P.FAU_W / 2.0
    fau = bd.Pos(fau_x, P.PIC_Y, P.Z_PIC_BOT + P.FAU_H / 2.0) * bd.Box(P.FAU_W, P.FAU_D, P.FAU_H)
    fau.material = glass.borosilicate()
    fau.color = "#cfe8f7"
    fau.label = "quartz_fau_16ch"
    parts.append(fau)

    # FAU rubber strain-relief boot extending West (-X), cleanly clear above interposer top (Z_PIC_BOT = 42.4)
    boot_x = fau_x - P.FAU_W / 2.0 - 2.55
    boot = bd.Pos(boot_x, P.PIC_Y, P.Z_PIC_BOT + 1.55) * bd.Rot(0, 90, 0) * bd.Cylinder(1.35, 4.9)
    boot.material = plastics.rubber()
    boot.color = "#1f2937"
    boot.label = "fau_strain_boot"
    parts.append(boot)

    # 6. Amber Kapton 20-Pin Flex Ribbon Cable bridging North Interposer Edge -> Control PCB J5 (0.8 mm clear at ends)
    flex_path = bd.Spline(
        (P.PIC_X, P.PIC_Y + P.INTERPOSER_D / 2.0 + 0.50, P.Z_INTERPOSER_BOT + 1.3),
        (P.PIC_X + 6.0, P.PIC_Y + P.INTERPOSER_D / 2.0 + 10.0, P.Z_INTERPOSER_BOT + 2.5),
        (P.PIC_X + 18.0, -28.0, 35.5),
        (P.PIC_X + 24.0, -22.8, 29.8),
    )
    flex_plane = bd.Plane(origin=flex_path @ 0, z_dir=flex_path % 0)
    flex_sec = flex_plane * bd.Rectangle(14.0, 0.35)
    flex = bd.sweep(flex_sec, path=flex_path)
    flex.material = plastics.peek()
    flex.color = "#d97706"  # Classic polyimide amber Kapton
    flex.label = "pic_kapton_flex_ribbon"
    parts.append(flex)

    return bd.Compound(children=parts, label="siph_pic_assembly")


@model
def optical_fiber_harness():
    """Minimum-bend-radius (R >= 25 mm) Fiber Management Spool & Yellow PM-1550 Fiber Bundles."""
    parts = []

    # 1. CNC Anodized Fiber Management Spool (Front-Right bay: X=+80, Y=-63, Z: 11..27 mm)
    spool_base = bd.Pos(P.SPOOL_X, P.SPOOL_Y, P.Z_FLOOR_TOP + 1.5) * bd.Cylinder(P.SPOOL_R_OUTER, 3.0)
    spool_core = bd.Pos(P.SPOOL_X, P.SPOOL_Y, P.Z_FLOOR_TOP + P.SPOOL_H / 2.0) * bd.Cylinder(P.SPOOL_R_CORE, P.SPOOL_H)
    spool_top = bd.Pos(P.SPOOL_X, P.SPOOL_Y, P.Z_FLOOR_TOP + P.SPOOL_H - 1.5) * bd.Cylinder(P.SPOOL_R_OUTER, 3.0)
    spool_bore = bd.Pos(P.SPOOL_X, P.SPOOL_Y, P.Z_FLOOR_TOP + P.SPOOL_H / 2.0) * bd.Cylinder(12.0, P.SPOOL_H + 2.0)
    spool = (spool_base + spool_core + spool_top) - spool_bore
    spool.material = materials.anodized("gold")
    spool.color = "#b48a3e"
    spool.label = "fiber_management_spool"
    parts.append(spool)

    # 2. Yellow PM-1550 Optical Fiber Bundle #1: CW Comb Laser output collar -> Quartz FAU boot (zero overlap!)
    f1_pts = [
        (P.LASER_X + P.LASER_W / 2.0 + 4.6, P.LASER_Y - 20.0, 26.0),
        (-40.0, -42.0, 31.0),
        (-26.0, -61.0, 41.5),
        (P.PIC_X - P.PIC_DIE_W / 2.0 - P.FAU_W - 5.6, P.PIC_Y, P.Z_PIC_BOT + 1.55),
    ]
    f1_path = bd.Spline(*f1_pts)
    f1_prof = bd.Plane(origin=f1_path @ 0, z_dir=f1_path % 0) * bd.Circle(1.20)
    fiber_laser = bd.sweep(f1_prof, path=f1_path)
    fiber_laser.material = plastics.tpu()
    fiber_laser.color = "#eab308"  # Classic single-mode PM-1550 yellow jacket!
    fiber_laser.label = "pm1550_fiber_laser_to_fau"
    parts.append(fiber_laser)

    # 3. Yellow PM-1550 Optical Fiber Bundle #2: Front MPO-16 Patch -> Clean 8-Point Circular Wrap Around Spool Core
    # Spool core R=22.0, lips Z=14..24 mm -> wrap strictly at R=24.3 mm, Z=19.0 mm (1.2 mm clear of core & lips!)
    r_wrap = P.SPOOL_R_CORE + 2.35  # 24.35 mm
    d45 = r_wrap * 0.7071
    f2_pts = [
        (-14.0, -88.8, 39.0),
        (16.0, -90.5, 20.5),
        (52.0, -89.5, 19.0),
        (P.SPOOL_X, P.SPOOL_Y - r_wrap, 19.0),
        (P.SPOOL_X + d45, P.SPOOL_Y - d45, 19.0),
        (P.SPOOL_X + r_wrap, P.SPOOL_Y, 19.0),
        (P.SPOOL_X + d45, P.SPOOL_Y + d45, 19.0),
        (P.SPOOL_X, P.SPOOL_Y + r_wrap, 19.0),
        (P.SPOOL_X - d45, P.SPOOL_Y + d45, 19.0),
        (P.SPOOL_X - r_wrap, P.SPOOL_Y, 19.0),
        (P.SPOOL_X - d45, P.SPOOL_Y - d45, 19.0),
        (46.0, -78.0, 19.0),
    ]
    f2_path = bd.Spline(*f2_pts)
    f2_prof = bd.Plane(origin=f2_path @ 0, z_dir=f2_path % 0) * bd.Circle(1.05)
    fiber_patch = bd.sweep(f2_prof, path=f2_path)
    fiber_patch.material = plastics.tpu()
    fiber_patch.color = "#facc15"
    fiber_patch.label = "pm1550_fiber_patch_spool"
    parts.append(fiber_patch)

    # 4. Yellow PM-1550 FC/APC Collector Bundle (Front-Left FC/APC ports -> Laser Front Face, zero overlap!)
    f3_pts = [
        (-78.0, -89.0, 38.0),
        (-78.0, -74.0, 32.0),
        (-78.0, P.LASER_Y - P.LASER_D / 2.0 - 1.3, 26.0),
    ]
    f3_path = bd.Spline(*f3_pts)
    f3_prof = bd.Plane(origin=f3_path @ 0, z_dir=f3_path % 0) * bd.Circle(1.30)
    fiber_fc = bd.sweep(f3_prof, path=f3_path)
    fiber_fc.material = plastics.tpu()
    fiber_fc.color = "#eab308"
    fiber_fc.label = "pm1550_fiber_fc_to_laser"
    parts.append(fiber_fc)

    return bd.Compound(children=parts, label="optical_fiber_harness")


if __name__ == "__main__":
    tec_thermal_stack()
    siph_pic_assembly()
    optical_fiber_harness()
