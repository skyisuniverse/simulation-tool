"""First-principles geometric volume, propellant mass, dry shell mass, and envelope validation."""

from __future__ import annotations

import math
from dataclasses import dataclass

from starship_tanks.domain.materials import ALLOY_30X_STAINLESS
from starship_tanks.domain.propellants import PropellantType, get_propellant
from starship_tanks.domain.specs import (
    ALL_TANKS,
    BOOSTER_TANKS,
    SHIP_TANKS,
    STARSHIP_V3_STACK,
    DomeProfile,
    TankGeometrySpec,
)


def nosecone_ogive_radius_m(z_m: float) -> float:
    """Exact tangent-ogive outer radius [m] of the 52.0 m Ship V3 nosecone at axial height z_m.

    Cylindrical fuselage runs Z = 0..33.25 m (R = 4.5 m); tangent ogive runs Z = 33.25..52.0 m.
    """
    z_base = STARSHIP_V3_STACK.ship_nosecone_base_z_m
    z_tip = STARSHIP_V3_STACK.ship_height_m
    r_base = 0.5 * STARSHIP_V3_STACK.outer_diameter_m
    if z_m <= z_base:
        return r_base
    if z_m >= z_tip:
        return 0.0
    length = z_tip - z_base
    ogive_rho = (r_base**2 + length**2) / (2.0 * r_base)
    x_from_base = z_m - z_base
    return math.sqrt(ogive_rho**2 - x_from_base**2) - (ogive_rho - r_base)


def _ellipsoidal_dome_volume(radius_m: float, height_m: float) -> float:
    return (2.0 / 3.0) * math.pi * (radius_m**2) * height_m


def _ellipsoidal_dome_surface_area(radius_m: float, height_m: float) -> float:
    """Exact oblate spheroid half-surface area (a = radius_m >= b = height_m)."""
    if height_m <= 0.0:
        return math.pi * radius_m**2
    if abs(radius_m - height_m) < 1e-9:
        return 2.0 * math.pi * radius_m**2
    if radius_m > height_m:
        ecc = math.sqrt(1.0 - (height_m / radius_m) ** 2)
        return math.pi * (
            radius_m**2 + (height_m**2 / (2.0 * ecc)) * math.log((1.0 + ecc) / (1.0 - ecc))
        )
    # Prolate case (height > radius)
    ecc = math.sqrt(1.0 - (radius_m / height_m) ** 2)
    return math.pi * (radius_m**2 + (radius_m * height_m / ecc) * math.asin(ecc))


def _frustum_volume(r_bottom: float, r_top: float, height: float) -> float:
    return (math.pi * height / 3.0) * (r_bottom**2 + r_bottom * r_top + r_top**2)


def _frustum_lateral_area(r_bottom: float, r_top: float, height: float) -> float:
    slant = math.hypot(r_bottom - r_top, height)
    return math.pi * (r_bottom + r_top) * slant


@dataclass(frozen=True)
class TankVolumeMetrics:
    """Analytical volume, propellant capacity, wetted area, and dry structural shell mass."""

    tank_id: str
    internal_volume_m3: float
    propellant_volume_m3: float
    ullage_volume_m3: float
    propellant_mass_kg: float
    wetted_surface_area_m2: float
    dry_shell_mass_kg: float
    hydrostatic_column_height_m: float


