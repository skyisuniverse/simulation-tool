"""Exact geometric verification checks for M/T VOLTAIRE (EV Crude Oil Tanker)."""

from cad.build123d import closest_points, leaves, overlap_volume, posed

from ev_tanker_ship import ev_tanker_ship
from spec import Z_DECK_TOP


def find_part(tree, label):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


handle = ev_tanker_ship()
tree = handle.shape

bb = tree.bounding_box()
print(f"Overall bounds (mm): X={bb.size.X:.2f}, Y={bb.size.Y:.2f}, Z={bb.size.Z:.2f}")
print(f"  X: [{bb.min.X:.2f}, {bb.max.X:.2f}] (LOA = {bb.size.X / 10:.2f} m full scale)")
print(f"  Y: [{bb.min.Y:.2f}, {bb.max.Y:.2f}] (Beam = {bb.size.Y / 10:.2f} m across bridge wings)")
print(f"  Z: [{bb.min.Z:.2f}, {bb.max.Z:.2f}] (Air draft + keel = {bb.size.Z / 10:.2f} m full scale)")

# Verify exact deck contact (distance == 0) for major deck-mounted assemblies
main_deck = find_part(tree, "main_deck")
for lbl in (
    "superstructure_body",
    "battery_bay_platform",
    "cofferdam_firewall",
    "catwalk_trestles",
    "manifold_drip_tray_port",
    "mcs_shore_charger_port",
    "crane_pedestal_port",
):
    matches = [p for p in leaves(tree) if p.label == lbl]
    assert matches, f"Missing {lbl}"
    d = closest_points(main_deck, matches[0]).distance
    print(f"Contact main_deck <-> {lbl}: {d:.4f} mm")
    assert d < 0.05, f"{lbl} floats above main_deck by {d:.4f} mm"

# Verify Azipod clearance to hull_lower across underway, port_berthing & 180-deg crash-stop reverse
for pose_name, pose_arg in (("underway", "underway"), ("port_berthing", "port_berthing"), ("reverse_180", {"azipod_port_steer": 180, "azipod_stbd_steer": -180})):
    ptree = posed(handle, pose_arg)
    hl = find_part(ptree, "hull_lower")
    hl_shell = hl.shells()[0]
    pods = [p for path, p in leaves(ptree, paths=True) if "azipod_pod_port" in path and p.label == "azipod_housing"]
    props = [p for path, p in leaves(ptree, paths=True) if "azipod_prop_port" in path]
    d_pod = closest_points(hl_shell, pods[0].shells()[0]).distance
    d_prop = closest_points(hl_shell, props[0].solids()[0].shells()[0]).distance
    ov_prop = overlap_volume(hl.solids()[0], props[0].solids()[0])
    print(f"Pose {pose_name:14s}: hull_lower <-> azipod_housing = {d_pod:.3f} mm, hull_lower <-> prop = {d_prop:.3f} mm (overlap={ov_prop:.4f} mm^3)")
    assert ov_prop == 0.0, f"Propeller overlaps hull in {pose_name}: {ov_prop}"
    assert d_pod >= 0.4, f"Pod too close in {pose_name}: {d_pod}"
    assert d_prop >= 4.0, f"Propeller too close to hull in {pose_name}: {d_prop}"

# Verify cargo tank capacity (10 tanks)
tanks = [p for p in leaves(tree) if p.label and p.label.startswith("cargo_tank_") and p.label != "cargo_tank_hatches"]
assert len(tanks) == 10, f"Expected 10 cargo tanks, found {len(tanks)}"
vol_model_mm3 = sum(t.volume for t in tanks)
# 1:100 linear scale -> 1:1,000,000 volume scale; 1 mm^3 at 1:100 = 1e-3 m^3 full scale!
# Wait: 10 mm = 1 m -> (10 mm)^3 = 1000 mm^3 = 1 m^3 full scale!
vol_full_m3 = vol_model_mm3 / 1000.0
barrels = vol_full_m3 * 6.28981
print(f"Segregated Cargo Tanks: {len(tanks)} tanks, model vol = {vol_model_mm3:,.0f} mm^3 -> {vol_full_m3:,.0f} m^3 (~{barrels:,.0f} bbl crude oil)")
print("ALL GEOMETRIC CHECKS PASSED!")
