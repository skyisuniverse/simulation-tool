"""Solar Power Array Truss, Articulating PV Wings, and Ammonia Thermal Radiators.

Models:
- solar_truss_core: Fixed inner aluminum space-frame solar truss stubs along ±X at Z = +5,900 mm,
  carrying Integrated Equipment Assembly (IEA) Li-Ion battery packs and SARJ rotary drive drums.
- solar_wing_stbd: Articulating starboard (+X) dual-pair triple-junction solar array wing
  (x = +6,460 .. +27,200 mm, 360-deg clear of the spinning centrifuge ring).
- solar_wing_port: Articulating port (-X) dual-pair triple-junction solar array wing
  (x = -27,200 .. -6,460 mm).
- radiator_assembly: Fixed orthogonal Active Thermal Control System (ATCS) ammonia radiator
  wings along ±Y at Z = -5,600 mm (total span 34.4 m, > 2.0 m clear below the spinning ring).
"""

import build123d as bd
from cad import model

import spec


def _strut_between(p1, p2, radius: float):
    """Cylinder connecting two 3D points."""
    v = p2 - p1
    z_dir = v.normalized()
    ref = bd.Vector(0.0, 0.0, 1.0) if abs(z_dir.Z) < 0.9 else bd.Vector(1.0, 0.0, 0.0)
    x_dir = ref.cross(z_dir).normalized()
    return bd.Location(bd.Plane(origin=p1, x_dir=x_dir, z_dir=z_dir)) * bd.Cylinder(
        radius, v.length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )


