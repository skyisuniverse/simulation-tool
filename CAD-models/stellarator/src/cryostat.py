"""Outer toroidal vacuum cryostat, cryo-feed manifold, support legs, and floor plinth.

Architecture:
- 72-deg double-wall toroidal stainless-steel cryostat sectors (3 of 5 shown in cutaway,
  all 5 in full enclosed stellarator), with external circumferential & radial stiffening ribs
  and exact circular penetrations for all 5 diagnostic/heating/cryopump ports per sector.
- 10 inner cryogenic CSR pedestal columns (R=1110 mm, phi=18 & 54 deg per period) grounding
  the 5-lobed Central Support Ring straight through thermal-break ports in the cryostat floor
  down to the Torus Hall steel foundation base plinth ring (Z=-1960..-1850 mm).
- Outer cryostat support columns (R=2940 mm) under every installed cryostat sector.
- Upper liquid-helium cryogenic distribution manifold ring with stanchions on the cryostat deck.
"""

import math

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, memo

from lib import spec
from ports import port_clearance_cutters_period

CSR_PEDESTAL_R = 1110.0         # Sits squarely under CSR lower flange (Z=-390) at phi=18, 54 deg
CSR_PEDESTAL_RAD = 58.0         # OD = 116 mm cryo thermal-break column
CSR_PEDESTAL_ANGLES = (18.0, 54.0)

OUTER_LEG_R = 2940.0            # Outer cryostat column radius on base plinth [960, 3160]
OUTER_LEG_RAD = 88.0            # OD = 176 mm heavy outer cryostat structural leg

CRYO_RING_R = 1180.0            # Upper liquid-He cryogenic manifold ring radius
CRYO_RING_Z = 1585.0            # Centerline Z above top deck (1360)
CRYO_RING_RAD = 54.0            # OD = 108 mm cryo supply manifold


@memo
def _build_cryostat_sector_solid() -> bd.Solid:
    """Build one 72-deg stainless-steel cryostat sector with stiffening ribs and port cutouts."""
    r_in = spec.CRYO_INNER_R
    t_in = spec.CRYO_INNER_WALL_THK
    r_out = spec.CRYO_OUTER_R
    t_out = spec.CRYO_OUTER_WALL_THK
    hz = spec.CRYO_HALF_Z
    t_end = spec.CRYO_ENDPLATE_THK

    # Hollow toroidal box cross-section in XZ plane (Y=0) revolved 72 deg around Z
    outer_box = bd.Face(
        bd.Wire.make_polygon(
            [
                (r_in, 0.0, -hz),
                (r_out, 0.0, -hz),
                (r_out, 0.0, hz),
                (r_in, 0.0, hz),
            ],
            close=True,
        )
    )
    inner_cav = bd.Face(
        bd.Wire.make_polygon(
            [
                (r_in + t_in, 0.0, -(hz - t_end)),
                (r_out - t_out, 0.0, -(hz - t_end)),
                (r_out - t_out, 0.0, hz - t_end),
                (r_in + t_in, 0.0, hz - t_end),
            ],
            close=True,
        )
    )
    shell = bd.revolve(outer_box - inner_cav, bd.Axis.Z, spec.PERIOD_DEG).solids()[0]

    # External circumferential stiffening rings on outer cylindrical wall (clear of all ports!)
    rib_z_levels = (-1080.0, -310.0, 310.0, 1080.0)
    rib_w = 54.0
    rib_h = 46.0
    for rz in rib_z_levels:
        rf = bd.Face(
            bd.Wire.make_polygon(
                [
                    (r_out - 2.0, 0.0, rz - rib_h / 2.0),
                    (r_out + rib_w, 0.0, rz - rib_h / 2.0 + 6.0),
                    (r_out + rib_w, 0.0, rz + rib_h / 2.0 - 6.0),
                    (r_out - 2.0, 0.0, rz + rib_h / 2.0),
                ],
                close=True,
            )
        )
        shell = shell + bd.revolve(rf, bd.Axis.Z, spec.PERIOD_DEG).solids()[0]

    # Top and bottom beveled perimeter crown flanges
    for z_sign in (-1.0, 1.0):
        z_base = z_sign * hz
        z_in = z_sign * (hz - 90.0)
        cf = bd.Face(
            bd.Wire.make_polygon(
                [
                    (r_out - 2.0, 0.0, min(z_base, z_in)),
                    (r_out + 62.0, 0.0, min(z_base, z_in)),
                    (r_out + 62.0, 0.0, max(z_base, z_in)),
                    (r_out - 2.0, 0.0, max(z_base, z_in)),
                ],
                close=True,
            )
        )
        shell = shell + bd.revolve(cf, bd.Axis.Z, spec.PERIOD_DEG).solids()[0]

    # Radial top-deck structural stiffener fins (at 6, 36, 66 deg -> completely clear of ports at 52 deg!)
    fin_h = 64.0
    fin_thk = 32.0
    fin_r0 = r_in + 60.0
    fin_r1 = r_out - 40.0
    fin_len = fin_r1 - fin_r0
    fin_rmid = 0.5 * (fin_r0 + fin_r1)
    for ang_deg in (6.0, 36.0, 66.0):
        fin = (
            bd.Rot(0, 0, ang_deg)
            * bd.Pos(fin_rmid, 0, hz + fin_h / 2.0 - 2.0)
            * bd.Box(fin_len, fin_thk, fin_h + 4.0)
        )
        shell = shell + fin

    # Subtract exact clearance holes for all 5 vacuum ports in this period
    cutters = list(port_clearance_cutters_period())

    # Subtract exact circular penetrations in bottom deck for the 2 inner CSR pedestal columns
    for ang_deg in CSR_PEDESTAL_ANGLES:
        phi = math.radians(ang_deg)
        cx, cy = CSR_PEDESTAL_R * math.cos(phi), CSR_PEDESTAL_R * math.sin(phi)
        ped_cut = bd.Pos(cx, cy, -hz) * bd.Cylinder(CSR_PEDESTAL_RAD + 3.0, 260.0)
        cutters.append(ped_cut)

    sector = shell - cutters
    sols = sector.solids()
    assert len(sols) == 1, f"Expected 1 cryostat sector solid, got {len(sols)}"
    assert sols[0].is_valid, "Cryostat sector solid is invalid"
    return sols[0]


