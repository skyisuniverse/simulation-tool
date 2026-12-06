"""SpaceX Raptor 3 Vacuum (RVac) — Complete Starship Upper-Stage Rocket Engine Assembly.

Composes the four functional subassemblies:
1. vac_nozzle_extension  — 2.34 m ID / 2.42 m OD Rao parabolic regen-cooled vacuum bell
2. combustion_chamber    — GRCop-42 copper chamber/throat liner, coaxial injector & SX500 jacket
3. powerhead             — Monolithic Raptor 3 FFSC dual turbopumps, preburners & conduits
4. mount_structure       — Fixed Starship Ti-6Al-4V thrust spider, skirt sway braces & actuators

Overall envelope: 2,420 x 2,420 x 4,480 mm (Z = 0 at nozzle exit plane, +Z up).
"""

import build123d as bd
from cad import model

from combustion_chamber import combustion_chamber
from lib import specs as s
from mount_structure import mount_structure
from nozzle_extension import vac_nozzle_extension
from powerhead import powerhead


@model
def raptor3_rvac() -> bd.Compound:
    """Complete SpaceX Raptor 3 Vacuum (RVac) rocket engine assembly."""
    nozzle_ext = vac_nozzle_extension().shape
    chamber = combustion_chamber().shape
    ph = powerhead().shape
    mount = mount_structure().shape

    engine = bd.Compound(
        children=[nozzle_ext, chamber, ph, mount],
        label="raptor3_rvac",
    )

    bb = engine.bounding_box()
    assert abs(bb.min.Z - s.Z_EXIT) < 0.5, f"Expected nozzle exit at Z=0, got {bb.min.Z}"
    assert abs(bb.max.Z - s.Z_ENGINE_TOP) < 0.5, f"Expected height {s.Z_ENGINE_TOP}, got {bb.max.Z}"
    assert abs(bb.size.X - 2420.0) < 2.0, f"Expected width 2420 mm, got {bb.size.X}"
    assert abs(bb.size.Y - 2420.0) < 2.0, f"Expected depth 2420 mm, got {bb.size.Y}"
    return engine


if __name__ == "__main__":
    raptor3_rvac()