def _build_open_box_truss_x(x0: float, x1: float, half_yz: float, z_center: float,
                            bays: int, chord_r: float, diag_r: float):
    """Build a crisp fused triangulated square space-frame truss along X from x0 to x1."""
    length = abs(x1 - x0)
    x_min = min(x0, x1)
    dx = length / bays
    parts = []

    # 4 longitudinal main chord tubes
    corners = [
        (-half_yz, -half_yz),
        (half_yz, -half_yz),
        (half_yz, half_yz),
        (-half_yz, half_yz),
    ]
    for cy, cz in corners:
        parts.append(
            bd.Pos(x_min, cy, z_center + cz)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(chord_r, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Transverse batten rings + alternating Warren diagonal braces inset cleanly from ends
    # so only the 4 square-cut longitudinal chords meet the mating flanges/SARJ drums (0.0 mm overlap).
    end_inset = diag_r + 18.0
    x_node_start = x_min + end_inset
    dx = (length - 2.0 * end_inset) / bays

    for b in range(bays + 1):
        xb = x_node_start + b * dx
        for i in range(4):
            y1, z1 = corners[i]
            y2, z2 = corners[(i + 1) % 4]
            parts.append(
                _strut_between(
                    bd.Vector(xb, y1, z_center + z1),
                    bd.Vector(xb, y2, z_center + z2),
                    diag_r,
                )
            )
        if b < bays:
            xn = xb + dx
            for i in range(4):
                y1, z1 = corners[i]
                y2, z2 = corners[(i + 1) % 4]
                if (b + i) % 2 == 0:
                    p_a = bd.Vector(xb, y1, z_center + z1)
                    p_b = bd.Vector(xn, y2, z_center + z2)
                else:
                    p_a = bd.Vector(xb, y2, z_center + z2)
                    p_b = bd.Vector(xn, y1, z_center + z1)
                parts.append(_strut_between(p_a, p_b, diag_r))

    truss = parts[0]
    for p in parts[1:]:
        truss = truss + p
    return truss


def _build_solar_stub(side_sgn: float, label_prefix: str):
    """Build one fixed solar truss stub (+X or -X) with battery boxes and SARJ stator drum."""
    parts = []
    zc = spec.SOLAR_TRUSS_Z
    x_root = side_sgn * spec.SOLAR_COLLAR_R      # ±2,600 mm (exact flush on Zenith collar pad!)
    x_flange = side_sgn * (spec.SOLAR_COLLAR_R + 140.0)  # ±2,740 mm
    x_sarj_in = side_sgn * 5920.0
    x_sarj_out = side_sgn * spec.SOLAR_STUB_END_X        # ±6,400 mm

    # Mounting bulkhead flange plate
    flange = bd.Pos(min(x_root, x_flange), 0.0, zc) * bd.Box(
        140.0, 2.0 * (spec.SOLAR_TRUSS_HALF + 60.0), 2.0 * (spec.SOLAR_TRUSS_HALF + 60.0),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    flange.label = f"{label_prefix}_root_flange"
    spec.apply_titanium_dark(flange)
    parts.append(flange)

    # Open 4-bay space-frame aluminum truss (x_flange .. x_sarj_in)
    truss = _build_open_box_truss_x(
        x_flange, x_sarj_in, spec.SOLAR_TRUSS_HALF - 45.0, zc,
        bays=4, chord_r=45.0, diag_r=28.0,
    )
    truss.label = f"{label_prefix}_truss"
    spec.apply_hull_shell(truss)
    parts.append(truss)

    # Integrated Equipment Assembly (IEA) Li-Ion Battery & PMAD Converter Boxes on top & bottom
    x_iea = side_sgn * 4330.0
    for z_sgn, z_name in ((1.0, "zenith"), (-1.0, "nadir")):
        z_box_base = zc + z_sgn * (spec.SOLAR_TRUSS_HALF + 5.0)
        iea = bd.Pos(x_iea, 0.0, z_box_base) * bd.Box(
            1380.0, 740.0, 380.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN if z_sgn > 0 else bd.Align.MAX),
        )
        iea.label = f"{label_prefix}_battery_iea_{z_name}"
        spec.apply_gold_mli(iea)
        parts.append(iea)

    # SARJ (Solar Array Rotary Joint) Stator Drive Drum (|x| = 5,920 .. 6,400)
    sarj_x0 = min(x_sarj_in, x_sarj_out)
    sarj_len = abs(x_sarj_out - x_sarj_in)
    sarj = (
        bd.Pos(sarj_x0, 0.0, zc)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(620.0, sarj_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Trim any tiny corner overlap with truss chords cleanly by starting sarj at x_sarj_in
    sarj.label = f"{label_prefix}_sarj_stator"
    spec.apply_titanium_dark(sarj)
    parts.append(sarj)

    # Gold thermal gear-shroud accent band around SARJ stator center
    sarj_band = (
        bd.Pos(sarj_x0 + 140.0, 0.0, zc)
        * bd.Rot(0.0, 90.0, 0.0)
        * (
            bd.Cylinder(655.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(620.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    )
    sarj_band.label = f"{label_prefix}_sarj_shroud"
    spec.apply_gold_mli(sarj_band)
    parts.append(sarj_band)

    return bd.Compound(children=parts, label=label_prefix)


@model
def solar_truss_core():
    """Fixed inner solar truss backbone, battery IEAs, and SARJ alpha rotary stators."""
    stbd = _build_solar_stub(1.0, "solar_stub_stbd")
    port = _build_solar_stub(-1.0, "solar_stub_port")
    return bd.Compound(children=[stbd, port], label="solar_truss_core")


def _build_solar_wing(side_sgn: float, label: str):
    """Build one articulating solar array wing (+X starboard or -X port), flat at Z = SOLAR_TRUSS_Z."""
    parts = []
    zc = spec.SOLAR_TRUSS_Z
    x0 = side_sgn * spec.SOLAR_WING_START_X   # ±6,460 mm (60 mm clean rotary gap from SARJ stator)
    x_hub_end = side_sgn * 6920.0
    x_tip = side_sgn * spec.SOLAR_WING_END_X  # ±27,200 mm

    # 1. SARJ Rotor Hub & Rotary Drive Collar (|x| = 6,460 .. 6,920)
    rotor = (
        bd.Pos(min(x0, x_hub_end), 0.0, zc)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(540.0, abs(x_hub_end - x0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    rotor.label = f"{label}_sarj_rotor"
    spec.apply_titanium_light(rotor)
    parts.append(rotor)

    # 2. Central Carbon-Fiber (CFRP) Deployable Truss Spine (|x| = 6,920 .. 27,200)
    spine = _build_open_box_truss_x(
        x_hub_end, x_tip, half_yz=220.0, z_center=zc,
        bays=16, chord_r=34.0, diag_r=20.0,
    )
    spine.label = f"{label}_cfrp_spine"
    spec.apply_cfrp(spine)
    parts.append(spine)

    # 3. Two Dual-Blanket Triple-Junction Photovoltaic Wing Pairs (Inner & Outer)
    wing_spans = [
        ("inner", 7350.0, 16850.0),   # 9.50 m long
        ("outer", 17450.0, 26950.0),  # 9.50 m long
    ]
    y_in = 340.0
    y_out = spec.SOLAR_PANEL_HALF_W   # 3,450 mm (3.11 m wide per blanket!)

    for span_name, r_a, r_b in wing_spans:
        xa = side_sgn * r_a
        xb = side_sgn * r_b
        x_lo, x_hi = min(xa, xb), max(xa, xb)
        span_len = x_hi - x_lo

        # Transverse structural spreader yoke bars at both ends of this wing pair (spanning -y_out .. +y_out)
        # Split cleanly into ±Y arms starting outside the CFRP spine (|y| >= 260) so 0.0 mm overlap!
        for end_name, xe in (("root", x_lo), ("tip", x_hi)):
            for y_sgn, y_lbl in ((1.0, "pos_y"), (-1.0, "neg_y")):
                arm = bd.Pos(xe, y_sgn * 260.0, zc) * bd.Box(
                    95.0, y_out - 260.0, 85.0,
                    align=(bd.Align.CENTER, bd.Align.MIN if y_sgn > 0 else bd.Align.MAX, bd.Align.CENTER),
                )
                arm.label = f"{label}_{span_name}_{end_name}_spreader_{y_lbl}"
                spec.apply_titanium_light(arm)
                parts.append(arm)

        # 5 segmented fold-out solar cell sub-panels per blanket (clear of spreader bars at ends!)
        n_segs = 5
        usable_len = span_len - 180.0
        seg_pitch = usable_len / n_segs
        seg_len = seg_pitch - 65.0  # 65 mm crisp fold-hinge shadow gap between sub-panels

        # Build ONE segmented PV panel + frame prototype and instance it cleanly!
        # Perimeter titanium frame around the solar cell slab -> 0.0 mm overlap!
        pw = seg_len
        pd = y_out - y_in
        frame_border = 55.0
        frame_proto = (
            bd.Box(pw, pd, 34.0)
            - bd.Box(pw - 2.0 * frame_border, pd - 2.0 * frame_border, 40.0)
        )
        spec.apply_titanium_dark(frame_proto)

        cell_proto = bd.Box(pw - 2.0 * frame_border - 6.0, pd - 2.0 * frame_border - 6.0, 26.0)
        spec.apply_solar_cell(cell_proto)

        # Central longitudinal gold power busbar rail connecting the 5 segments cleanly along ±Y midpoint
        bus_y = 0.5 * (y_in + y_out)
        for y_sgn, y_lbl in ((1.0, "pos_y"), (-1.0, "neg_y")):
            busbar = bd.Pos(x_lo + 48.0, y_sgn * bus_y, zc + 22.0) * bd.Box(
                span_len - 96.0, 65.0, 16.0,
                align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
            )
            busbar.label = f"{label}_{span_name}_busbar_{y_lbl}"
            spec.apply_gold_mli(busbar)
            parts.append(busbar)

            for s_idx in range(n_segs):
                xc = x_lo + 90.0 + (s_idx + 0.5) * seg_pitch
                yc = y_sgn * bus_y
                loc = bd.Pos(xc, yc, zc)
                pf = loc * frame_proto
                pc = loc * cell_proto
                pf.label = f"{label}_{span_name}_{y_lbl}_frame_{s_idx + 1}"
                pc.label = f"{label}_{span_name}_{y_lbl}_cells_{s_idx + 1}"
                parts.extend([pf, pc])

    return bd.Compound(children=parts, label=label)


@model
def solar_wing_stbd():
    """Articulating starboard (+X) solar array wing."""
    wing = _build_solar_wing(1.0, "solar_wing_stbd")
    bb = wing.bounding_box()
    assert bb.max.X > 27000.0, f"Unexpected stbd wing span: {bb}"
    return wing


@model
def solar_wing_port():
    """Articulating port (-X) solar array wing."""
    wing = _build_solar_wing(-1.0, "solar_wing_port")
    bb = wing.bounding_box()
    assert bb.min.X < -27000.0, f"Unexpected port wing span: {bb}"
    return wing


def _build_radiator_wing(side_sgn: float, label: str):
    """Build one orthogonal ammonia ATCS thermal radiator wing along +Y or -Y at Z = -5,600 mm."""
    parts = []
    zc = spec.RAD_TRUSS_Z
    y0 = side_sgn * spec.RAD_START_Y    # ±2,600 mm (exact flush on Nadir radiator collar!)
    y_fl = side_sgn * (spec.RAD_START_Y + 160.0)
    y_tip = side_sgn * spec.RAD_END_Y   # ±17,200 mm

    # Mounting bulkhead flange
    flange = bd.Pos(0.0, min(y0, y_fl), zc) * bd.Box(
        480.0, 160.0, 820.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)
    )
    flange.label = f"{label}_root_flange"
    spec.apply_titanium_dark(flange)
    parts.append(flange)

    # Central thermal support boom spine (|y| = 2,760 .. 17,200)
    y_min_b, y_max_b = min(y_fl, y_tip), max(y_fl, y_tip)
    boom = bd.Pos(0.0, y_min_b, zc) * bd.Box(
        220.0, y_max_b - y_min_b, 320.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)
    )
    boom.label = f"{label}_manifold_boom"
    spec.apply_titanium_dark(boom)
    parts.append(boom)

    # Twin copper ammonia heat-exchange header pipes running along ±X sides of the boom
    for x_sgn, x_lbl in ((-1.0, "left"), (1.0, "right")):
        pipe = (
            bd.Pos(x_sgn * 165.0, y_min_b, zc)
            * bd.Rot(-90.0, 0.0, 0.0)
            * bd.Cylinder(48.0, y_max_b - y_min_b - 60.0,
                          align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pipe.label = f"{label}_ammonia_header_{x_lbl}"
        spec.apply_copper_accent(pipe)
        parts.append(pipe)

    # 8 Crisp Vertical High-Emissivity White Radiator Fin Panels (4 upper + 4 lower)
    # Upper panels span Z = zc + 200 .. zc + RAD_PANEL_HALF_Z (-5,400 .. -4,150 mm)
    # Lower panels span Z = zc - RAD_PANEL_HALF_Z .. zc - 200 (-7,050 .. -5,800 mm)
    panel_h = spec.RAD_PANEL_HALF_Z - 200.0  # 1,250 mm tall each
    n_bays = 4
    y_start_panels = 3400.0
    y_end_panels = 16900.0
    pitch = (y_end_panels - y_start_panels) / n_bays
    panel_len = pitch - 220.0  # 3,155 mm long with crisp expansion spacing

    # Ribbed radiator panel prototype (white plate + 5 slim vertical heat-pipe ribs fused cleanly)
    base_plate = bd.Box(38.0, panel_len, panel_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    rib_x = bd.Box(72.0, 75.0, panel_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    ribbed_panel = base_plate
    for r_idx in range(5):
        ry = -panel_len / 2.0 + 180.0 + r_idx * ((panel_len - 360.0) / 4.0)
        ribbed_panel = ribbed_panel + bd.Pos(0.0, ry, 0.0) * rib_x
    spec.apply_radiator_white(ribbed_panel)

    # Short manifold strut bridging boom (zc ± 160) to panel header (zc ± 200) -> 0.0 mm gap!
    link_proto = bd.Box(80.0, 140.0, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    spec.apply_titanium_light(link_proto)

    for b_idx in range(n_bays):
        yc = side_sgn * (y_start_panels + (b_idx + 0.5) * pitch)
        # Upper panel (+Z from boom)
        up_p = bd.Pos(0.0, yc, zc + 200.0) * ribbed_panel
        up_p.label = f"{label}_panel_zenith_{b_idx + 1}"
        up_lk = bd.Pos(0.0, yc, zc + 160.0) * link_proto
        up_lk.label = f"{label}_mount_zenith_{b_idx + 1}"
        # Lower panel (-Z from boom)
        lo_p = bd.Pos(0.0, yc, zc - 200.0 - panel_h) * ribbed_panel
        lo_p.label = f"{label}_panel_nadir_{b_idx + 1}"
        lo_lk = bd.Pos(0.0, yc, zc - 200.0) * link_proto
        lo_lk.label = f"{label}_mount_nadir_{b_idx + 1}"
        parts.extend([up_p, up_lk, lo_p, lo_lk])

    return bd.Compound(children=parts, label=label)


@model
def radiator_assembly():
    """Active Thermal Control System (ATCS) ammonia radiator wings along ±Y at Z = -5,600 mm."""
    pos_y = _build_radiator_wing(1.0, "radiator_wing_pos_y")
    neg_y = _build_radiator_wing(-1.0, "radiator_wing_neg_y")
    result = bd.Compound(children=[pos_y, neg_y], label="radiator_assembly")
    bb = result.bounding_box()
    assert bb.max.Z < -4000.0, f"Radiators too close to centrifuge ring: {bb}"
    return result


if __name__ == "__main__":
    solar_truss_core()
    solar_wing_stbd()
    solar_wing_port()
    radiator_assembly()
