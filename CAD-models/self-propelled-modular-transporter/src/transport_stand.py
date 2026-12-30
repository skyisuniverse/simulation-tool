"""SpaceX Starbase Booster / Full-Stack Vertical Transport Stand (BTS).

Seated at Z = 1,560 mm (atop SPMT hardwood bolster mats) up to Z = 6,360 mm (vehicle support ring).
Includes:
- Lower welded box-girder skid frame + 4 cantilevered corner outrigger jack sleeves
- 4 articulated corner telescoping hydraulic outrigger parking legs (outrigger_leg_ram)
- 8 heavy primary box columns + structural diagonal truss bracing
- OLM-replica 9 m circular support ring (11,000 mm OD x 8,800 mm ID x 900 mm deep)
  with 20 external radial stiffener gussets & 20 clamp mounting pedestals
- 20 articulated OLM-style hold-down clamp arms (hold_down_clamp_arm)
- 360-degree maintenance catwalk with safety-yellow handrails & rear caged vertical access ladder
- Twin high-pressure GN2 ullage purge bottle racks on the front transverse girder
"""

import math
import build123d as bd
from cad import model

from lib import materials as mat
from lib import specs


def _loft_box_strut(p0, p1, wx, wy):
    """Build a welded rectangular structural box strut between horizontal faces at p0 and p1."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    f0 = bd.Pos(x0, y0, z0) * bd.Rectangle(wx, wy)
    f1 = bd.Pos(x1, y1, z1) * bd.Rectangle(wx, wy)
    return bd.loft([f0, f1], ruled=True)


def _loft_hollow_box_strut(p0, p1, wx, wy, wall=55.0):
    """Build a hollow welded structural box-section strut between horizontal faces at p0 and p1."""
    outer = _loft_box_strut(p0, p1, wx, wy)
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    # Hollow interior cavity sealed 50 mm inside top & bottom end weld plates
    t_bot = 50.0 / (z1 - z0)
    t_top = 1.0 - t_bot
    ip0 = (x0 + (x1 - x0) * t_bot, y0 + (y1 - y0) * t_bot, z0 + 50.0)
    ip1 = (x0 + (x1 - x0) * t_top, y0 + (y1 - y0) * t_top, z1 - 50.0)
    inner = _loft_box_strut(ip0, ip1, wx - 2.0 * wall, wy - 2.0 * wall)
    return outer - inner


@model
def outrigger_leg_ram():
    """Single telescoping hydraulic corner outrigger parking leg + elephant footpad.

    Built in local coordinates centered at (0, 0) in XY, with retracted footpad bottom at
    Z = LEG_RETRACTED_Z (900 mm) and square ram top at Z = 2,860 mm (stroke -900 mm -> Z = 0.0 mm).
    """
    z_bot = specs.LEG_RETRACTED_Z          # 900 mm
    pad_h = specs.FOOTPAD_THICKNESS        # 100 mm
    pad_w = specs.FOOTPAD_SIZE             # 740 mm
    ram_w = specs.LEG_INNER_W              # 420 mm
    ram_top = 2860.0

    # Heavy beveled steel elephant footpad (Safety Yellow)
    f_bot = bd.Pos(0, 0, z_bot) * bd.Rectangle(pad_w, pad_w)
    f_top = bd.Pos(0, 0, z_bot + pad_h) * bd.Rectangle(pad_w - 80.0, pad_w - 80.0)
    footpad = bd.loft([f_bot, f_top], ruled=True)
    footpad.label = "elephant_footpad"
    footpad.material = mat.safety_yellow()

    # Telescoping square structural hydraulic ram shaft (Dark Steel)
    ram = bd.Pos(0, 0, z_bot + pad_h) * bd.Box(
        ram_w, ram_w, ram_top - (z_bot + pad_h),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ram.label = "jack_ram_shaft"
    ram.material = mat.dark_charcoal_steel()

    comp = bd.Compound(children=[footpad, ram], label="outrigger_leg_ram")
    bb = comp.bounding_box()
    assert abs(bb.min.Z - specs.LEG_RETRACTED_Z) < 0.5, f"Footpad Z mismatch: {bb.min.Z}"
    return comp


@model
def hold_down_clamp_arm():
    """Single OLM-style hold-down clamp arm pivoted at local origin (0, 0, 0) around local Y axis.

    Local frame convention (when placed at ring azimuth theta, R = 4,900 mm, Z = 6,620 mm):
    - Local +X points radially OUTWARD (+R), -X points radially INWARD (-R toward booster)
    - Local +Y is tangential (hinge pivot axis: +angle around +Y pitches nose UP & OUTWARD!)
      Wait: right-hand rule around +Y -> rotation +theta sends (-X, 0) to (-cos, +sin) = UP!
      Let's verify: v = (-1, 0, 0), axis = (0, 1, 0) -> axis x v = (0, 1, 0) x (-1, 0, 0) = (0, 0, +1) = +Z (UP)!
      EXACT! So angle = 0 deg is ENGAGED/CLAMPED, angle = +35 deg is OPEN/RETRACTED!
    """
    arm_w = 190.0  # Clears 220 mm cheek-plate gap by 15 mm per side

    # Side profile in XZ plane (local X = radial outward, local Z = up from hinge Z=6,620)
    # Hinge pin center is at (0, 0) = (R=4,900, Z=6,620); ring deck is at local Z = -260 mm!
    # Booster outer wall is at R=4,500 -> local X = -400 mm; inward reach to X = -475 mm!
    pts = [
        (-475.0, -40.0),   # Lower gripping jaw tip (R = 4,425 mm, Z = 6,580 mm)
        (-475.0, 145.0),   # Upper hold-down hook nose (Z = 6,765 mm)
        (-330.0, 175.0),   # Top sloped shoulder
        (-90.0, 130.0),    # Main arm upper spine
        (145.0, 95.0),     # Rear actuator tail top
        (170.0, -75.0),    # Rear actuator tail bottom (at +35 deg -> Z_local = -159 mm > -260 deck!)
        (30.0, -105.0),    # Pivot boss underside
        (-190.0, -110.0),  # Mid underside clearance over ring deck
        (-355.0, -155.0),  # Lower load-bearing pad under booster aft skirt ledge (Z = 6,465 mm)
        (-440.0, -155.0),
        (-440.0, -40.0),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in pts], close=True)
    face = bd.Face(wire)
    arm_body = bd.extrude(face, amount=arm_w / 2.0, both=True)
    # Cut central hinge pin bore through arm
    bore = bd.Rot(90, 0, 0) * bd.Cylinder(radius=42.0, height=arm_w + 10.0)
    arm_body = arm_body - bore
    arm_body.label = "clamp_arm_body"
    arm_body.material = mat.safety_yellow()

    # Dark hardened alloy-steel booster contact wear shoe on inner gripping face
    # Positioned at Z_local = 0 to +155 mm so +50 deg pivot retracts entire shoe >80 mm outside R=4,500!
    shoe = bd.Pos(-483.0, 0, 77.5) * bd.Box(16.0, arm_w - 16.0, 155.0)
    shoe.label = "clamp_contact_shoe"
    shoe.material = mat.dark_charcoal_steel()

    return bd.Compound(children=[arm_body, shoe], label="hold_down_clamp_arm")


def build_stand_structure():
    """Return the fixed (non-articulated) SpaceX Booster Transport Stand structural components.

    Split cleanly at horizontal weldment planes so each subsystem is distinct and zero-overlap.
    """
    z0 = specs.STAND_BASE_Z          # 1,560 mm
    z_base_top = specs.STAND_BASE_TOP_Z  # 2,300 mm
    base_h = specs.STAND_BASE_BEAM_H     # 740 mm
    L = specs.STAND_BASE_LEN_X           # 11,200 mm
    skid_w = specs.STAND_BASE_SKID_WIDTH  # 1,400 mm
    y_train = specs.TRAIN_Y_OFFSET       # 4,800 mm

    parts = []

    # ------------------------------------------------------------------
    # 1. Lower Hollow Welded Box-Girder Skid Base Frame + 4 Outrigger Jack Housings
    # ------------------------------------------------------------------
    w_plate = 52.0  # 52 mm heavy structural steel box-girder wall plates
    skid_L = bd.Pos(0, y_train, z0) * bd.Box(
        L, skid_w, base_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ) - bd.Pos(0, y_train, z0 + w_plate) * bd.Box(
        L - 2 * w_plate, skid_w - 2 * w_plate, base_h - 2 * w_plate,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    skid_R = bd.Pos(0, -y_train, z0) * bd.Box(
        L, skid_w, base_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ) - bd.Pos(0, -y_train, z0 + w_plate) * bd.Box(
        L - 2 * w_plate, skid_w - 2 * w_plate, base_h - 2 * w_plate,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Front & rear transverse end tie hollow box beams spanning between skids (Y = -4,100 to +4,100 mm)
    tie_span_y = 2.0 * (y_train - skid_w / 2.0)  # 8,200 mm
    tie_F = bd.Pos(L / 2.0 - 500.0, 0, z0) * bd.Box(
        1000.0, tie_span_y, base_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ) - bd.Pos(L / 2.0 - 500.0, 0, z0 + w_plate) * bd.Box(
        1000.0 - 2 * w_plate, tie_span_y - 2 * w_plate, base_h - 2 * w_plate,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    tie_R = bd.Pos(-(L / 2.0 - 500.0), 0, z0) * bd.Box(
        1000.0, tie_span_y, base_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ) - bd.Pos(-(L / 2.0 - 500.0), 0, z0 + w_plate) * bd.Box(
        1000.0 - 2 * w_plate, tie_span_y - 2 * w_plate, base_h - 2 * w_plate,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    base_frame = skid_L + skid_R + tie_F + tie_R

    # 4 Cantilevered Corner Outrigger Brackets + Hollow Square Hydraulic Jack Sleeves
    # Outrigger center: (±5,000, ±6,450); sleeve 540x540 (inner wall at ±6,180 -> 165 mm outside SPMT!)
    ox = specs.OUTRIGGER_X          # 5,000 mm
    oy = specs.OUTRIGGER_Y          # 6,450 mm
    hs = specs.LEG_HOUSING_W        # 540 mm
    bore_w = specs.LEG_INNER_W + 24.0  # 444 mm bore (12 mm radial clearance around 420 mm ram!)
    sleeve_z0 = 1280.0
    sleeve_z1 = 2950.0
    cap_h = 50.0

    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx, cy = sx * ox, sy * oy
            # Cantilever bridge arm from skid outer edge (Y = ±5,500) to sleeve (Z = 1,620..2,300 -> clears SPMT deck!)
            y_skid_outer = sy * (y_train + skid_w / 2.0)  # ±5,500 mm
            arm_len = abs(cy - y_skid_outer) + hs / 2.0
            arm_cy = y_skid_outer + sy * (arm_len / 2.0 - 40.0)
            cantilever = bd.Pos(cx, arm_cy, z0 + 60.0) * bd.Box(
                640.0, arm_len + 80.0, base_h - 60.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            # Upper sloping reinforcement gusset starting cleanly at skid outer wall (Y = ±5,500, clear of columns!)
            gusset = _loft_box_strut(
                (cx, sy * (y_train + skid_w / 2.0 + 180.0), z_base_top),
                (cx, cy, sleeve_z1),
                420.0,
                320.0,
            )
            # Outer square sleeve + top cap
            sleeve = bd.Pos(cx, cy, sleeve_z0) * bd.Box(
                hs, hs, sleeve_z1 - sleeve_z0 + cap_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            # Bore cut from bottom (sleeve_z0 - 10) up to sleeve_z1 (leaving 50 mm solid top cap)
            bore = bd.Pos(cx, cy, sleeve_z0 - 10.0) * bd.Box(
                bore_w, bore_w, sleeve_z1 - sleeve_z0 + 10.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            outrigger_unit = (cantilever + gusset + sleeve) - bore
            base_frame = base_frame + outrigger_unit

    base_frame.label = "stand_base_frame"
    base_frame.material = mat.spacex_stand_grey()
    parts.append(base_frame)

    # ------------------------------------------------------------------
    # 2. 8 Primary Structural Columns & Diagonal Truss Bracing (Z = 2,300..5,460 mm)
    # ------------------------------------------------------------------
    z_ring_bot = specs.RING_BOTTOM_Z     # 5,460 mm
    r_mid = (specs.RING_INNER_RADIUS + specs.RING_OUTER_RADIUS) / 2.0  # 4,950 mm
    col_solids = []

    # 4 Corner Diagonal Hollow Box Columns (rising from base corners to 45-deg ring stations!)
    r_45 = r_mid / math.sqrt(2.0)        # 3,500.2 mm
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            col_solids.append(
                _loft_hollow_box_strut(
                    (sx * 4750.0, sy * 4800.0, z_base_top),
                    (sx * r_45, sy * r_45, z_ring_bot),
                    660.0,
                    660.0,
                    wall=52.0,
                )
            )
            # Side longitudinal diagonal hollow K-braces on ±Y skids
            col_solids.append(
                _loft_hollow_box_strut(
                    (sx * 4400.0, sy * 4800.0, z_base_top),
                    (sx * 700.0, sy * r_mid, z_ring_bot),
                    300.0,
                    340.0,
                    wall=36.0,
                )
            )

    # 4 Cardinal Vertical Hollow Box Columns (Port, Starboard, Front, Rear at R = 4,950 mm)
    col_h = z_ring_bot - z_base_top
    for cx, cy in ((0.0, r_mid), (0.0, -r_mid), (r_mid, 0.0), (-r_mid, 0.0)):
        col_solids.append(
            bd.Pos(cx, cy, z_base_top) * bd.Box(
                640.0, 640.0, col_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            ) - bd.Pos(cx, cy, z_base_top + 52.0) * bd.Box(
                536.0, 536.0, col_h - 104.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
        )

    # Rear (-X) transverse diagonal hollow braces (front +X stays open for GN2 bottle racks!)
    for sy in (-1.0, 1.0):
        col_solids.append(
            _loft_hollow_box_strut(
                (-4950.0, sy * 4100.0, z_base_top),
                (-4950.0, sy * 700.0, z_ring_bot),
                340.0,
                300.0,
                wall=36.0,
            )
        )

    # Fuse all columns & braces into one clean welded structural steel frame
    truss = col_solids[0]
    for s in col_solids[1:]:
        truss = truss + s
    truss.label = "stand_columns_and_bracing"
    truss.material = mat.spacex_stand_grey()
    parts.append(truss)

    # ------------------------------------------------------------------
    # 3. OLM-Replica 9 m Circular Support Ring (Z = 5,460 to 6,360 mm)
    # ------------------------------------------------------------------
    r_in = specs.RING_INNER_RADIUS       # 4,400 mm
    r_out = specs.RING_OUTER_RADIUS      # 5,500 mm
    ring_h = specs.RING_DEPTH            # 900 mm
    z_ring_top = specs.RING_TOP_Z        # 6,360 mm

    # Revolved hollow welded annular box-ring (58 mm heavy steel plate walls + chamfered blast bevel)
    rw = 58.0
    ring_outer_pts = [
        (r_in + 160.0, z_ring_bot),
        (r_out, z_ring_bot),
        (r_out, z_ring_top),
        (r_in, z_ring_top),
        (r_in, z_ring_top - 420.0),
    ]
    ring_inner_pts = [
        (r_in + 160.0 + rw, z_ring_bot + rw),
        (r_out - rw, z_ring_bot + rw),
        (r_out - rw, z_ring_top - rw),
        (r_in + rw, z_ring_top - rw),
        (r_in + rw, z_ring_top - 420.0 + rw * 0.5),
    ]
    outer_f = bd.Face(bd.Wire.make_polygon([bd.Vector(r, 0, z) for r, z in ring_outer_pts], close=True))
    inner_f = bd.Face(bd.Wire.make_polygon([bd.Vector(r, 0, z) for r, z in ring_inner_pts], close=True))
    ring_face = outer_f - inner_f
    ring_body = bd.revolve(ring_face, axis=bd.Axis.Z, revolution_arc=360)

    # Add 20 external radial structural stiffener gussets + catwalk knee-brackets around R = 5,500 mm
    catwalk_z = specs.CATWALK_DECK_Z     # 6,010 mm
    for k in range(specs.CLAMP_COUNT):
        ang = k * (360.0 / specs.CLAMP_COUNT)
        # Tapered cantilevered catwalk knee bracket on outer wall of ring (R = 5,480 to 6,420 mm)
        kb_pts = [
            (r_out - 20.0, z_ring_bot + 120.0),
            (specs.CATWALK_OUTER_R - 40.0, catwalk_z - 70.0),
            (specs.CATWALK_OUTER_R - 40.0, catwalk_z),
            (r_out - 20.0, catwalk_z),
        ]
        kb_wire = bd.Wire.make_polygon([bd.Vector(r, 0, z) for r, z in kb_pts], close=True)
        kb_solid = bd.Rot(0, 0, ang) * bd.extrude(bd.Face(kb_wire), amount=32.0, both=True)
        ring_body = ring_body + kb_solid

    ring_body.label = "olm_support_ring"
    ring_body.material = mat.spacex_stand_grey()
    parts.append(ring_body)

    # ------------------------------------------------------------------
    # 4. 20 Fixed OLM Hold-Down Clamp Pedestals, Cheek Plates & Hydraulic Actuators
    # ------------------------------------------------------------------
    pedestal_solids = []
    pin_solids = []
    for k in range(specs.CLAMP_COUNT):
        ang = k * (360.0 / specs.CLAMP_COUNT)
        # Twin cheek plates flanking each articulated clamp arm (gap = 220 mm, arm = 190 mm -> 15 mm/side!)
        # Spans R = 4,760 to 5,280 mm, Z = 6,360 to 6,740 mm
        cheek_L = bd.Pos(5020.0, 138.0, z_ring_top) * bd.Box(
            520.0, 56.0, 380.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cheek_R = bd.Pos(5020.0, -138.0, z_ring_top) * bd.Box(
            520.0, 56.0, 380.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        rear_block = bd.Pos(5220.0, 0.0, z_ring_top) * bd.Box(
            120.0, 220.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        pin_bore = bd.Pos(4900.0, 0.0, 6620.0) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=40.0, height=400.0)
        ped = bd.Rot(0, 0, ang) * ((cheek_L + cheek_R + rear_block) - pin_bore)
        ped.material = mat.dark_charcoal_steel()
        pedestal_solids.append(ped)

        # Stainless hinge pin spanning across the cheek plates at R = 4,900, Z = 6,620 (radius 40 inside 42 bore!)
        pin = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4900.0, 0.0, 6620.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=38.0, height=346.0)
        )
        pin.material = mat.stainless_hardware()
        pin_solids.append(pin)

    parts.append(bd.Compound(children=pedestal_solids, label="clamp_pedestals"))
    parts.append(bd.Compound(children=pin_solids, label="clamp_hinge_pins"))

    # ------------------------------------------------------------------
    # 5. 360-Degree Perimeter Maintenance Catwalk & Safety Yellow Handrails
    # ------------------------------------------------------------------
    cw_in = specs.CATWALK_INNER_R        # 5,500 mm
    cw_out = specs.CATWALK_OUTER_R       # 6,450 mm
    cw_t = 40.0                          # Grating thickness (Z = 6,010 to 6,050 mm)
    catwalk_ring = (
        bd.Pos(0, 0, catwalk_z)
        * (
            bd.Cylinder(radius=cw_out, height=cw_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(radius=cw_in + 1.0, height=cw_t + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    )
    catwalk_ring.label = "perimeter_catwalk_deck"
    catwalk_ring.material = mat.galvanized_steel()
    parts.append(catwalk_ring)

    # Safety Yellow Handrails (top rail, mid rail, kickplate, 36 stanchions; open 14 deg gate at rear 180 deg!)
    r_rail = cw_out - 45.0               # 6,405 mm
    z_cw_top = catwalk_z + cw_t          # 6,050 mm
    rail_h = specs.HANDRAIL_HEIGHT       # 1,100 mm
    gate_half_deg = 7.0                  # Rear ladder entry gate (173 to 187 deg open)
    arc_sweep = 360.0 - 2.0 * gate_half_deg  # 346 deg

    # Build kick/mid/top as clean XZ plane faces before revolving around Z!
    kick_f = bd.Plane.XZ * (bd.Pos(r_rail, z_cw_top + 60.0) * bd.Rectangle(14.0, 120.0))
    mid_f = bd.Plane.XZ * (bd.Pos(r_rail, z_cw_top + 560.0) * bd.Rectangle(40.0, 40.0))
    top_f = bd.Plane.XZ * (bd.Pos(r_rail, z_cw_top + rail_h - 22.0) * bd.Rectangle(48.0, 48.0))

    kick_s = bd.Rot(0, 0, 180.0 + gate_half_deg) * bd.revolve(kick_f, axis=bd.Axis.Z, revolution_arc=arc_sweep)
    mid_s = bd.Rot(0, 0, 180.0 + gate_half_deg) * bd.revolve(mid_f, axis=bd.Axis.Z, revolution_arc=arc_sweep)
    top_s = bd.Rot(0, 0, 180.0 + gate_half_deg) * bd.revolve(top_f, axis=bd.Axis.Z, revolution_arc=arc_sweep)

    handrail_solid = kick_s + mid_s + top_s
    # 36 vertical stanchion posts evenly spaced around the 346-deg perimeter
    n_posts = 36
    for i in range(n_posts + 1):
        ang = (180.0 + gate_half_deg) + i * (arc_sweep / n_posts)
        post = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r_rail, 0, z_cw_top)
            * bd.Box(44.0, 44.0, rail_h - 46.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        handrail_solid = handrail_solid + post
    handrail_solid.label = "catwalk_handrails"
    handrail_solid.material = mat.safety_yellow()
    parts.append(handrail_solid)

    # ------------------------------------------------------------------
    # 6. Rear (-X) Caged Vertical Access Ladder & Boarding Platform
    # ------------------------------------------------------------------
    # Descending along X = -6,420 mm, Y = 0 from catwalk (Z = 6,010) to Z = 1,560 mm
    lad_x = -(cw_out + 40.0)             # -6,490 mm (clears rear crossbeam top Z = 1,500 by 60 mm!)
    lad_z0 = z0                          # 1,560 mm
    lad_z1 = z_cw_top + rail_h           # 7,150 mm (walk-through handrails at top!)
    lad_w = 480.0

    rail_l = bd.Pos(lad_x, lad_w / 2.0, lad_z0) * bd.Box(
        45.0, 32.0, lad_z1 - lad_z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rail_r = bd.Pos(lad_x, -lad_w / 2.0, lad_z0) * bd.Box(
        45.0, 32.0, lad_z1 - lad_z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ladder = rail_l + rail_r
    # Rungs every 300 mm from Z = 1,750 to Z = 5,950 mm
    for rz in range(1750, 6000, 300):
        rung = bd.Pos(lad_x, 0, float(rz)) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=14.0, height=lad_w - 30.0)
        ladder = ladder + rung
    # Lower structural bridge connecting ladder rails back to rear stand base beam (X = -5,600, Z = 2,000)
    for sy in (-1.0, 1.0):
        tie = bd.Pos(-6045.0, sy * (lad_w / 2.0), 1960.0) * bd.Box(890.0, 48.0, 70.0)
        ladder = ladder + tie
    # Upper safety cage hoops (from Z = 3,400 to Z = 7,000 mm every 900 mm)
    cage_r = 390.0
    for cz in (3400.0, 4300.0, 5200.0, 6100.0, 7000.0):
        hoop_o = bd.Pos(lad_x - 280.0, 0, cz) * bd.Cylinder(radius=cage_r, height=42.0)
        hoop_i = bd.Pos(lad_x - 280.0, 0, cz) * bd.Cylinder(radius=cage_r - 22.0, height=50.0)
        hoop = (hoop_o - hoop_i) - bd.Pos(lad_x + 200.0, 0, cz) * bd.Box(400.0, 900.0, 60.0)
        ladder = ladder + hoop
    # 3 vertical cage straps connecting the hoops
    for ang_deg in (130.0, 180.0, 230.0):
        a = math.radians(ang_deg)
        sx_c = (lad_x - 280.0) + (cage_r - 11.0) * math.cos(a)
        sy_c = (cage_r - 11.0) * math.sin(a)
        strap = bd.Pos(sx_c, sy_c, 3400.0) * bd.Box(
            24.0, 24.0, 3600.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        ladder = ladder + strap

    ladder.label = "rear_caged_access_ladder"
    ladder.material = mat.safety_yellow()
    parts.append(ladder)

    # ------------------------------------------------------------------
    # 7. Twin High-Pressure GN2 Ullage Pressurization Bottle Racks (Front +X Base Beam)
    # ------------------------------------------------------------------
    # Mounted squarely atop front transverse tie beam (X = +5,100, Z = 2,300 mm) at Y = ±2,200 mm
    bottle_solids = []
    rack_solids = []
    for sy in (-1.0, 1.0):
        ry = sy * 2200.0
        rx = 5100.0
        # Steel protective skid frame (760 x 1,240 x 1,850 mm)
        base_p = bd.Pos(rx, ry, z_base_top) * bd.Box(
            760.0, 1240.0, 60.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        top_frame = (
            bd.Pos(rx, ry, z_base_top + 1780.0) * bd.Box(760.0, 1240.0, 60.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Pos(rx, ry, z_base_top + 1775.0) * bd.Box(640.0, 1120.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        rack = base_p + top_frame
        for cx_off in (-350.0, 350.0):
            for cy_off in (-590.0, 590.0):
                post = bd.Pos(rx + cx_off, ry + cy_off, z_base_top + 60.0) * bd.Box(
                    58.0, 58.0, 1720.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
                rack = rack + post
        rack.material = mat.scheuerle_dark_grey()
        rack_solids.append(rack)

        # 6 high-pressure brushed stainless steel GN2 cylinders per rack (2 x 3 grid)
        for bx in (-170.0, 170.0):
            for by in (-360.0, 0.0, 360.0):
                cyl_body = bd.Pos(rx + bx, ry + by, z_base_top + 60.0) * bd.Cylinder(
                    radius=130.0, height=1500.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
                dome = bd.Pos(rx + bx, ry + by, z_base_top + 1560.0) * bd.Sphere(radius=130.0)
                valve = bd.Pos(rx + bx, ry + by, z_base_top + 1690.0) * bd.Cylinder(
                    radius=32.0, height=130.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
                bottle = cyl_body + dome + valve
                bottle.material = mat.stainless_hardware()
                bottle_solids.append(bottle)

    parts.append(bd.Compound(children=rack_solids, label="gn2_purge_racks"))
    parts.append(bd.Compound(children=bottle_solids, label="gn2_pressurization_bottles"))

    return parts


@model
def booster_transport_stand():
    """Standalone SpaceX Booster Transport Stand (with clamps & legs in nominal transport state)."""
    parts = build_stand_structure()

    # Place 20 hold-down clamp arms in engaged pose (0 deg) for standalone preview
    arm_shape = hold_down_clamp_arm().shape
    arms = []
    for k in range(specs.CLAMP_COUNT):
        ang = k * (360.0 / specs.CLAMP_COUNT)
        a = bd.Rot(0, 0, ang) * bd.Pos(4900.0, 0.0, 6620.0) * arm_shape
        a.label = f"clamp_arm_{k + 1:02d}"
        arms.append(a)
    parts.append(bd.Compound(children=arms, label="hold_down_clamps"))

    # Place 4 telescoping outrigger legs in retracted transport pose (Z = 900 mm)
    leg_shape = outrigger_leg_ram().shape
    legs = []
    for name, sx, sy in (("FL", 1.0, 1.0), ("FR", 1.0, -1.0), ("RL", -1.0, 1.0), ("RR", -1.0, -1.0)):
        leg = bd.Pos(sx * specs.OUTRIGGER_X, sy * specs.OUTRIGGER_Y, 0.0) * leg_shape
        leg.label = f"outrigger_leg_{name}"
        legs.append(leg)
    parts.append(bd.Compound(children=legs, label="outrigger_legs"))

    return bd.Compound(children=parts, label="booster_transport_stand")


if __name__ == "__main__":
    outrigger_leg_ram()
    hold_down_clamp_arm()
    booster_transport_stand()
