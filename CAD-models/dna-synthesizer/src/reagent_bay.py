"""Station 1: Chilled 8-vial reagent rack, 8-channel micro-pump array, waste bottle, and enzymatic DNA synthesizer."""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import specs as S


def _make_reagent_block_and_vials():
    """Chilled aluminum thermal block with 8 color-coded borosilicate reagent vials."""
    w = S.REAGENT_BLOCK_X1 - S.REAGENT_BLOCK_X0   # 122.0
    d = S.REAGENT_BLOCK_Y1 - S.REAGENT_BLOCK_Y0   # 100.0
    cx = (S.REAGENT_BLOCK_X0 + S.REAGENT_BLOCK_X1) / 2.0
    cy = (S.REAGENT_BLOCK_Y0 + S.REAGENT_BLOCK_Y1) / 2.0

    block = bd.Pos(cx, cy, S.DECK_Z1) * bd.Box(
        w, d, S.REAGENT_BLOCK_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # 8 counterbored pockets (Ø27 mm for Ø25 mm vials -> 1 mm radial clearance)
    pockets = [
        bd.Pos(vx, vy, S.VIAL_SEAT_Z)
        * bd.Cylinder(13.5, S.REAGENT_BLOCK_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for _, vx, vy, _, _ in S.REAGENT_VIALS
    ]
    # Front thermoelectric heat-dissipation slots along -Y face
    front_fins = [
        bd.Pos(S.REAGENT_BLOCK_X0 + 10.0 + i * 10.0, S.REAGENT_BLOCK_Y0, S.DECK_Z1 + 6.0)
        * bd.Box(4.0, 4.0, 26.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN))
        for i in range(11)
    ]
    block = block - (pockets + front_fins)
    block.material = materials.anodized("#2E3A4A")
    block.label = "chilled_reagent_block"

    parts = [block]

    def _clear_glass():
        mat = glass.borosilicate()
        mat.pbr = mat.pbr.override(transmission=1.0, roughness=0.05, ior=1.47)
        return mat

    for lbl, vx, vy, hex_col, fill in S.REAGENT_VIALS:
        # Hollow borosilicate vial body (revolved or subtracted cylinders -> clean, fast B-rep)
        r_out = S.VIAL_DIA / 2.0          # 12.5
        r_in = r_out - 1.8                # 10.7
        z0 = S.VIAL_SEAT_Z                # 69.0
        h_body = 68.0                     # Z: 69 .. 137
        h_cone = 7.0                      # Z: 137 .. 144
        h_neck = 8.0                      # Z: 144 .. 152

        outer = (
            bd.Pos(vx, vy, z0)
            * bd.Cylinder(r_out, h_body, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(vx, vy, z0 + h_body)
            * bd.Cone(r_out, 7.0, h_cone, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(vx, vy, z0 + h_body + h_cone)
            * bd.Cylinder(7.0, h_neck, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        inner_cav = (
            bd.Pos(vx, vy, z0 + 2.5)
            * bd.Cylinder(r_in, h_body - 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(vx, vy, z0 + h_body)
            * bd.Cone(r_in, 5.2, h_cone, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(vx, vy, z0 + h_body + h_cone)
            * bd.Cylinder(5.2, h_neck + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        bottle = outer - inner_cav
        bottle.material = _clear_glass()
        bottle.color = "#DCE8F2"
        bottle.label = f"{lbl}_glass"

        # Colored reagent liquid core (0.8 mm clear of inner glass wall & floor to prevent mottling)
        liq_h = max(14.0, (h_body - 6.0) * fill)
        liquid = bd.Pos(vx, vy, z0 + 3.3) * bd.Cylinder(
            r_in - 0.8, liq_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        liquid.material = plastics.abs_()
        liquid.material.pbr = liquid.material.pbr.override(roughness=0.18, clearcoat=0.4)
        liquid.color = hex_col
        liquid.label = f"{lbl}_liquid"

        # Color-coded anodized septum crimp cap (Z: 152.2 .. 161.0)
        cap = bd.Pos(vx, vy, z0 + h_body + h_cone + h_neck + 0.2) * bd.Cylinder(
            8.4, 8.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cap.material = materials.anodized(hex_col)
        cap.label = f"{lbl}_cap"

        # PEEK capillary union ferrule on top of cap (Z: 161.2 .. 168.0)
        ferrule = bd.Pos(vx, vy, z0 + h_body + h_cone + h_neck + 9.2) * bd.Cylinder(
            3.8, 6.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        ferrule.material = plastics.peek()
        ferrule.color = "#C8B896"
        ferrule.label = f"{lbl}_ferrule"

        parts.extend([bottle, liquid, cap, ferrule])

    return bd.Compound(children=parts, label="reagent_vial_bay")


def _make_micro_pump_bank():
    """8-channel precision micro-peristaltic / piezo diaphragm pump manifold."""
    w = S.PUMP_BANK_X1 - S.PUMP_BANK_X0   # 120.0
    d = S.PUMP_BANK_Y1 - S.PUMP_BANK_Y0   # 56.0
    cx = (S.PUMP_BANK_X0 + S.PUMP_BANK_X1) / 2.0
    cy = (S.PUMP_BANK_Y0 + S.PUMP_BANK_Y1) / 2.0

    # Machined pump drive base rail (Z: 64 .. 88 mm)
    base = bd.Pos(cx, cy, S.DECK_Z1) * bd.Box(
        w, d, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    base.material = materials.anodized("#252B34")
    base.label = "pump_manifold_base"

    parts = [base]

    # 8 individual precision circular micro-pump heads arranged across X
    pump_xs = [S.PUMP_BANK_X0 + 9.5 + i * 14.4 for i in range(8)]
    for idx, px in enumerate(pump_xs, start=1):
        # Pump stator body (Z: 88 .. 110)
        body = bd.Pos(px, cy, S.DECK_Z1 + 24.0) * bd.Cylinder(
            6.2, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        body.material = materials.anodized("silver")
        body.label = f"micropump_head_{idx}"

        # Top rotor cap (Z: 110 .. 115)
        top = bd.Pos(px, cy, S.DECK_Z1 + 46.0) * bd.Cylinder(
            5.4, 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        top.material = materials.anodized("#1C222A")
        top.label = f"micropump_cap_{idx}"

        # Front inlet & rear outlet brass barbed ports (Y: cy ± 14, Z: 88 .. 97)
        inlet = bd.Pos(px, cy - 16.0, S.DECK_Z1 + 24.0) * bd.Cylinder(
            2.4, 9.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        inlet.material = metals.brass()
        inlet.label = f"micropump_inlet_{idx}"

        outlet = bd.Pos(px, cy + 16.0, S.DECK_Z1 + 24.0) * bd.Cylinder(
            2.4, 9.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        outlet.material = metals.brass()
        outlet.label = f"micropump_outlet_{idx}"

        parts.extend([body, top, inlet, outlet])

    # Swept 3D PTFE capillary lines from the 8 vial ferrules to the 8 micro-pump inlets
    # Interleave front row (vials 0..3 -> pumps 0,2,4,6) and rear row (vials 4..7 -> pumps 1,3,5,7)
    # so every capillary runs nearly straight back with zero crossing or ferrule interference.
    pump_order = [0, 2, 4, 6, 1, 3, 5, 7]
    for idx, (vial_spec, p_idx) in enumerate(zip(S.REAGENT_VIALS, pump_order), start=1):
        _, vx, vy, _, _ = vial_spec
        px = pump_xs[p_idx]
        is_front = vy < -75.0
        if is_front:
            # Arch gracefully OVER the rear row ferrules (ferrule top = 168 mm)
            path = bd.Spline(
                (vx, vy, 168.5),
                (vx, vy + 8.0, 186.0),
                ((vx + px) / 2.0, -50.0, 188.0),
                (px, cy - 22.0, 150.0),
                (px, cy - 16.0, 97.5),
            )
        else:
            path = bd.Spline(
                (vx, vy, 168.5),
                (vx, vy + 6.0, 177.5),
                ((vx + px) / 2.0, -24.0, 166.0),
                (px, cy - 16.0, 126.0),
                (px, cy - 16.0, 97.5),
            )
        plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
        tube = bd.sweep(plane * bd.Circle(0.95), path)
        tube.material = plastics.ptfe()
        tube.color = "#E8EEF2"
        tube.label = f"reagent_tube_{idx}"
        parts.append(tube)

    # Connect rear pump outlets: 2 waste-flush lines -> waste bottle cap, 4 reagent feeds -> enzymatic synth
    for idx, p_idx in enumerate((0, 1), start=1):
        px = pump_xs[p_idx]
        path = bd.Spline(
            (px, cy + 16.0, 97.9),
            (px, cy + 20.0, 148.0),
            (S.WASTE_BOTTLE_X + (idx - 1.5) * 6.0, S.WASTE_BOTTLE_Y - 10.0, 174.0),
            (S.WASTE_BOTTLE_X + (idx - 1.5) * 6.0, S.WASTE_BOTTLE_Y, 163.2),
            tangents=[(0.0, 0.0, 1.0), (0.0, 0.0, -1.0)],
        )
        plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
        tube = bd.sweep(plane * bd.Circle(0.85), path)
        tube.material = plastics.ptfe()
        tube.color = "#C8E0E8"
        tube.label = f"pump_to_waste_tube_{idx}"
        parts.append(tube)

    for idx, p_idx in enumerate((4, 5, 6, 7), start=1):
        px = pump_xs[p_idx]
        tx = S.ENZYMATIC_SYNTH_X0 + 16.0 + (idx - 1) * 12.0
        path = bd.Spline(
            (px, cy + 16.0, 97.5),
            (px, cy + 22.0, 114.0),
            (tx, S.ENZYMATIC_SYNTH_Y0 - 6.0, 116.0),
            (tx, S.ENZYMATIC_SYNTH_Y0 - 0.5, 116.0),
        )
        plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
        tube = bd.sweep(plane * bd.Circle(0.85), path)
        tube.material = plastics.ptfe()
        tube.color = "#E8EEF2"
        tube.label = f"pump_to_synth_tube_{idx}"
        parts.append(tube)

    return bd.Compound(children=parts, label="micro_pump_bank")


def _make_waste_recovery_bottle():
    """Recyclable saltwater buffer waste container in spill tray (rear-left)."""
    cx, cy = S.WASTE_BOTTLE_X, S.WASTE_BOTTLE_Y

    # Anodized retention tray bolted to deck (Z: 64 .. 74)
    tray_outer = bd.Pos(cx, cy, S.DECK_Z1) * bd.Box(
        46.0, 58.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tray_cav = bd.Pos(cx, cy, S.DECK_Z1 + 3.0) * bd.Box(
        41.0, 53.0, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tray = tray_outer - tray_cav
    tray.material = materials.anodized("#343C48")
    tray.label = "waste_drip_tray"

    # Translucent amber-frosted recovery bottle (Z: 67.2 .. 144.0)
    shell = bd.Pos(cx, cy, S.DECK_Z1 + 3.2) * bd.Box(
        39.0, 51.0, 76.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    shell = shell.fillet(5.0, shell.edges().filter_by(bd.Axis.Z))
    inner = bd.Pos(cx, cy, S.DECK_Z1 + 5.5) * bd.Box(
        34.0, 46.0, 71.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    neck = bd.Pos(cx, cy, S.DECK_Z1 + 79.2) * bd.Cylinder(
        9.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    neck_bore = bd.Pos(cx, cy, S.DECK_Z1 + 75.0) * bd.Cylinder(
        6.5, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bottle = (shell + neck) - (inner + neck_bore)
    bottle.material = glass.borosilicate()
    bottle.material.pbr = bottle.material.pbr.override(transmission=1.0, roughness=0.28)
    bottle.color = "#C8A678"
    bottle.label = "waste_recovery_bottle"

    # Saltwater buffer fluid fill inside (0.8 mm clear of inner walls)
    fluid = bd.Pos(cx, cy, S.DECK_Z1 + 6.3) * bd.Box(
        32.4, 44.4, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    fluid.material = plastics.abs_()
    fluid.color = "#5CA6B0"
    fluid.label = "recyclable_buffer_fluid"

    # Quick-disconnect manifold cap (Z: 153.4 .. 162.4)
    cap = bd.Pos(cx, cy, S.DECK_Z1 + 89.4) * bd.Cylinder(
        11.0, 9.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cap.material = plastics.pp()
    cap.color = "#1F6FA8"
    cap.label = "waste_bottle_cap"

    return bd.Compound(children=[tray, bottle, fluid, cap], label="waste_recovery_module")


def _make_enzymatic_dna_synthesizer():
    """Phase 1: Room-temperature enzymatic TdT oligo synthesis reactor & 4-column cartridge."""
    w = S.ENZYMATIC_SYNTH_X1 - S.ENZYMATIC_SYNTH_X0  # 68.0
    d = S.ENZYMATIC_SYNTH_Y1 - S.ENZYMATIC_SYNTH_Y0  # 64.0
    cx = (S.ENZYMATIC_SYNTH_X0 + S.ENZYMATIC_SYNTH_X1) / 2.0
    cy = (S.ENZYMATIC_SYNTH_Y0 + S.ENZYMATIC_SYNTH_Y1) / 2.0

    # Thermally stabilized 37 C Peltier cradle base (Z: 64 .. 108)
    cradle_raw = bd.Pos(cx, cy, S.DECK_Z1) * bd.Box(
        w, d, 44.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cartridge_pocket = bd.Pos(cx, cy, S.DECK_Z1 + 26.0) * bd.Box(
        56.0, 48.0, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Cooling fin ribs milled along right face
    side_slots = [
        bd.Pos(S.ENZYMATIC_SYNTH_X1 - 3.0, S.ENZYMATIC_SYNTH_Y0 + 8.0 + i * 8.0, S.DECK_Z1 + 6.0)
        * bd.Box(4.0, 3.5, 32.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
        for i in range(7)
    ]
    cradle = cradle_raw - [cartridge_pocket, *side_slots]
    cradle.material = materials.anodized("#293445")
    cradle.label = "enzymatic_reactor_cradle"

    # White PEEK removable 4-column enzymatic synthesis cartridge (Z: 90.5 .. 134.5)
    cartridge = bd.Pos(cx, cy, S.DECK_Z1 + 26.5) * bd.Box(
        54.0, 46.0, 44.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Bore 4 vertical column wells in top of cartridge
    col_xs = [cx - 18.0, cx - 6.0, cx + 6.0, cx + 18.0]
    col_bores = [
        bd.Pos(x, cy, S.DECK_Z1 + 48.0)
        * bd.Cylinder(4.6, 25.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for x in col_xs
    ]
    cartridge = cartridge - col_bores
    cartridge.material = plastics.peek()
    cartridge.color = "#E8E3D5"
    cartridge.label = "tdt_synthesis_cartridge"

    parts = [cradle, cartridge]

    # 4 Solid-Phase CPG Enzymatic Synthesis Columns + brass capillary fittings
    col_colors = ("#D9383A", "#2673C9", "#2B9E55", "#E5821A")
    for idx, (x, col_hex) in enumerate(zip(col_xs, col_colors), start=1):
        column = bd.Pos(x, cy, S.DECK_Z1 + 48.5) * (
            bd.Cylinder(4.2, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(3.5, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        column.material = glass.borosilicate()
        column.material.pbr = column.material.pbr.override(transmission=1.0, roughness=0.06)
        column.color = "#D8E8F4"
        column.label = f"oligo_column_glass_{idx}"

        resin_bed = bd.Pos(x, cy, S.DECK_Z1 + 51.0) * bd.Cylinder(
            2.9, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        resin_bed.material = plastics.abs_()
        resin_bed.color = col_hex
        resin_bed.label = f"oligo_column_bed_{idx}"

        nut = bd.Pos(x, cy, S.DECK_Z1 + 78.7) * bd.Cylinder(
            4.5, 6.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        nut.material = metals.brass()
        nut.label = f"oligo_column_fitting_{idx}"

        parts.extend([column, resin_bed, nut])

    # Status LED strip on front face of reactor cradle
    led = bd.Pos(cx, S.ENZYMATIC_SYNTH_Y0 - 1.5, S.DECK_Z1 + 36.0) * bd.Box(
        40.0, 1.5, 3.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    led.material = materials.led_lens("blue")
    led.label = "enzymatic_status_led"
    parts.append(led)

    # Front stainless quick-release thumb latch
    latch = bd.Pos(cx, S.ENZYMATIC_SYNTH_Y0 - 5.0, S.DECK_Z1 + 14.0) * bd.Box(
        18.0, 5.0, 14.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    latch.material = metals.stainless()
    latch.label = "cartridge_release_latch"
    parts.append(latch)

    # 4 PTFE outlet capillary lines routing cleanly from the synthesis columns into Station 2
    # chip_inlet_port_1..4 tops (X = MICROFLUIDIC_X0 + 5 = -109.0, Y = 30, 39, 48, 57, Z = 107.4)
    for idx, x in enumerate(col_xs, start=1):
        y_tgt = 30.0 + (idx - 1) * 9.0
        x_tgt = S.MICROFLUIDIC_X0 + 5.0   # -109.0
        path = bd.Spline(
            (x, cy, S.DECK_Z1 + 85.6),
            (x, cy, S.DECK_Z1 + 98.0 + idx * 1.6),
            (-126.0, (cy + y_tgt) / 2.0, S.DECK_Z1 + 88.0),
            (x_tgt, y_tgt, 116.0),
            (x_tgt, y_tgt, 107.4),
        )
        plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
        tube = bd.sweep(plane * bd.Circle(0.95), path)
        tube.material = plastics.ptfe()
        tube.color = "#E8EEF2"
        tube.label = f"synth_to_chip_tube_{idx}"
        parts.append(tube)

    return bd.Compound(children=parts, label="enzymatic_dna_synthesizer")


@model
def reagent_bay():
    """Station 1 assembly: Reagent vials, 8-ch micro-pumps, waste recovery, and enzymatic DNA synth."""
    vials = _make_reagent_block_and_vials()
    pumps = _make_micro_pump_bank()
    waste = _make_waste_recovery_bottle()
    synth = _make_enzymatic_dna_synthesizer()
    return bd.Compound(
        children=[vials, pumps, waste, synth],
        label="reagent_bay",
    )


if __name__ == "__main__":
    reagent_bay()
