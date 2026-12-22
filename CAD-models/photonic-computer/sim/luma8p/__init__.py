"""LUMA-8P Silicon Photonics AI Accelerator physics and compute simulator."""

from .physics import (
    C_LIGHT,
    Q_ELECTRON,
    OpticalLinkBudget,
    OperatingMode,
    SOIWaveguideModel,
    WDM_WAVELENGTHS_NM,
    compute_link_budget,
)
from .mzi import (
    ClementsDecomposition,
    MZIHardwareParams,
    clements_decompose,
    clements_reconstruct,
    mzi_transfer_matrix,
)
from .core import Luma8PCore, PhotonicHardwareConfig, InferenceMetrics

__all__ = [
    "C_LIGHT",
    "Q_ELECTRON",
    "OpticalLinkBudget",
    "OperatingMode",
    "SOIWaveguideModel",
    "WDM_WAVELENGTHS_NM",
    "compute_link_budget",
    "ClementsDecomposition",
    "MZIHardwareParams",
    "clements_decompose",
    "clements_reconstruct",
    "mzi_transfer_matrix",
    "Luma8PCore",
    "PhotonicHardwareConfig",
    "InferenceMetrics",
]
