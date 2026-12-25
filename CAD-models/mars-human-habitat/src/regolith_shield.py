"""ARES-IV Martian Surface Habitat — 3D-Printed Sintered Regolith Radiation Carapace.

Builds:
  - 450 mm thick vaulted sintered Martian basaltic regolith radiation shield
    (R = 4250..4700, Z = 1550..9180) seated directly onto the foundation ring outer ledge.
  - 12 sculpted aerodynamic vertical buttress ribs wrapping up the cylinder and over the dome,
    plus additive-layering horizontal strata bands for unmistakable Mars 3D-printed character.
  - Radiation-baffled framed brow hoods over the +X Airlock portal, -X Rover Docking portal,
    and -Y panoramic observation viewports & flanking crew portholes.
  - 12 titanium thermal-isolation standoff struts bridging the 140 mm airgap between
    the inner pressure hull ring frames and the sintered regolith inner wall.
  - Full sealed carapace (`regolith_shield`) and architectural cutaway (`regolith_shield_cutaway`).
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

import spec
from pressure_hull import _make_wedge_solid


def _make_regolith_vault():
    """Revolved sintered Martian regolith shell with smooth elliptical dome vault."""
    r_in = spec.R_SHIELD_IN
    r_out = spec.R_SHIELD_OUT
    z0 = spec.Z_SHIELD_BOT
    z_ct = spec.Z_SHIELD_CYL_TOP
    z_top = spec.Z_SHIELD_TOP
    r_open = spec.R_CUPOLA_OUT + 90.0  # 1510 mm: 90 mm thermal gap around cupola collar

    # Vault rises cleanly above pressure hull dome (h_dome = 1800) with >=140 mm thermal airgap everywhere!
    h_vault_out = (z_top - z_ct) + 120.0  # 2340 mm
    h_vault_in = h_vault_out - 380.0      # 1960 mm (> 1800 mm hull dome!)

    th_out = math.degrees(math.acos(r_open / r_out))
    th_in = math.degrees(math.acos(r_open / r_in))
    z_open_out = z_ct + h_vault_out * math.sin(math.radians(th_out))
    z_open_in = z_ct + h_vault_in * math.sin(math.radians(th_in))

    with bd.BuildSketch(bd.Plane.XZ) as sk_out:
        with bd.BuildLine():
            bd.Line((0.0, z0), (r_out, z0))
            bd.Line((r_out, z0), (r_out, z_ct))
            bd.EllipticalCenterArc(
                center=(0.0, z_ct),
                x_radius=r_out,
                y_radius=h_vault_out,
                start_angle=0.0,
                arc_size=th_out,
            )
            bd.Line((r_open, z_open_out), (0.0, z_open_out))
            bd.Line((0.0, z_open_out), (0.0, z0))
        bd.make_face()
    outer_solid = bd.revolve(sk_out.sketch.face(), axis=bd.Axis.Z, revolution_arc=360.0)

    with bd.BuildSketch(bd.Plane.XZ) as sk_in:
        with bd.BuildLine():
            bd.Line((0.0, z0 - 20.0), (r_in, z0 - 20.0))
            bd.Line((r_in, z0 - 20.0), (r_in, z_ct))
            bd.EllipticalCenterArc(
                center=(0.0, z_ct),
                x_radius=r_in,
                y_radius=h_vault_in,
                start_angle=0.0,
                arc_size=th_in,
            )
            bd.Line((r_open, z_open_in), (r_open, z_top + 400.0))
            bd.Line((r_open, z_top + 400.0), (0.0, z_top + 400.0))
            bd.Line((0.0, z_top + 400.0), (0.0, z0 - 20.0))
        bd.make_face()
    inner_solid = bd.revolve(sk_in.sketch.face(), axis=bd.Axis.Z, revolution_arc=360.0)

    shell = outer_solid - inner_solid

    # Carve subtle horizontal 3D-printed strata shadow grooves along cylindrical outer face
    grooves = []
    for z_g in range(2150, 7100, 550):
        g_out = bd.Pos(0, 0, z_g) * bd.Cylinder(r_out + 10.0, 32.0)
        g_in = bd.Pos(0, 0, z_g) * bd.Cylinder(r_out - 28.0, 40.0)
        grooves.append(g_out - g_in)
    shell = shell - grooves
    return shell


def _make_carapace_ribs():
    """12 sculpted exterior vertical buttress ribs following the vault curvature."""
    r_in = spec.R_SHIELD_OUT - 35.0
    r_out = spec.R_SHIELD_RIB_OUT
    z0 = spec.Z_SHIELD_BOT
    z_ct = spec.Z_SHIELD_CYL_TOP
    z_top = spec.Z_SHIELD_TOP
    r_open = spec.R_CUPOLA_OUT + 130.0

    h_vault_rib = (z_top - z_ct) + 250.0  # 2470 mm outer rib crest
    h_vault_in = (z_top - z_ct) + 20.0    # 2240 mm strictly inside outer shell, >280 mm outside airgap!
    th_rib = math.degrees(math.acos(r_open / r_out))
    th_in = math.degrees(math.acos(r_open / r_in))
    z_rib_end = z_ct + h_vault_rib * math.sin(math.radians(th_rib))
    z_in_end = z_ct + h_vault_in * math.sin(math.radians(th_in))

    # Build one rib profile in XZ plane with concentric inner & outer elliptical arcs
    with bd.BuildSketch(bd.Plane.XZ) as sk_rib:
        with bd.BuildLine():
            bd.Line((r_in, z0), (r_out, z0))
            bd.Line((r_out, z0), (r_out, z_ct))
            bd.EllipticalCenterArc(
                center=(0.0, z_ct),
                x_radius=r_out,
                y_radius=h_vault_rib,
                start_angle=0.0,
                arc_size=th_rib,
            )
            bd.Line((r_open, z_rib_end), (r_open, z_in_end))
            bd.EllipticalCenterArc(
                center=(0.0, z_ct),
                x_radius=r_in,
                y_radius=h_vault_in,
                start_angle=th_in,
                arc_size=-th_in,
            )
            bd.Line((r_in, z_ct), (r_in, z0))
        bd.make_face()
    # Extrude along +Y and -Y by 110 mm each (220 mm wide buttress rib)
    single_rib = bd.extrude(sk_rib.sketch.face(), 110.0, both=True)

    # Subtract outer vault core so ribs sit cleanly outside the shell (no overlapping solids!)
    # We'll trim ribs outside the main shell outer volume cleanly below.
    ribs = []
    # Angles at 15, 45, 75, 105, ... deg so ribs frame (and never block) 0, 180, +/-90 portals!
    for i in range(12):
        deg = i * 30.0 + 15.0
        ribs.append(bd.Rot(0, 0, deg) * single_rib)
    return ribs[0] + ribs[1:]


def _shield_cutouts(cutaway: bool):
    """Portals, viewports, umbilical penetrations, and optional cutaway wedge."""
    # +X EVA Airlock passage through regolith shield (with 50 mm thermal collar clearance)
    airlock_cut = (
        bd.Pos(spec.R_SHIELD_IN - 300.0, 0, spec.Z_AIRLOCK_AXIS)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            spec.R_AIRLOCK_OUT + 50.0,
            1500.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # -X Rover Docking tunnel passage through regolith shield
    dock_cut = (
        bd.Pos(-spec.R_SHIELD_IN + 300.0, 0, spec.Z_DOCK_AXIS)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(
            spec.R_DOCK_OUT + 50.0,
            1500.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # -Y Panoramic armored viewport recesses (flared openings on Level 1 & Level 2)
    vp1_cut = bd.Pos(0, -spec.R_SHIELD_OUT + 100.0, 3420.0) * bd.Box(2060.0, 1400.0, 1140.0)
    vp2_cut = bd.Pos(0, -spec.R_SHIELD_OUT + 100.0, 6020.0) * bd.Box(2420.0, 1400.0, 1280.0)

    # Flanking Level 2 porthole openings at -150 and -30 deg
    portholes = [
        bd.Rot(0, 0, deg)
        * bd.Pos(spec.R_SHIELD_OUT - 100.0, 0, 6020.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(450.0, 1400.0)
        for deg in (-150.0, -30.0)
    ]

    # +Y Utility umbilical bridge penetration (for ECLSS/ISRU pipes & power bus)
    umbilical_cut = bd.Pos(0, spec.R_SHIELD_OUT - 100.0, 2650.0) * bd.Box(1520.0, 1400.0, 920.0)

    # Roof Comms Mast pedestal penetration on +Y dome shoulder (tall enough to clear raised vault!)
    comms_cut = (
        bd.Pos(spec.X_COMMS_BASE, spec.Y_COMMS_BASE, spec.Z_COMMS_MOUNT - 200.0)
        * bd.Cylinder(380.0, 1600.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    cuts = [airlock_cut, dock_cut, vp1_cut, vp2_cut, *portholes, umbilical_cut, comms_cut]
    if cutaway:
        cuts.append(
            _make_wedge_solid(
                spec.CUTAWAY_START_DEG,
                spec.CUTAWAY_END_DEG,
                spec.R_SHIELD_RIB_OUT + 400.0,
                spec.CUTAWAY_Z_BOT - 10.0,
                spec.CUTAWAY_Z_TOP + 600.0,
            )
        )
    return cuts


def _build_window_hoods(cutaway: bool):
    """Radiation-baffled regolith brow visors & titanium portal trim collars."""
    parts = []

    # +X Airlock portal transition collar (seals airgap between regolith and airlock shell)
    al_col_out = (
        bd.Pos(spec.R_SHIELD_IN + 5.0, 0, spec.Z_AIRLOCK_AXIS)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(spec.R_AIRLOCK_OUT + 48.0, 520.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    al_col_in = (
        bd.Pos(spec.R_SHIELD_IN - 20.0, 0, spec.Z_AIRLOCK_AXIS)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(spec.R_AIRLOCK_OUT + 4.0, 570.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    al_collar = al_col_out - al_col_in
    spec.apply_material(al_collar, "titanium", "titanium_dark", "shield_airlock_collar")
    parts.append(al_collar)

    # -X Rover Docking portal transition collar
    dk_col_out = (
        bd.Pos(-spec.R_SHIELD_IN - 5.0, 0, spec.Z_DOCK_AXIS)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(spec.R_DOCK_OUT + 48.0, 520.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    dk_col_in = (
        bd.Pos(-spec.R_SHIELD_IN + 20.0, 0, spec.Z_DOCK_AXIS)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(spec.R_DOCK_OUT + 4.0, 570.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    dk_collar = dk_col_out - dk_col_in
    spec.apply_material(dk_collar, "titanium", "titanium_dark", "shield_dock_collar")
    parts.append(dk_collar)

    # Crown trim collar rim framing the cupola opening in the regolith dome
    crown_r_in = spec.R_CUPOLA_OUT + 50.0
    crown_r_out = spec.R_CUPOLA_OUT + 170.0
    crown = (
        bd.Pos(0, 0, 9260.0)
        * bd.Cylinder(crown_r_out, 115.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, 9250.0)
        * bd.Cylinder(crown_r_in, 135.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spec.apply_material(crown, "titanium", "hull_frame", "shield_crown_collar")
    parts.append(crown)

    if not cutaway:
        # Sculpted overhead regolith radiation brow visors above the two front -Y panoramic viewports
        for tag, z_top_vp, w_vp in (("brow_level1", 3990.0, 2120.0), ("brow_level2", 6660.0, 2480.0)):
            visor = bd.Pos(0, -spec.R_SHIELD_OUT - 140.0, z_top_vp + 85.0) * bd.Box(
                w_vp, 320.0, 150.0
            )
            # Clip inner face of visor cleanly outside R_SHIELD_OUT + 2
            trim_cyl = bd.Pos(0, 0, z_top_vp - 100.0) * bd.Cylinder(
                spec.R_SHIELD_OUT + 2.0, 400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            visor = visor - trim_cyl
            spec.apply_material(visor, "regolith", "regolith_rib", tag)
            parts.append(visor)

    return parts


def _build_standoff_struts(cutaway: bool):
    """Thermal-isolation titanium standoff struts bridging pressure hull frames to regolith shell."""
    r0 = spec.R_HULL_RIB_OUT + 2.0  # 4112
    r1 = spec.R_SHIELD_IN - 2.0     # 4248
    dr = r1 - r0                    # 136 mm radial span
    r_mid = (r0 + r1) / 2.0

    struts = []
    for z_ring in (2060.0, 4775.0, 7140.0):
        for i in range(12):
            deg = i * 30.0 + 15.0
            if cutaway and (spec.CUTAWAY_START_DEG - 8.0 <= deg - 360.0 <= spec.CUTAWAY_END_DEG + 8.0):
                continue
            # Also check positive angle wrap
            norm_deg = deg - 360.0 if deg > 180.0 else deg
            if cutaway and (spec.CUTAWAY_START_DEG - 8.0 <= norm_deg <= spec.CUTAWAY_END_DEG + 8.0):
                continue
            st = (
                bd.Rot(0, 0, deg)
                * bd.Pos(r_mid, 0, z_ring)
                * bd.Box(dr, 70.0, 80.0)
            )
            struts.append(st)
    combined = struts[0] + struts[1:]
    spec.apply_material(combined, "orange_coat", "safety_orange", "thermal_standoff_struts")
    return combined


def build_regolith_shield(cutaway: bool = False):
    """Build full or cutaway 3D-printed Martian sintered regolith radiation shield."""
    vault = _make_regolith_vault()
    ribs = _make_carapace_ribs()
    # Subtract the solid outer vault from ribs so ribs are distinct exterior cladding with zero overlap
    ribs_clean = ribs - vault
    cuts = _shield_cutouts(cutaway=cutaway)

    vault = vault - cuts
    ribs_clean = ribs_clean - cuts

    hoods = _build_window_hoods(cutaway=cutaway)
    # Seat crown collar & brow visors with zero overlap against carapace & buttress ribs
    crown_parts = [p for p in hoods if p.label == "shield_crown_collar"]
    if crown_parts:
        vault = vault - crown_parts[0]
    cleaned_hoods = []
    for p in hoods:
        if p.label and p.label.startswith("brow_"):
            trimmed = p - ribs_clean
            spec.apply_material(trimmed, "regolith", "regolith_rib", p.label)
            cleaned_hoods.append(trimmed)
        else:
            cleaned_hoods.append(p)

    spec.apply_material(vault, "regolith", "regolith_shell", "regolith_carapace")
    spec.apply_material(ribs_clean, "regolith", "regolith_rib", "regolith_buttress_ribs")

    standoffs = _build_standoff_struts(cutaway=cutaway)
    standoffs = standoffs - cuts
    spec.apply_material(standoffs, "orange_coat", "safety_orange", "thermal_standoff_struts")

    label = "regolith_shield_cutaway" if cutaway else "regolith_shield"
    return bd.Compound(
        children=[vault, ribs_clean, *cleaned_hoods, standoffs],
        label=label,
    )


@model
def regolith_shield():
    """Complete sealed 3D-printed Martian regolith radiation carapace."""
    return build_regolith_shield(cutaway=False)


@model
def regolith_shield_cutaway():
    """Architectural cutaway sintered regolith carapace exposing wall layers."""
    return build_regolith_shield(cutaway=True)


if __name__ == "__main__":
    regolith_shield()
    regolith_shield_cutaway()
