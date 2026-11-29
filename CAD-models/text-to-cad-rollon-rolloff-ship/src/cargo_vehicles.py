"""Stylized Electric Vehicles (EV Semi-Trucks & EV Passenger Cars) for Ro-Ro cargo decks.

All single vehicle models are built centered in X and Y with wheel bottoms resting at Z = 0,
facing +X (forward), so placing them at (x, y, DECK_Z) seats every tire flush on the deck.

Exports:
  - ev_semi_truck(): Sleek 14.2 m electric semi-tractor and logistics dry-van trailer.
  - ev_car_unit(): Sleek 4.65 m electric fastback crossover/sedan (reused across decks + boarding joint).
  - cargo_deck_vehicles(): Full parked fleet across Decks 2, 3, and 4 (strictly clear of ramps,
    pillars, hull walls, and the stern boarding lane).
"""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import memo

import spec as S

M = S.M


def _paint(shape, label: str, mat, color_hex: str, roughness: float = 0.35, metalness: float = 0.25):
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    shape.label = label
    shape.material = mat
    shape.color = color_hex
    return shape


def _build_wheel(radius: float, width: float, label: str) -> bd.Solid:
    """Tire + recessed rim profile built centered on origin, axle along Y."""
    tire = bd.Rot(90, 0, 0) * bd.Cylinder(radius=radius, height=width)
    _paint(tire, label, plastics.rubber(), "#1C2026", roughness=0.85, metalness=0.05)
    return tire


@memo
def _build_ev_car_parts(body_color: str = "#E2E8F0"):
    """Build a sleek aerodynamic electric fastback car (4.65 m L x 1.90 m W x 1.50 m H).
    Wheels rest cleanly on Z = 0, car faces +X.
    """
    wr = 0.34 * M
    ww = 0.24 * M
    # Lower sculpted body (side profile extruded along Y = -0.95 -> +0.95 m)
    # Z bottom = 0.22 m (ground clearance), flat beltline at Z = 0.98 m from X = -1.65 to +1.05 m
    body_pts = [
        (-2.30 * M, 0.30 * M),
        (-2.28 * M, 0.90 * M),
        (-1.65 * M, 0.98 * M),
        (1.05 * M, 0.98 * M),
        (2.15 * M, 0.78 * M),
        (2.32 * M, 0.56 * M),
        (2.26 * M, 0.22 * M),
        (-2.15 * M, 0.22 * M),
    ]
    bf = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in body_pts]))
    body = bd.extrude(bf, amount=0.95 * M, both=True)

    # Cut clean wheel arches so tires sit with zero overlap inside arches!
    arches = []
    for wx in (-1.42 * M, 1.42 * M):
        for y_sign in (1.0, -1.0):
            arch = (
                bd.Pos(wx, y_sign * 0.80 * M, wr)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(radius=wr + 0.06 * M, height=0.38 * M)
            )
            arches.append(arch)
    body = body - arches
    _paint(body, "car_body", metals.aluminum(), body_color, roughness=0.22, metalness=0.45)

    # Tinted fastback panoramic greenhouse cabin sitting flush on flat Z = 0.98 m beltline (zero overlap!)
    cab_pts = [
        (-1.62 * M, 0.98 * M),
        (-0.82 * M, 1.50 * M),
        (0.32 * M, 1.49 * M),
        (1.04 * M, 0.98 * M),
    ]
    cf = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in cab_pts]))
    cabin = bd.extrude(cf, amount=0.78 * M, both=True)
    # Give greenhouse dark smoked automotive look without transparent see-through overlap artifacts
    _paint(cabin, "car_greenhouse", plastics.pc(), "#1E2B3A", roughness=0.10, metalness=0.30)

    # 4 wheels resting at Z = 0 (center at Z = wr = 0.34 m)
    wheels = []
    for tag, wx, wy in (
        ("rl", -1.42 * M, 0.82 * M),
        ("rr", -1.42 * M, -0.82 * M),
        ("fl", 1.42 * M, 0.82 * M),
        ("fr", 1.42 * M, -0.82 * M),
    ):
        w = bd.Pos(wx, wy, wr) * _build_wheel(wr, ww, f"car_wheel_{tag}")
        wheels.append(w)

    return [body, cabin] + wheels