def compute_tank_volume_metrics(spec: TankGeometrySpec) -> TankVolumeMetrics:
    """Compute exact analytical internal volume, propellant mass, and structural dry mass."""
    r_in = spec.inner_radius_m
    r_bore = spec.central_bore_radius_m
    prop = get_propellant(spec.propellant)

    # Cylindrical barrel net volume & area
    annular_area = math.pi * (r_in**2 - r_bore**2)
    v_cyl = annular_area * spec.barrel_length_m
    a_cyl = 2.0 * math.pi * spec.outer_radius_m * spec.barrel_length_m

    # Bottom dome contribution
    v_bot = 0.0
    a_bot = 0.0
    if spec.bottom_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_DOWN:
        v_bot = _ellipsoidal_dome_volume(r_in, spec.bottom_dome_height_m)
        if r_bore > 0.0:
            # Subtract central cylinder bore through dome
            z_bore_dome = spec.bottom_dome_height_m * math.sqrt(max(0.0, 1.0 - (r_bore / r_in) ** 2))
            v_bore_cap = _ellipsoidal_dome_volume(r_bore, spec.bottom_dome_height_m - z_bore_dome)
            v_bot -= math.pi * (r_bore**2) * z_bore_dome + v_bore_cap
        a_bot = _ellipsoidal_dome_surface_area(spec.outer_radius_m, spec.bottom_dome_height_m)
    elif spec.bottom_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_UP:
        # Protrudes UPWARD into tank -> subtracts from barrel bottom volume
        v_bot = -_ellipsoidal_dome_volume(r_in, spec.bottom_dome_height_m)
        # Shared common dome mass counted on the lower LOX tank to prevent double-counting
        a_bot = 0.0 if spec.has_shared_common_dome_bottom else _ellipsoidal_dome_surface_area(
            spec.outer_radius_m, spec.bottom_dome_height_m
        )
    elif spec.bottom_dome_profile == DomeProfile.CONICAL_SUMP_DOWN:
        r_out = 0.5 * spec.outlet_diameter_m
        v_bot = _frustum_volume(r_in, r_out, spec.bottom_dome_height_m)
        a_bot = _frustum_lateral_area(spec.outer_radius_m, r_out, spec.bottom_dome_height_m)

    # Top dome contribution
    v_top = 0.0
    a_top = 0.0
    if spec.top_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_UP:
        v_top = _ellipsoidal_dome_volume(r_in, spec.top_dome_height_m)
        if r_bore > 0.0:
            z_bore_dome = spec.top_dome_height_m * math.sqrt(max(0.0, 1.0 - (r_bore / r_in) ** 2))
            v_bore_cap = _ellipsoidal_dome_volume(r_bore, spec.top_dome_height_m - z_bore_dome)
            v_top -= math.pi * (r_bore**2) * z_bore_dome + v_bore_cap
        a_top = _ellipsoidal_dome_surface_area(spec.outer_radius_m, spec.top_dome_height_m)
    elif spec.top_dome_profile == DomeProfile.OGIVE_CONFORMAL_UP:
        # Smooth frustum + hemispherical top cap matching Ship V3 nosecone apex
        r_cap = 0.5 * spec.top_cap_diameter_m
        h_cap = r_cap
        h_frust = max(0.0, spec.top_dome_height_m - h_cap)
        v_top = _frustum_volume(r_in, r_cap, h_frust) + (2.0 / 3.0) * math.pi * (r_cap**3)
        a_top = _frustum_lateral_area(spec.outer_radius_m, r_cap, h_frust) + 2.0 * math.pi * (r_cap**2)
    elif spec.top_dome_profile == DomeProfile.FLAT_FLANGE:
        v_top = 0.0
        a_top = 0.0

    internal_vol = max(0.0, v_cyl + v_bot + v_top)
    prop_vol = internal_vol * spec.fill_fraction
    ullage_vol = internal_vol * (1.0 - spec.fill_fraction)
    prop_mass = prop_vol * prop.liquid_density_kg_m3
    wetted_area = a_cyl + a_bot + a_top

    # Dry structural mass: barrel + domes + internal stringers + slosh baffles
    rho_steel = ALLOY_30X_STAINLESS.density_kg_m3
    m_barrel = a_cyl * spec.barrel_wall_thickness_m * rho_steel
    m_domes = (a_bot + a_top) * spec.dome_wall_thickness_m * rho_steel
    m_stringers = (
        spec.num_stringers
        * spec.stringer_height_m
        * spec.stringer_thickness_m
        * spec.barrel_length_m
        * rho_steel
    )
    r_baffle_in = max(r_bore, r_in - spec.baffle_radial_width_m)
    a_single_baffle = math.pi * (r_in**2 - r_baffle_in**2)
    m_baffles = spec.num_slosh_baffles * a_single_baffle * spec.baffle_thickness_m * rho_steel
    dry_mass = m_barrel + m_domes + m_stringers + m_baffles

    # Effective liquid column height for hydrostatic head calculation
    hydro_height = spec.total_height_m * spec.fill_fraction

    return TankVolumeMetrics(
        tank_id=spec.tank_id,
        internal_volume_m3=internal_vol,
        propellant_volume_m3=prop_vol,
        ullage_volume_m3=ullage_vol,
        propellant_mass_kg=prop_mass,
        wetted_surface_area_m2=wetted_area,
        dry_shell_mass_kg=dry_mass,
        hydrostatic_column_height_m=hydro_height,
    )


