"""Five-stage gold-plated cryogenic quantum chandelier, central pulse-tube/still cascade,
cryogenic RF electronics (HEMT amplifiers, circulators, inline attenuators, IR filters),
superconducting split-pair magnet frame, vertical QPU cold-finger with Silicon-28 qubit die,
and 8 swept semi-rigid gold-beryllium microwave coaxial control looms.
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import spec


def _gold_plated_copper(roughness: float = 0.18):
    """Gold-plated OFHC copper: copper bulk density (8,960 kg/m^3) with electroplated gold finish."""
    mat = metals.copper()
    mat.pbr = mat.pbr.override(roughness=roughness)
    return mat


def _build_stage_plates_and_struts():
    parts = []
    z_above = spec.STAGE_300K_Z_BOT  # 374.0

    for idx, (name, z0, thick, radius, strut_bc, strut_r, strut_angles) in enumerate(spec.STAGES):
        z1 = z0 + thick
        coax_r = spec.COAX_STAGE_RADII[idx + 1]

        # Main gold-plated OFHC copper thermal plate
        plate = bd.Pos(0, 0, z0) * bd.Cylinder(
            radius, thick, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        top_e = plate.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-1:]
        bot_e = plate.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[0:1]
        plate = plate.chamfer(0.6, None, top_e)
        plate = plate.chamfer(0.6, None, bot_e)

        cuts = []
        # 8 precision coax pass-through clearance bores on stages 50K..100mK (MXC terminates on top!)
        if idx < len(spec.STAGES) - 1:
            for ang in spec.COAX_ANGLES_DEG:
                cx, cy = spec.polar_xy(coax_r, ang)
                cuts.append(
                    bd.Pos(cx, cy, z0 - 1.0)
                    * bd.Cylinder(
                        spec.COAX_HOLE_RADIUS,
                        thick + 2.0,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    )
                )

        # Vacuum pumping & thermal-relief circular ports on the upper two wide plates (50K, 4K)
        if idx == 0:  # 50K plate
            for pang in (72.0, 108.0, 270.0):
                px, py = spec.polar_xy(32.0, pang)
                cuts.append(
                    bd.Pos(px, py, z0 - 1.0)
                    * bd.Cylinder(5.5, thick + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )
        elif idx == 1:  # 4K plate
            for pang in (24.0, 156.0):
                px, py = spec.polar_xy(27.0, pang)
                cuts.append(
                    bd.Pos(px, py, z0 - 1.0)
                    * bd.Cylinder(4.5, thick + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )

        if cuts:
            plate = plate - cuts
        plate.label = name
        plate.material = _gold_plated_copper(0.18)
        plate.color = spec.COL_GOLD_PLATE
        parts.append(plate)

        # 3 staggered suspension struts connecting top of this stage (z1) to underside of stage above (z_above)
        strut_h = z_above - z1
        collar_h = 3.0
        for s_idx, sang in enumerate(strut_angles, start=1):
            sx, sy = spec.polar_xy(strut_bc, sang)
            rod = bd.Pos(sx, sy, z1) * bd.Cylinder(
                strut_r, strut_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            bot_col = bd.Pos(sx, sy, z1) * bd.Cylinder(
                strut_r + 1.3, collar_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            top_col = bd.Pos(sx, sy, z_above - collar_h) * bd.Cylinder(
                strut_r + 1.3, collar_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            strut = rod + bot_col + top_col
            strut.label = f"{name}_strut_{s_idx}"
            if idx == 0:
                # 300K -> 50K low-conductivity titanium/stainless thermal standoffs
                strut.material = metals.stainless()
            else:
                strut.material = metals.brass()
                strut.color = spec.COL_BRASS
            parts.append(strut)

        z_above = z0

    return bd.Compound(children=parts, label="thermal_stages")


def _build_central_cryo_column():
    """Stepped central pulse-tube cold-head, regenerator, He-3 still, heat exchanger, and mixing chamber."""
    parts = []

    # 1. 300K -> 50K (Z = 342.0 .. 374.0): 1st-stage OFHC copper pulse-tube cold link
    c1 = bd.Pos(0, 0, 342.0) * bd.Cylinder(
        15.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    g1 = [
        bd.Pos(0, 0, 348.0 + i * 7.5)
        * (
            bd.Cylinder(16.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(13.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        for i in range(3)
    ]
    c1 = c1 - g1
    c1.label = "pulse_tube_stage1_link"
    c1.material = metals.copper()
    c1.color = spec.COL_COPPER
    parts.append(c1)

    # 2. 50K -> 4K (Z = 292.0 .. 336.0): Stainless regenerator tube with dual gold bellows rings
    c2 = bd.Pos(0, 0, 292.0) * bd.Cylinder(
        10.5, 44.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for bz in (304.0, 320.0):
        ring = bd.Pos(0, 0, bz) * bd.Cylinder(
            13.2, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        c2 = c2 + ring
    c2.label = "pulse_tube_regenerator"
    c2.material = metals.stainless()
    parts.append(c2)

    # 3. 4K -> 800mK (Z = 245.0 .. 286.0): Ribbed sintered-copper He-3 still chamber
    c3 = bd.Pos(0, 0, 245.0) * bd.Cylinder(
        9.5, 41.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for i in range(5):
        fin = bd.Pos(0, 0, 251.0 + i * 6.5) * bd.Cylinder(
            13.0, 2.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        c3 = c3 + fin
    c3.label = "still_heat_exchanger"
    c3.material = metals.copper()
    c3.color = spec.COL_COPPER
    parts.append(c3)

    # 4. 800mK -> 100mK (Z = 204.5 .. 240.0): Continuous counterflow copper exchanger core
    c4 = bd.Pos(0, 0, 204.5) * bd.Cylinder(
        7.8, 35.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for fz in (212.0, 221.0, 230.0):
        c4 = c4 + bd.Pos(0, 0, fz) * bd.Cylinder(
            10.2, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
    c4.label = "counterflow_exchanger"
    c4.material = metals.copper()
    c4.color = spec.COL_COPPER
    parts.append(c4)

    # 5. 100mK -> MXC (Z = 177.0 .. 200.0): Gold-plated Mixing Chamber drum
    c5 = bd.Pos(0, 0, 177.0) * bd.Cylinder(
        13.5, 23.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    flutes = []
    for k in range(6):
        fx, fy = spec.polar_xy(13.8, k * 60.0)
        flutes.append(
            bd.Pos(fx, fy, 179.0)
            * bd.Cylinder(2.4, 19.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    c5 = c5 - flutes
    c5.label = "mixing_chamber_drum"
    c5.material = _gold_plated_copper(0.16)
    c5.color = spec.COL_GOLD_PLATE
    parts.append(c5)

    return bd.Compound(children=parts, label="central_cryo_column")


def _build_cryo_rf_modules():
    """HEMT low-noise amplifiers, ferrite circulators, inline cryo-attenuators, and IR filters."""
    parts = []

    # 1. 2 Copper thermalization clamp blocks on 50K plate (Z = 342.0 .. 353.0)
    for side, ang in (("right", 45.0), ("left", 135.0)):
        bx, by = spec.polar_xy(47.0, ang)
        blk = (
            bd.Pos(bx, by, 342.0)
            * bd.Rot(0, 0, ang)
            * bd.Box(11.0, 16.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        blk.label = f"thermal_clamp_50k_{side}"
        blk.material = metals.copper()
        blk.color = spec.COL_COPPER
        parts.append(blk)

    # 2. 2 Cryogenic HEMT Low-Noise Amplifier cavities on 4K plate (Z = 292.0 .. 308.0)
    for side, ang in (("right", 52.0), ("left", 128.0)):
        hx, hy = spec.polar_xy(38.0, ang)
        body = (
            bd.Pos(hx, hy, 292.0)
            * bd.Rot(0, 0, ang)
            * bd.Box(12.0, 18.0, 14.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        top_e = body.edges().filter_by_position(bd.Axis.Z, 306.4, 306.6)
        body = body.chamfer(0.8, None, top_e)
        # Miniature gold tuning cap on top of HEMT
        cap = bd.Pos(hx, hy, 306.5) * bd.Cylinder(
            2.4, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        hemt = body + cap
        hemt.label = f"hemt_amplifier_{side}"
        hemt.material = _gold_plated_copper(0.20)
        hemt.color = spec.COL_GOLD_PLATE
        parts.append(hemt)

    # 3. 2 Octagonal Cryo-Circulator / Isolator pucks on 4K plate (Z = 292.0 .. 306.0)
    for side, cy in (("front", -27.5), ("rear", 27.5)):
        puck = bd.Pos(0, cy, 292.0) * bd.extrude(bd.RegularPolygon(radius=7.8, side_count=8), 13.5)
        boss = bd.Pos(0, cy, 305.5) * bd.Cylinder(
            4.2, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        circ = puck + boss
        circ.label = f"cryo_circulator_{side}"
        circ.material = metals.copper()
        circ.color = spec.COL_COPPER
        parts.append(circ)

    # 4. 8 Inline Gold Hexagonal Cryo-Attenuators seated on 800mK plate (Z = 245.0 .. 257.0)
    r_800 = spec.COAX_STAGE_RADII[3]  # 44.0
    for idx, ang in enumerate(spec.COAX_ANGLES_DEG, start=1):
        ax, ay = spec.polar_xy(r_800, ang)
        hex_body = bd.Pos(ax, ay, 245.0) * bd.extrude(bd.RegularPolygon(radius=3.4, side_count=6), 12.0)
        bore = bd.Pos(ax, ay, 244.0) * bd.Cylinder(
            1.2, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        att = hex_body - bore
        att.label = f"cryo_attenuator_{idx}"
        att.material = _gold_plated_copper(0.20)
        att.color = spec.COL_GOLD_PLATE
        parts.append(att)

    # 5. 4 Copper Eccosorb IR Low-Pass Filter cans on 100mK plate (Z = 204.5 .. 216.0)
    for idx, ang in enumerate((60.0, 120.0, -30.0, -150.0), start=1):
        fx, fy = spec.polar_xy(23.5, ang)
        flt = bd.Pos(fx, fy, 204.5) * bd.Cylinder(
            4.2, 11.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        flt.label = f"ir_filter_100mk_{idx}"
        flt.material = metals.copper()
        flt.color = spec.COL_COPPER
        parts.append(flt)

    # 6. 8 Gold SMA Termination Bulkhead Barrels on top of MXC plate (Z = 177.0 .. 182.5)
    r_mxc = spec.COAX_STAGE_RADII[5]  # 29.0
    for idx, ang in enumerate(spec.COAX_ANGLES_DEG, start=1):
        mx, my = spec.polar_xy(r_mxc, ang)
        hex_nut = bd.Pos(mx, my, 177.0) * bd.extrude(bd.RegularPolygon(radius=3.1, side_count=6), 3.0)
        collar = bd.Pos(mx, my, 180.0) * bd.Cylinder(
            2.1, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        bore = bd.Pos(mx, my, 176.5) * bd.Cylinder(
            1.15, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        term = (hex_nut + collar) - bore
        term.label = f"mxc_sma_term_{idx}"
        term.material = _gold_plated_copper(0.20)
        term.color = spec.COL_GOLD_PLATE
        parts.append(term)

    return bd.Compound(children=parts, label="cryo_rf_modules")


def _build_qpu_core_and_magnet():
    """Vertical gold-plated QPU cold-finger, RF interposer, Silicon-28 128-qubit die,
    and open-windowed superconducting split-pair Helmholtz magnet coil cage.
    """
    parts = []
    mxc_z0 = 172.0

    # 1. Gold-plated OFHC Cold-Finger Pedestal hanging from MXC underside (Z = 147.0 .. 172.0)
    mount_boss = bd.Pos(0, 1.5, mxc_z0 - 2.5) * bd.Cylinder(
        13.5, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    blade = bd.Pos(0, 1.5, 147.0) * bd.Box(
        24.0, 5.5, 22.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Trim top boss if needed so they fuse cleanly
    finger = mount_boss + blade
    finger.label = "qpu_cold_finger"
    finger.material = _gold_plated_copper(0.16)
    finger.color = spec.COL_GOLD_PLATE
    parts.append(finger)

    # 2. Cryo-Ceramic QPU Interposer Board mounted flush on -Y face of cold finger (Y = -3.05 .. -1.25)
    interposer = bd.Pos(0, -2.15, 148.5) * bd.Box(
        21.0, 1.8, 20.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    interposer.label = "qpu_interposer_board"
    interposer.material = materials.soldermask_matte_black()
    parts.append(interposer)

    # 16 Gold micro-launch bond fingers around perimeter of interposer front face (Y = -3.30 .. -3.05)
    pads = []
    zc = 158.75
    for i in range(4):
        off = -6.0 + i * 4.0
        # Top & bottom fingers
        pads.append(bd.Pos(off, -3.175, zc + 8.6) * bd.Box(1.8, 0.25, 2.2))
        pads.append(bd.Pos(off, -3.175, zc - 8.6) * bd.Box(1.8, 0.25, 2.2))
        # Left & right fingers
        pads.append(bd.Pos(-8.6, -3.175, zc + off) * bd.Box(2.2, 0.25, 1.8))
        pads.append(bd.Pos(8.6, -3.175, zc + off) * bd.Box(2.2, 0.25, 1.8))
    pad_grp = pads[0]
    for p in pads[1:]:
        pad_grp = pad_grp + p
    pad_grp.label = "qpu_bond_fingers"
    pad_grp.material = metals.gold()
    pad_grp.color = spec.COL_QPU_GOLD
    parts.append(pad_grp)

    # 3. 128-Qubit Silicon-28 Processor Die (12.6 x 12.6 x 1.0 mm, Y = -4.05 .. -3.05)
    die = bd.Pos(0, -3.55, zc) * bd.Box(12.6, 1.0, 12.6)
    die.label = "qpu_silicon_die"
    die.material = materials.anodized(spec.COL_QPU_SILICON)
    die.material.pbr = die.material.pbr.override(roughness=0.08, metalness=0.75)
    parts.append(die)

    # 4 x 4 Superconducting Gold Qubit Resonator Array on front face of Silicon-28 die (Y = -4.35 .. -4.05)
    resonators = []
    for ix in range(4):
        for iz in range(4):
            qx = -3.9 + ix * 2.6
            qz = zc - 3.9 + iz * 2.6
            resonators.append(bd.Pos(qx, -4.20, qz) * bd.Box(1.6, 0.3, 1.6))
    # Cross-bus readout lines framing the lattice
    resonators.append(bd.Pos(0, -4.18, zc) * bd.Box(10.8, 0.22, 0.45))
    resonators.append(bd.Pos(0, -4.18, zc) * bd.Box(0.45, 0.22, 10.8))
    res_grp = resonators[0]
    for r in resonators[1:]:
        res_grp = res_grp + r
    res_grp.label = "qpu_resonator_lattice"
    res_grp.material = metals.gold()
    res_grp.material.pbr = res_grp.material.pbr.override(roughness=0.14)
    res_grp.color = spec.COL_QPU_GOLD
    parts.append(res_grp)

    # 4. Open-Windowed Superconducting Split-Pair Helmholtz Magnet Coil Cage (Z = 146.0 .. 172.0)
    # Upper coil ring (Z = 166.0 .. 170.5, R_in=22.0, R_out=30.0) & lower coil ring (Z = 146.5 .. 151.0)
    for tag, cz0 in (("upper", 166.0), ("lower", 146.5)):
        winding = bd.Pos(0, 0, cz0 + 0.8) * (
            bd.Cylinder(29.8, 2.9, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(22.6, 2.9, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        winding.label = f"helmholtz_coil_{tag}"
        winding.material = metals.copper()
        winding.color = spec.COL_COPPER
        parts.append(winding)

        bobbin_bot = bd.Pos(0, 0, cz0) * (
            bd.Cylinder(31.0, 0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(21.8, 0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        bobbin_top = bd.Pos(0, 0, cz0 + 3.7) * (
            bd.Cylinder(31.0, 0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(21.8, 0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        bobbin_in = bd.Pos(0, 0, cz0 + 0.8) * (
            bd.Cylinder(22.6, 2.9, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(21.8, 2.9, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        bobbin = bobbin_bot + bobbin_top + bobbin_in
        bobbin.label = f"helmholtz_bobbin_{tag}"
        bobbin.material = _gold_plated_copper(0.18)
        bobbin.color = spec.COL_GOLD_PLATE
        parts.append(bobbin)

    # Twin side tie pillars at X = +/-26.5, Y = 0 joining lower bobbin, upper bobbin, and MXC underside
    for side, px in (("left", -26.5), ("right", 26.5)):
        mid_post = bd.Pos(px, 0, 151.0) * bd.Cylinder(
            2.4, 15.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        mid_post.label = f"helmholtz_pillar_{side}"
        mid_post.material = metals.stainless()

        top_standoff = bd.Pos(px, 0, 170.5) * bd.Cylinder(
            2.8, 1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        top_standoff.label = f"helmholtz_standoff_{side}"
        top_standoff.material = metals.stainless()
        parts.extend([mid_post, top_standoff])

    return bd.Compound(children=parts, label="qpu_core_assembly")


def _build_coaxial_looms():
    """8 semi-rigid gold-beryllium microwave coax cables swept cleanly along piecewise-straight
    stage pass-throughs connected by smooth G1-continuous thermal-expansion Bezier S-bends.
    """
    parts = []
    # Vertical straight intervals at each stage so cables clear every plate bore & attenuator cleanly
    # (radius, z_top_straight, z_bot_straight)
    segments = (
        (spec.COAX_STAGE_RADII[0], 374.0, 368.0),  # exit 300K flange underside
        (spec.COAX_STAGE_RADII[1], 344.0, 334.0),  # through 50K plate (336..342)
        (spec.COAX_STAGE_RADII[2], 294.0, 284.0),  # through 4K plate (286..292)
        (spec.COAX_STAGE_RADII[3], 259.0, 238.0),  # through 800mK attenuator (245..257) & plate (240..245)
        (spec.COAX_STAGE_RADII[4], 206.5, 198.0),  # through 100mK plate (200..204.5)
        (spec.COAX_STAGE_RADII[5], 184.0, 177.2),  # terminate cleanly into MXC SMA bulkhead (177..182.5)
    )

    for idx, ang in enumerate(spec.COAX_ANGLES_DEG, start=1):
        edges = []
        for s_i, (r, zt, zb) in enumerate(segments):
            x, y = spec.polar_xy(r, ang)
            edges.append(bd.Line((x, y, zt), (x, y, zb)))

            if s_i < len(segments) - 1:
                r_next, zt_next, _ = segments[s_i + 1]
                xn, yn = spec.polar_xy(r_next, ang)
                dz = zb - zt_next
                # Slight radial outward thermal-stress relief bow on each inter-stage S-bend
                xb1, yb1 = spec.polar_xy(r + 2.4, ang)
                xb2, yb2 = spec.polar_xy(r_next + 2.4, ang)
                # Keep tangent strictly vertical at ends by placing P1 straight below P0 and P2 straight above P3
                # Wait: using 5-point Bezier lets ends stay strictly vertical while bowing gently outward!
                p0 = (x, y, zb)
                p1 = (x, y, zb - dz * 0.22)
                p2 = (0.5 * (xb1 + xb2), 0.5 * (yb1 + yb2), 0.5 * (zb + zt_next))
                p3 = (xn, yn, zt_next + dz * 0.22)
                p4 = (xn, yn, zt_next)
                edges.append(bd.Bezier(p0, p1, p2, p3, p4))

        path = bd.Wire(edges)
        x0, y0 = spec.polar_xy(segments[0][0], ang)
        profile = bd.Pos(x0, y0, segments[0][1]) * bd.Circle(spec.COAX_RADIUS)
        cable = bd.sweep(profile, path=path)
        cable.label = f"coax_loom_{idx}"
        cable.material = metals.copper()
        cable.material.pbr = cable.material.pbr.override(roughness=0.22)
        cable.color = "#D99252"  # warm gold-beryllium semi-rigid coax sheen
        parts.append(cable)

    return bd.Compound(children=parts, label="coaxial_looms")


@model
def cryo_chandelier():
    stages = _build_stage_plates_and_struts()
    column = _build_central_cryo_column()
    rf_mods = _build_cryo_rf_modules()
    qpu = _build_qpu_core_and_magnet()
    looms = _build_coaxial_looms()
    asm = bd.Compound(children=[stages, column, rf_mods, qpu, looms], label="cryo_chandelier")
    bb = asm.bounding_box()
    assert bb.max.Z <= spec.STAGE_300K_Z_BOT + 0.1, bb
    assert bb.min.Z >= spec.FLANGE_BOT_Z1 + 8.0, bb  # clears bottom floor cleanly
    assert max(abs(bb.min.X), abs(bb.max.X), abs(bb.min.Y), abs(bb.max.Y)) < spec.GLASS_R_INNER - 5.0, bb
    return asm


if __name__ == "__main__":
    cryo_chandelier()