@memo
def _build_ev_semi_parts():
    """Build a 14.2 m sleek all-electric semi-truck & dry-van trailer (wheels on Z = 0, +X fwd)."""
    wr = 0.52 * M
    ww = 0.32 * M

    # 1. Aerodynamic electric tractor cab (X = +3.0 -> +7.1 m)
    cab_pts = [
        (3.00 * M, 0.48 * M),
        (3.00 * M, 3.65 * M),
        (4.80 * M, 3.65 * M),
        (6.45 * M, 2.25 * M),
        (7.10 * M, 1.45 * M),
        (7.10 * M, 0.48 * M),
    ]
    cf = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in cab_pts]))
    tractor = bd.extrude(cf, amount=1.24 * M, both=True)
    # Cut tractor wheel wells (front steer axle X=+5.85 m, rear tandem drive X=+3.75 m)
    t_cuts = []
    for wx in (3.75 * M, 5.85 * M):
        for y_sign in (1.0, -1.0):
            t_cuts.append(
                bd.Pos(wx, y_sign * 1.06 * M, wr)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(radius=wr + 0.08 * M, height=0.48 * M)
            )
    tractor = tractor - t_cuts
    _paint(tractor, "semi_tractor", metals.aluminum(), "#ECEFF4", roughness=0.26, metalness=0.30)

    # Flush wrap-around dark glass windshield built directly along exact cab front slope (zero overlap!)
    # Slope runs from (4.80, 3.65) to (6.45, 2.25); unit outward normal = (0.647, 0, 0.763)
    w_pts = [
        (5.05 * M, 3.438 * M),
        (6.20 * M, 2.462 * M),
        (6.20 * M + 0.052 * M, 2.462 * M + 0.061 * M),
        (5.05 * M + 0.052 * M, 3.438 * M + 0.061 * M),
    ]
    wf = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in w_pts]))
    visor = bd.extrude(wf, amount=1.15 * M, both=True)
    _paint(visor, "semi_windshield", plastics.pc(), "#182433", roughness=0.08, metalness=0.28)

    # 2. Dry-van electric cargo box trailer (X = -7.10 -> +2.85 m, Z = 1.28 -> 3.92 m)
    trailer = bd.Pos(-2.125 * M, 0.0, 1.28 * M) * bd.Box(
        9.95 * M, 2.52 * M, 2.64 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    _paint(trailer, "semi_trailer", metals.aluminum(), "#F4F6F9", roughness=0.34, metalness=0.20)

    # EV Cyan logistics stripe along trailer sides
    stripe_l = bd.Pos(-2.125 * M, 1.28 * M, 2.45 * M) * bd.Box(9.6 * M, 0.04 * M, 0.42 * M)
    stripe_r = bd.Pos(-2.125 * M, -1.28 * M, 2.45 * M) * bd.Box(9.6 * M, 0.04 * M, 0.42 * M)
    _paint(stripe_l, "semi_stripe_l", plastics.pc(), S.COLOR_EV_CYAN, roughness=0.25, metalness=0.15)
    _paint(stripe_r, "semi_stripe_r", plastics.pc(), S.COLOR_EV_CYAN, roughness=0.25, metalness=0.15)

    # Chassis frame rails under trailer (X = -6.4 -> +2.98 m, clear of tractor rear wall at X=+3.0 m!)
    chassis = bd.Pos(-1.71 * M, 0.0, 0.65 * M) * bd.Box(
        9.38 * M, 1.10 * M, 0.63 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    _paint(chassis, "semi_chassis", metals.mild_steel(), "#2B323B", roughness=0.55, metalness=0.35)

    # 4 axles (8 wheels: trailer rear tandem X=-5.6, -4.3; tractor drive X=+3.75; front steer X=+5.85)
    wheels = []
    for i, wx in enumerate((-5.60 * M, -4.30 * M, 3.75 * M, 5.85 * M)):
        for tag, y_sign in (("l", 1.0), ("r", -1.0)):
            w = bd.Pos(wx, y_sign * 1.06 * M, wr) * _build_wheel(wr, ww, f"semi_wheel_{i}_{tag}")
            wheels.append(w)

    return [tractor, visor, trailer, stripe_l, stripe_r, chassis] + wheels


@model
def ev_car_unit():
    """Single stylized EV passenger car (cyan-metallic livery, used for boarding animation)."""
    return bd.Compound(children=_build_ev_car_parts(S.COLOR_EV_CYAN), label="ev_car_unit")


@model
def ev_semi_truck():
    """Single stylized 14.2 m electric semi-truck and box trailer."""
    return bd.Compound(children=_build_ev_semi_parts(), label="ev_semi_truck")


@model
def cargo_deck_vehicles():
    """Full parked EV vehicle cargo fleet across Decks 2, 3, and 4."""
    semi = ev_semi_truck().shape
    # Create 4 clean car color prototypes (reused by fast placement across decks!)
    car_white = bd.Compound(children=_build_ev_car_parts("#EEF2F6"), label="ev_car_white")
    car_blue = bd.Compound(children=_build_ev_car_parts("#2B598A"), label="ev_car_blue")
    car_silver = bd.Compound(children=_build_ev_car_parts("#9BA7B4"), label="ev_car_silver")
    car_red = bd.Compound(children=_build_ev_car_parts("#B83232"), label="ev_car_red")
    car_palette = [car_white, car_blue, car_silver, car_red]

    fleet = []

    # --- Deck 2 (Z = 8.80 m): Heavy EV Semi-Trucks + Forward EV Cars ---
    # Lanes stay clear of centerline pillars (Y=±0.3 m), port internal ramp (X=-26..+4, Y=+4.4..+9.8),
    # starboard side ramp entry (X=+6..+18, Y=-11..-5), and stern boarding lane (Y=+2.8, X=-66..-18)!
    semi_positions = [
        (-22.0, -3.5),
        (-2.0, -3.5),
        (18.0, -3.5),
        (-24.0, -8.0),
        (-4.0, -8.0),
        (2.0, 3.2),
        (22.0, 3.2),
    ]
    for idx, (xm, ym) in enumerate(semi_positions):
        t = bd.Pos(xm * M, ym * M, S.DECK2_Z) * semi
        t.label = f"d2_ev_semi_{idx:02d}"
        fleet.append(t)

    # Cars parked neatly near starboard side ramp & forward Deck 2
    d2_cars = [
        (36.0, -3.5), (43.0, -3.5),
        (36.0, 3.2), (43.0, 3.2),
        (-46.0, -3.5), (-38.0, -3.5),
        (-46.0, -7.8), (-38.0, -7.8),
    ]
    for idx, (xm, ym) in enumerate(d2_cars):
        c = bd.Pos(xm * M, ym * M, S.DECK2_Z) * car_palette[idx % len(car_palette)]
        c.label = f"d2_ev_car_{idx:02d}"
        fleet.append(c)

    # --- Deck 3 (Z = 14.50 m): Upper EV Car Lanes ---
    # Clear of Port ramp opening (X=-26..+4, Y=+4.4..+9.8) and Stbd ramp up (X=+6..+30, Y=-9.8..-4.4)!
    d3_slots = []
    for xm in (-48, -41, -34, -27, -20, -13, -6, 1, 8, 15, 22, 29):
        # Inner stbd & inner port lanes (Y = -2.6, +2.6 m) run cleanly full length!
        d3_slots.append((xm, -2.6))
        d3_slots.append((xm, 2.6))
    for xm in (-48, -41, -34, 10, 17, 24, 31):
        # Outer port lane clear of ramp23 (-26..+4)
        d3_slots.append((xm, 7.2))
    for xm in (-48, -41, -34, -27, -20, -13, -6):
        # Outer stbd lane clear of ramp34 (+6..+30)
        d3_slots.append((xm, -7.2))

    for idx, (xm, ym) in enumerate(d3_slots):
        c = bd.Pos(xm * M, ym * M, S.DECK3_Z) * car_palette[(idx * 3 + 1) % len(car_palette)]
        c.label = f"d3_ev_car_{idx:02d}"
        fleet.append(c)

    # --- Deck 4 (Z = 19.00 m): Top Enclosed EV Car Deck ---
    # Clear of Stbd ramp opening (X=+6..+30, Y=-9.8..-4.4)
    d4_slots = []
    for xm in (-46, -39, -32, -25, -18, -11, -4, 3, 10, 17, 24, 31):
        d4_slots.append((xm, -2.6))
        d4_slots.append((xm, 2.6))
        d4_slots.append((xm, 7.2))
    for xm in (-46, -39, -32, -25, -18, -11, -4):
        d4_slots.append((xm, -7.2))

    for idx, (xm, ym) in enumerate(d4_slots):
        c = bd.Pos(xm * M, ym * M, S.DECK4_Z) * car_palette[(idx + 2) % len(car_palette)]
        c.label = f"d4_ev_car_{idx:02d}"
        fleet.append(c)

    return bd.Compound(children=fleet, label="cargo_deck_vehicles")


if __name__ == "__main__":
    ev_car_unit()
    ev_semi_truck()
    cargo_deck_vehicles()