@dataclass(frozen=True)
class StackMassBudget:
    """Aggregated propellant and structural tank mass budget across Starship V3."""

    booster_lox_kg: float
    booster_ch4_kg: float
    booster_total_propellant_kg: float
    booster_of_ratio: float
    booster_dry_tanks_kg: float
    ship_lox_kg: float
    ship_ch4_kg: float
    ship_total_propellant_kg: float
    ship_of_ratio: float
    ship_dry_tanks_kg: float
    total_stack_propellant_kg: float
    total_stack_dry_tanks_kg: float


def compute_stack_budget() -> StackMassBudget:
    """Compute full Super Heavy Booster V3 + Starship Ship V3 propellant & tank dry mass budget."""
    b_metrics = [compute_tank_volume_metrics(t) for t in BOOSTER_TANKS]
    s_metrics = [compute_tank_volume_metrics(t) for t in SHIP_TANKS]

    # Note: Booster LOX header sits inside Main LOX volume; subtract its exterior displacement from Main LOX
    b_lox_header_spec = next(t for t in BOOSTER_TANKS if t.tank_id == "booster_lox_header")
    b_lox_header_vol = compute_tank_volume_metrics(b_lox_header_spec).internal_volume_m3
    lox_rho = get_propellant(PropellantType.LOX).liquid_density_kg_m3

    b_lox = sum(
        m.propellant_mass_kg
        for t, m in zip(BOOSTER_TANKS, b_metrics)
        if t.propellant == PropellantType.LOX
    ) - b_lox_header_vol * b_lox_header_spec.fill_fraction * lox_rho
    b_ch4 = sum(
        m.propellant_mass_kg
        for t, m in zip(BOOSTER_TANKS, b_metrics)
        if t.propellant == PropellantType.LCH4
    )
    b_dry = sum(m.dry_shell_mass_kg for m in b_metrics)

    s_lox = sum(
        m.propellant_mass_kg
        for t, m in zip(SHIP_TANKS, s_metrics)
        if t.propellant == PropellantType.LOX
    )
    s_ch4 = sum(
        m.propellant_mass_kg
        for t, m in zip(SHIP_TANKS, s_metrics)
        if t.propellant == PropellantType.LCH4
    )
    s_dry = sum(m.dry_shell_mass_kg for m in s_metrics)

    return StackMassBudget(
        booster_lox_kg=b_lox,
        booster_ch4_kg=b_ch4,
        booster_total_propellant_kg=b_lox + b_ch4,
        booster_of_ratio=b_lox / b_ch4,
        booster_dry_tanks_kg=b_dry,
        ship_lox_kg=s_lox,
        ship_ch4_kg=s_ch4,
        ship_total_propellant_kg=s_lox + s_ch4,
        ship_of_ratio=s_lox / s_ch4,
        ship_dry_tanks_kg=s_dry,
        total_stack_propellant_kg=(b_lox + b_ch4) + (s_lox + s_ch4),
        total_stack_dry_tanks_kg=b_dry + s_dry,
    )


