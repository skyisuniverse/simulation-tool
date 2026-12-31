"""Master Integrated Site Assembly: SpaceX Starship V3 Electromagnetic Landing Pad.

Combines all subsystems into a single articulated parametric CAD complex:
1. Reinforced Site Apron, Acoustic/Plume Blast Deflection Berm, and 34.5 kV MV Feeder Busway
2. Electromagnetic Arrestor Core (`arrestor_core`: 16x 25 K REBCO HTS cryostats, 8x LIM/LSM
   stator pylons, 4x hold-down cradles, 8x 25 MW / 200 MJ pulsed-power vaults, 25 K cryoplant)
3. 100% Off-Grid Renewable Microgrid (`energy_microgrid`: 4x Tesla Megablocks = 80 MWh AC /
   16x Megapack 3 units + 24x single-axis bifacial solar tracker tables sector + MV substation)
4. SpaceX Starship Block 3 (V3) with Cryo-Chilled Al-Cu Reaction Band & Base HTS Collar,
   articulated on a vertical LinearJoint (`starship_altitude`) with named landing states:
   - `approach`         (Z clearance = 12.5 m: entering active LIM capture gate)
   - `arrest_capture`   (Z clearance =  6.5 m: mid-stroke 0.5-1.0 g electromagnetic braking)
   - `levitating_hover` (Z clearance =  2.2 m: steady 1 g superconducting hover, as-built pose)
   - `cradled_landed`   (Z clearance =  0.6 m: zero-shock lock-in on 4 titanium support cradles)
   and a continuous `landing_arrest` configuration sequence.

Also exports `landing_pad_cutaway_hero`, pairing `arrestor_core_cutaway` with hovering Starship V3
to expose the REBCO superconducting coils, twin flame deflector, and base reaction collar.
"""

import build123d as bd
from bd_materials import metals, resins
from cad import model
from cad.build123d import configuration_sequence, materials, mechanism_state

from arrestor_core import arrestor_core, arrestor_core_cutaway
from energy_microgrid import energy_microgrid
from lib.specs import (
    MEGABLOCK_YARD_ORIGIN,
    PAD_DECK_ELEVATION,
    Z_CLEARANCE_APPROACH,
    Z_CLEARANCE_CAPTURE,
    Z_CLEARANCE_CRADLED,
    Z_CLEARANCE_HOVER,
)
from starship_v3_maglev import starship_v3_maglev


