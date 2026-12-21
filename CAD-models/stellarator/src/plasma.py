"""5-field-period Helias-5 fusion plasma column (outer LCFS and glowing hot core).

Built from exact VMEC-style Fourier boundary harmonics (bean cross-section at phi=0 deg,
triangular cross-section at phi=36 deg) with 5-fold rotational and stellarator symmetry.
"""

import math

import build123d as bd
from bd_materials import glass
from cad import model
from cad.build123d import memo

from lib import spec

N_THETA = 24          # Poloidal spline points (clean, light, accurate to <0.2 mm)
N_PHI_PERIOD = 12     # Toroidal loft stations per 72-deg period (6-deg step)


def _section_face(phi: float, scale_minor: float = 1.0) -> bd.Face:
    """Create a planar closed spline Face for the plasma cross-section at angle phi (rad)."""
    rz_pts = [spec.plasma_rz(2.0 * math.pi * i / N_THETA, phi) for i in range(N_THETA)]
    if scale_minor != 1.0:
        # Scale about the true poloidal centroid (accounts for Shafranov shift at the bean dimple!)
        r_c = sum(p[0] for p in rz_pts) / len(rz_pts)
        z_c = sum(p[1] for p in rz_pts) / len(rz_pts)
        rz_pts = [(r_c + scale_minor * (r - r_c), z_c + scale_minor * (z - z_c)) for r, z in rz_pts]
    pts = [spec.rz_phi_to_xyz(r, z, phi) for r, z in rz_pts]
    return bd.Face(bd.Wire([bd.Edge.make_spline(pts, periodic=True)]))


@memo
def _build_plasma_torus(scale_minor: float) -> bd.Solid:
    """Build one continuous 360-deg Helias plasma solid by fusing 5 smooth period lofts."""
    sections = [
        _section_face(spec.PERIOD_RAD * k / N_PHI_PERIOD, scale_minor=scale_minor)
        for k in range(N_PHI_PERIOD + 1)
    ]
    period_solid = bd.loft(sections)
    torus = period_solid
    for p in range(1, spec.N_FP):
        torus = torus + (bd.Rot(0, 0, p * spec.PERIOD_DEG) * period_solid)
    solids = torus.solids()
    assert len(solids) == 1, f"Expected 1 closed plasma solid, got {len(solids)}"
    return solids[0]


@model
def plasma_lcfs():
    """Translucent outer Last Closed Flux Surface (LCFS) plasma boundary."""
    body = _build_plasma_torus(scale_minor=1.0)
    body.label = "plasma_lcfs"
    mat = glass.borosilicate()
    mat.pbr = mat.pbr.override(
        roughness=0.18,
        metalness=0.0,
        transmission=0.88,
        opacity=0.38,
        emissive="#c026d3",
        emissive_intensity=0.85,
    )
    body.material = mat
    body.color = "#d946ef"
    assert body.is_valid, "plasma_lcfs solid is invalid"
    return body


@model
def plasma_core():
    """Hot inner fusion plasma core (50% minor radius around Shafranov-shifted centroid)."""
    body = _build_plasma_torus(scale_minor=0.50)
    body.label = "plasma_core"
    mat = glass.borosilicate()
    mat.pbr = mat.pbr.override(
        roughness=0.12,
        metalness=0.0,
        transmission=0.0,
        opacity=1.0,
        emissive="#fb7185",
        emissive_intensity=1.6,
    )
    body.material = mat
    body.color = "#f472b6"
    assert body.is_valid, "plasma_core solid is invalid"
    return body


@model
def plasma():
    """Complete Helias-5 plasma assembly (hot core inside translucent LCFS)."""
    lcfs = plasma_lcfs().shape
    core = plasma_core().shape
    return bd.Compound(children=[core, lcfs], label="plasma")


if __name__ == "__main__":
    plasma()