def validate_all_specs() -> list[str]:
    """Validate geometric clearances, positive volumes, nosecone containment, and O/F balance.

    Returns a list of error strings (empty list means all checks passed).
    """
    errors: list[str] = []

    for spec in ALL_TANKS:
        if spec.barrel_wall_thickness_m <= 0.0 or spec.dome_wall_thickness_m <= 0.0:
            errors.append(f"{spec.tank_id}: wall thickness must be positive.")
        if spec.inner_radius_m <= spec.central_bore_radius_m:
            errors.append(f"{spec.tank_id}: central bore exceeds inner radius.")
        metrics = compute_tank_volume_metrics(spec)
        if metrics.internal_volume_m3 <= 0.0:
            errors.append(f"{spec.tank_id}: internal volume is non-positive.")

    # Check Booster offset LOX header clearance inside Main LOX annular gap
    b_lox = next(t for t in BOOSTER_TANKS if t.tank_id == "booster_main_lox")
    b_tube = next(t for t in BOOSTER_TANKS if t.tank_id == "booster_ch4_transfer_tube")
    b_hdr = next(t for t in BOOSTER_TANKS if t.tank_id == "booster_lox_header")
    inner_gap = (b_hdr.radial_offset_x_m - b_hdr.outer_radius_m) - b_tube.outer_radius_m
    outer_gap = b_lox.inner_radius_m - (b_hdr.radial_offset_x_m + b_hdr.outer_radius_m)
    if inner_gap < 0.10:
        errors.append(f"booster_lox_header inner clearance to transfer tube too small: {inner_gap:.3f} m")
    if outer_gap < 0.10:
        errors.append(f"booster_lox_header outer clearance to Main LOX wall too small: {outer_gap:.3f} m")

    # Check Ship nosecone header tanks fit inside exact 52.0 m tangent-ogive nosecone envelope
    for hdr_id in ("ship_lox_header", "ship_ch4_header"):
        hdr = next(t for t in SHIP_TANKS if t.tank_id == hdr_id)
        for z_check, r_tank in (
            (hdr.z_barrel_bottom_m, hdr.outer_radius_m),
            (hdr.z_barrel_top_m, hdr.outer_radius_m),
            (hdr.z_highest_m - 0.15, 0.5 * hdr.top_cap_diameter_m if hdr.top_cap_diameter_m > 0 else 0.15),
        ):
            r_env = nosecone_ogive_radius_m(z_check)
            clearance = r_env - r_tank
            if clearance < 0.08:
                errors.append(
                    f"{hdr_id} at z={z_check:.2f} m violates nosecone ogive envelope "
                    f"(r_tank={r_tank:.2f} m vs r_nose={r_env:.2f} m, clearance={clearance:.3f} m)"
                )

    # Check axial separation between Ship LOX header and Ship CH4 header
    s_lox_hdr = next(t for t in SHIP_TANKS if t.tank_id == "ship_lox_header")
    s_ch4_hdr = next(t for t in SHIP_TANKS if t.tank_id == "ship_ch4_header")
    if s_lox_hdr.z_lowest_m - s_ch4_hdr.z_highest_m < 0.25:
        errors.append("ship_lox_header and ship_ch4_header lack axial plumbing clearance.")

    # Check Booster and Ship propellant budgets match Starship V3 target envelope
    budget = compute_stack_budget()
    if not (3.30 <= budget.booster_of_ratio <= 3.80):
        errors.append(f"Booster O/F ratio out of Raptor 3 range: {budget.booster_of_ratio:.3f}")
    if not (3.30 <= budget.ship_of_ratio <= 3.80):
        errors.append(f"Ship O/F ratio out of Raptor 3 range: {budget.ship_of_ratio:.3f}")

    return errors
