"""Helias-5 Compact Modular HTS Stellarator — Root Engineering Assemblies.

A 5-field-period modular Helias stellarator (W7-X class, R0 = 2.0 m) featuring:
- Continuous 360-deg VMEC-Fourier Helias plasma (bean -> triangular cross-sections, hot core + LCFS)
- Conformal 3D stainless-steel vacuum vessel sectors with internal CFC/tungsten island divertors
- 40 3D non-planar superconducting modular coils (4 unique stellarator-symmetric coil types x 10)
- Upper & lower Poloidal Field (PF) equilibrium trim rings on cantilevered cryogenic spiders
- 5-lobed pentagonal cast stainless Central Support Ring, 40 coil brackets, 100 intercoil struts
- 5 stellarator-symmetric heating, diagnostic & cryopump ports per active period with CF flanges
- Double-wall toroidal stainless outer cryostat, liquid-He distribution ring, support legs & plinth

Configurations:
- `stellarator`              : Layered 3-stage cutaway (tunable cryo_sectors & vv_sectors)
- `stellarator_magnet_core`  : Unenclosed magnetic cage, support ring, PF spiders & glowing plasma
- `stellarator_full`         : Complete 360-deg enclosed fusion device (all 5 sectors closed)
"""

import build123d as bd
from cad import model

from coils import modular_coil_cage, pf_trim_coils
from cryostat import build_cryostat_and_supports
from lib import spec
from plasma import plasma
from ports import build_ports_assembly
from support_ring import coil_support_structure
from vacuum_vessel import build_vacuum_vessel_assembly

# Tunable cutaway controls in the CAD Viewer (0 = open, 5 = fully enclosed 360 deg)
CRYO_SECTORS = model.param("cryo_sectors", 3, min=0, max=5)
VV_SECTORS = model.param("vv_sectors", 4, min=0, max=5)


def _assemble_stellarator(cryo_sectors: int, vv_sectors: int, include_cryostat: bool, label: str) -> bd.Compound:
    children = [
        plasma().shape,
        modular_coil_cage().shape,
        pf_trim_coils().shape,
        coil_support_structure().shape,
    ]
    if vv_sectors > 0:
        vv = build_vacuum_vessel_assembly(num_sectors=vv_sectors, include_divertors=True)
        if vv is not None:
            children.append(vv)
        pts = build_ports_assembly(num_sectors=vv_sectors)
        if pts is not None:
            children.append(pts)
    if include_cryostat:
        children.append(build_cryostat_and_supports(num_cryo_sectors=cryo_sectors))
    return bd.Compound(children=children, label=label)


@model
def stellarator():
    """Helias-5 Stellarator — layered engineering cutaway assembly."""
    return _assemble_stellarator(
        cryo_sectors=CRYO_SECTORS,
        vv_sectors=VV_SECTORS,
        include_cryostat=True,
        label="helias5_stellarator",
    )


@model
def stellarator_magnet_core():
    """Helias-5 Stellarator — exposed 40-coil magnet cage, 5-lobed CSR, PF rings & glowing plasma."""
    return _assemble_stellarator(
        cryo_sectors=0,
        vv_sectors=0,
        include_cryostat=False,
        label="helias5_magnet_core",
    )


@model
def stellarator_full():
    """Helias-5 Stellarator — complete 360-deg enclosed fusion device."""
    return _assemble_stellarator(
        cryo_sectors=spec.N_FP,
        vv_sectors=spec.N_FP,
        include_cryostat=True,
        label="helias5_stellarator_full",
    )


if __name__ == "__main__":
    stellarator()
    stellarator_magnet_core()
    stellarator_full()