@memo
def _build_base_plinth_solid() -> bd.Solid:
    """Build the heavy circular steel foundation plinth ring sitting at FLOOR_Z."""
    z0 = spec.FLOOR_Z
    z1 = spec.FLOOR_Z + spec.BASE_RING_HEIGHT
    r0 = spec.BASE_RING_INNER_R
    r1 = spec.BASE_RING_OUTER_R
    ch = 18.0

    prof = bd.Face(
        bd.Wire.make_polygon(
            [
                (r0, 0.0, z0),
                (r1, 0.0, z0),
                (r1, 0.0, z1 - ch),
                (r1 - ch, 0.0, z1),
                (r0 + ch, 0.0, z1),
                (r0, 0.0, z1 - ch),
            ],
            close=True,
        )
    )
    ring = bd.revolve(prof, bd.Axis.Z, 360.0).solids()[0]

    # 10 outer radial seismic anchor lugs around the plinth perimeter
    lugs = []
    for k in range(2 * spec.N_FP):
        ang = k * spec.HALF_PERIOD_DEG + 18.0
        lug = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r1 + 55.0, 0, z0 + 42.0)
            * bd.Box(130.0, 140.0, 84.0)
        )
        lugs.append(lug)
    for l in lugs:
        ring = ring + l
    return ring.solids()[0]


