"""SpaceX Removable Upper-Stage Starship Aft-Skirt Transport Adapter Ring.

Drops directly onto the 9 m Booster Transport Stand ring (Z = 6,360 mm) via 10 locating
spacer legs positioned cleanly in the open deck bays BETWEEN the 20 booster hold-down clamps,
so no booster clamps need to be unbolted when switching between Super Heavy Booster / Full-Stack
and Upper-Stage Starship rollouts.

Features:
- Heavy welded steel elevated adapter ring (Z = 6,840 to 7,260 mm, clearing all 20 retracted booster clamps)
- 10 radial locating legs landing at odd 18-deg midpoints (9, 45, 81, ..., 333 deg) on Z = 6,360 mm
- 6 heavy-duty Starship aft-skirt clamp pedestals with TPS-safe curved neoprene bolsters
  (positioned at 0, 48, 132, 180, 228, 312 deg -> wide ±42 deg clear bays at ±90 deg for aft aero flaps!)
- 4 crane rigging lifting padeyes for rapid overhead crane installation
"""

import build123d as bd
from cad import model

from lib import materials as mat
from lib import specs


@model
def ship_transport_adapter():
    """Removable Starship upper-stage adapter ring seated on the BTS top deck (Z = 6,360 mm)."""
    z_base = specs.SHIP_ADAPTER_BASE_Z   # 6,360 mm (flush on BTS ring deck)
    leg_h = 760.0                        # Raises adapter ring underside to Z = 7,120 mm (clears +50 deg clamps!)
    z_ring_bot = z_base + leg_h          # 7,120 mm
    ring_h = 400.0                       # Adapter ring depth (Z = 7,120 to 7,520 mm)
    z_ring_top = z_ring_bot + ring_h     # 7,520 mm

    r_in = 4420.0                        # Clears Starship 3x Sea-Level + 3x RVac engine nozzles
    r_out = 5320.0                       # Concentric within BTS 5,500 mm outer ring radius

    parts = []

    # 1. Main Elevated Hollow Welded Steel Box Adapter Ring (42 mm steel plate walls)
    aw = 42.0
    outer_ring_pts = [
        (r_in, z_ring_bot),
        (r_out, z_ring_bot),
        (r_out, z_ring_top),
        (r_in, z_ring_top),
    ]
    inner_ring_pts = [
        (r_in + aw, z_ring_bot + aw),
        (r_out - aw, z_ring_bot + aw),
        (r_out - aw, z_ring_top - aw),
        (r_in + aw, z_ring_top - aw),
    ]
    ring_sec = (
        bd.Face(bd.Wire.make_polygon([bd.Vector(r, 0, z) for r, z in outer_ring_pts], close=True))
        - bd.Face(bd.Wire.make_polygon([bd.Vector(r, 0, z) for r, z in inner_ring_pts], close=True))
    )
    ring = bd.revolve(ring_sec, axis=bd.Axis.Z, revolution_arc=360)

    # 10 Heavy Radial Locating Legs seated on Z = 6,360 mm at midpoints between booster clamps
    # Midpoints: 9, 45, 81, 117, 153, 189, 225, 261, 297, 333 deg (each 9 deg = 770 mm from nearest clamp!)
    leg_angles = tuple(9.0 + i * 36.0 for i in range(10))
    for ang in leg_angles:
        leg = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4940.0, 0.0, z_base)
            * bd.Box(680.0, 260.0, leg_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        foot = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4940.0, 0.0, z_base)
            * bd.Box(780.0, 380.0, 50.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        ring = ring + leg + foot

    ring.label = "ship_adapter_ring"
    ring.material = mat.spacex_ship_adapter_white()
    parts.append(ring)

    # 2. 6 Starship Aft-Skirt Clamp Pedestals & Curved TPS-Safe Neoprene Cushion Shoes
    # Wide ±42 deg clear bays at +90 deg (+Y) and -90 deg (-Y) accommodate the Starship's two aft flaps!
    pedestals = []
    pads = []
    for ang in specs.SHIP_CLAMP_ANGLES_DEG:
        # Heavy steel L-clamp pedestal bolted to adapter top deck (Z = 7,280 to 7,960 mm)
        base_blk = bd.Pos(4880.0, 0.0, z_ring_top) * bd.Box(
            540.0, 420.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        upright = bd.Pos(4710.0, 0.0, z_ring_top + 220.0) * bd.Box(
            240.0, 340.0, 480.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # Inward seating shelf catching the Starship 9.0 m (R = 4,500) aft skirt rim
        shelf = bd.Pos(4540.0, 0.0, z_ring_top) * bd.Box(
            240.0, 420.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        ped = bd.Rot(0, 0, ang) * (base_blk + upright + shelf)
        ped.material = mat.safety_yellow()
        pedestals.append(ped)

        # High-durometer neoprene TPS-safe cushion pad facing the R = 4,500 mm Ship aft skirt wall
        pad_side = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4560.0, 0.0, z_ring_top + 240.0)
            * bd.Box(60.0, 320.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pad_seat = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4510.0, 0.0, z_ring_top + 140.0)
            * bd.Box(160.0, 380.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pad = pad_side + pad_seat
        pad.material = mat.tps_pad_neoprene()
        pad.color = "#2b4c7e"
        pads.append(pad)

    parts.append(bd.Compound(children=pedestals, label="ship_aft_skirt_clamps"))
    parts.append(bd.Compound(children=pads, label="tps_neoprene_bolsters"))

    # 3. 4 Crane Lifting Padeyes on Outer Rim (at 27, 153, 207, 333 deg — clear of clamps!)
    lugs = []
    for ang in (27.0, 153.0, 207.0, 333.0):
        eye = bd.Pos(5180.0, 0.0, z_ring_top) * bd.Box(
            220.0, 56.0, 240.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        hole = bd.Pos(5180.0, 0.0, z_ring_top + 145.0) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=48.0, height=80.0)
        lug = bd.Rot(0, 0, ang) * (eye - hole)
        lug.material = mat.safety_yellow()
        lugs.append(lug)
    parts.append(bd.Compound(children=lugs, label="adapter_lifting_padeyes"))

    comp = bd.Compound(children=parts, label="ship_transport_adapter")
    bb = comp.bounding_box()
    assert abs(bb.min.Z - specs.SHIP_ADAPTER_BASE_Z) < 0.5, f"Adapter base Z mismatch: {bb.min.Z}"
    return comp


if __name__ == "__main__":
    ship_transport_adapter()
