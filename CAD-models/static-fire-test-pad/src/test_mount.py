"""Main Universal Static Fire Test Mount, 20 Articulated Hold-Down Clamps, and Modular Ship Adapter.

Supports:
  - Direct Super Heavy Booster (33-engine) static fires on the 20 articulated hold-down clamps.
  - Starship Upper Stage (6-engine) & Multi-Raptor cluster static fires via the lock-in
    Modular Ship Static Fire Adapter Ring (with integrated 6-axis load cells & RVac blast shrouds).

Models:
  - ship_adapter_ring: Modular Ship & Multi-Raptor static fire adapter deck.
  - main_test_stand: Elevated 6-leg box-girder test mount ring with 20 coupled hold-down clamps.
"""

import math
import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, gear_pair, mechanism_state

from lib import dimensions as D
from lib import materials as M
from lib.geo import cylinder_between, fuse_many


def _make_support_legs():
    """6 battered heavy steel concrete-filled columns with anchor baseplates and lateral X-bracing."""
    z_bot = D.MAIN_LEG_PLINTH_H      # 400 mm (top of concrete plinths)
    z_top = D.MOUNT_RING_Z_BOT       # 9,500 mm (underside of main ring)

    parts = []
    # Main battered columns + baseplates + gussets
    for fx, fy, tx, ty in D.MOUNT_LEG_COORDS:
        # Heavy square steel anchor baseplate resting flush on plinth (Z = 400..540)
        plate = bd.Pos(fx, fy, z_bot) * bd.Box(
            2200.0, 2200.0, 140.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        # Battered main column extending slightly past ends then trimmed flush to [z_bot, z_top]
        col = cylinder_between((fx, fy, z_bot), (tx, ty, z_top), D.MOUNT_LEG_RADIUS, extend_both=900.0)
        # Top bolster collar flange under ring
        cap = bd.Pos(tx, ty, z_top - 220.0) * bd.Cylinder(
            D.MOUNT_LEG_RADIUS + 260.0, 220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.extend([plate, col, cap])

    # Lateral horizontal tie beams & diagonal X-bracing linking the 3 West legs and 3 East legs
    for side_idx in (0, 3):  # 0..2 = West, 3..5 = East
        leg_list = D.MOUNT_LEG_COORDS[side_idx : side_idx + 3]

        def leg_pt(leg_tuple, frac):
            fx, fy, tx, ty = leg_tuple
            return (
                fx + (tx - fx) * frac,
                fy + (ty - fy) * frac,
                z_bot + (z_top - z_bot) * frac,
            )

        for i in range(2):  # Pair (0,1) and Pair (1,2)
            l_a = leg_list[i]
            l_b = leg_list[i + 1]
            # Mid-height and upper horizontal tie struts
            parts.append(cylinder_between(leg_pt(l_a, 0.45), leg_pt(l_b, 0.45), 280.0))
            parts.append(cylinder_between(leg_pt(l_a, 0.85), leg_pt(l_b, 0.85), 260.0))
            # Lower & upper diagonal X-braces
            parts.append(cylinder_between(leg_pt(l_a, 0.12), leg_pt(l_b, 0.45), 220.0))
            parts.append(cylinder_between(leg_pt(l_b, 0.12), leg_pt(l_a, 0.45), 220.0))
            parts.append(cylinder_between(leg_pt(l_a, 0.45), leg_pt(l_b, 0.85), 220.0))
            parts.append(cylinder_between(leg_pt(l_b, 0.45), leg_pt(l_a, 0.85), 220.0))

    raw = fuse_many(parts)
    # Trim cleanly to exact Z band [z_bot, z_top] so legs sit flush on plinths & under ring
    trim_box = bd.Pos(0.0, 0.0, z_bot) * bd.Box(
        24000.0, 20000.0, z_top - z_bot,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    trimmed = raw & trim_box
    M.apply_look(trimmed, M.structural_steel_dark, label="mount_legs_substructure")
    return trimmed


def _make_mount_ring_body():
    """Heavy 12-sided structural steel box-girder test mount ring (Z = 9,500..12,500 mm)."""
    z0 = D.MOUNT_RING_Z_BOT
    h = D.MOUNT_RING_HEIGHT
    r_bore = D.MOUNT_BORE_RADIUS + 140.0  # 4,740 mm (inner stainless liner occupies 4,600..4,740)

    # Core 12-sided structural drum
    outer_poly = bd.RegularPolygon(radius=D.MOUNT_OUTER_RADIUS - 350.0, side_count=12)
    core = bd.Pos(0, 0, z0) * bd.extrude(outer_poly, amount=h, dir=(0, 0, 1))

    # Top and bottom heavy steel flange collars
    top_flange = bd.Pos(0, 0, z0 + h - 260.0) * bd.extrude(
        bd.RegularPolygon(radius=D.MOUNT_OUTER_RADIUS + 100.0, side_count=12),
        amount=260.0,
        dir=(0, 0, 1),
    )
    bot_flange = bd.Pos(0, 0, z0) * bd.extrude(
        bd.RegularPolygon(radius=D.MOUNT_OUTER_RADIUS - 100.0, side_count=12),
        amount=260.0,
        dir=(0, 0, 1),
    )

    # 24 external radial structural stiffener web gussets around the ring perimeter
    gussets = []
    gusset_proto = bd.Pos(D.MOUNT_OUTER_RADIUS - 520.0, 0.0, z0 + 220.0) * bd.Box(
        960.0, 220.0, h - 440.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    for k in range(24):
        gussets.append(bd.Rot(0, 0, k * 15.0) * gusset_proto)

    ring = fuse_many([core, top_flange, bot_flange, *gussets])
    # Bore out clean circular exhaust opening
    bore_cut = bd.Pos(0, 0, z0 - 100.0) * bd.Cylinder(
        r_bore, h + 200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ring = ring - bore_cut
    M.apply_look(ring, M.structural_steel_grey, label="mount_ring_box_girder")
    return ring


def _make_bore_blast_liner():
    """Water-cooled stainless steel inner bore liner (R = 4,600..4,735, Z = 9,500..12,500, 5 mm thermal gap)."""
    z0 = D.MOUNT_RING_Z_BOT
    h = D.MOUNT_RING_HEIGHT
    outer = bd.Pos(0, 0, z0) * bd.Cylinder(
        D.MOUNT_BORE_RADIUS + 135.0, h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    inner = bd.Pos(0, 0, z0 - 50.0) * bd.Cylinder(
        D.MOUNT_BORE_RADIUS, h + 100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    liner = outer - inner
    M.apply_look(liner, M.stainless_304l, label="mount_bore_blast_liner")
    return liner


def _make_ring_deluge_manifold():
    """Circular DN350 upper ring deluge spray header suspended under the ring bore lip."""
    z_pipe = D.MOUNT_RING_Z_BOT - 380.0   # 9,120 mm (pipe R=180 -> top at 9,300, 200 mm below ring)
    r_ring = D.MOUNT_BORE_RADIUS + 420.0  # 5,020 mm (well clear of battered legs at R=6400..6580)
    torus = bd.Pos(0, 0, z_pipe) * bd.Torus(major_radius=r_ring, minor_radius=180.0)

    # 24 downward-inward deluge spray nozzles + 12 hanger brackets up to Z = 9,500
    parts = [torus]
    for k in range(24):
        ang = k * 15.0
        rad = math.radians(ang)
        nx = r_ring * math.cos(rad)
        ny = r_ring * math.sin(rad)
        # Angled nozzle pointing inward (-radial) and downward (-Z)
        noz = (
            bd.Pos(nx, ny, z_pipe)
            * bd.Rot(0, 0, ang)
            * bd.Rot(0, -135.0, 0)
            * bd.Cylinder(85.0, 420.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(noz)
        if k % 2 == 0:
            # Vertical hanger strap meeting ring underside flush at Z = 9,500
            hanger = (
                bd.Pos(nx, ny, z_pipe + 140.0)
                * bd.Rot(0, 0, ang)
                * bd.Box(160.0, 120.0, D.MOUNT_RING_Z_BOT - (z_pipe + 140.0),
                         align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            parts.append(hanger)

    manifold = fuse_many(parts)
    M.apply_look(manifold, M.deluge_blue, label="mount_ring_deluge_manifold")
    return manifold


def _make_catwalk_and_railings():
    """Perimeter service walkway deck & industrial safety handrails around the Test Mount Ring."""
    z_deck = D.MOUNT_RING_Z_TOP - 160.0   # 12,340 .. 12,500 mm
    r_in = D.MOUNT_OUTER_RADIUS + 110.0   # 7,710 mm (10 mm expansion clearance outside outer flange)
    r_out = D.MOUNT_CATWALK_RADIUS        # 8,400 mm

    walk_outer = bd.Pos(0, 0, z_deck) * bd.Cylinder(
        r_out, 160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    walk_inner = bd.Pos(0, 0, z_deck - 20.0) * bd.Cylinder(
        r_in, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    walk = walk_outer - walk_inner
    M.apply_look(walk, M.structural_steel_dark, label="mount_service_catwalk")

    # Safety handrails (leave a clean 2,400 mm entry gap on East face at angle 0° for Tower Bridge)
    rail_r = r_out - 70.0
    rail_parts = []
    # Top and mid tubular rails over angular arc [+10°, +350°]
    for z_rail in (D.MOUNT_RING_Z_TOP + 550.0, D.MOUNT_RING_Z_TOP + 1100.0):
        arc = bd.Edge.make_circle(
            radius=rail_r,
            plane=bd.Plane.XY.offset(z_rail),
            start_angle=10.0,
            end_angle=350.0,
        )
        start_pt = arc.position_at(0.0)
        start_tan = arc.tangent_at(0.0)
        prof = bd.Plane(origin=start_pt, z_dir=start_tan) * bd.Circle(32.0)
        rail_parts.append(bd.sweep(prof, path=bd.Wire([arc])))

    # Vertical stanchion posts every 15° (skip 0° bridge entry)
    for k in range(24):
        ang = k * 15.0
        if ang == 0.0:
            continue
        rad = math.radians(ang)
        px = rail_r * math.cos(rad)
        py = rail_r * math.sin(rad)
        post = bd.Pos(px, py, D.MOUNT_RING_Z_TOP) * bd.Cylinder(
            35.0, 1120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        rail_parts.append(post)

    rails = fuse_many(rail_parts)
    M.apply_look(rails, M.safety_yellow, label="mount_safety_railings")
    return walk, rails


def _make_clamp_pedestal_proto():
    """Single fixed hold-down clamp pedestal & hydraulic actuator blast hood at angle 0° (+X).

    Sits flush on Z = MOUNT_RING_Z_TOP (12,500 mm), radial R = 4,840 .. 6,420 mm.
    Includes a full-depth open twin-cheek clevis slot (Y = -145..+145) down to Z = 12,500
    so the forged clamp arm pivots cleanly across 0°..42° with zero interference.
    """
    z0 = D.MOUNT_RING_Z_TOP
    # Left and right clevis cheeks with integrated mounting flanges flanking Y = -145..+145
    cheek_l = bd.Pos(5180.0, 225.0, z0) * bd.Box(
        680.0, 160.0, 560.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cheek_r = bd.Pos(5180.0, -225.0, z0) * bd.Box(
        680.0, 160.0, 560.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    flange_l = bd.Pos(5380.0, 245.0, z0) * bd.Box(
        1120.0, 200.0, 110.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    flange_r = bd.Pos(5380.0, -245.0, z0) * bd.Box(
        1120.0, 200.0, 110.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Rear armored hydraulic drive hood (starts at R = 5,740 -> 140+ mm clear of fully retracted arm!)
    hood = bd.Pos(6080.0, 0.0, z0) * bd.Box(
        680.0, 620.0, 760.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pedestal = fuse_many([cheek_l, cheek_r, flange_l, flange_r, hood])
    M.apply_look(pedestal, M.structural_steel_dark, label="clamp_pedestal")
    return pedestal


def _make_clamp_arm_proto():
    """Single forged steel articulated hold-down clamp jaw at angle 0° (+X), clamped pose.

    Pivot center: (R = 5,180, Z = 12,740).
    In clamped pose (0 deg):
      - Lower support anvil top sits flush at Z = 12,850 (BOOSTER_SEAT_Z), R = 4,530..4,850.
      - Upper hold-down clamp jaw sits at Z = 13,170..13,380 (10 mm clear over lug top 13,160).
      - Inner face stays at R >= 4,530 (30 mm clear of R=4,500 Booster hull).
    Rotating +42 deg outward/upward clears both the Booster lug circle and the pedestal hood/deck.
    """
    pts_xz = [
        (5280.0, 12670.0),  # Compact rounded pivot heel (stays >110 mm above Z=12,500 deck at 42°)
        (4530.0, 12670.0),  # Underside of lower support nose
        (4530.0, 12850.0),  # Lower support anvil top (supports Booster/Adapter lug at Z=12,850)
        (4820.0, 12850.0),  # Vertical lug pocket back wall
        (4820.0, 13170.0),  # Upper jaw throat
        (4530.0, 13170.0),  # Upper hold-down hook underside (10 mm clear over 310 mm lug)
        (4530.0, 13380.0),  # Upper hold-down hook top
        (5180.0, 13380.0),  # Top spine (reaches R = 5,608 < 5,740 hood at 42°)
        (5340.0, 13000.0),  # Rear actuator clevis boss
    ]
    face = bd.make_face(bd.Wire.make_polygon([bd.Vector(x, -115.0, z) for x, z in pts_xz]))
    arm = bd.extrude(face, amount=230.0, dir=(0, 1, 0))
    M.apply_look(arm, M.safety_yellow, label="clamp_arm")
    return arm


@model
def ship_adapter_ring():
    """Modular Ship & Multi-Raptor Universal Static Fire Adapter Ring.

    Drops onto the Main Test Mount Ring (Z = 12,500..15,200 mm) and locks into the same
    20 base hold-down clamps used by Super Heavy, providing:
      - 6 instrumented Ship hold-down clamp & load-cell towers at Z = 15,200..15,400 mm
      - 3 internal steel RVac blast/acoustic exhaust shrouds clearing the 3 RVac bells
    """
    z0 = D.SHIP_ADAPTER_Z_BOT        # 12,500 mm
    h = D.SHIP_ADAPTER_HEIGHT        # 2,700 mm
    z_top = D.SHIP_ADAPTER_Z_TOP     # 15,200 mm
    r_in = 4150.0                    # 8.3 m clear bore (350 mm outside RVac outer edge at 3,800)
    r_out = 4500.0                   # Matches 9.0 m Ship hull outer diameter

    # Main welded heavy steel cylinder barrel
    barrel = (
        bd.Pos(0, 0, z0) * bd.Cylinder(r_out, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, z0 - 50.0) * bd.Cylinder(r_in, h + 100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Top flange ring & 18 external vertical stiffening ribs (kept below R=4,800, above clamp heads Z>=13,450)
    top_ring = (
        bd.Pos(0, 0, z_top - 220.0) * bd.Cylinder(r_out + 380.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, z_top - 260.0) * bd.Cylinder(r_in, 300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    parts = [barrel, top_ring]
    # 20 base interface hold-down lugs (R = 4,480..4,780, Z = 12,850..13,150) — exact Super Heavy lug interface!
    lug_proto = bd.Pos(4620.0, 0.0, D.BOOSTER_SEAT_Z) * bd.Box(
        300.0, 220.0, 300.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    for k in range(D.CLAMP_COUNT):
        parts.append(bd.Rot(0, 0, k * (360.0 / D.CLAMP_COUNT)) * lug_proto)

    # Upper radial structural gussets (Z = 13,550..15,000, clear of clamp arms)
    rib_proto = bd.Pos(r_out + 180.0, 0.0, 13550.0) * bd.Box(
        380.0, 140.0, 1450.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    for k in range(20):
        parts.append(bd.Rot(0, 0, k * 18.0 + 9.0) * rib_proto)

    adapter_body = fuse_many(parts)
    M.apply_look(adapter_body, M.structural_steel_grey, label="ship_adapter_barrel")

    # 6 Instrumented Load-Cell & Ship Hold-Down Clamp Towers on top rim (Z = 15,200..15,850)
    load_cells = []
    ship_clamps = []
    for k in range(D.SHIP_ADAPTER_CLAMP_COUNT):
        ang = k * 60.0 + 30.0
        # Machined stainless 6-axis thrust load cell cartridge under Ship skirt (R = 4,180..4,580)
        lc = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4380.0, 0.0, z_top)
            * bd.Cylinder(200.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        load_cells.append(lc)

        # Heavy yellow Ship hold-down clamp tower outside load cells (R = 4,620..4,980, Z = 15,200..15,920)
        cl = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4800.0, 0.0, z_top)
            * bd.Box(360.0, 360.0, 720.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        ship_clamps.append(cl)

    lc_solid = fuse_many(load_cells)
    M.apply_look(lc_solid, M.stainless_304l, label="ship_thrust_load_cells")

    sc_solid = fuse_many(ship_clamps)
    M.apply_look(sc_solid, M.safety_yellow, label="ship_hold_down_clamps")

    # 3 Curved Refractory Steel RVac Exhaust Blast Shrouds at 0°, 120°, 240°
    # Shield the 3 large Raptor Vacuum nozzle bells (centered at R = 2,650, r = 1,150 -> R_max = 3,800)
    shrouds = []
    for k in range(3):
        ang = k * 120.0
        # Curved annular sector baffle wall mounted inside adapter bore (R = 3,920..4,150, Z = 11,400..13,400)
        r_sh_in = 3940.0
        r_sh_out = 4150.0
        a0, a1 = math.radians(-28.0), math.radians(28.0)
        p1 = bd.Vector(r_sh_in * math.cos(a0), r_sh_in * math.sin(a0), 11400.0)
        pm_in = bd.Vector(r_sh_in, 0.0, 11400.0)
        p2 = bd.Vector(r_sh_in * math.cos(a1), r_sh_in * math.sin(a1), 11400.0)
        p3 = bd.Vector(r_sh_out * math.cos(a1), r_sh_out * math.sin(a1), 11400.0)
        pm_out = bd.Vector(r_sh_out, 0.0, 11400.0)
        p4 = bd.Vector(r_sh_out * math.cos(a0), r_sh_out * math.sin(a0), 11400.0)
        w = bd.Wire([
            bd.Edge.make_three_point_arc(p1, pm_in, p2),
            bd.Edge.make_line(p2, p3),
            bd.Edge.make_three_point_arc(p3, pm_out, p4),
            bd.Edge.make_line(p4, p1),
        ])
        baffle = bd.Rot(0, 0, ang) * bd.extrude(bd.make_face(w), amount=2000.0, dir=(0, 0, 1))
        shrouds.append(baffle)

    shroud_solid = fuse_many(shrouds)
    M.apply_look(shroud_solid, M.refractory_steel, label="rvac_exhaust_blast_shrouds")

    return bd.Compound(
        children=[adapter_body, lc_solid, sc_solid, shroud_solid],
        label="ship_adapter_ring",
    )


@model
def main_test_stand():
    """Main Elevated Universal Static Fire Test Stand with 20 Coupled Articulated Hold-Down Clamps."""
    legs = _make_support_legs()
    ring = _make_mount_ring_body()
    liner = _make_bore_blast_liner()
    deluge = _make_ring_deluge_manifold()
    catwalk, railings = _make_catwalk_and_railings()

    pedestal_proto = _make_clamp_pedestal_proto()
    arm_proto = _make_clamp_arm_proto()

    pedestals = []
    arms = []
    clamp_coupling = {}

    for i in range(D.CLAMP_COUNT):
        ang = i * (360.0 / D.CLAMP_COUNT)
        rad = math.radians(ang)
        rot = bd.Rot(0, 0, ang)

        ped = rot * pedestal_proto
        ped.label = f"clamp_pedestal_{i + 1:02d}"
        pedestals.append(ped)

        arm = rot * arm_proto
        arm.label = f"clamp_arm_{i + 1:02d}"

        # Revolute pivot axis tangent to circle at (R = 5,180, Z = 12,740)
        # At angle 0° (+X), tangent direction (0, +1, 0) gives right-hand rotation of (+Z) toward (+X) = OUTWARD!
        px = 5180.0 * math.cos(rad)
        py = 5180.0 * math.sin(rad)
        tx = -math.sin(rad)
        ty = math.cos(rad)
        j_name = f"clamp_{i + 1:02d}"
        hinge = bd.RevoluteJoint(
            j_name,
            ped,
            axis=bd.Axis((px, py, 12740.0), (tx, ty, 0.0)),
            angular_range=(0.0, D.CLAMP_RETRACT_ANGLE),
        )
        bd.RigidJoint(j_name, arm, hinge.location)
        hinge.connect_to(arm.joints[j_name], angle=0.0)  # As built: clamped (0 deg)
        arms.append(arm)
        clamp_coupling[j_name] = 1.0

    stand = bd.Compound(
        children=[
            legs,
            ring,
            liner,
            deluge,
            catwalk,
            railings,
            *pedestals,
            *arms,
        ],
        label="main_test_stand",
    )

    # Couple all 20 hold-down clamps into a single synchronized hydraulic actuator group
    gear_pair(stand, "hold_down_clamps", **clamp_coupling)
    mechanism_state(stand, "clamped", hold_down_clamps=0.0)
    mechanism_state(stand, "retracted", hold_down_clamps=D.CLAMP_RETRACT_ANGLE)
    configuration_sequence(
        stand,
        "clamp_cycle",
        [(0.0, "retracted"), (1.8, "clamped"), (3.5, "clamped"), (5.3, "retracted")],
    )
    return stand


if __name__ == "__main__":
    ship_adapter_ring()
    main_test_stand()
