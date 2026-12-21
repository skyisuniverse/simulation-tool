"""CNC-machined Al 7075-T6 flat-pack structural chassis & cold-plate housing.

Primary load-bearing flight structure for SLV3-BAT-100V-3K6:
- 480 x 416 x 88 mm bath-tub enclosure with precision-lapped thermal cold-plate
- External CNC weight-relief pockets (leaving 3.5 mm web + 8 mm structural ribs)
- Lightweighted full-height central shear spine + internal EMI/thermal bulkhead
- 8 x external M6 spacecraft mounting lugs with triangular stiffening gussets
- 6 x integral machined M3 BMS PCB standoffs + HV/LV EMI divider rib
- Bulkhead connector cutouts (+X) and flame-arrestor vent bore (-X)
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

from lib.spec import (
    ARM_PLUG_BORE,
    ARM_PLUG_Y,
    BASE_T,
    BULKHEAD_X_MAX,
    BULKHEAD_X_MIN,
    CHASSIS_H,
    CONN_Z,
    ELEC_ZONE_X_MAX,
    ELEC_ZONE_X_MIN,
    FLANGE_OUT,
    GND_STUD_Y,
    GND_STUD_Z,
    HV_CONN_BORE,
    HV_CONN_Y,
    INNER_X_MAX,
    INNER_X_MIN,
    INNER_Y_MAX,
    INNER_Y_MIN,
    LID_TAP_DIA,
    MOUNT_HOLE_DIA,
    MOUNT_LUG_H,
    MOUNT_LUG_L,
    MOUNT_X,
    MOUNT_Y,
    PACK_L,
    PACK_W,
    PCB_MOUNT_WORLD,
    PCB_STANDOFF_H,
    PCB_STANDOFF_OD,
    SPINE_W,
    TLM_CONN_BORE,
    TLM_CONN_Y,
    VENT_VALVE_BORE,
    VENT_VALVE_Y,
    VENT_VALVE_Z,
    WALL_T,
)


def lid_bolt_positions():
    """Return (x, y) coordinates for all 24 x M4 lid-fastening screws (clear of R8 corners)."""
    pts = []
    # Perimeter -Y and +Y walls (Y = ±204.0 mm, X = ±228 clear of R=8 corner fillet)
    for x in (-228.0, -152.0, -76.0, 0.0, 76.0, 152.0, 228.0):
        pts.append((x, -PACK_W / 2.0 + WALL_T / 2.0))
        pts.append((x, PACK_W / 2.0 - WALL_T / 2.0))
    # Perimeter -X and +X walls
    for y in (-100.0, 100.0):
        pts.append((-PACK_L / 2.0 + WALL_T / 2.0, y))
        pts.append((PACK_L / 2.0 - WALL_T / 2.0, y))
    # Center spine tie-down screws (Y = 0)
    for x in (-150.0, -50.0, 50.0):
        pts.append((x, 0.0))
    # Internal bulkhead tie-down screws (X = +112.0)
    for y in (-145.0, 0.0, 145.0):
        pts.append(((BULKHEAD_X_MIN + BULKHEAD_X_MAX) / 2.0, y))
    return pts


def _make_chassis():
    with bd.BuildPart() as bp:
        # 1. Outer solid block with vertical corner fillets (R=8 mm)
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(PACK_L, PACK_W, 8.0)
        bd.extrude(amount=CHASSIS_H)

        # 2. Carve the 3 main interior cavities down to Z = BASE_T (6.0 mm)
        cavity_depth = CHASSIS_H - BASE_T
        bay_l = BULKHEAD_X_MIN - INNER_X_MIN  # 340.0 mm
        bay_x_mid = (INNER_X_MIN + BULKHEAD_X_MIN) / 2.0  # -62.0 mm
        bay_w = INNER_Y_MAX - SPINE_W / 2.0  # 194.0 mm
        bay_y_mid = (SPINE_W / 2.0 + INNER_Y_MAX) / 2.0  # 103.0 mm

        elec_l = ELEC_ZONE_X_MAX - ELEC_ZONE_X_MIN  # 116.0 mm
        elec_x_mid = (ELEC_ZONE_X_MIN + ELEC_ZONE_X_MAX) / 2.0  # +174.0 mm
        elec_w = INNER_Y_MAX - INNER_Y_MIN  # 400.0 mm

        with bd.BuildSketch(bd.Plane.XY.offset(BASE_T)):
            with bd.Locations((bay_x_mid, -bay_y_mid), (bay_x_mid, bay_y_mid)):
                bd.RectangleRounded(bay_l, bay_w, 4.0)
            with bd.Locations((elec_x_mid, 0.0)):
                bd.RectangleRounded(elec_l, elec_w, 4.0)
        bd.extrude(amount=cavity_depth, mode=bd.Mode.SUBTRACT)

        # 3. Underside thermal-deck weight-relief pockets (leaving 3.0 mm web & wide contact lands)
        # Keep flat 6.0 mm solid lands under perimeter, spine, bulkhead, and mounting lugs
        with bd.BuildSketch(bd.Plane.XY):
            for px in (-185.0, -103.0, -21.0, 61.0):
                for py in (-145.0, -61.0, 61.0, 145.0):
                    with bd.Locations((px, py)):
                        bd.RectangleRounded(68.0, 68.0, 6.0)
            for py in (-135.0, -52.0, 52.0, 135.0):
                with bd.Locations((174.0, py)):
                    bd.RectangleRounded(82.0, 64.0, 6.0)
        bd.extrude(amount=2.5, mode=bd.Mode.SUBTRACT)

        # 4. External spacecraft mounting lugs (8 x M6) with triangular gussets
        for mx in MOUNT_X:
            for side in (-1, 1):
                y_lug_mid = side * (PACK_W / 2.0 + FLANGE_OUT / 2.0 - 2.0)
                lug_depth = FLANGE_OUT + 4.0
                with bd.BuildSketch(bd.Plane.XY):
                    with bd.Locations((mx, y_lug_mid)):
                        bd.RectangleRounded(MOUNT_LUG_L, lug_depth, 4.0)
                bd.extrude(amount=MOUNT_LUG_H)

                # Twin triangular side gussets tying lug into side wall (Z = 10 to 38 mm)
                for gx_off in (-11.0, 11.0):
                    y_wall = side * (PACK_W / 2.0 - 1.0)
                    y_tip = side * (PACK_W / 2.0 + FLANGE_OUT - 3.0)
                    pts_yz = [
                        (y_wall, MOUNT_LUG_H - 0.5),
                        (y_tip, MOUNT_LUG_H - 0.5),
                        (y_wall, 38.0),
                    ]
                    if side < 0:
                        pts_yz.reverse()
                    with bd.BuildSketch(bd.Plane.YZ.offset(mx + gx_off)):
                        with bd.BuildLine():
                            bd.Polyline(*pts_yz, close=True)
                        bd.make_face()
                    bd.extrude(amount=2.5, both=True)

        # 5. Internal EMI divider rib in Electronics Bay
        with bd.BuildSketch(bd.Plane.XY.offset(BASE_T)):
            with bd.Locations((elec_x_mid, 0.0)):
                bd.Rectangle(elec_l + 2.0, 5.0)
        bd.extrude(amount=36.0)

        # 6. Six integral machined M3 BMS PCB standoffs (Z = 6.0 to 24.0 mm)
        with bd.BuildSketch(bd.Plane.XY.offset(BASE_T)):
            with bd.Locations(*PCB_MOUNT_WORLD):
                bd.Circle(PCB_STANDOFF_OD / 2.0)
        bd.extrude(amount=PCB_STANDOFF_H)

        # 7. External CNC weight-relief pockets on -Y/+Y walls (4.5 mm deep, 3.5 mm web)
        pocket_x_spans = [(-137.5, 92.0), (0.0, 96.0), (137.5, 92.0)]
        for side in (-1, 1):
            y_face = side * (PACK_W / 2.0)
            plane_xz = bd.Plane(
                origin=(0.0, y_face, 0.0),
                x_dir=(1.0, 0.0, 0.0),
                z_dir=(0.0, float(side), 0.0),
            )
            with bd.BuildSketch(plane_xz):
                for px, pw in pocket_x_spans:
                    with bd.Locations((px, 46.0)):
                        bd.RectangleRounded(pw, 58.0, 6.0)
            bd.extrude(amount=-4.5, mode=bd.Mode.SUBTRACT)

        # External CNC pockets on -X rear wall (flanking the vent valve)
        rear_pocket_pl = bd.Plane(
            origin=(-PACK_L / 2.0, 0.0, 0.0),
            x_dir=(0.0, -1.0, 0.0),
            z_dir=(-1.0, 0.0, 0.0),
        )
        with bd.BuildSketch(rear_pocket_pl):
            for py in (-135.0, -56.0, 56.0, 135.0):
                with bd.Locations((py, 44.0)):
                    bd.RectangleRounded(64.0, 56.0, 6.0)
        bd.extrude(amount=-4.5, mode=bd.Mode.SUBTRACT)

        # 8. Internal central shear spine weight-relief cutouts (truss-like aerospace web)
        spine_pl = bd.Plane(
            origin=(0.0, -SPINE_W / 2.0 - 1.0, 0.0),
            x_dir=(1.0, 0.0, 0.0),
            z_dir=(0.0, 1.0, 0.0),
        )
        with bd.BuildSketch(spine_pl):
            for sx in (-190.0, -100.0, 0.0, 75.0):
                with bd.Locations((sx, 40.0)):
                    bd.RectangleRounded(52.0, 42.0, 8.0)
        bd.extrude(amount=SPINE_W + 2.0, mode=bd.Mode.SUBTRACT)

        # 9. Mounting lug M6 through-bores (8 x Ø6.6 mm)
        with bd.BuildSketch(bd.Plane.XY):
            lug_holes = [(mx, my) for mx in MOUNT_X for my in MOUNT_Y]
            with bd.Locations(*lug_holes):
                bd.Circle(MOUNT_HOLE_DIA / 2.0)
        bd.extrude(amount=MOUNT_LUG_H + 5.0, mode=bd.Mode.SUBTRACT)

        # 10. BMS standoff M3 tap bores (Ø2.5 mm, 10 mm deep)
        with bd.BuildSketch(bd.Plane.XY.offset(BASE_T + PCB_STANDOFF_H)):
            with bd.Locations(*PCB_MOUNT_WORLD):
                bd.Circle(1.25)
        bd.extrude(amount=-10.0, mode=bd.Mode.SUBTRACT)

        # 11. Center spine midpoint busbar pass-through saddle notch (-X end)
        with bd.BuildSketch(bd.Plane.XY.offset(73.0)):
            with bd.Locations((-223.0, 0.0)):
                bd.Rectangle(22.0, SPINE_W + 4.0)
        bd.extrude(amount=CHASSIS_H - 73.0 + 2.0, mode=bd.Mode.SUBTRACT)

        # 12. Internal bulkhead pass-through windows (B-, B+, and dual cell-sense flex slots)
        bk_plane = bd.Plane(
            origin=(BULKHEAD_X_MIN - 1.0, 0.0, 0.0),
            x_dir=(0.0, 1.0, 0.0),
            z_dir=(1.0, 0.0, 0.0),
        )
        with bd.BuildSketch(bk_plane):
            with bd.Locations((-103.0, 77.0), (103.0, 77.0)):
                bd.RectangleRounded(22.0, 14.0, 2.5)
            with bd.Locations((-28.0, 79.0), (28.0, 79.0)):
                bd.RectangleRounded(16.0, 10.0, 2.0)
        bd.extrude(amount=BULKHEAD_X_MAX - BULKHEAD_X_MIN + 2.0, mode=bd.Mode.SUBTRACT)

        # 13. External +X connector wall bores & flange mounting holes
        front_plane = bd.Plane(
            origin=(PACK_L / 2.0 + 1.0, 0.0, 0.0),
            x_dir=(0.0, 1.0, 0.0),
            z_dir=(1.0, 0.0, 0.0),
        )
        with bd.BuildSketch(front_plane):
            with bd.Locations((HV_CONN_Y, CONN_Z)):
                bd.Circle(HV_CONN_BORE / 2.0)
            for dy in (-17.5, 17.5):
                for dz in (-17.5, 17.5):
                    with bd.Locations((HV_CONN_Y + dy, CONN_Z + dz)):
                        bd.Circle(1.6)
            with bd.Locations((ARM_PLUG_Y, CONN_Z)):
                bd.Circle(ARM_PLUG_BORE / 2.0)
            for dy in (-13.0, 13.0):
                for dz in (-13.0, 13.0):
                    with bd.Locations((ARM_PLUG_Y + dy, CONN_Z + dz)):
                        bd.Circle(1.6)
            with bd.Locations((TLM_CONN_Y, CONN_Z)):
                bd.Circle(TLM_CONN_BORE / 2.0)
            for dy in (-12.0, 12.0):
                for dz in (-12.0, 12.0):
                    with bd.Locations((TLM_CONN_Y + dy, CONN_Z + dz)):
                        bd.Circle(1.6)
            with bd.Locations((GND_STUD_Y, GND_STUD_Z)):
                bd.Circle(2.5)
        bd.extrude(amount=-(WALL_T + 2.0), mode=bd.Mode.SUBTRACT)

        # 14. External -X wall flame-arrestor rupture-disc vent bore (y_dir = +Z!)
        rear_plane = bd.Plane(
            origin=(-PACK_L / 2.0 - 1.0, 0.0, 0.0),
            x_dir=(0.0, -1.0, 0.0),
            z_dir=(-1.0, 0.0, 0.0),
        )
        with bd.BuildSketch(rear_plane):
            with bd.Locations((-VENT_VALVE_Y, VENT_VALVE_Z)):
                bd.Circle(VENT_VALVE_BORE / 2.0)
        bd.extrude(amount=-(WALL_T + 2.0), mode=bd.Mode.SUBTRACT)

        # 15. Top rim M4 lid-fastening tap drills (24 x Ø3.3 mm, 12 mm deep)
        with bd.BuildSketch(bd.Plane.XY.offset(CHASSIS_H)):
            with bd.Locations(*lid_bolt_positions()):
                bd.Circle(LID_TAP_DIA / 2.0)
        bd.extrude(amount=-12.0, mode=bd.Mode.SUBTRACT)

    chassis = bp.part
    chassis.label = "chassis_housing"
    # Al 7075-T6 aerospace alloy with dark space-qualified hard-anodized titanium-grey look
    al7075 = metals.aluminum()
    chassis.material = materials.anodized("#464e59", substrate=al7075)

    bb = chassis.bounding_box()
    assert abs(bb.size.X - PACK_L) < 1e-3, bb.size
    assert abs(bb.size.Z - CHASSIS_H) < 1e-3, bb.size
    return chassis


@model
def chassis_housing():
    return _make_chassis()


if __name__ == "__main__":
    chassis_housing()