@memo
def _build_support_leg_prototypes() -> tuple[bd.Solid, bd.Solid]:
    """Build (inner_csr_pedestal, outer_cryo_column) standing cleanly on base plinth top."""
    z_plinth_top = spec.FLOOR_Z + spec.BASE_RING_HEIGHT  # -1850 mm

    # 1. Inner CSR thermal-break pedestal: Z from -1850 up to CSR bottom flange (-390 mm)
    z_csr_bot = -spec.CSR_HALF_Z
    h_in = z_csr_bot - z_plinth_top  # 1460 mm
    shaft_in = bd.Pos(0, 0, z_plinth_top + h_in / 2.0) * bd.Cylinder(CSR_PEDESTAL_RAD, h_in - 0.4)
    # Foot flange on plinth + head flange under CSR + mid thermal-break collar below cryostat
    foot_in = bd.Pos(0, 0, z_plinth_top + 22.2) * bd.Cylinder(CSR_PEDESTAL_RAD + 34.0, 44.0)
    head_in = bd.Pos(0, 0, z_csr_bot - 22.2) * bd.Cylinder(CSR_PEDESTAL_RAD + 26.0, 44.0)
    # Thermal-break vacuum bellows collar situated just below cryostat bottom deck (-1360)
    boot_in = bd.Pos(0, 0, -spec.CRYO_HALF_Z - 58.0) * bd.Cylinder(CSR_PEDESTAL_RAD + 28.0, 72.0)
    inner_ped = (shaft_in + foot_in + head_in + boot_in).solids()[0]

    # 2. Outer cryostat support column: Z from -1850 up to cryostat bottom deck (-1360 mm)
    z_cryo_bot = -spec.CRYO_HALF_Z
    h_out = z_cryo_bot - z_plinth_top  # 490 mm
    shaft_out = bd.Pos(0, 0, z_plinth_top + h_out / 2.0) * bd.Cylinder(OUTER_LEG_RAD, h_out - 0.4)
    foot_out = bd.Pos(0, 0, z_plinth_top + 28.2) * bd.Cylinder(OUTER_LEG_RAD + 48.0, 56.0)
    head_out = bd.Pos(0, 0, z_cryo_bot - 24.2) * bd.Cylinder(OUTER_LEG_RAD + 42.0, 48.0)
    # 4 stiffening gusset fins around outer leg base
    outer_leg = shaft_out + foot_out + head_out
    for k in range(4):
        g = (
            bd.Rot(0, 0, k * 90.0)
            * bd.Pos(OUTER_LEG_RAD + 18.0, 0, z_plinth_top + 110.0)
            * bd.Box(48.0, 22.0, 140.0)
        )
        outer_leg = outer_leg + g
    outer_leg_sol = outer_leg.solids()[0]
    return inner_ped, outer_leg_sol


