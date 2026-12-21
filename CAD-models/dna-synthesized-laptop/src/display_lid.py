"""16.0-inch MLD-OLED display lid assembly (built in closed pose, angle = 0 deg).

Includes:
  - CNC-sculpted Aluminum-Graphene composite outer lid shell (4.5 mm total lid stack)
  - Flush 24K-gold molecular DNA Double-Helix & Graphene-Hexagon back emblem inlay
  - 16.0-inch (16:10) Molecular-Layer-Deposited (MLD) IGZO OLED active panel
  - Anti-reflective obsidian sapphire-silica display cover glass + dual-optic camera bar
  - Perimeter elastomer sealing gasket & rear rotating dark-anodized clutch barrel
  - Twin concentric hinge relief pockets matching the stationary base titanium hinge lugs
"""

from __future__ import annotations

import math
import build123d as bd
from cad import model

import spec


def _rrect(cx: float, cy: float, w: float, d: float, r: float, z0: float, z1: float) -> bd.Solid:
    face = bd.RectangleRounded(w, d, r)
    solid = bd.extrude(face, amount=z1 - z0)
    return bd.Pos(cx, cy, z0) * solid


def _hex_prism(cx: float, cy: float, r_outer: float, z0: float, z1: float) -> bd.Solid:
    """Regular flat-topped graphene hexagon prism spanning Z in [z0, z1]."""
    pts = [
        (cx + r_outer * math.cos(math.radians(60 * k)), cy + r_outer * math.sin(math.radians(60 * k)))
        for k in range(6)
    ]
    face = bd.make_face(bd.Polygon(pts))
    return bd.Pos(0, 0, z0) * bd.extrude(face, amount=z1 - z0)


