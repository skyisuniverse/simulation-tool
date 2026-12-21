"""Residential pitched-roof solar racking hardware.

Includes:
- Extruded slotted aluminum PV mounting rails with top and side T-channels + EPDM end caps
- Anodized black 30 mm module end clamps with stainless M8 socket cap bolts and T-nuts
- Serrated aluminum roof-attachment L-feet with stainless M8 flange & lag bolts
- Waterproof painted aluminum shingle roof flashings with raised EPDM sealing collars
- Finned die-cast residential MLPE microinverter (NEC 690.12 rapid-shutdown ready)
- Lay-in equipment grounding lug
- Cutaway residential pitched roof deck with layered slate shingles and rafters
"""

import build123d as bd
from bd_materials import metals, plastics, wood
from cad import model
from cad.build123d import materials

import spec


def _hex_prism_z(af: float, height: float) -> bd.Solid:
    """Hexagonal prism along +Z starting at Z=0."""
    r = af / (3.0 ** 0.5)
    return bd.extrude(bd.RegularPolygon(radius=r, side_count=6), amount=height, dir=(0, 0, 1))


@model
def mounting_rail():
    """1320 mm extruded 6005-T6 aluminum PV mounting rail with top & side T-slot channels.

    Local frame: runs along Y (-660 .. +660 mm), X in [-20, +20] mm, Z in [-44, 0] mm.
    Top face at Z=0 supports the solar panel frame directly.
    """
    hw = spec.RAIL_W / 2.0      # 20.0 mm
    h = spec.RAIL_H             # 44.0 mm
    wall = 2.6

    # Solid outer envelope (X in [-20, +20], Z in [-44, 0]) extruded along Y
    outer = bd.Box(
        spec.RAIL_W, spec.RAIL_LENGTH, h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )

    cutters = []

    # 1. Top T-slot channel (for module end-clamp / mid-clamp M8 T-bolts)
    #    Throat: X in [-4.8, +4.8], Z in [-4.0, +0.5]
    #    Cavity: X in [-11.5, +11.5], Z in [-10.5, -3.5]
    cutters.append(
        bd.Pos(0, 0, -4.0)
        * bd.Box(9.6, spec.RAIL_LENGTH + 2.0, 4.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    cutters.append(
        bd.Pos(0, 0, -10.5)
        * bd.Box(23.0, spec.RAIL_LENGTH + 2.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 2. +X Side T-slot channel (for L-foot attachment M8 flange bolt, centered at Z = -26 mm)
    #    Throat: X in [16.5, 20.5], Z in [-30.6, -21.4] (9.2 mm wide)
    #    Cavity: X in [10.0, 16.8], Z in [-36.5, -15.5] (21.0 mm tall)
    cutters.append(
        bd.Pos(16.5, 0, -26.0)
        * bd.Box(4.0, spec.RAIL_LENGTH + 2.0, 9.2, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    )
    cutters.append(
        bd.Pos(10.0, 0, -26.0)
        * bd.Box(6.8, spec.RAIL_LENGTH + 2.0, 21.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    )

    # 3. -X Side T-slot channel (for microinverter & grounding lug M8 bolts, symmetric!)
    cutters.append(
        bd.Pos(-16.5, 0, -26.0)
        * bd.Box(4.0, spec.RAIL_LENGTH + 2.0, 9.2, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER))
    )
    cutters.append(
        bd.Pos(-10.0, 0, -26.0)
        * bd.Box(6.8, spec.RAIL_LENGTH + 2.0, 21.0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER))
    )

    # 4. Central hollow weight-reduction box core (X in [-7.2, +7.2], Z in [-41.2, -13.3])
    cutters.append(
        bd.Pos(0, 0, -41.2)
        * bd.Box(14.4, spec.RAIL_LENGTH + 2.0, 27.9, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Subtle outer corner chamfers via 4 diagonal trims
    ch = 1.4
    for sx in (-1.0, 1.0):
        for sz, zc in ((-1.0, -h), (1.0, 0.0)):
            cutters.append(
                bd.Pos(sx * hw, 0, zc)
                * bd.Rot(0, 45, 0)
                * bd.Box(ch * 1.42, spec.RAIL_LENGTH + 2.0, ch * 1.42)
            )

    rail = (outer - cutters).solids()[0]
    rail.material = metals.aluminum()
    rail.material.pbr = rail.material.pbr.override(roughness=0.35, anisotropy=0.25)
    rail.color = spec.COLOR_RAIL_SILVER
    rail.label = "mounting_rail"
    return rail


@model
def rail_end_cap():
    """Black EPDM weatherproof end cap fitting flush on the +Y end of a mounting rail."""
    cap = bd.Pos(0, 0, 0) * bd.Box(
        spec.RAIL_W + 2.0, 14.0, spec.RAIL_H + 2.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MAX),
    )
    # Shift cap up by +1 mm so it wraps symmetrically around Z = [-44, 0] -> [-45, +1],
    # wait: keep top flush at Z=0 so it never interferes with anything resting on Z=0!
    cap = bd.Pos(0, 0, 0) * bd.Box(
        spec.RAIL_W + 1.6, 12.0, spec.RAIL_H + 0.8,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MAX),
    )
    # Trim top-outer bevel on the exposed +Y end face
    bevel = bd.Pos(0, 12.0, 0.0) * bd.Rot(45, 0, 0) * bd.Box(spec.RAIL_W + 4.0, 3.0, 3.0)
    cap = (cap - bevel).solids()[0]
    cap.material = plastics.rubber()
    cap.material.pbr = cap.material.pbr.override(roughness=0.82)
    cap.color = spec.COLOR_CLAMP_BLACK
    cap.label = "rail_end_cap"
    return cap


@model
def end_clamp():
    """Black anodized 30 mm residential end clamp with stainless M8 socket bolt & T-nut.

    Local frame: origin at (rail_center_X, module_edge_Y, rail_top_Z=0).
    Module frame sits in Y <= 0 (Z = 0..30 mm); clamp body sits in Y >= +0.2 mm with
    clamping finger reaching over the module top lip to Y = -9.0 mm at Z = 30.0..35.0 mm.
    """
    cw = spec.CLAMP_W           # 40.0 mm along X
    # 2D Z-profile in YZ plane (extruded along X from -20 to +20)
    # Clear of module side wall by 0.2 mm (Y >= 0.2 for Z < 30.0)
    pts = [
        (0.2, 0.0),
        (36.0, 0.0),
        (36.0, 18.0),
        (28.0, 22.0),
        (10.0, 22.0),
        (8.0, 35.0),
        (-spec.CLAMP_OVERLAP, 35.0),   # -9.0 mm engagement over module top lip
        (-spec.CLAMP_OVERLAP, 30.0),   # rests cleanly on module top at Z=30.0 mm
        (0.2, 30.0),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(-cw / 2.0, y, z) for y, z in pts], close=True)
    body = bd.extrude(bd.Face(wire), amount=cw, dir=(1, 0, 0))

    # M8 bolt through-hole at Y = 20.0 mm (cleanly centered on the bolt boss)
    bolt_y = 20.0
    bore = bd.Pos(0, bolt_y, -0.5) * bd.Cylinder(
        4.4, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    body = (body - bore).solids()[0]
    body.material = materials.anodized("black")
    body.color = spec.COLOR_CLAMP_BLACK
    body.label = "end_clamp_body"

    # Stainless M8 socket head cap bolt (head sits on Z=22.0, shank runs down to Z=-9.5 inside rail T-slot)
    head = bd.Pos(0, bolt_y, 22.0) * bd.Cylinder(
        6.5, 7.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hex_socket = bd.Pos(0, bolt_y, 25.5) * _hex_prism_z(6.0, 4.5)
    shank = bd.Pos(0, bolt_y, -9.5) * bd.Cylinder(
        3.9, 31.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bolt = ((head - hex_socket) + shank).solids()[0]
    bolt.material = metals.stainless()
    bolt.color = "#C8CFD8"
    bolt.label = "end_clamp_bolt"

    # Stainless T-slot nut inside rail top T-channel (X in [-10.8, +10.8], Z in [-9.8, -4.2], clear of cavity!)
    tnut = bd.Pos(0, bolt_y, -9.8) * bd.Box(
        21.2, 16.0, 5.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tnut_hole = bd.Pos(0, bolt_y, -10.0) * bd.Cylinder(
        4.0, 6.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tnut = (tnut - tnut_hole).solids()[0]
    tnut.material = metals.stainless()
    tnut.color = "#C2C9D2"
    tnut.label = "end_clamp_tnut"

    return bd.Compound(children=[body, bolt, tnut], label="end_clamp")


@model
def l_foot_flashing():
    """Serrated roof-attachment L-foot, waterproof shingle flashing, EPDM collar, & stainless bolts.

    Local frame: origin at (rail_center_X, rafter_Y, rail_top_Z=0).
    Vertical L-foot leg bears against the +X side of the rail (X = +20.0 mm) and secures to
    the +X side T-slot at Z = -26.0 mm. Flashing base sits at Z = -97.2 .. -96.0 mm.
    """
    rx = spec.RAIL_W / 2.0      # 20.0 mm (+X rail outer wall)
    z_foot_bot = -92.0          # Top of EPDM flashing collar
    z_flash_top = -96.0         # Top of aluminum flashing plate
    z_flash_bot = z_flash_top - spec.FLASHING_T   # -97.2 mm (roof deck datum!)

    # 1. Extruded L-foot bracket (width 42 mm along Y, thickness 7.5 mm)
    #    Vertical leg: X = 20.0 .. 27.5, Z = -92.0 .. -10.0
    #    Horizontal foot: X = 20.0 .. 66.0, Z = -92.0 .. -84.5
    pts = [
        (rx, z_foot_bot),
        (rx + 46.0, z_foot_bot),
        (rx + 46.0, z_foot_bot + 7.5),
        (rx + 10.5, z_foot_bot + 7.5),
        (rx + 7.5, z_foot_bot + 10.5),
        (rx + 7.5, -10.0),
        (rx, -10.0),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, -21.0, z) for x, z in pts], close=True)
    lfoot = bd.extrude(bd.Face(wire), amount=42.0, dir=(0, 1, 0))

    # Vertical adjustment slot in vertical leg (centered at Z = -26.0 mm, height 28 mm, width 9.2 mm)
    v_slot = bd.Pos(rx - 0.5, 0, -26.0) * bd.Box(
        9.0, 9.2, 26.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )
    # Lag bolt hole in horizontal foot at X = rx + 26.0 = 46.0 mm
    lag_x = rx + 26.0
    lag_hole = bd.Pos(lag_x, 0, z_foot_bot - 0.5) * bd.Cylinder(
        5.2, 9.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lfoot = (lfoot - [v_slot, lag_hole]).solids()[0]
    lfoot.material = materials.anodized("black")
    lfoot.color = spec.COLOR_CLAMP_BLACK
    lfoot.label = "l_foot"

    # 2. Stainless M8 rail-attachment hex flange bolt + T-nut (at Z = -26.0 mm along X)
    #    Bolt head on +X side of L-foot (X = 27.5 .. 34.5), shank enters +X side T-slot (X = 11.0 .. 27.5)
    f_flange = bd.Pos(rx + 7.5, 0, -26.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        9.0, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    f_hex = bd.Pos(rx + 9.5, 0, -26.0) * bd.Rot(0, 90, 0) * _hex_prism_z(13.0, 5.5)
    f_shank = bd.Pos(11.0, 0, -26.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        3.9, rx + 7.5 - 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rail_bolt = (f_flange + f_hex + f_shank).solids()[0]
    rail_bolt.material = metals.stainless()
    rail_bolt.color = "#C8CFD8"
    rail_bolt.label = "l_foot_rail_bolt"

    # Side T-nut inside rail +X T-channel (X in [10.6, 16.0], Z in [-35.5, -16.5])
    s_tnut = bd.Pos(10.6, 0, -26.0) * bd.Box(
        5.4, 16.0, 19.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )
    s_hole = bd.Pos(10.4, 0, -26.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        4.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    side_tnut = (s_tnut - s_hole).solids()[0]
    side_tnut.material = metals.stainless()
    side_tnut.color = "#C2C9D2"
    side_tnut.label = "l_foot_tnut"

    # 3. Waterproof painted aluminum roof flashing plate (centered at lag_x, Z = -97.2 .. -96.0)
    flashing = bd.Pos(lag_x, 0, z_flash_bot) * bd.Box(
        spec.FLASHING_L, spec.FLASHING_W, spec.FLASHING_T,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    flashing_bore = bd.Pos(lag_x, 0, z_flash_bot - 0.5) * bd.Cylinder(
        5.2, spec.FLASHING_T + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    flashing = (flashing - flashing_bore).solids()[0]
    flashing.material = materials.powder_coat("RAL7016", finish="satin", substrate=metals.aluminum())
    flashing.color = spec.COLOR_FLASHING
    flashing.label = "roof_flashing"

    # 4. Raised waterproof EPDM sealing collar cone (Z = -96.0 .. -92.0) between flashing & L-foot
    collar = bd.Pos(lag_x, 0, z_flash_top) * bd.Cone(
        22.0, 15.0, z_foot_bot - z_flash_top,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    collar_bore = bd.Pos(lag_x, 0, z_flash_top - 0.5) * bd.Cylinder(
        5.2, (z_foot_bot - z_flash_top) + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    collar = (collar - collar_bore).solids()[0]
    collar.material = plastics.rubber()
    collar.material.pbr = collar.material.pbr.override(roughness=0.82)
    collar.color = spec.COLOR_GASKET
    collar.label = "epdm_collar"

    # 5. Stainless M8/5/16" roof lag bolt + bonded sealing washer resting on L-foot horizontal leg
    w_z = z_foot_bot + 7.5      # -84.5 mm
    washer = bd.Pos(lag_x, 0, w_z) * bd.Cylinder(
        10.5, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lag_hex = bd.Pos(lag_x, 0, w_z + 2.5) * _hex_prism_z(13.0, 6.0)
    # Lag shank extends cleanly down through L-foot, collar, and flashing to Z = -97.2 mm (flush at roof surface)
    lag_shank = bd.Pos(lag_x, 0, z_flash_bot) * bd.Cylinder(
        4.6, w_z - z_flash_bot, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lag_bolt = (washer + lag_hex + lag_shank).solids()[0]
    lag_bolt.material = metals.stainless()
    lag_bolt.color = "#C8CFD8"
    lag_bolt.label = "roof_lag_bolt"

    return bd.Compound(
        children=[lfoot, rail_bolt, side_tnut, flashing, collar, lag_bolt],
        label="l_foot_flashing",
    )


@model
def microinverter():
    """Residential MLPE finned die-cast aluminum microinverter mounted on the -X side of upper rail.

    Local frame: origin at (rail_center_X, 0, rail_top_Z=0).
    Mounting flange sits flush against -X face of rail (X = -20.0 mm) and bolts into the
    -X side T-slot at Z = -26.0 mm. Body sits cleanly at X = [-205, -30], Z = [-41, -11].
    """
    rx = -spec.RAIL_W / 2.0     # -20.0 mm (-X face of upper rail)
    z_ctr = -26.0

    # Die-cast main housing body (172 mm along X, 212 mm along Y, 28 mm along Z)
    body_x1 = rx - 14.0         # -34.0 mm (leaves clean 14 mm bracket neck clearance from rail)
    body_x0 = body_x1 - spec.MI_W   # -209.0 mm
    main_box = bd.Pos(body_x0, 0, z_ctr) * bd.Box(
        spec.MI_W, spec.MI_L, spec.MI_H,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )

    # Cut longitudinal cooling-fin channels on top (+Z) and bottom (-Z) faces
    fin_cuts = []
    for fy in range(-84, 85, 14):
        fin_cuts.append(
            bd.Pos(body_x0 + 8.0, float(fy), z_ctr + spec.MI_H / 2.0 - 5.5)
            * bd.Box(spec.MI_W - 16.0, 6.5, 6.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
        )
        fin_cuts.append(
            bd.Pos(body_x0 + 8.0, float(fy), z_ctr - spec.MI_H / 2.0 - 0.5)
            * bd.Box(spec.MI_W - 16.0, 6.5, 6.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
        )

    # Integrated side mounting bridge ears reaching from body_x1 (-34 mm) to rail -X wall (-20 mm)
    ears = []
    for ey in (-65.0, 65.0):
        ear = bd.Pos(body_x1 - 2.0, ey, z_ctr) * bd.Box(
            16.0, 32.0, 22.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
        )
        # Step recess for flange bolt head on -X side of ear
        ear_cut = bd.Pos(body_x1 - 2.5, ey, z_ctr) * bd.Box(
            10.5, 22.0, 24.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
        )
        # Bolt through-bore in mounting ear flange (X = -26..-20)
        ear_bore = bd.Pos(rx - 7.0, ey, z_ctr) * bd.Rot(0, 90, 0) * bd.Cylinder(
            4.4, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        ears.append((ear - ear_cut) - ear_bore)

    housing = ((main_box - fin_cuts) + ears[0] + ears[1]).solids()[0]
    housing.material = materials.powder_coat("RAL7016", finish="matte", substrate=metals.aluminum())
    housing.color = spec.COLOR_MI_BODY
    housing.label = "microinverter_housing"

    # Twin DC input bulkhead connectors on -X face (facing solar panel MC4 harness)
    dc_ports = []
    for idx, dy in enumerate((-32.0, 32.0)):
        port = bd.Pos(body_x0, dy, z_ctr) * bd.Rot(0, -90, 0) * bd.Cylinder(
            8.0, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        port.material = materials.connector_housing("black")
        port.color = spec.COLOR_JBOX
        port.label = f"mi_dc_port_{idx + 1}"
        dc_ports.append(port)

    # AC trunk output connector on +Y end
    ac_port = bd.Pos((body_x0 + body_x1) / 2.0, spec.MI_L / 2.0, z_ctr) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        10.5, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ac_port.material = materials.connector_housing("black")
    ac_port.color = spec.COLOR_JBOX
    ac_port.label = "mi_ac_trunk_port"

    # Two stainless M8 rail-mounting bolts & T-nuts into -X side T-slot of upper rail
    hardware = []
    for idx, ey in enumerate((-65.0, 65.0)):
        b_head = bd.Pos(rx - 6.0, ey, z_ctr) * bd.Rot(0, -90, 0) * _hex_prism_z(13.0, 5.5)
        b_shank = bd.Pos(rx - 6.0, ey, z_ctr) * bd.Rot(0, 90, 0) * bd.Cylinder(
            3.9, 15.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        bolt = (b_head + b_shank).solids()[0]
        bolt.material = metals.stainless()
        bolt.color = "#C8CFD8"
        bolt.label = f"mi_mount_bolt_{idx + 1}"

        tn = bd.Pos(-16.0, ey, z_ctr) * bd.Box(
            5.4, 16.0, 19.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
        )
        tn_h = bd.Pos(-16.2, ey, z_ctr) * bd.Rot(0, 90, 0) * bd.Cylinder(
            4.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        tnut = (tn - tn_h).solids()[0]
        tnut.material = metals.stainless()
        tnut.color = "#C2C9D2"
        tnut.label = f"mi_mount_tnut_{idx + 1}"
        hardware.extend([bolt, tnut])

    return bd.Compound(
        children=[housing, *dc_ports, ac_port, *hardware],
        label="microinverter",
    )


@model
def grounding_lug():
    """Tin-plated lay-in equipment grounding lug bolted onto the -X side of lower rail."""
    rx = -spec.RAIL_W / 2.0     # -20.0 mm
    z_ctr = -26.0

    # Lug U-channel body extending outward along -X from -20 to -42 mm
    lug_outer = bd.Pos(rx, 0, z_ctr) * bd.Box(
        22.0, 16.0, 18.0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER)
    )
    wire_channel = bd.Pos(rx - 14.0, 0, z_ctr + 3.0) * bd.Box(
        8.5, 18.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    lug = (lug_outer - wire_channel).solids()[0]
    lug.material = metals.aluminum()
    lug.color = "#D4DAE2"
    lug.label = "grounding_lug_body"

    # Copper wire clamping set-screw on top
    screw = bd.Pos(rx - 14.0, 0, z_ctr + 9.0) * _hex_prism_z(10.0, 6.0)
    screw.material = metals.stainless()
    screw.color = "#C8CFD8"
    screw.label = "grounding_set_screw"

    # Rail-mounting T-nut inside -X T-slot (X in [-16.0, -10.6])
    tn = bd.Pos(-16.0, 0, z_ctr) * bd.Box(
        5.4, 14.0, 19.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )
    tn.material = metals.stainless()
    tn.color = "#C2C9D2"
    tn.label = "grounding_tnut"

    return bd.Compound(children=[lug, screw, tn], label="grounding_lug")


@model
def roof_deck_section():
    """Cutaway residential roof deck with layered architectural shingles, sheathing, & rafters.

    Top shingle datum sits at Z = -97.2 mm (exact mating plane of the 4 waterproof flashings).
    Two structural roof rafters align directly beneath the L-foot lag bolts at Y = +/-440 mm.
    """
    z_top = -97.2               # Exact mating plane for flashing undersides
    deck_l = 2120.0             # Along X (slope direction)
    deck_w = 1600.0             # Along Y (horizontal across roof)
    shingle_base_t = 8.0
    sheathing_t = 18.0          # 3/4" structural plywood roof decking
    rafter_h = 115.0            # Cutaway 2x6 nominal rafter depth
    rafter_w = 45.0             # 45 mm rafter width

    # Architectural overlapping shingle courses (12 courses along X, stepped 3.5 mm ridge detail)
    # Keep top surface of the flashing-bearing plane strictly <= z_top (-97.2 mm)!
    shingle_slab = bd.Pos(0, 0, z_top) * bd.Box(
        deck_l, deck_w, shingle_base_t,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    # Cut shallow horizontal shadow-line reveals across the shingle surface (Z = z_top - 2.2 .. z_top)
    reveal_cuts = []
    n_courses = 13
    course_pitch = deck_l / n_courses
    for i in range(1, n_courses):
        cx = -deck_l / 2.0 + i * course_pitch
        # Horizontal course shadow groove
        reveal_cuts.append(
            bd.Pos(cx, 0, z_top + 0.1)
            * bd.Box(3.5, deck_w + 2.0, 2.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
        )
        # Staggered vertical tab cutouts between courses
        offset_y = 140.0 if (i % 2 == 0) else 0.0
        for ty in range(-700, 750, 280):
            y_pos = float(ty) + offset_y
            if abs(y_pos) < deck_w / 2.0 - 30.0:
                reveal_cuts.append(
                    bd.Pos(cx - course_pitch / 2.0, y_pos, z_top + 0.1)
                    * bd.Box(course_pitch, 4.0, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
                )

    shingles = (shingle_slab - reveal_cuts).solids()[0]
    shingles.material = plastics.rubber()
    shingles.material.pbr = shingles.material.pbr.override(roughness=0.92)
    shingles.color = spec.COLOR_ROOF_DECK
    shingles.label = "roof_shingles"

    # Structural plywood roof sheathing underneath shingles
    z_sheath_top = z_top - shingle_base_t
    sheathing = bd.Pos(0, 0, z_sheath_top) * bd.Box(
        deck_l, deck_w, sheathing_t,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    sheathing.material = wood.pine()
    sheathing.material.pbr = sheathing.material.pbr.override(roughness=0.78)
    sheathing.color = "#C9A574"
    sheathing.label = "roof_sheathing"

    # Two structural timber rafters directly under L-foot lag bolts (Y = +/-440 mm) + outer trim rafters
    z_rafter_top = z_sheath_top - sheathing_t
    rafter_proto = bd.Pos(0, 0, z_rafter_top) * bd.Box(
        deck_l, rafter_w, rafter_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    rafter_proto.material = wood.spruce()
    rafter_proto.material.pbr = rafter_proto.material.pbr.override(roughness=0.75)
    rafter_proto.color = "#B38A58"

    rafters = []
    for name, ry in (("rafter_left", -spec.LFOOT_Y_POS), ("rafter_right", spec.LFOOT_Y_POS)):
        r = bd.Pos(0, ry, 0) * rafter_proto
        r.label = name
        rafters.append(r)

    return bd.Compound(
        children=[shingles, sheathing, *rafters],
        label="roof_deck_section",
    )


@model
def racking_assembly():
    """Complete flat roof-racking hardware assembly (rails, caps, 4 end clamps, 4 L-feet, microinverter, lug)."""
    rail = mounting_rail().shape
    cap = rail_end_cap().shape
    clamp = end_clamp().shape
    lfoot = l_foot_flashing().shape
    mi = microinverter().shape
    lug = grounding_lug().shape

    children = []
    hw = spec.MODULE_WIDTH / 2.0        # 567.0 mm
    hl_rail = spec.RAIL_LENGTH / 2.0    # 660.0 mm

    for r_name, rx in (("lower", -spec.RAIL_X_POS), ("upper", spec.RAIL_X_POS)):
        r = bd.Pos(rx, 0, 0) * rail
        r.label = f"rail_{r_name}"
        children.append(r)

        # EPDM rail end caps at +/- 660 mm
        cap_pos = bd.Pos(rx, hl_rail, 0) * cap
        cap_pos.label = f"rail_cap_{r_name}_north"
        cap_neg = bd.Pos(rx, -hl_rail, 0) * bd.Rot(0, 0, 180) * cap
        cap_neg.label = f"rail_cap_{r_name}_south"
        children.extend([cap_pos, cap_neg])

        # Module end clamps at Y = +/- 567 mm
        cl_north = bd.Pos(rx, hw, 0) * clamp
        cl_north.label = f"end_clamp_{r_name}_north"
        cl_south = bd.Pos(rx, -hw, 0) * bd.Rot(0, 0, 180) * clamp
        cl_south.label = f"end_clamp_{r_name}_south"
        children.extend([cl_north, cl_south])

        # Roof attachment L-feet + flashings aligned over rafters at Y = +/- 440 mm
        for s_name, ry in (("south", -spec.LFOOT_Y_POS), ("north", spec.LFOOT_Y_POS)):
            lf = bd.Pos(rx, ry, 0) * lfoot
            lf.label = f"l_foot_{r_name}_{s_name}"
            children.append(lf)

    # Microinverter mounted on -X side of upper rail (X = +420 mm, Y = 0)
    mi_placed = bd.Pos(spec.RAIL_X_POS, 0, 0) * mi
    mi_placed.label = "microinverter"
    children.append(mi_placed)

    # Equipment grounding lug mounted on -X side of lower rail near north end (X = -420, Y = +630)
    lug_placed = bd.Pos(-spec.RAIL_X_POS, 630.0, 0) * lug
    lug_placed.label = "grounding_lug"
    children.append(lug_placed)

    return bd.Compound(children=children, label="racking_assembly")


if __name__ == "__main__":
    racking_assembly()
    roof_deck_section()