@memo
def _build_cryo_manifold_sector() -> tuple[bd.Solid, list[bd.Solid]]:
    """Build one 72-deg arc of the upper liquid-He cryogenic distribution ring + 2 stanchions."""
    # Circular cross-section in XZ plane revolved 72 deg around Z
    prof = bd.Face(
        bd.Wire(
            [
                bd.Edge.make_circle(
                    CRYO_RING_RAD,
                    bd.Plane(origin=(CRYO_RING_R, 0.0, CRYO_RING_Z), z_dir=(0, 1, 0)),
                )
            ]
        )
    )
    arc = bd.revolve(prof, bd.Axis.Z, spec.PERIOD_DEG).solids()[0]

    # End bolted flange rings at 0.3 deg and 71.7 deg so cutaway ends look finished!
    for end_ang in (0.4, spec.PERIOD_DEG - 0.4):
        fl_p = bd.Face(
            bd.Wire(
                [
                    bd.Edge.make_circle(
                        CRYO_RING_RAD + 24.0,
                        bd.Plane(origin=(CRYO_RING_R, 0.0, CRYO_RING_Z), z_dir=(0, 1, 0)),
                    )
                ]
            )
        )
        fl = bd.Rot(0, 0, end_ang - 0.4) * bd.revolve(fl_p, bd.Axis.Z, 0.8).solids()[0]
        arc = arc + fl
    arc_sol = arc.solids()[0]

    # 2 vertical support stanchions at phi = 18 & 54 deg from cryostat top deck (1360) to pipe underside
    stanchions = []
    z_deck = spec.CRYO_HALF_Z
    z_top = CRYO_RING_Z - CRYO_RING_RAD + 10.0
    h = z_top - z_deck
    for ang_deg in CSR_PEDESTAL_ANGLES:
        phi = math.radians(ang_deg)
        sx, sy = CRYO_RING_R * math.cos(phi), CRYO_RING_R * math.sin(phi)
        raw_post = bd.Pos(sx, sy, z_deck + h / 2.0 + 0.2) * bd.Cylinder(26.0, h - 0.2)
        base_pad = bd.Pos(sx, sy, z_deck + 12.2) * bd.Cylinder(48.0, 24.0)
        st = (raw_post + base_pad) - arc_sol
        stanchions.append(sorted(st.solids(), key=lambda s: s.volume, reverse=True)[0])

    # Cryogenic LHe feed turret & jumper tap at phi = 28 deg (clear of 36 deg fin, 18 deg post & 52 deg port)
    phi_tap = math.radians(28.0)
    r_turret = 1500.0
    tx, ty = r_turret * math.cos(phi_tap), r_turret * math.sin(phi_tap)
    turret_h = 150.0
    turret_body = bd.Pos(tx, ty, z_deck + turret_h / 2.0 + 0.2) * bd.Cylinder(62.0, turret_h - 0.2)
    turret_fl = bd.Pos(tx, ty, z_deck + 14.2) * bd.Cylinder(88.0, 28.0)
    turret_cap = bd.Pos(tx, ty, z_deck + turret_h - 10.0) * bd.Cylinder(76.0, 20.0)
    turret = (turret_body + turret_fl + turret_cap).solids()[0]

    # Radial-to-vertical cryo transfer jumper connecting the blue manifold arc into the feed turret
    r_j0 = CRYO_RING_R
    j_pts = [
        (r_j0 * math.cos(phi_tap), r_j0 * math.sin(phi_tap), CRYO_RING_Z),
        (tx, ty, CRYO_RING_Z),
        (tx, ty, z_deck + turret_h - 12.0),
    ]
    j_horiz = (
        bd.Rot(0, 0, 28.0)
        * bd.Pos(0.5 * (r_j0 + r_turret), 0, CRYO_RING_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(26.0, r_turret - r_j0)
    )
    j_elbow = bd.Pos(tx, ty, CRYO_RING_Z) * bd.Sphere(26.0)
    j_drop_h = CRYO_RING_Z - (z_deck + turret_h - 12.0)
    j_drop = bd.Pos(tx, ty, CRYO_RING_Z - j_drop_h / 2.0) * bd.Cylinder(26.0, j_drop_h)
    raw_jumper = j_horiz + j_elbow + j_drop
    # Trim cleanly against arc_sol and turret so 0.000 mm^3 overlap
    jumper_trim = raw_jumper - arc_sol - turret
    jumper = sorted(jumper_trim.solids(), key=lambda s: s.volume, reverse=True)[0]
    stanchions.extend([turret, jumper])
    return arc_sol, stanchions


@model
def cryostat_sector():
    """Single 72-deg stainless-steel outer cryostat sector with port & pedestal cutouts."""
    body = _build_cryostat_sector_solid()
    body.label = "cryostat_sector"
    body.material = materials.brushed(substrate=metals.stainless())
    body.material.pbr = body.material.pbr.override(roughness=0.34, metalness=0.86)
    body.color = spec.COLOR_CRYOSTAT
    return body


def build_cryostat_and_supports(num_cryo_sectors: int = spec.DEFAULT_CRYO_SECTORS) -> bd.Compound:
    """Assemble the outer cryostat sectors, base plinth, all 10 CSR pedestals, outer legs, and cryo ring."""
    sec_shape = cryostat_sector().shape
    plinth = _build_base_plinth_solid()
    plinth.label = "base_plinth_ring"
    plinth.material = materials.powder_coat("RAL7016", finish="satin")
    plinth.color = spec.COLOR_BASE_RING

    inner_ped, outer_leg = _build_support_leg_prototypes()
    inner_ped.label = "csr_pedestal_column"
    inner_ped.material = materials.powder_coat("RAL7016", finish="satin")
    inner_ped.color = spec.COLOR_SUPPORT_LEG

    outer_leg.label = "outer_cryo_column"
    outer_leg.material = materials.powder_coat("RAL7016", finish="satin")
    outer_leg.color = spec.COLOR_SUPPORT_LEG

    cryo_arc, cryo_posts = _build_cryo_manifold_sector()
    cryo_arc.label = "helium_manifold_arc"
    cryo_arc.material = materials.anodized("#2563eb")
    cryo_arc.color = spec.COLOR_CRYO_FEED
    post_specs = [
        ("manifold_stanchion_1", materials.brushed(substrate=metals.stainless()), spec.COLOR_CRYO_RIB),
        ("manifold_stanchion_2", materials.brushed(substrate=metals.stainless()), spec.COLOR_CRYO_RIB),
        ("cryo_valve_turret", materials.brushed(substrate=metals.stainless()), spec.COLOR_PORT_FLANGE),
        ("helium_transfer_jumper", materials.anodized("#2563eb"), spec.COLOR_CRYO_FEED),
    ]
    for st, (lbl, mat, col) in zip(cryo_posts, post_specs):
        st.label = lbl
        st.material = mat
        st.color = col
    cryo_unit = bd.Compound(children=[cryo_arc, *cryo_posts], label="cryo_manifold_sector")

    # Active cryostat periods: for cutaway (3 sectors), install periods 1, 2, 3 (72..288 deg)
    # so period 0 exposes bare plasma+coils and period 4 exposes bare VV+ports+coils!
    if num_cryo_sectors <= 0:
        active_cryo = []
    elif num_cryo_sectors >= spec.N_FP:
        active_cryo = list(range(spec.N_FP))
    else:
        active_cryo = [p % spec.N_FP for p in range(1, 1 + num_cryo_sectors)]

    cryo_shells = []
    outer_legs = []
    cryo_rings = []
    for p in active_cryo:
        s_inst = bd.Rot(0, 0, p * spec.PERIOD_DEG) * sec_shape
        s_inst.label = f"cryostat_sector_{p + 1}"
        cryo_shells.append(s_inst)

        m_inst = bd.Rot(0, 0, p * spec.PERIOD_DEG) * cryo_unit
        m_inst.label = f"cryo_manifold_p{p + 1}"
        cryo_rings.append(m_inst)

        for k, ang_deg in enumerate(CSR_PEDESTAL_ANGLES):
            phi = math.radians(p * spec.PERIOD_DEG + ang_deg)
            lx, ly = OUTER_LEG_R * math.cos(phi), OUTER_LEG_R * math.sin(phi)
            l_inst = bd.Pos(lx, ly, 0) * bd.Rot(0, 0, p * spec.PERIOD_DEG + ang_deg) * outer_leg
            l_inst.label = f"outer_leg_p{p + 1}_{k + 1}"
            outer_legs.append(l_inst)

    # All 10 inner CSR pedestal columns support the full 360-deg Central Support Ring
    inner_legs = []
    for p in range(spec.N_FP):
        for k, ang_deg in enumerate(CSR_PEDESTAL_ANGLES):
            phi = math.radians(p * spec.PERIOD_DEG + ang_deg)
            px, py = CSR_PEDESTAL_R * math.cos(phi), CSR_PEDESTAL_R * math.sin(phi)
            p_inst = bd.Pos(px, py, 0) * inner_ped
            p_inst.label = f"csr_pedestal_p{p + 1}_{k + 1}"
            inner_legs.append(p_inst)

    top_children = [plinth, bd.Compound(children=inner_legs, label="csr_pedestals")]
    if cryo_shells:
        top_children.append(bd.Compound(children=cryo_shells, label="cryostat_vessel"))
        top_children.append(bd.Compound(children=cryo_rings, label="cryo_helium_manifold"))
        top_children.append(bd.Compound(children=outer_legs, label="outer_support_legs"))

    return bd.Compound(children=top_children, label="cryostat_and_supports")


@model
def cryostat_cutaway():
    """3-of-5-sector cutaway cryostat with plinth, all 10 CSR pedestals, outer legs, and He ring."""
    return build_cryostat_and_supports(num_cryo_sectors=spec.DEFAULT_CRYO_SECTORS)


@model
def cryostat_full():
    """Complete 360-deg 5-sector outer cryostat with plinth, all supports, and full He ring."""
    return build_cryostat_and_supports(num_cryo_sectors=spec.N_FP)


if __name__ == "__main__":
    cryostat_cutaway()