@model
def lid_shell():
    """Ultra-slim Aluminum-Graphene composite lid shell with OLED pocket, emblem recess, and hinge pockets."""
    # Main lid body: Z = 12.60 .. 16.80 (4.20 mm shell), Y = -124.0 .. +122.8 (center -0.6)
    shell = _rrect(0.0, spec.LID_Y_CENTER, spec.LAPTOP_W, spec.LID_D, spec.CORNER_R, 12.60, spec.LID_Z1)

    # Sculpted outer top perimeter fillet (1.6 mm radius around top face Z = 16.80)
    top_e = shell.edges().filter_by(lambda e: abs(e.center().Z - spec.LID_Z1) < 0.05)
    shell = shell.fillet(1.6, top_e)

    # Crisp bottom-edge micro-chamfer
    bot_e = shell.edges().filter_by(lambda e: abs(e.center().Z - 12.60) < 0.05)
    shell = shell.chamfer(0.25, None, bot_e)

    # Inner pocket for display glass & MLD-OLED panel (Z = 12.50 .. 15.30)
    disp_pocket = _rrect(
        0.0, spec.GLASS_Y_CENTER, spec.GLASS_W + 0.6, spec.GLASS_D + 0.6, 8.0, 12.40, 15.30
    )

    # Shallow hexagonal recess on outer top back of lid for the flush gold DNA/Graphene emblem (Z = 16.52 .. 16.90)
    emblem_recess = _hex_prism(0.0, 0.0, 21.5, 16.52, 16.95)

    # Twin concentric hinge relief pockets for stationary base titanium hinge lugs & torque pivot pins
    # Radius = LID_HINGE_POCKET_R (3.2 mm) around (HINGE_Y, HINGE_Z) at X in [+-128.2, +-144.8]
    hinge_pockets = []
    p_x_in = spec.CLUTCH_HALF_W - 0.2                                 # 128.2 mm
    p_x_out = spec.HINGE_LUG_X_OUT + 0.8                              # 144.8 mm
    p_w = p_x_out - p_x_in                                            # 16.6 mm
    p_cx_abs = (p_x_in + p_x_out) / 2.0                               # 136.5 mm
    for sx in (-1.0, 1.0):
        hp = (
            bd.Pos(sx * p_cx_abs, spec.HINGE_Y, spec.HINGE_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(spec.LID_HINGE_POCKET_R, p_w)
        )
        hinge_pockets.append(hp)

    shell = shell - [disp_pocket, emblem_recess, *hinge_pockets]
    solids = shell.solids()
    assert len(solids) == 1, f"Expected 1 solid for lid_shell, got {len(solids)}"
    shell = solids[0]
    shell.label = "lid_shell"
    shell.material = spec.mat_al_graphene_chassis()
    return shell


@model
def dna_helix_emblem():
    """Flush 24K-gold Molecular Double-Helix & Graphene-Hexagon emblem inlaid into the lid back."""
    # Backing dark obsidian graphene inlay disk inside the lid hexagon recess (Z = 16.54 .. 16.70)
    backing = _hex_prism(0.0, 0.0, 21.2, 16.54, 16.70)
    backing.label = "emblem_graphene_backing"
    backing.material = spec.mat_cnt_nram_core()

    # Gold outer graphene hexagon frame + stylized double helix waves & A-T/C-G base-pair rungs (Z = 16.71 .. 16.82)
    z0, z1 = 16.71, 16.82
    h = z1 - z0
    zm = (z0 + z1) / 2.0

    hex_ring = (_hex_prism(0.0, 0.0, 19.6, z0, z1) - _hex_prism(0.0, 0.0, 17.6, z0 - 0.1, z1 + 0.1)).solids()[0]

    # Stylized DNA Double-Helix oriented along Y (vertical when laptop lid is open!)
    # Two sinusoidal ribbons approximated cleanly by smooth segmented capsules + 5 horizontal base-pair rungs
    helix_parts = [hex_ring]
    n_seg = 12
    y_span = 22.0
    amp = 5.4
    for strand_sign in (-1.0, 1.0):
        pts = []
        for i in range(n_seg + 1):
            t = i / n_seg
            y = -y_span / 2.0 + t * y_span
            x = strand_sign * amp * math.sin(2.0 * math.pi * t)
            pts.append((x, y))
        # Build clean straight-bar ribbon segments with circular joint nodes for silky visual continuity
        for i in range(n_seg):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            seg_len = math.hypot(dx, dy)
            ang_deg = math.degrees(math.atan2(dy, dx))
            seg = (
                bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, zm)
                * bd.Rot(0, 0, ang_deg)
                * bd.Box(seg_len + 0.3, 1.25, h)
            )
            helix_parts.append(seg)
            helix_parts.append(bd.Pos(x0, y0, zm) * bd.Cylinder(0.65, h))
        helix_parts.append(bd.Pos(pts[-1][0], pts[-1][1], zm) * bd.Cylinder(0.65, h))

    # 5 horizontal Watson-Crick base-pair rungs spanning between the two helical backbones
    for t in (0.14, 0.25, 0.36, 0.64, 0.75, 0.86):
        y = -y_span / 2.0 + t * y_span
        x_half = abs(amp * math.sin(2.0 * math.pi * t))
        if x_half > 1.2:
            rung = bd.Pos(0.0, y, zm) * bd.Box(2.0 * x_half, 0.90, h)
            helix_parts.append(rung)

    # Fuse gold emblem into one crisp solid
    gold_emblem = helix_parts[0]
    for p in helix_parts[1:]:
        gold_emblem = gold_emblem + p
    gold_emblem = bd.Compound(children=gold_emblem.solids(), label="dna_helix_gold_inlay")
    for s in gold_emblem.solids():
        s.material = spec.mat_gold_metallized()
    gold_emblem.material = spec.mat_gold_metallized()

    return bd.Compound(children=[backing, gold_emblem], label="dna_helix_emblem")


