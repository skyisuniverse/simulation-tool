"""Cryogenic propellant thermophysical properties for Starship V3 (subcooled LOX & LCH4).

Properties correspond to SpaceX densified / subcooled loading conditions:
- Subcooled LOX at ~72 K (well below 90.19 K NBP, density ~1226 kg/m^3)
- Subcooled LCH4 at ~95 K (well below 111.67 K NBP, density ~446 kg/m^3)
All values in SI units.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum


class PropellantType(str, Enum):
    LOX = "LOX"
    LCH4 = "LCH4"


@dataclass(frozen=True)
class PropellantSpec:
    """Thermophysical specification for a cryogenic liquid propellant and its vapor."""

    propellant_type: PropellantType
    name: str
    formula: str
    molar_mass_kg_mol: float
    # Liquid phase at subcooled operating point
    subcooled_temp_k: float
    normal_boiling_temp_k: float
    triple_point_temp_k: float
    critical_temp_k: float
    critical_pressure_pa: float
    liquid_density_kg_m3: float
    liquid_cp_j_kgk: float
    liquid_conductivity_w_mk: float
    liquid_viscosity_pa_s: float
    sound_speed_m_s: float
    surface_tension_n_m: float
    latent_heat_vap_j_kg: float
    # Antoine vapor pressure coefficients: log10(P_bar) = A - B / (T_K + C)
    antoine_a: float
    antoine_b: float
    antoine_c: float
    # Autogenous vapor phase properties (at ~250-350 K ullage mean)
    vapor_cp_j_kgk: float
    vapor_gamma: float
    vapor_conductivity_w_mk: float
    vapor_viscosity_pa_s: float

    @property
    def gas_constant_j_kgk(self) -> float:
        return 8.314462618 / self.molar_mass_kg_mol

    def vapor_pressure_pa(self, temperature_k: float) -> float:
        """Saturation vapor pressure [Pa] via Antoine equation."""
        if temperature_k <= 0.0:
            raise ValueError("Temperature must be positive Kelvin.")
        log10_bar = self.antoine_a - self.antoine_b / (temperature_k + self.antoine_c)
        return (10.0**log10_bar) * 1e5

    def saturation_temp_k(self, pressure_pa: float) -> float:
        """Inverse Antoine equation: saturation temperature [K] at pressure_pa."""
        if pressure_pa <= 0.0:
            raise ValueError("Pressure must be positive Pa.")
        log10_bar = math.log10(pressure_pa / 1e5)
        return self.antoine_b / (self.antoine_a - log10_bar) - self.antoine_c

    def vapor_density_kg_m3(self, pressure_pa: float, temperature_k: float) -> float:
        """Ideal-gas vapor density [kg/m^3] in ullage space."""
        return pressure_pa / (self.gas_constant_j_kgk * temperature_k)

    def kinematic_viscosity_m2_s(self) -> float:
        return self.liquid_viscosity_pa_s / self.liquid_density_kg_m3

    def subcooling_margin_k(self, ullage_pressure_pa: float) -> float:
        """Subcooling margin T_sat(P_ullage) - T_subcooled [K]."""
        return self.saturation_temp_k(ullage_pressure_pa) - self.subcooled_temp_k


SUBCOOLED_LOX = PropellantSpec(
    propellant_type=PropellantType.LOX,
    name="Subcooled Liquid Oxygen",
    formula="O2",
    molar_mass_kg_mol=0.0319988,
    subcooled_temp_k=72.0,
    normal_boiling_temp_k=90.19,
    triple_point_temp_k=54.36,
    critical_temp_k=154.58,
    critical_pressure_pa=5.043e6,
    liquid_density_kg_m3=1226.0,
    liquid_cp_j_kgk=1665.0,
    liquid_conductivity_w_mk=0.168,
    liquid_viscosity_pa_s=3.25e-4,
    sound_speed_m_s=1030.0,
    surface_tension_n_m=0.0178,
    latent_heat_vap_j_kg=213_100.0,
    # NIST WebBook O2 (54-100 K): log10(P_bar) = 3.9523 - 340.024 / (T - 4.144)
    antoine_a=3.9523,
    antoine_b=340.024,
    antoine_c=-4.144,
    vapor_cp_j_kgk=920.0,
    vapor_gamma=1.39,
    vapor_conductivity_w_mk=0.024,
    vapor_viscosity_pa_s=1.8e-5,
)

SUBCOOLED_LCH4 = PropellantSpec(
    propellant_type=PropellantType.LCH4,
    name="Subcooled Liquid Methane",
    formula="CH4",
    molar_mass_kg_mol=0.0160425,
    subcooled_temp_k=95.0,
    normal_boiling_temp_k=111.67,
    triple_point_temp_k=90.69,
    critical_temp_k=190.56,
    critical_pressure_pa=4.599e6,
    liquid_density_kg_m3=446.0,
    liquid_cp_j_kgk=3345.0,
    liquid_conductivity_w_mk=0.212,
    liquid_viscosity_pa_s=1.72e-4,
    sound_speed_m_s=1460.0,
    surface_tension_n_m=0.0165,
    latent_heat_vap_j_kg=510_800.0,
    # NIST WebBook CH4 (91-190 K): log10(P_bar) = 3.9895 - 443.028 / (T - 0.49)
    antoine_a=3.9895,
    antoine_b=443.028,
    antoine_c=-0.49,
    vapor_cp_j_kgk=2150.0,
    vapor_gamma=1.31,
    vapor_conductivity_w_mk=0.030,
    vapor_viscosity_pa_s=1.05e-5,
)


def get_propellant(prop_type: PropellantType) -> PropellantSpec:
    return SUBCOOLED_LOX if prop_type == PropellantType.LOX else SUBCOOLED_LCH4
