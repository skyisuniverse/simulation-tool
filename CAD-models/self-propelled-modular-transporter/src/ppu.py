"""Scheuerle Z390 Diesel-Hydraulic Power Pack Unit (PPU).

Built in its local frame with rear coupling face at X = 0.0 mm extending forward to +X = 4,150 mm,
centered at Y = 0, cantilevered subframe bottom at Z = 950 mm (clears road by 650 mm when lowered).
"""

import build123d as bd
from cad import model

from lib import materials as mat
from lib import specs


@model
def ppu_z390():
    """Scheuerle Z390 (390 kW / 530 hp) Diesel-Hydraulic Power Pack Unit."""
    L = specs.PPU_LENGTH          # 4,150 mm
    W = specs.PPU_WIDTH           # 2,320 mm
    z0 = specs.PPU_BOTTOM_Z       # 950 mm
    skid_h = 240.0                # Z = 950 to 1,190 mm heavy cantilevered subframe
    z_skid_top = z0 + skid_h      # 1,190 mm
    canopy_h = 1040.0             # Z = 1,190 to 2,230 mm
    z_roof = z_skid_top + canopy_h  # 2,230 mm

    parts = []

    # 1. Heavy Cantilevered Steel Subframe & Rear Coupling Hooks (Anthracite Grey)
    # Starts at X = 4.0 mm (leaving clean 4 mm coupling seam to SPMT front face at X = 0!)
    skid = bd.Pos(4.0, 0, z0) * bd.Box(
        L - 124.0, W, skid_h, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)
    )
    # Heavy rear coupling transition brackets connecting PPU subframe to SPMT deck height (Z = 1,190 to 1,500)
    rear_plate = bd.Pos(4.0, 0, z_skid_top) * bd.Box(
        260.0, W - 120.0, 310.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)
    )
    subframe = skid + rear_plate
    subframe.label = "ppu_subframe"
    subframe.material = mat.scheuerle_dark_grey()
    parts.append(subframe)

    # 2. Acoustic Diesel Engine Canopy (Signal Red, sloped industrial hood nose)
    # Spans X = 264 mm to X = 3,920 mm (length 3,656 mm), sitting flush on skid top (Z = 1,190 mm)
    hood_x0 = 264.0
    hood_x1 = L - 230.0           # 3,920 mm
    hood_w = W - 100.0            # 2,220 mm
    # Profile in XZ plane (extruded along Y symmetrically): flat roof with sloped front nose
    hood_pts = [
        (hood_x0, z_skid_top),
        (hood_x1, z_skid_top),
        (hood_x1, z_roof - 220.0),
        (hood_x1 - 240.0, z_roof),
        (hood_x0, z_roof),
    ]
    hood_wire = bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in hood_pts], close=True)
    hood_face = bd.Face(hood_wire)
    canopy = bd.extrude(hood_face, amount=hood_w / 2.0, both=True)

    # Hollow acoustic diesel engine canopy (28 mm welded steel shell instead of solid block)
    wall = 28.0
    inner_pts = [
        (hood_x0 + wall, z_skid_top + wall),
        (hood_x1 - wall, z_skid_top + wall),
        (hood_x1 - wall, z_roof - 220.0 - wall),
        (hood_x1 - 240.0 - wall, z_roof - wall),
        (hood_x0 + wall, z_roof - wall),
    ]
    inner_wire = bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in inner_pts], close=True)
    inner_cavity = bd.extrude(bd.Face(inner_wire), amount=hood_w / 2.0 - wall, both=True)
    canopy = canopy - inner_cavity

    # Cut front radiator recess, side cooling grille recesses, and side operator control bay
    front_recess = bd.Pos(hood_x1 - 15.0, 0, z_skid_top + 130.0) * bd.Box(
        34.0, 1560.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    side_recesses = []
    for sy in (-1.0, 1.0):
        # Engine bay louvered intake opening
        side_recesses.append(
            bd.Pos(2450.0, sy * (hood_w / 2.0 - 15.0), z_skid_top + 220.0)
            * bd.Box(1500.0, 34.0, 560.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Rear hydraulic cabinet opening
        side_recesses.append(
            bd.Pos(880.0, sy * (hood_w / 2.0 - 15.0), z_skid_top + 180.0)
            * bd.Box(920.0, 34.0, 640.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    canopy = canopy - [front_recess] - side_recesses
    canopy.label = "ppu_canopy"
    canopy.material = mat.scheuerle_red()
    parts.append(canopy)

    # Dark internal engine bay acoustic backing plates behind the radiator & louver openings
    # Top stays at z_roof - 270 mm (cleanly below the sloped front hood chamfer at z_roof - 248 mm!)
    backing = bd.Pos((hood_x0 + hood_x1) / 2.0, 0, z_skid_top + 90.0) * bd.Box(
        (hood_x1 - hood_x0) - 180.0, hood_w - 140.0, canopy_h - 360.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    backing = backing - bd.Pos((hood_x0 + hood_x1) / 2.0, 0, z_skid_top + 115.0) * bd.Box(
        (hood_x1 - hood_x0) - 230.0, hood_w - 190.0, canopy_h - 410.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    backing.label = "diesel_engine_enclosure"
    backing.material = mat.galvanized_steel()
    backing.color = "#86909c"
    parts.append(backing)

    # 3. Louvered Radiator Grilles & Side Cooling Louvers (Dark Charcoal)
    louvers = []
    # Front radiator horizontal bars inside front_recess
    for i in range(9):
        lz = z_skid_top + 165.0 + i * 64.0
        bar = bd.Pos(hood_x1 - 35.0, 0, lz) * bd.Box(
            42.0, 1500.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        bar.material = mat.dark_charcoal_steel()
        louvers.append(bar)
    # Side cooling louver slats
    for sy in (-1.0, 1.0):
        for i in range(7):
            lz = z_skid_top + 250.0 + i * 74.0
            slat = bd.Pos(2450.0, sy * (hood_w / 2.0 - 22.0), lz) * bd.Box(
                1440.0, 32.0, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            slat.material = mat.dark_charcoal_steel()
            louvers.append(slat)
    parts.append(bd.Compound(children=louvers, label="radiator_louvers"))

    # 4. Operator Control Cabinets & Telemetry Display Panels (both sides for ambidextrous port/stbd install)
    cabinets = []
    for sy in (-1.0, 1.0):
        panel = bd.Pos(880.0, sy * (hood_w / 2.0 - 24.0), z_skid_top + 210.0) * bd.Box(
            840.0, 36.0, 580.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        panel.material = mat.control_screen_dark()
        panel.color = "#1b2028"
        cabinets.append(panel)
        # Bright red emergency-stop mushroom button
        estop = (
            bd.Pos(1210.0, sy * (hood_w / 2.0 + 18.0), z_skid_top + 380.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=34.0, height=34.0)
        )
        estop.material = mat.scheuerle_red()
        cabinets.append(estop)
    parts.append(bd.Compound(children=cabinets, label="control_panels"))

    # 5. Stainless Steel Diesel Exhaust Muffler & Smoothly Bent Vertical Exhaust Stack
    muffler = (
        bd.Pos(1380.0, -560.0, z_roof)
        * bd.Cylinder(radius=145.0, height=280.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    stack = (
        bd.Pos(1380.0, -560.0, z_roof + 280.0)
        * bd.Cylinder(radius=72.0, height=440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    elbow = bd.Pos(1380.0, -560.0, z_roof + 720.0) * bd.Sphere(radius=72.0)
    tip = (
        bd.Pos(1380.0, -560.0, z_roof + 720.0)
        * bd.Rot(0, -38, 0)
        * bd.Cylinder(radius=72.0, height=160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    exhaust = muffler + stack + elbow + tip
    exhaust.label = "diesel_exhaust_stack"
    exhaust.material = mat.stainless_hardware()
    parts.append(exhaust)

    # 6. Hollow Hydraulic Reservoir & Pressure Filter Bank (seated squarely on rear canopy roof)
    hyd_outer = bd.Pos(680.0, 520.0, z_roof) * bd.Box(
        680.0, 760.0, 260.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hyd_inner = bd.Pos(680.0, 520.0, z_roof + 24.0) * bd.Box(
        632.0, 712.0, 212.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hyd_tank = hyd_outer - hyd_inner
    hyd_tank.label = "hydraulic_expansion_tank"
    hyd_tank.material = mat.scheuerle_dark_grey()
    parts.append(hyd_tank)

    # 7. Front Safety Yellow Heavy Push Bumper + Work Headlights
    bumper = bd.Pos(L - 120.0, 0, z0 + 20.0) * bd.Box(
        120.0, W + 40.0, 220.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)
    )
    bumper.label = "front_safety_bumper"
    bumper.material = mat.safety_yellow()
    parts.append(bumper)

    # Dual work lights + Twin roof amber rotating strobe beacons
    lights = []
    for sy in (-1.0, 1.0):
        headlight = bd.Pos(L + 10.0, sy * 820.0, z0 + 130.0) * bd.Box(20.0, 180.0, 95.0)
        headlight.material = mat.amber_beacon()
        headlight.color = "#f8fafc"
        lights.append(headlight)

        # Strobe mast + amber dome on roof corners
        mast = bd.Pos(hood_x1 - 420.0, sy * 860.0, z_roof) * bd.Cylinder(
            radius=28.0, height=130.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        mast.material = mat.dark_charcoal_steel()
        dome = bd.Pos(hood_x1 - 420.0, sy * 860.0, z_roof + 130.0) * bd.Cylinder(
            radius=68.0, height=145.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        dome.material = mat.amber_beacon()
        lights.extend([mast, dome])
    parts.append(bd.Compound(children=lights, label="lights_and_beacons"))

    # 8. 4 Corner Heavy Crane Lifting Padeyes on PPU Roof
    padeyes = []
    for px in (460.0, hood_x1 - 360.0):
        for sy in (-1.0, 1.0):
            eye = bd.Pos(px, sy * (hood_w / 2.0 - 120.0), z_roof) * bd.Box(
                140.0, 36.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            hole = (
                bd.Pos(px, sy * (hood_w / 2.0 - 120.0), z_roof + 80.0)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(radius=34.0, height=60.0)
            )
            lug = eye - hole
            lug.material = mat.safety_yellow()
            padeyes.append(lug)
    parts.append(bd.Compound(children=padeyes, label="lifting_padeyes"))

    comp = bd.Compound(children=parts, label="ppu_z390")
    bb = comp.bounding_box()
    assert abs(bb.min.Z - specs.PPU_BOTTOM_Z) < 0.5, f"PPU bottom mismatch: {bb.min.Z}"
    return comp


if __name__ == "__main__":
    ppu_z390()