@model
def display_stack():
    """16.0-inch (16:10) MLD IGZO OLED panel, sapphire-silica display glass, camera bar, and lid gasket."""
    # 1. Active 16.0" MLD-OLED emitter panel (Z = 14.05 .. 15.15 -> 0.15 mm clear of lid inner roof 15.30)
    oled = _rrect(0.0, spec.OLED_Y_CENTER, spec.OLED_W, spec.OLED_D, 4.0, 14.05, 15.15)
    oled.label = "oled_panel_16in"
    oled.material = spec.mat_oled_panel()

    # 2. Flush anti-reflective sapphire-silica cover glass (Z = 12.70 .. 13.50 -> 0.55 mm clear of OLED)
    glass = _rrect(0.0, spec.GLASS_Y_CENTER, spec.GLASS_W, spec.GLASS_D, 7.6, 12.70, 13.50)
    glass.label = "display_cover_glass"
    glass.material = spec.mat_display_glass()

    # 3. Subtle inlaid active-screen perimeter hairline bezel frame (dark satin accent at Z = 12.66 .. 12.69?
    #    No, put dual-optics camera & IR sensor bar cleanly at Z = 13.56 .. 13.98 between glass & OLED!)
    cam_bar = _rrect(0.0, -116.2, 34.0, 5.4, 2.2, 13.56, 13.98)
    cam_bar.label = "camera_sensor_bar"
    cam_bar.material = spec.mat_al_graphene_dark()

    # Tiny gold-ringed camera lens & ambient optical sensor visible at front-top of display bezel (Z = 12.63 .. 12.69)
    lens_cam = bd.Pos(-4.0, -116.2, 12.66) * bd.Cylinder(1.2, 0.06)
    lens_ir = bd.Pos(4.0, -116.2, 12.66) * bd.Cylinder(1.0, 0.06)
    lenses = bd.Compound(children=[lens_cam, lens_ir], label="camera_optics")
    for s in lenses.solids():
        s.material = spec.mat_titanium_hinge()
    lenses.material = spec.mat_titanium_hinge()

    # 4. Perimeter elastomer cushioning gasket (Z = 12.35 .. 12.58 -> 0.35 mm clear of base palm rest!)
    #    Trimmed strictly forward of Y = +112.0 so it never enters the rear hinge zone.
    g_outer = _rrect(0.0, spec.GLASS_Y_CENTER, spec.GLASS_W + 5.4, spec.GLASS_D + 5.4, 10.5, 12.35, 12.58)
    g_inner = _rrect(0.0, spec.GLASS_Y_CENTER, spec.GLASS_W + 2.2, spec.GLASS_D + 2.2, 8.9, 12.20, 12.70)
    gasket = (g_outer - g_inner).solids()[0]
    gasket.label = "lid_perimeter_gasket"
    gasket.material = spec.mat_elastomer()

    return bd.Compound(children=[oled, glass, cam_bar, lenses, gasket], label="display_stack")


@model
def lid_clutch_barrel():
    """Rotating center passive-thermal clutch barrel & twin titanium torque-hinge pivot pins."""
    # Center cylindrical D-barrel centered on (HINGE_Y, HINGE_Z), radius 3.0 mm, X: -128.4 .. +128.4
    # Flat-topped at Z = 12.58 (0.02 mm clear of lid_shell underside 12.60) and flush-rear at Y = 122.8
    cyl = (
        bd.Pos(0.0, spec.HINGE_Y, spec.HINGE_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(spec.CLUTCH_BARREL_R, 2.0 * spec.CLUTCH_HALF_W)
    )
    clip_box = bd.Pos(0.0, spec.HINGE_Y - 0.35, 10.79) * bd.Box(
        2.0 * spec.CLUTCH_HALF_W + 2.0, 5.30, 3.58  # Y: 117.5..122.8, Z: 9.00..12.58
    )
    barrel = (cyl & clip_box).solids()[0]
    barrel.label = "lid_clutch_barrel"
    barrel.material = spec.mat_al_graphene_dark()

    # Twin short titanium torque-pivot shafts bridging the 1.6 mm gap between clutch barrel & base hinge lugs
    pins = []
    for side, sx in (("left", -1.0), ("right", 1.0)):
        px = sx * ((spec.CLUTCH_HALF_W + spec.HINGE_LUG_X_IN) / 2.0)  # +-129.2 mm
        pin = (
            bd.Pos(px, spec.HINGE_Y, spec.HINGE_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(1.45, (spec.HINGE_LUG_X_IN - spec.CLUTCH_HALF_W) - 0.12)
        )
        pin.label = f"hinge_pivot_pin_{side}"
        pin.material = spec.mat_titanium_hinge()
        pins.append(pin)

    return bd.Compound(children=[barrel, *pins], label="lid_clutch_barrel_group")


@model
def display_lid_assembly():
    """Complete 16.0-inch MLD-OLED display lid sub-assembly (closed datum)."""
    return bd.Compound(
        children=[
            lid_shell().shape,
            dna_helix_emblem().shape,
            display_stack().shape,
            lid_clutch_barrel().shape,
        ],
        label="display_lid_assembly",
    )


if __name__ == "__main__":
    display_lid_assembly()
