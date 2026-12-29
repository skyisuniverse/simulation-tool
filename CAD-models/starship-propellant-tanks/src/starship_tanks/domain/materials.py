"""Temperature-dependent aerospace structural and thermal protection material models.

All units are strictly SI (K, Pa, kg/m^3, W/(m*K), J/(kg*K), 1/K).
Zero external dependencies: pure Python math for complete domain isolation.
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass


def _interp_table(temps: tuple[float, ...], values: tuple[float, ...], temperature_k: float) -> float:
    """Piecewise-linear interpolation clamped to the valid table bounds."""
    if len(temps) != len(values) or len(temps) < 2:
        raise ValueError("Interpolation table requires at least two matching (T, value) points.")
    if temperature_k <= temps[0]:
        return values[0]
    if temperature_k >= temps[-1]:
        return values[-1]
    idx = bisect_right(temps, temperature_k) - 1
    t0, t1 = temps[idx], temps[idx + 1]
    v0, v1 = values[idx], values[idx + 1]
    frac = (temperature_k - t0) / (t1 - t0)
    return v0 + frac * (v1 - v0)


@dataclass(frozen=True)
class IsotropicMaterialState:
    """Evaluated isotropic thermomechanical properties at a specific temperature."""

    name: str
    temperature_k: float
    density_kg_m3: float
    youngs_modulus_pa: float
    poissons_ratio: float
    yield_strength_pa: float
    ultimate_strength_pa: float
    thermal_conductivity_w_mk: float
    specific_heat_j_kgk: float
    thermal_expansion_1_k: float
    emissivity: float

    @property
    def youngs_modulus_mpa(self) -> float:
        return self.youngs_modulus_pa * 1e-6

    @property
    def yield_strength_mpa(self) -> float:
        return self.yield_strength_pa * 1e-6

    @property
    def ultimate_strength_mpa(self) -> float:
        return self.ultimate_strength_pa * 1e-6

    @property
    def density_t_per_mm3(self) -> float:
        """Density in CalculiX mm-N-MPa consistent units (tonnes/mm^3)."""
        return self.density_kg_m3 * 1e-12


@dataclass(frozen=True)
class TemperatureDependentMaterial:
    """Temperature-dependent alloy curve (65 K cryogenic through 1200 K reentry)."""

    name: str
    designation: str
    density_kg_m3: float
    poissons_ratio: float
    emissivity: float
    temperatures_k: tuple[float, ...]
    youngs_modulus_gpa: tuple[float, ...]
    yield_strength_mpa: tuple[float, ...]
    ultimate_strength_mpa: tuple[float, ...]
    thermal_conductivity_w_mk: tuple[float, ...]
    specific_heat_j_kgk: tuple[float, ...]
    thermal_expansion_e6_k: tuple[float, ...]

    def at_temperature(self, temperature_k: float) -> IsotropicMaterialState:
        """Evaluate material properties at temperature_k [K]."""
        if temperature_k <= 0.0:
            raise ValueError(f"Temperature must be positive Kelvin, got {temperature_k}")
        return IsotropicMaterialState(
            name=self.name,
            temperature_k=temperature_k,
            density_kg_m3=self.density_kg_m3,
            youngs_modulus_pa=_interp_table(self.temperatures_k, self.youngs_modulus_gpa, temperature_k) * 1e9,
            poissons_ratio=self.poissons_ratio,
            yield_strength_pa=_interp_table(self.temperatures_k, self.yield_strength_mpa, temperature_k) * 1e6,
            ultimate_strength_pa=_interp_table(self.temperatures_k, self.ultimate_strength_mpa, temperature_k) * 1e6,
            thermal_conductivity_w_mk=_interp_table(
                self.temperatures_k, self.thermal_conductivity_w_mk, temperature_k
            ),
            specific_heat_j_kgk=_interp_table(self.temperatures_k, self.specific_heat_j_kgk, temperature_k),
            thermal_expansion_1_k=_interp_table(self.temperatures_k, self.thermal_expansion_e6_k, temperature_k) * 1e-6,
            emissivity=self.emissivity,
        )

    def mean_thermal_strain(self, t_ref_k: float, t_target_k: float, n_steps: int = 40) -> float:
        """Integrate instantaneous CTE from t_ref_k to t_target_k: integral alpha(T) dT."""
        if n_steps < 2:
            raise ValueError("n_steps must be >= 2")
        dt = (t_target_k - t_ref_k) / n_steps
        total = 0.0
        for i in range(n_steps):
            t_mid = t_ref_k + (i + 0.5) * dt
            total += self.at_temperature(t_mid).thermal_expansion_1_k * dt
        return total


@dataclass(frozen=True)
class ThermalInsulationLayer:
    """Thermal protection or cryogenic insulation layer specification."""

    name: str
    thickness_m: float
    density_kg_m3: float
    thermal_conductivity_w_mk: float
    specific_heat_j_kgk: float
    surface_emissivity: float
    solar_absorptivity: float
    max_service_temp_k: float


# SpaceX 30X / Cold-Rolled 3/4-Hard 301-304L Austenitic Stainless Steel
# Incorporates authentic cold-work + cryogenic martensitic strengthening (NIST Cryo Materials DB:
# cold-rolled 301/304L/30X reaches ~1,080-1,180 MPa yield at 77-95 K, enabling 9 m thin-walled tanks
# to survive 8.5 bar cryo proof and high-g hydrostatic heads) and elevated-T reentry strength retention.
ALLOY_30X_STAINLESS = TemperatureDependentMaterial(
    name="SpaceX 30X / Cold-Rolled 304L-301 Stainless Steel",
    designation="30X Cryo-Hardened Stainless",
    density_kg_m3=7930.0,
    poissons_ratio=0.29,
    emissivity=0.22,  # Rolled bare stainless skin (oxidized increases to ~0.35-0.45)
    temperatures_k=(65.0, 77.0, 95.0, 150.0, 293.0, 500.0, 700.0, 900.0, 1100.0, 1250.0),
    youngs_modulus_gpa=(208.0, 207.0, 205.0, 200.0, 193.0, 178.0, 164.0, 148.0, 128.0, 110.0),
    yield_strength_mpa=(1220.0, 1180.0, 1080.0, 860.0, 650.0, 510.0, 410.0, 280.0, 155.0, 85.0),
    ultimate_strength_mpa=(1820.0, 1750.0, 1620.0, 1340.0, 1050.0, 820.0, 680.0, 520.0, 310.0, 165.0),
    thermal_conductivity_w_mk=(7.8, 8.2, 9.4, 11.4, 15.0, 18.2, 20.8, 23.2, 25.8, 27.6),
    specific_heat_j_kgk=(165.0, 195.0, 250.0, 380.0, 500.0, 535.0, 565.0, 595.0, 625.0, 650.0),
    thermal_expansion_e6_k=(10.8, 11.3, 12.1, 14.0, 16.5, 17.6, 18.3, 18.9, 19.5, 20.0),
)

# Ship V3 Windward Hexagonal Ceramic TPS Tile (TUFROC / Reaction-Cured Glass coated silica-alumina)
TPS_TUFROC_TILE = ThermalInsulationLayer(
    name="Hexagonal Silica-Ceramic TPS Tile (RCG-Coated)",
    thickness_m=0.055,  # 55 mm windward tile thickness
    density_kg_m3=195.0,
    thermal_conductivity_w_mk=0.085,  # Effective high-T radiative+conductive k
    specific_heat_j_kgk=1050.0,
    surface_emissivity=0.88,
    solar_absorptivity=0.85,
    max_service_temp_k=1920.0,
)

# Ship V3 Secondary Ablative/Ceramic Fiber Blanket beneath TPS tiles (added Block 2/3)
CERAMIC_FIBER_BLANKET = ThermalInsulationLayer(
    name="Secondary Ceramic Fiber Thermal Blanket (Block 3)",
    thickness_m=0.012,  # 12 mm secondary barrier blanket
    density_kg_m3=128.0,
    thermal_conductivity_w_mk=0.055,
    specific_heat_j_kgk=950.0,
    surface_emissivity=0.80,
    solar_absorptivity=0.40,
    max_service_temp_k=1530.0,
)

# Multi-Layer Insulation (MLI) for orbital coast / header tanks
MLI_CRYO_BLANKET = ThermalInsulationLayer(
    name="20-Layer Double-Aluminized Mylar MLI",
    thickness_m=0.025,
    density_kg_m3=45.0,
    thermal_conductivity_w_mk=0.00018,  # Vacuum effective conductivity
    specific_heat_j_kgk=1100.0,
    surface_emissivity=0.04,
    solar_absorptivity=0.14,
    max_service_temp_k=420.0,
)