def _build_site_ground_and_berm() -> tuple[bd.Solid, list]:
    """Build level site apron slab (Z = -450..-4), blast deflection berm, and 34.5 kV feeder busway."""
    apron_mat = resins.ceramic()
    apron_mat.pbr = apron_mat.pbr.override(roughness=0.94, metalness=0.02)
    berm_mat = resins.ceramic()
    berm_mat.pbr = berm_mat.pbr.override(roughness=0.90, metalness=0.02)
    orange_mat = materials.powder_coat("#d96b27", finish="satin")
    steel_mat = metals.mild_steel()

    # 1. Site Apron Base Slab strictly below Z = 0 (-450..-4 mm) so all surface facilities clear cleanly
    ground = bd.Pos(24_000.0, 21_000.0, -450.0) * bd.Box(
        164_000.0, 122_000.0, 446.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ground.label = "site_ground_apron"
    ground.material = apron_mat
    ground.color = "#c5c3bc"

    extras = []

    # 2. Concrete Acoustic & Plume Blast Deflection Berm (X = 34,000..37,200, Y = -30,000..+72,000)
    # Angled trapezoidal profile reflects pad acoustic waves upward away from Megablocks & Solar PV
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        pts = [
            (34_000.0, 0.0),
            (37_200.0, 0.0),
            (37_200.0, 6_500.0),
            (35_800.0, 6_500.0),
        ]
        bd.Polygon(*pts, align=None)
    berm_raw = bd.Pos(0.0, -30_000.0, 0.0) * bd.extrude(sk.sketch.face(), amount=-102_000.0)
    # Note: Plane.XZ normal points along -Y, so negative extrude runs along +Y (-30,000 to +72,000)
    # Cut clean utility culvert opening at Y = -14,000 (width 3,400 mm, height 2,400 mm)
    culvert = bd.Pos(35_600.0, MEGABLOCK_YARD_ORIGIN[1], -50.0) * bd.Box(
        4_200.0, 3_400.0, 2_450.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    berm = berm_raw - culvert
    berm.label = "acoustic_blast_berm"
    berm.material = berm_mat
    berm.color = "#969a9e"
    extras.append(berm)

    # 3. Armored 34.5 kV Medium-Voltage Feeder Busway linking Megablock Yard to Pad Pulsed-Power Ring
    # Runs straight along Y = -14,000 through the berm culvert and cleanly between Vaults #7 and #8
    my = MEGABLOCK_YARD_ORIGIN[1]
    x_start = 17_200.0   # Cleanly outside octagonal plinth 315-deg diagonal wall (x = 15,698 at Y=-14,000)
    x_end = 41_060.0     # Cleanly meets mv_pad_feeder_junction west face (X = 41,100)
    bus_len = x_end - x_start
    bus_mid = 0.5 * (x_start + x_end)

    feeder_duct = bd.Pos(bus_mid, my, 420.0) * bd.Box(
        bus_len, 1_500.0, 920.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    feeder_duct.label = "mv_34kv_feeder_busway"
    feeder_duct.material = orange_mat
    feeder_duct.color = "#d47128"
    extras.append(feeder_duct)

    # Concrete support piers along the MV feeder busway (avoiding berm culvert and yard slab)
    for idx, x_pier in enumerate((19_000.0, 24_000.0, 29_000.0, 39_000.0)):
        pier = bd.Pos(x_pier, my, 4.0) * bd.Box(
            700.0, 1_800.0, 410.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        pier.label = f"feeder_support_pier_{idx + 1}"
        pier.material = steel_mat
        pier.color = "#5c636b"
        extras.append(pier)

    return ground, extras


def _attach_starship_mechanism(ground_anchor: bd.Shape, ship_shape: bd.Compound, static_children: list, label: str) -> bd.Compound:
    """Mount Starship V3 on a vertical LinearJoint above the pad with full landing states & sequence."""
    # Place ship initially at Z = PAD_DECK_ELEVATION (zero slide position datum),
    # rotated 180 deg around Z so gleaming stainless steel leeward side faces the hero camera
    # while both aft flaps stay centered in the 58-deg +/-Y corridors.
    ship = bd.Pos(0.0, 0.0, PAD_DECK_ELEVATION) * bd.Rot(0.0, 0.0, 180.0) * ship_shape
    ship.label = "starship_v3_vehicle"

    slide_axis = bd.Axis((0.0, 0.0, PAD_DECK_ELEVATION), (0.0, 0.0, 1.0))
    j_alt = bd.LinearJoint(
        "starship_altitude",
        ground_anchor,
        axis=slide_axis,
        linear_range=(Z_CLEARANCE_CRADLED, 14_000.0),
    )
    bd.RigidJoint("starship_altitude", ship, bd.Location((0.0, 0.0, PAD_DECK_ELEVATION)))
    # Connect as-built in steady superconducting levitation hover (Z = 2.2 m above ceramic deck!)
    j_alt.connect_to(ship.joints["starship_altitude"], position=Z_CLEARANCE_HOVER)

    assembly = bd.Compound(children=[ground_anchor, *static_children, ship], label=label)

    mechanism_state(assembly, "approach", starship_altitude=Z_CLEARANCE_APPROACH)
    mechanism_state(assembly, "arrest_capture", starship_altitude=Z_CLEARANCE_CAPTURE)
    mechanism_state(assembly, "levitating_hover", starship_altitude=Z_CLEARANCE_HOVER)
    mechanism_state(assembly, "cradled_landed", starship_altitude=Z_CLEARANCE_CRADLED)

    configuration_sequence(
        assembly,
        "landing_arrest",
        [
            (0.0, "approach"),
            (1.8, "arrest_capture"),
            (4.0, "levitating_hover"),
            (6.5, "levitating_hover"),
            (9.0, "cradled_landed"),
        ],
        ease="cubic",
    )
    return assembly


@model
def electromagnetic_starship_landing_pad():
    """Complete Off-Grid Solar + Tesla Megablock Electromagnetic Landing Pad for Starship V3."""
    ground, site_extras = _build_site_ground_and_berm()
    core = arrestor_core().shape
    microgrid = energy_microgrid().shape
    ship = starship_v3_maglev().shape

    return _attach_starship_mechanism(
        ground_anchor=ground,
        ship_shape=ship,
        static_children=[*site_extras, core, microgrid],
        label="electromagnetic_starship_landing_pad",
    )


@model
def landing_pad_cutaway_hero():
    """Architectural 90-deg cutaway of the Electromagnetic Arrestor Core with hovering Starship V3."""
    # Small cutaway anchor plinth under Z = 0 so LinearJoint has a clean solid ground anchor
    anchor_mat = resins.ceramic()
    anchor_mat.pbr = anchor_mat.pbr.override(roughness=0.92, metalness=0.02)
    anchor = bd.Pos(0.0, 0.0, -350.0) * bd.Box(
        68_000.0, 62_000.0, 346.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    anchor.label = "cutaway_base_plate"
    anchor.material = anchor_mat
    anchor.color = "#c5c3bc"

    core_cut = arrestor_core_cutaway().shape
    ship = starship_v3_maglev().shape

    return _attach_starship_mechanism(
        ground_anchor=anchor,
        ship_shape=ship,
        static_children=[core_cut],
        label="landing_pad_cutaway_hero",
    )


if __name__ == "__main__":
    electromagnetic_starship_landing_pad()
    landing_pad_cutaway_hero()
