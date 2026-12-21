"""Verify Helias-5 stellarator mathematical properties, symmetry, and clearances."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from lib import spec


def dist3(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def check_section(name, fn, phi_deg):
    phi = math.radians(phi_deg)
    n = 120
    pts = [fn(2 * math.pi * i / n, phi) for i in range(n)]
    rs = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    # Signed area in (R, Z)
    area = 0.0
    for i in range(n):
        r0, z0 = pts[i]
        r1, z1 = pts[(i + 1) % n]
        area += 0.5 * (r0 * z1 - r1 * z0)
    # Check self-intersection via segment checks (skip adjacent)
    crossings = 0
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = pts[j], pts[(j + 1) % n]
            def ccw(p, q, r):
                return (r[1] - p[1]) * (q[0] - p[0]) > (q[1] - p[1]) * (r[0] - p[0])
            if ccw(a, c, d) != ccw(b, c, d) and ccw(a, b, c) != ccw(a, b, d):
                crossings += 1
    print(
        f"  {name:10s} phi={phi_deg:4.1f} deg: R=[{min(rs):6.1f}, {max(rs):6.1f}] "
        f"Z=[{min(zs):6.1f}, {max(zs):6.1f}] width={max(rs)-min(rs):5.1f} "
        f"height={max(zs)-min(zs):5.1f} area={area/1e4:5.2f} dm^2 crossings={crossings}"
    )
    assert crossings == 0, f"Self-crossing detected in {name} at phi={phi_deg}!"
    assert area > 0, f"Negative area in {name} at phi={phi_deg}!"


def main():
    print("=== 1. Cross-section profiles across half-period (0..36 deg) ===")
    for phi_deg in (0.0, 9.0, 18.0, 27.0, 36.0):
        check_section("Plasma", spec.plasma_rz, phi_deg)
    print()
    for phi_deg in (0.0, 18.0, 36.0):
        check_section(
            "VV_outer",
            lambda th, ph: spec.offset_surface_rz(th, ph, spec.VV_OUTER_OFFSET, 0.30),
            phi_deg,
        )
        check_section(
            "CWS",
            lambda th, ph: spec.offset_surface_rz(th, ph, spec.CWS_OFFSET, 0.55),
            phi_deg,
        )

    print("\n=== 2. Check all 40 modular coil centerlines & clearances ===")
    placements = spec.all_coil_placements_deg()
    n_th = 72
    thetas = [2 * math.pi * i / n_th for i in range(n_th)]

    # Build centerline points for all 40 coils
    coil_pts = []
    min_r_coil = 1e9
    max_r_coil = -1e9
    max_z_coil = -1e9
    for idx, p, ctype, zrot, flip in placements:
        u = spec.COIL_U_RAD[ctype]
        pts = [spec.transform_coil_point(spec.coil_centerline_xyz(th, u), zrot, flip) for th in thetas]
        coil_pts.append(pts)
        for x, y, z in pts:
            r = math.hypot(x, y)
            min_r_coil = min(min_r_coil, r)
            max_r_coil = max(max_r_coil, r)
            max_z_coil = max(max_z_coil, abs(z))

    print(
        f"  Coil centerlines envelope: R=[{min_r_coil:.1f}, {max_r_coil:.1f}] mm, "
        f"|Z|<= {max_z_coil:.1f} mm"
    )
    print(
        f"  Coil outer metal approx:   R=[{min_r_coil - spec.COIL_RADIAL_HEIGHT/2:.1f}, "
        f"{max_r_coil + spec.COIL_RADIAL_HEIGHT/2:.1f}] mm, "
        f"|Z|<= {max_z_coil + spec.COIL_RADIAL_HEIGHT/2:.1f} mm"
    )
    # Check minimum radial clearance between 5-lobed CSR outer wall and every coil point
    min_csr_gap = 1e9
    for pts in coil_pts[:spec.COILS_PER_PERIOD]:
        for x, y, z in pts:
            if abs(z) <= spec.CSR_HALF_Z + spec.COIL_RADIAL_HEIGHT:
                r = math.hypot(x, y)
                phi = math.atan2(y, x)
                _, r_csr = spec.csr_radii(phi)
                gap = (r - spec.COIL_RADIAL_HEIGHT / 2) - r_csr
                min_csr_gap = min(min_csr_gap, gap)
    print(f"  5-lobed CSR min radial gap to nearest inboard coil outer face = {min_csr_gap:.1f} mm")
    assert min_csr_gap > 80.0, f"CSR too close to coils: {min_csr_gap}"

    # Adjacent coil centerline minimum distance (within 1 period + boundary to next period)
    min_adj = 1e9
    min_pair = None
    for i in range(spec.COILS_PER_PERIOD):
        j = (i + 1) % spec.TOTAL_MODULAR_COILS
        d_pair = 1e9
        at_th = None
        for ia, pa in enumerate(coil_pts[i]):
            for pb in coil_pts[j]:
                d = dist3(pa, pb)
                if d < d_pair:
                    d_pair = d
                    at_th = math.degrees(thetas[ia])
        clear_metal = d_pair - spec.COIL_TOROIDAL_WIDTH
        print(
            f"  Gap coil {i} <-> coil {j}: min centerline dist = {d_pair:6.1f} mm "
            f"(approx metal clearance = {clear_metal:5.1f} mm) near theta={at_th:.0f} deg"
        )
        if d_pair < min_adj:
            min_adj = d_pair
            min_pair = (i, j)

    # Check VV outer to coil inner minimum distance
    print("\n=== 3. Check Vacuum Vessel outer vs Coil inner clearance ===")
    vv_samples = []
    for k in range(36):
        phi = spec.PERIOD_RAD * k / 36.0
        for th in [2 * math.pi * m / 36 for m in range(36)]:
            vv_samples.append(spec.vv_xyz(th, phi, outer=True))

    min_vv_coil = 1e9
    for c_idx in range(spec.COILS_PER_PERIOD):
        for pc in coil_pts[c_idx]:
            # Check nearby vv samples
            for pv in vv_samples:
                d = dist3(pc, pv)
                if d < min_vv_coil:
                    min_vv_coil = d
    print(
        f"  Min distance (coil centerline to VV outer): {min_vv_coil:.1f} mm "
        f"(radial clearance to coil inner face ~ {min_vv_coil - spec.COIL_RADIAL_HEIGHT/2:.1f} mm)"
    )

    # Check exact stellarator symmetry of coil 0 vs coil 7 (at period 0)
    print("\n=== 4. Check exact stellarator symmetry of coil twins ===")
    # Coil 0 is at u = +4.5 deg; Coil 7 is flipped and rotated to 72 - 4.5 = 67.5 deg
    # Wait: check that coil 7 lies cleanly on the CWS!
    max_cws_err = 0.0
    for th in thetas:
        p0 = spec.coil_centerline_xyz(th, spec.COIL_U_RAD[0])
        p7 = spec.transform_coil_point(p0, spec.PERIOD_DEG, True)
        r7 = math.hypot(p7[0], p7[1])
        phi7 = math.atan2(p7[1], p7[0])
        z7 = p7[2]
        # Compare with direct CWS evaluation at (-th, phi7)
        r_ref, z_ref = spec.offset_surface_rz(-th, phi7, spec.CWS_OFFSET, 0.55)
        err = math.hypot(r7 - r_ref, z7 - z_ref)
        max_cws_err = max(max_cws_err, err)
    print(f"  Max CWS symmetry error on flipped coil twin: {max_cws_err:.2e} mm")
    assert max_cws_err < 1e-9, f"Stellarator symmetry broken: {max_cws_err}"

    # Check toroidal excursion amplitude of each coil type
    print("\n=== 5. Toroidal 3D non-planar excursion of the 4 unique coil types ===")
    for ctype, u in enumerate(spec.COIL_U_RAD):
        phis = [math.degrees(spec.coil_phi(th, u)) for th in thetas]
        u_deg = math.degrees(u)
        print(
            f"  Coil type {ctype+1} (u={u_deg:4.1f} deg): phi in [{min(phis):5.2f}, {max(phis):5.2f}] deg "
            f"(span = {max(phis)-min(phis):5.2f} deg)"
        )

    assert min_adj > spec.COIL_TOROIDAL_WIDTH + 30.0, f"Coils too close at {min_pair}: {min_adj}"
    assert min_vv_coil > spec.COIL_RADIAL_HEIGHT / 2 + 25.0, f"Coil too close to VV: {min_vv_coil}"
    print("\nALL MATHEMATICAL CHECKS PASSED!")


if __name__ == "__main__":
    main()
