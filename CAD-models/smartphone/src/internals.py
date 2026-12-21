"""Internal flagship smartphone engineering stack:
- Laser-welded copper vapor chamber thermal spreader
- Stacked matte-black logic board with A-series Pro SoC & RF EMI shields
- Metal-cased L-shaped high-density lithium-ion battery pack
- MagSafe segmented neodymium magnet ring, alignment bar, and copper Qi2 coil
- Taptic Engine linear actuator and bottom acoustic loudspeaker chamber
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import geom
import spec


@model
def internal_stack():
    """Complete internal electronics, thermal, power, MagSafe, and haptics assembly."""
    # 1. Laser-welded copper vapor chamber thermal plate (right behind OLED panel)
    vc = geom.rounded_rect_y(
        58.0, 82.0, 4.0,
        -2.55, -2.18,
        cx=0.0, cz=67.0,
    )
    vc.label = "vapor_chamber"
    vc.material = metals.copper()
    vc.material.pbr = vc.material.pbr.override(roughness=0.28, metalness=0.90)
    vc.color = spec.COL_VAPOR_CHAMBER

    # 2. Stacked logic board PCB + EMI shields (+X right column, Z in [56.5, 112.0])
    pcb_w, pcb_h = 21.2, 55.5
    pcb_cx, pcb_cz = 20.8, 84.25
    pcb = geom.rounded_rect_y(pcb_w, pcb_h, 2.0, -2.05, -0.85, cx=pcb_cx, cz=pcb_cz)
    pcb.label = "logic_board_pcb"
    pcb.material = materials.soldermask_matte_black()

    shield_mat = metals.stainless()
    shield_mat.pbr = shield_mat.pbr.override(roughness=0.26, metalness=0.88)

    soc_shield = geom.rounded_rect_y(15.0, 20.0, 1.2, -0.80, 0.35, cx=20.8, cz=86.0)
    soc_shield.label = "soc_emi_shield"
    soc_shield.material = shield_mat
    soc_shield.color = "#8D949E"

    rf_shield = geom.rounded_rect_y(14.5, 15.0, 1.0, -0.80, 0.25, cx=20.8, cz=66.5)
    rf_shield.label = "rf_modem_shield"
    rf_shield.material = shield_mat
    rf_shield.color = "#7E858F"

    nand_shield = geom.rounded_rect_y(14.5, 12.0, 1.0, -0.80, 0.20, cx=20.8, cz=104.0)
    nand_shield.label = "storage_pmic_shield"
    nand_shield.material = shield_mat
    nand_shield.color = "#868D97"

    # 3. Laser-welded stainless-steel L-shaped battery pack
    # Vertical leg: X in [-31.0, +8.8], Z in [22.0, 111.5]
    # Lower horizontal leg: X in [-31.0, +29.5], Z in [22.0, 54.5]
    bat_upper = geom.rounded_rect_y(39.8, 89.5, 2.4, -2.05, 2.25, cx=-11.1, cz=66.75)
    bat_lower = geom.rounded_rect_y(60.5, 32.5, 2.4, -2.05, 2.25, cx=-0.75, cz=38.25)
    battery = bat_upper + bat_lower
    battery.label = "steel_battery_pack"
    battery.material = metals.custom_metal("LiIon_SteelCased_Cell", 2650.0, family="stainless")
    battery.material.pbr = battery.material.pbr.override(roughness=0.34, metalness=0.82)
    battery.color = spec.COL_BATTERY_STEEL

    # 4. MagSafe magnetic ring (18 discrete NdFeB arcs), clocking bar, and Qi2 copper coil
    y_ms0, y_ms1 = 2.50, 3.15
    qi_coil = (
        geom.cylinder_y(spec.MAGSAFE_COIL_OD / 2.0, y_ms0, y_ms1, cx=0.0, cz=spec.MAGSAFE_Z)
        - geom.cylinder_y(spec.MAGSAFE_COIL_ID / 2.0, y_ms0 - 0.2, y_ms1 + 0.2, cx=0.0, cz=spec.MAGSAFE_Z)
    )
    qi_coil.label = "qi2_copper_coil"
    qi_coil.material = metals.copper()
    qi_coil.material.pbr = qi_coil.material.pbr.override(roughness=0.25, metalness=0.92)
    qi_coil.color = "#C67B4B"

    # Segmented MagSafe ring (18 curved magnet blocks with clean 2-degree gaps)
    r_in = spec.MAGSAFE_RING_ID / 2.0
    r_out = spec.MAGSAFE_RING_OD / 2.0
    ring_full = (
        geom.cylinder_y(r_out, y_ms0, y_ms1, cx=0.0, cz=spec.MAGSAFE_Z)
        - geom.cylinder_y(r_in, y_ms0 - 0.2, y_ms1 + 0.2, cx=0.0, cz=spec.MAGSAFE_Z)
    )
    n_segs = 18
    gap_cuts = []
    for i in range(n_segs):
        angle_deg = i * (360.0 / n_segs)
        rad = math.radians(angle_deg)
        r_mid = (r_in + r_out) / 2.0
        gx = r_mid * math.cos(rad)
        gz = spec.MAGSAFE_Z + r_mid * math.sin(rad)
        # Thin radial cut box along the segment boundary
        cut = (
            bd.Pos(gx, (y_ms0 + y_ms1) / 2.0, gz)
            * bd.Rot(0.0, -angle_deg, 0.0)
            * bd.Box(r_out - r_in + 2.0, 1.4, 0.65)
        )
        gap_cuts.append(cut)
    magsafe_ring = ring_full - gap_cuts
    magsafe_ring.label = "magsafe_magnet_ring"
    magsafe_ring.material = metals.mild_steel()
    magsafe_ring.material.pbr = magsafe_ring.material.pbr.override(roughness=0.38, metalness=0.75)
    magsafe_ring.color = spec.COL_MAGSAFE_MAGNET

    align_bar = geom.rounded_rect_y(
        spec.MAGSAFE_ALIGN_W, spec.MAGSAFE_ALIGN_H, 1.2,
        y_ms0, y_ms1,
        cx=0.0, cz=spec.MAGSAFE_ALIGN_Z,
    )
    align_bar.label = "magsafe_alignment_magnet"
    align_bar.material = metals.mild_steel()
    align_bar.material.pbr = align_bar.material.pbr.override(roughness=0.38, metalness=0.75)
    align_bar.color = spec.COL_MAGSAFE_MAGNET

    # 5. Bottom Taptic Engine (left) & Bottom Loudspeaker Module (right)
    taptic = geom.rounded_rect_y(21.8, 14.0, 2.0, -2.05, 2.15, cx=-18.1, cz=12.8)
    taptic.label = "taptic_engine"
    taptic.material = metals.stainless()
    taptic.material.pbr = taptic.material.pbr.override(roughness=0.32, metalness=0.85)
    taptic.color = spec.COL_TAPTIC

    speaker = geom.rounded_rect_y(21.8, 14.0, 2.0, -2.05, 2.15, cx=18.1, cz=12.8)
    speaker.label = "bottom_loudspeaker"
    speaker.material = plastics.pc()
    speaker.material.pbr = speaker.material.pbr.override(roughness=0.52, metalness=0.05)
    speaker.color = spec.COL_SPEAKER_BOX

    return bd.Compound(
        children=[
            vc,
            pcb,
            soc_shield,
            rf_shield,
            nand_shield,
            battery,
            qi_coil,
            magsafe_ring,
            align_bar,
            taptic,
            speaker,
        ],
        label="internal_stack",
    )


if __name__ == "__main__":
    internal_stack()
