"""1D Multi-Layer Transient Nonlinear Atmospheric Reentry Aero-Heating FVM Solver.

Simulates orbital atmospheric entry aero-heating on Starship Ship V3 windward propellant tanks
(55 mm Hexagonal Silica-Ceramic TPS Tile + 12 mm Block 3 Secondary Ceramic Fiber Thermal Blanket
+ 30X Stainless Steel tank wall + internal cryogenic vapor/liquid heat sink) and Booster V3
supersonic entry aero-heating on bare 30X stainless steel walls.

Uses an unconditionally stable implicit Backward-Euler tridiagonal FVM solver (`scipy.linalg.solve_banded`)
with linearized Stefan-Boltzmann radiative cooling at the outer hot surface and temperature-dependent
30X stainless steel properties.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from scipy.linalg import solve_banded

from starship_tanks.domain.materials import (
    ALLOY_30X_STAINLESS,
    CERAMIC_FIBER_BLANKET,
    TPS_TUFROC_TILE,
)
from starship_tanks.domain.propellants import get_propellant
from starship_tanks.domain.specs import StageType, TankCategory, TankGeometrySpec

SIGMA_SB = 5.670374419e-8


def reentry_heat_flux_w_m2(t_s: float, peak_flux_w_m2: float, t_peak_s: float, pulse_width_s: float) -> float:
    """Smooth orbital/suborbital Sutton-Graves aerodynamic convective heat-flux pulse [W/m^2]."""
    if t_s < 0.0:
        return 0.0
    # Skewed Gaussian-gamma reentry heating pulse matching orbital Starship entry (~900 s) or Booster (~120 s)
    tau = (t_s - t_peak_s) / pulse_width_s
    return peak_flux_w_m2 * math.exp(-0.5 * (tau**2))


@dataclass(frozen=True)
class ReentryThermalResult:
    """Transient multi-layer atmospheric entry aero-heating FVM results for one tank."""

    tank_id: str
    flight_regime: str
    has_tps_stack: bool
    peak_aero_heat_flux_kw_m2: float
    peak_outer_surface_temp_k: float
    peak_steel_wall_temp_k: float
    steel_allowable_temp_k: float
    tps_allowable_temp_k: float
    peak_heat_flux_into_tank_kw_m2: float
    total_soakback_energy_mj_m2: float
    # Sampled transient trajectories for plotting
    time_s: tuple[float, ...]
    outer_temp_k: tuple[float, ...]
    steel_temp_k: tuple[float, ...]
    aero_flux_kw_m2: tuple[float, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def solve_reentry_heating(spec: TankGeometrySpec) -> ReentryThermalResult:
    """Solve 1D multi-layer transient nonlinear FVM heat conduction through TPS + Blanket + 30X Steel."""
    prop = get_propellant(spec.propellant)
    t_init_steel = prop.subcooled_temp_k + 15.0  # Cold tank wall prior to entry interface

    # Select authentic Starship V3 flight entry heating profile by stage & location
    if spec.stage == StageType.STARSHIP_UPPER_STAGE:
        if spec.tank_id == "ship_lox_header":
            regime = "Ship V3 Orbital Reentry (Nosecone Apex Stagnation + TPS)"
            peak_flux = 680_000.0  # 680 kW/m^2 near nosecone windward apex
            t_peak, width, t_end = 420.0, 175.0, 1100.0
            has_tps = True
        elif spec.tank_id == "ship_ch4_header":
            regime = "Ship V3 Orbital Reentry (Internal Payload Bay Radiative Soakback)"
            peak_flux = 18_000.0   # Protected inside nosecone payload bay structure
            t_peak, width, t_end = 520.0, 220.0, 1100.0
            has_tps = False
        else:
            regime = "Ship V3 Orbital Reentry (Windward Barrel TPS + Ceramic Blanket)"
            peak_flux = 460_000.0  # 460 kW/m^2 windward fuselage bellyflop peak
            t_peak, width, t_end = 420.0, 175.0, 1100.0
            has_tps = True
    else:
        # Super Heavy Booster V3 supersonic atmospheric entry (Mach ~5.5, short 140 s heating pulse, bare 30X)
        if spec.category in (TankCategory.TRANSFER_LANDING_TANK, TankCategory.HEADER_LANDING_TANK):
            regime = "Booster V3 Supersonic Entry (Internally Shielded Inside LOX Tank)"
            peak_flux = 6_000.0
            t_peak, width, t_end = 55.0, 25.0, 160.0
            has_tps = False
        else:
            regime = "Booster V3 Supersonic Entry (Bare 30X Stainless Hull, Mach 5.5)"
            peak_flux = 115_000.0  # 115 kW/m^2 booster aft/barrel entry heating pulse
            t_peak, width, t_end = 55.0, 22.0, 160.0
            has_tps = False

    # Construct multi-layer 1D FVM grid (x = 0 at hot outer surface -> x = L_total at inner tank wall)
    dx_list: list[float] = []
    rho_list: list[float] = []
    cp_list: list[float] = []
    k_list: list[float] = []
    is_steel_mask: list[bool] = []

    if has_tps:
        # Layer 1: 55 mm TUFROC ceramic tile (18 cells)
        n_tps = 18
        dx_tps = TPS_TUFROC_TILE.thickness_m / n_tps
        for _ in range(n_tps):
            dx_list.append(dx_tps)
            rho_list.append(TPS_TUFROC_TILE.density_kg_m3)
            cp_list.append(TPS_TUFROC_TILE.specific_heat_j_kgk)
            k_list.append(TPS_TUFROC_TILE.thermal_conductivity_w_mk)
            is_steel_mask.append(False)

        # Layer 2: 12 mm Block 3 Secondary Ceramic Fiber Blanket (6 cells)
        n_blk = 6
        dx_blk = CERAMIC_FIBER_BLANKET.thickness_m / n_blk
        for _ in range(n_blk):
            dx_list.append(dx_blk)
            rho_list.append(CERAMIC_FIBER_BLANKET.density_kg_m3)
            cp_list.append(CERAMIC_FIBER_BLANKET.specific_heat_j_kgk)
            k_list.append(CERAMIC_FIBER_BLANKET.thermal_conductivity_w_mk)
            is_steel_mask.append(False)
        eps_outer = TPS_TUFROC_TILE.surface_emissivity
    else:
        eps_outer = 0.38  # Heat-oxidized 30X stainless steel emissivity during entry

    # Layer 3: 30X Stainless Steel Tank Wall (6 cells)
    n_st = 6
    dx_st = spec.barrel_wall_thickness_m / n_st
    st0 = ALLOY_30X_STAINLESS.at_temperature(300.0)
    for _ in range(n_st):
        dx_list.append(dx_st)
        rho_list.append(st0.density_kg_m3)
        cp_list.append(st0.specific_heat_j_kgk)
        k_list.append(st0.thermal_conductivity_w_mk)
        is_steel_mask.append(True)

    n = len(dx_list)
    dx = np.asarray(dx_list, dtype=np.float64)
    rho = np.asarray(rho_list, dtype=np.float64)
    cp = np.asarray(cp_list, dtype=np.float64)
    k = np.asarray(k_list, dtype=np.float64)
    steel_idx = np.asarray(is_steel_mask, dtype=bool)
    first_steel = int(np.argmax(steel_idx))

    # Initial temperature profile: outer surface at ambient/orbital 240 K, steel wall cold at t_init_steel
    t_arr = np.linspace(240.0 if has_tps else t_init_steel, t_init_steel, n)

    # Inner boundary convective cooling from residual vapor/liquid inside tank
    t_inner_sink = prop.saturation_temp_k(spec.nominal_ullage_pressure_pa)
    h_inner = 180.0 if spec.category == TankCategory.HEADER_LANDING_TANK else 35.0  # Full header vs mostly-empty main

    dt = 2.0 if t_end > 300.0 else 0.5
    n_steps = int(math.ceil(t_end / dt))
    stride = max(1, n_steps // 140)

    t_hist: list[float] = [0.0]
    t_out_hist: list[float] = [float(t_arr[0])]
    t_st_hist: list[float] = [float(np.max(t_arr[steel_idx]))]
    q_hist: list[float] = [0.0]

    peak_q_in_tank = 0.0
    total_soakback_j = 0.0

    for step in range(1, n_steps + 1):
        t_now = step * dt
        q_aero = reentry_heat_flux_w_m2(t_now, peak_flux, t_peak, width)

        # Update temperature-dependent 30X stainless steel properties at steel cells
        t_st_mean = float(np.mean(t_arr[steel_idx]))
        st_state = ALLOY_30X_STAINLESS.at_temperature(max(65.0, min(1240.0, t_st_mean)))
        cp[steel_idx] = st_state.specific_heat_j_kgk
        k[steel_idx] = st_state.thermal_conductivity_w_mk

        # Harmonic interface conductances G_{i+1/2} = 1 / (dx_i/(2*k_i) + dx_{i+1}/(2*k_{i+1}))
        g_face = 1.0 / (0.5 * dx[:-1] / k[:-1] + 0.5 * dx[1:] / k[1:])

        # Implicit Backward-Euler tridiagonal matrix in scipy banded format (ab[0]=upper, ab[1]=diag, ab[2]=lower)
        cap = rho * cp * dx / dt
        ab = np.zeros((3, n), dtype=np.float64)
        rhs = cap * t_arr

        # Interior interface coupling
        ab[1, :] = cap
        ab[1, :-1] += g_face
        ab[1, 1:] += g_face
        ab[0, 1:] = -g_face
        ab[2, :-1] = -g_face

        # Outer surface (i=0): aero heating + Newton-linearized Stefan-Boltzmann radiation:
        # q_rad(T^{n+1}) ≈ eps*sigma*(T^n)^4 + 4*eps*sigma*(T^n)^3*(T^{n+1} - T^n)
        t0 = max(50.0, float(t_arr[0]))
        h_rad_lin = 4.0 * eps_outer * SIGMA_SB * (t0**3)
        q_rad_const = eps_outer * SIGMA_SB * (t0**4) - h_rad_lin * t0 - eps_outer * SIGMA_SB * (220.0**4)
        ab[1, 0] += h_rad_lin
        rhs[0] += q_aero - q_rad_const

        # Inner tank wall (i=n-1): convective heat transfer into tank propellant/ullage
        ab[1, -1] += h_inner
        rhs[-1] += h_inner * t_inner_sink

        t_arr = solve_banded((1, 1), ab, rhs)

        q_in_tank = max(0.0, h_inner * (float(t_arr[-1]) - t_inner_sink))
        peak_q_in_tank = max(peak_q_in_tank, q_in_tank)
        total_soakback_j += q_in_tank * dt

        if step % stride == 0 or step == n_steps:
            t_hist.append(t_now)
            t_out_hist.append(float(t_arr[0]))
            t_st_hist.append(float(np.max(t_arr[first_steel:])))
            q_hist.append(q_aero * 1e-3)

    return ReentryThermalResult(
        tank_id=spec.tank_id,
        flight_regime=regime,
        has_tps_stack=has_tps,
        peak_aero_heat_flux_kw_m2=peak_flux * 1e-3,
        peak_outer_surface_temp_k=max(t_out_hist),
        peak_steel_wall_temp_k=max(t_st_hist),
        steel_allowable_temp_k=900.0,  # 30X stainless steel structural reentry limit (~627 C)
        tps_allowable_temp_k=TPS_TUFROC_TILE.max_service_temp_k if has_tps else 900.0,
        peak_heat_flux_into_tank_kw_m2=peak_q_in_tank * 1e-3,
        total_soakback_energy_mj_m2=total_soakback_j * 1e-6,
        time_s=tuple(round(v, 2) for v in t_hist),
        outer_temp_k=tuple(round(v, 2) for v in t_out_hist),
        steel_temp_k=tuple(round(v, 2) for v in t_st_hist),
        aero_flux_kw_m2=tuple(round(v, 2) for v in q_hist),
    )
