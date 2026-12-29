"""Authoritative immutable specifications for all 8 SpaceX Starship V3 (Block 3) propellant tanks.

Architecture reflects latest-generation SpaceX Starship Version 3 (Block 3 / B18-B19+ & S39-S40+):
- Super Heavy Booster V3 (72.3 m tall, 9.0 m OD, 3,650 t propellant, 33 Raptor 3 engines):
    1. booster_main_lox          - 9.0 m OD Main LOX Tank (annular around 3.7 m CH4 transfer tube)
    2. booster_main_ch4          - 9.0 m OD Main CH4 Tank (above shared elliptical common dome)
    3. booster_ch4_transfer_tube - 3.7 m OD Coaxial CH4 Transfer Tube / Integrated CH4 Landing Tank
    4. booster_lox_header        - 2.0 m OD Offset Side-Mounted LOX Landing / Header Tank
- Starship Upper Stage Ship V3 (52.0 m tall, 9.0 m OD, 1,600 t propellant, 3 SL + 3 RVac Raptor 3):
    5. ship_main_lox             - 9.0 m OD Main LOX Tank (with V3 conical sump & CH4 downcomer pass-through)
    6. ship_main_ch4             - 9.0 m OD Main CH4 Tank (above shared common dome, orbital transfer boss)
    7. ship_lox_header           - 3.3 m OD Nosecone Apex Conformal LOX Header Tank (with V3 conical sump)
    8. ship_ch4_header           - 3.0 m OD Upper Nosecone CH4 Header Tank (below LOX header in nosecone)

All dimensions are strictly in SI metres [m], Pascals [Pa], Kelvin [K], and kg/s.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from starship_tanks.domain.propellants import PropellantType


class StageType(str, Enum):
    SUPER_HEAVY_BOOSTER = "super_heavy_booster_v3"
    STARSHIP_UPPER_STAGE = "starship_ship_v3"


class TankCategory(str, Enum):
    MAIN_PROPELLANT = "main_propellant"
    TRANSFER_LANDING_TANK = "transfer_landing_tank"
    HEADER_LANDING_TANK = "header_landing_tank"


class DomeProfile(str, Enum):
    ELLIPSOIDAL_CONVEX_UP = "ellipsoidal_convex_up"      # Protrudes toward +Z
    ELLIPSOIDAL_CONVEX_DOWN = "ellipsoidal_convex_down"  # Protrudes toward -Z
    CONICAL_SUMP_DOWN = "conical_sump_down"              # Conical sump tapering toward -Z
    OGIVE_CONFORMAL_UP = "ogive_conformal_up"            # Conformal nosecone apex dome (+Z)
    FLAT_FLANGE = "flat_flange"                          # Bolted/welded manifold end flange


@dataclass(frozen=True)
class TankGeometrySpec:
    """Complete parametric specification for a single Starship V3 propellant tank."""

    tank_id: str
    display_name: str
    stage: StageType
    category: TankCategory
    propellant: PropellantType

    # Core envelope & shell thicknesses [m]
    outer_diameter_m: float
    barrel_length_m: float
    barrel_wall_thickness_m: float
    dome_wall_thickness_m: float

    # Bottom and top closures
    bottom_dome_profile: DomeProfile
    bottom_dome_height_m: float
    top_dome_profile: DomeProfile
    top_dome_height_m: float

    # Stage axial placement [m] (z=0 at stage aft skirt base; barrel runs [z_barrel_bottom, z_barrel_bottom + barrel_length])
    z_barrel_bottom_m: float
    radial_offset_x_m: float = 0.0
    radial_offset_y_m: float = 0.0

    # Internal coaxial bore / downcomer pass-through [m] (0 if none)
    central_bore_diameter_m: float = 0.0
    # Sump outlet diameter for conical sumps or main feed port [m]
    outlet_diameter_m: float = 0.35
    # Conical top diameter for conformal ogive/frustum upper domes [m]
    top_cap_diameter_m: float = 0.0

    # Internal structural stiffening & fluid management
    num_stringers: int = 0
    stringer_height_m: float = 0.045
    stringer_thickness_m: float = 0.004
    num_slosh_baffles: int = 0
    baffle_radial_width_m: float = 0.45
    baffle_thickness_m: float = 0.004
    has_expansion_bellows: bool = False
    has_shared_common_dome_top: bool = False
    has_shared_common_dome_bottom: bool = False

    # Operating & structural design parameters
    fill_fraction: float = 0.96
    nominal_ullage_pressure_pa: float = 6.0e5     # 6.0 bar nominal autogenous flight ullage
    proof_pressure_pa: float = 8.5e5              # 8.5 bar cryo proof test pressure
    external_collapse_pressure_pa: float = 0.0    # Nonzero for submerged tanks/transfer tube
    max_axial_g: float = 4.5                      # Peak steady flight acceleration [g]
    max_lateral_g: float = 0.8                    # Peak lateral maneuver acceleration [g]
    axial_compression_load_n: float = 0.0         # Structural compressive thrust/stack load carried by barrel
    peak_mass_flow_rate_kg_s: float = 0.0         # Peak propellant outflow during full-thrust burn
    feedline_length_m: float = 5.0                # Equivalent downstream feedline length for water-hammer
    has_tps_windward: bool = False                # Ship outer hull TPS exposed to atmospheric reentry
    has_mli_insulation: bool = False              # Cryogenic MLI for header / orbital-coast tanks
    ambient_emissivity: float = 0.22

    @property
    def outer_radius_m(self) -> float:
        return 0.5 * self.outer_diameter_m

    @property
    def inner_radius_m(self) -> float:
        return self.outer_radius_m - self.barrel_wall_thickness_m

    @property
    def central_bore_radius_m(self) -> float:
        return 0.5 * self.central_bore_diameter_m

    @property
    def z_barrel_top_m(self) -> float:
        return self.z_barrel_bottom_m + self.barrel_length_m

    @property
    def z_lowest_m(self) -> float:
        if self.bottom_dome_profile in (DomeProfile.ELLIPSOIDAL_CONVEX_DOWN, DomeProfile.CONICAL_SUMP_DOWN):
            return self.z_barrel_bottom_m - self.bottom_dome_height_m
        return self.z_barrel_bottom_m

    @property
    def z_highest_m(self) -> float:
        if self.top_dome_profile in (DomeProfile.ELLIPSOIDAL_CONVEX_UP, DomeProfile.OGIVE_CONFORMAL_UP):
            return self.z_barrel_top_m + self.top_dome_height_m
        return self.z_barrel_top_m

    @property
    def total_height_m(self) -> float:
        return self.z_highest_m - self.z_lowest_m


@dataclass(frozen=True)
class FlightLoadCase:
    """Mission flight regime defining thermal, pressure, fill, and acceleration boundary conditions."""

    case_id: str
    name: str
    ullage_pressure_pa: float
    axial_g: float
    lateral_g: float
    ambient_temp_k: float
    wall_temp_k: float
    axial_load_factor: float       # Multiplier on tank's nominal axial_compression_load_n
    common_dome_delta_p_pa: float  # P_lower - P_upper across common dome [Pa]
    description: str
    fill_factor: float = 1.0       # Fraction of nominal tank propellant fill remaining in this phase


@dataclass(frozen=True)
class VehicleStackSpec:
    """Top-level Starship V3 full-stack structural envelope parameters."""

    name: str
    outer_diameter_m: float
    booster_height_m: float
    ship_height_m: float
    ship_nosecone_base_z_m: float
    booster_num_engines: int
    ship_num_engines: int
    booster_target_propellant_kg: float
    ship_target_propellant_kg: float
    target_of_ratio: float
    hot_stage_ring_height_m: float

    @property
    def full_stack_height_m(self) -> float:
        return self.booster_height_m + self.ship_height_m


STARSHIP_V3_STACK = VehicleStackSpec(
    name="SpaceX Starship V3 (Block 3)",
    outer_diameter_m=9.0,
    booster_height_m=72.3,
    ship_height_m=52.0,
    ship_nosecone_base_z_m=33.25,
    booster_num_engines=33,
    ship_num_engines=6,
    booster_target_propellant_kg=3_650_000.0,
    ship_target_propellant_kg=1_600_000.0,
    target_of_ratio=3.55,
    hot_stage_ring_height_m=2.75,
)


# ==============================================================================
# SUPER HEAVY BOOSTER V3 (BLOCK 3) — 4 PROPELLANT TANKS
# ==============================================================================

BOOSTER_MAIN_LOX = TankGeometrySpec(
    tank_id="booster_main_lox",
    display_name="Booster V3 Main LOX Tank",
    stage=StageType.SUPER_HEAVY_BOOSTER,
    category=TankCategory.MAIN_PROPELLANT,
    propellant=PropellantType.LOX,
    outer_diameter_m=9.0,
    barrel_length_m=43.15,
    barrel_wall_thickness_m=0.0105,       # 10.5 mm doubled/graded aft-mid Super Heavy V3 LOX barrel (14+ bar head)
    dome_wall_thickness_m=0.0115,         # 11.5 mm reinforced aft & common dome bulkheads with 3.7 m bore
    bottom_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_DOWN,
    bottom_dome_height_m=2.25,            # 2:1 ASME semi-ellipsoidal dome (R/h = 2)
    top_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_UP,
    top_dome_height_m=2.25,               # Shared elliptical common dome (convex up into CH4)
    z_barrel_bottom_m=3.20,               # Above 3.2 m aft engine skirt & thrust puck
    central_bore_diameter_m=3.70,         # Block 3 3.7 m coaxial CH4 transfer tube pass-through
    outlet_diameter_m=1.95,               # Equivalent hydraulic diameter of 33-Raptor distributed LOX manifold (~5.5 m/s)
    num_stringers=36,
    stringer_height_m=0.055,
    stringer_thickness_m=0.0050,
    num_slosh_baffles=5,
    baffle_radial_width_m=0.42,           # 420 mm ring baffles: >75 mm clear of offset LOX header!
    baffle_thickness_m=0.004,
    has_shared_common_dome_top=True,
    fill_fraction=0.96,
    nominal_ullage_pressure_pa=6.0e5,
    proof_pressure_pa=8.5e5,
    max_axial_g=4.5,
    max_lateral_g=0.6,
    axial_compression_load_n=32.0e6,      # Upper stack + CH4 mass under liftoff/Max-Q compression
    peak_mass_flow_rate_kg_s=19_975.0,    # 33x Raptor 3 LOX feed rate
    feedline_length_m=4.5,
    has_tps_windward=False,
    has_mli_insulation=False,
)

BOOSTER_MAIN_CH4 = TankGeometrySpec(
    tank_id="booster_main_ch4",
    display_name="Booster V3 Main CH4 Tank",
    stage=StageType.SUPER_HEAVY_BOOSTER,
    category=TankCategory.MAIN_PROPELLANT,
    propellant=PropellantType.LCH4,
    outer_diameter_m=9.0,
    barrel_length_m=21.70,
    barrel_wall_thickness_m=0.0045,       # 4.5 mm 30X barrel rings
    dome_wall_thickness_m=0.0050,
    bottom_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_UP,  # Shared common dome convex upward
    bottom_dome_height_m=2.25,
    top_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_UP,     # Forward dome beneath hot-stage ring
    top_dome_height_m=2.25,
    z_barrel_bottom_m=46.35,              # Flush with LOX barrel top at common dome equator (3.20+43.15)
    central_bore_diameter_m=0.0,
    outlet_diameter_m=3.70,               # Feeds directly into 3.7 m central transfer tube!
    num_stringers=36,
    stringer_height_m=0.050,
    stringer_thickness_m=0.004,
    num_slosh_baffles=3,
    baffle_radial_width_m=0.45,
    baffle_thickness_m=0.004,
    has_shared_common_dome_bottom=True,
    fill_fraction=0.96,
    nominal_ullage_pressure_pa=6.0e5,
    proof_pressure_pa=8.5e5,
    max_axial_g=4.5,
    max_lateral_g=0.7,
    axial_compression_load_n=18.5e6,      # Ship V3 stacked weight + hot-staging impulse
    peak_mass_flow_rate_kg_s=5_625.0,     # 33x Raptor 3 CH4 feed rate
    feedline_length_m=46.0,               # Via coaxial 3.7 m transfer tube
    has_tps_windward=False,
    has_mli_insulation=False,
)

BOOSTER_CH4_TRANSFER_TUBE = TankGeometrySpec(
    tank_id="booster_ch4_transfer_tube",
    display_name="Booster V3 CH4 Transfer Tube / Integrated Landing Tank",
    stage=StageType.SUPER_HEAVY_BOOSTER,
    category=TankCategory.TRANSFER_LANDING_TANK,
    propellant=PropellantType.LCH4,
    outer_diameter_m=3.70,                # Block 3 Falcon-9-scale 3.7 m coaxial transfer/landing tank
    barrel_length_m=46.00,                # Runs from aft thrust puck CH4 manifold (Z=2.40) to common dome bore (Z=48.40)
    barrel_wall_thickness_m=0.0105,       # 10.5 mm ring-stiffened wall sized against submerged external LOX collapse
    dome_wall_thickness_m=0.0105,
    bottom_dome_profile=DomeProfile.CONICAL_SUMP_DOWN,
    bottom_dome_height_m=1.10,            # Conical transition into thrust-puck CH4 manifold (apex Z=1.30)
    top_dome_profile=DomeProfile.FLAT_FLANGE,
    top_dome_height_m=0.0,                # Open flared intake collar welded at common dome center
    z_barrel_bottom_m=2.40,
    central_bore_diameter_m=0.0,
    outlet_diameter_m=1.40,               # High-flow 33-engine CH4 manifold collector
    num_stringers=18,
    stringer_height_m=0.045,
    stringer_thickness_m=0.0055,
    num_slosh_baffles=26,                 # Closely spaced collapse/anti-slosh ring frames (~1.7 m bay spacing)
    baffle_radial_width_m=0.18,
    baffle_thickness_m=0.008,
    has_expansion_bellows=True,           # Thermal expansion bellows for CH4(95K)/LOX(72K) gradient
    fill_fraction=0.96,
    nominal_ullage_pressure_pa=6.0e5,
    proof_pressure_pa=8.5e5,
    external_collapse_pressure_pa=3.2e5,  # Max net LOX-minus-CH4 hydrostatic + ullage fault differential (3.2 bar)
    max_axial_g=4.5,
    max_lateral_g=0.8,
    axial_compression_load_n=4.5e6,
    peak_mass_flow_rate_kg_s=5_625.0,     # Full 33-engine CH4 flow (~2,215 kg/s during 13-engine landing burn)
    feedline_length_m=46.0,
    has_tps_windward=False,
    has_mli_insulation=False,
)

BOOSTER_LOX_HEADER = TankGeometrySpec(
    tank_id="booster_lox_header",
    display_name="Booster V3 Offset LOX Landing / Header Tank",
    stage=StageType.SUPER_HEAVY_BOOSTER,
    category=TankCategory.HEADER_LANDING_TANK,
    propellant=PropellantType.LOX,
    outer_diameter_m=2.00,                # Offset cylindrical-conical vessel clear of 3.7 m core & 9.0 m wall
    barrel_length_m=12.5,
    barrel_wall_thickness_m=0.0060,       # 6.0 mm ring-stiffened submerged LOX landing header shell
    dome_wall_thickness_m=0.0060,
    bottom_dome_profile=DomeProfile.CONICAL_SUMP_DOWN,
    bottom_dome_height_m=1.00,            # Conical sump feeding 13 center landing Raptor 3s
    top_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_UP,
    top_dome_height_m=0.50,               # 2:1 ellipsoidal top dome
    z_barrel_bottom_m=5.00,               # Bottom apex at Z=4.00 m (above aft dome); top at Z=18.00 m
    radial_offset_x_m=2.98,               # Centered in annular gap [1.85..4.07 m baffle edge] -> >75 mm clear both sides
    radial_offset_y_m=0.0,
    central_bore_diameter_m=0.0,
    outlet_diameter_m=1.05,               # 13-engine center landing LOX collector manifold (~7.4 m/s, cavitation-free)
    num_stringers=8,
    stringer_height_m=0.030,
    stringer_thickness_m=0.0040,
    num_slosh_baffles=10,                 # Ring-stiffened every ~1.1 m against external LOX differential collapse
    baffle_radial_width_m=0.16,
    baffle_thickness_m=0.0050,
    fill_fraction=0.96,
    nominal_ullage_pressure_pa=6.5e5,     # Slightly elevated header pressure for landing NPSH margin
    proof_pressure_pa=9.0e5,
    external_collapse_pressure_pa=2.2e5,  # Max net external LOX pressure differential during off-nominal vent (2.2 bar)
    max_axial_g=4.5,
    max_lateral_g=1.2,                    # Boostback / catch-tower landing lateral maneuvers
    axial_compression_load_n=1.2e6,
    peak_mass_flow_rate_kg_s=7_870.0,     # 13 center Raptor 3 LOX landing burn flow
    feedline_length_m=6.0,
    has_tps_windward=False,
    has_mli_insulation=False,
)


# ==============================================================================
# STARSHIP UPPER STAGE SHIP V3 (BLOCK 3) — 4 PROPELLANT TANKS
# ==============================================================================

SHIP_MAIN_LOX = TankGeometrySpec(
    tank_id="ship_main_lox",
    display_name="Ship V3 Main LOX Tank",
    stage=StageType.STARSHIP_UPPER_STAGE,
    category=TankCategory.MAIN_PROPELLANT,
    propellant=PropellantType.LOX,
    outer_diameter_m=9.0,
    barrel_length_m=13.4,                 # Sized for ~1,217 t main LOX (+31 t header = 1,248 t total)
    barrel_wall_thickness_m=0.0062,       # 6.2 mm graded Ship V3 LOX barrel (Max-Q hydrostatic + common dome margin)
    dome_wall_thickness_m=0.0068,
    bottom_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_DOWN,
    bottom_dome_height_m=2.25,            # Aft bulkhead with V3 conical sump & 6-Raptor manifold
    top_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_UP,
    top_dome_height_m=2.25,               # Shared common dome convex upward into CH4
    z_barrel_bottom_m=4.50,               # Above 4.5 m aft engine skirt (3 SL + 3 RVac Raptor 3)
    central_bore_diameter_m=0.65,         # Central CH4 main downcomer shroud pass-through
    outlet_diameter_m=0.85,               # 6-Raptor LOX manifold collector (~5.2 m/s)
    num_stringers=24,
    stringer_height_m=0.045,
    stringer_thickness_m=0.004,
    num_slosh_baffles=3,
    baffle_radial_width_m=0.45,
    baffle_thickness_m=0.004,
    has_shared_common_dome_top=True,
    fill_fraction=0.96,
    nominal_ullage_pressure_pa=6.0e5,
    proof_pressure_pa=8.5e5,
    max_axial_g=4.2,
    max_lateral_g=2.0,                    # Atmospheric reentry bellyflop normal load (~2 g lateral)
    axial_compression_load_n=14.5e6,      # Payload + upper CH4 tank compression during boost
    peak_mass_flow_rate_kg_s=3_589.0,     # 6x Raptor 3 LOX flow
    feedline_length_m=3.8,
    has_tps_windward=True,
    has_mli_insulation=False,
)

SHIP_MAIN_CH4 = TankGeometrySpec(
    tank_id="ship_main_ch4",
    display_name="Ship V3 Main CH4 Tank",
    stage=StageType.STARSHIP_UPPER_STAGE,
    category=TankCategory.MAIN_PROPELLANT,
    propellant=PropellantType.LCH4,
    outer_diameter_m=9.0,
    barrel_length_m=12.6,                 # Sized for ~343 t main LCH4 (+8.6 t header = 352 t total)
    barrel_wall_thickness_m=0.0042,       # 4.2 mm 30X barrel skin
    dome_wall_thickness_m=0.0046,
    bottom_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_UP,  # Shared common dome convex up
    bottom_dome_height_m=2.25,
    top_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_UP,     # Forward bulkhead beneath payload bay
    top_dome_height_m=2.25,
    z_barrel_bottom_m=17.90,              # Flush with Ship Main LOX top (4.5 + 13.4 = 17.9 m)
    central_bore_diameter_m=0.0,
    outlet_diameter_m=0.65,               # Feeds central CH4 downcomer through LOX tank
    num_stringers=24,
    stringer_height_m=0.042,
    stringer_thickness_m=0.0038,
    num_slosh_baffles=2,
    baffle_radial_width_m=0.42,
    baffle_thickness_m=0.0038,
    has_shared_common_dome_bottom=True,
    fill_fraction=0.96,
    nominal_ullage_pressure_pa=6.0e5,
    proof_pressure_pa=8.5e5,
    max_axial_g=4.2,
    max_lateral_g=2.0,
    axial_compression_load_n=8.5e6,       # Payload bay + nosecone headers under peak boost g
    peak_mass_flow_rate_kg_s=1_011.0,     # 6x Raptor 3 CH4 flow
    feedline_length_m=18.5,               # Downcomer through Main LOX tank to aft engines
    has_tps_windward=True,
    has_mli_insulation=False,
)

SHIP_LOX_HEADER = TankGeometrySpec(
    tank_id="ship_lox_header",
    display_name="Ship V3 Nosecone Apex LOX Header Tank",
    stage=StageType.STARSHIP_UPPER_STAGE,
    category=TankCategory.HEADER_LANDING_TANK,
    propellant=PropellantType.LOX,
    outer_diameter_m=3.30,                # Conformal nosecone apex vessel (OD 3.30 m at equator Z=46.15 m)
    barrel_length_m=1.05,                 # Equatorial weld ring belt sized for ~29.7 t landing LOX
    barrel_wall_thickness_m=0.0038,       # 3.8 mm 30X stainless shell (toriconical knuckle rated for 9 bar proof)
    dome_wall_thickness_m=0.0042,
    bottom_dome_profile=DomeProfile.CONICAL_SUMP_DOWN,
    bottom_dome_height_m=1.35,            # Block 2/3 V3 Conical Sump for 100% drainage during flip!
    top_dome_profile=DomeProfile.OGIVE_CONFORMAL_UP,
    top_dome_height_m=3.00,               # Tapering smoothly inside nosecone apex to Z=50.2 m
    z_barrel_bottom_m=46.15,              # Bottom sump apex Z=44.80 m, top apex Z=50.20 m (inside 52 m nose)
    central_bore_diameter_m=0.0,
    outlet_diameter_m=0.48,               # Dedicated 3-SL Raptor spine LOX header downcomer (~8.2 m/s, NPSH-safe)
    top_cap_diameter_m=1.40,              # Rounded spherical nosecap diameter at Z=50.2 m (r_nose=0.91 m)
    num_stringers=0,
    num_slosh_baffles=2,
    baffle_radial_width_m=0.18,
    baffle_thickness_m=0.003,
    fill_fraction=0.96,
    nominal_ullage_pressure_pa=6.5e5,     # Higher header press for high-g flip NPSH
    proof_pressure_pa=9.0e5,
    max_axial_g=4.2,
    max_lateral_g=2.5,                    # Peak bellyflop + rapid flip maneuver
    axial_compression_load_n=0.45e6,
    peak_mass_flow_rate_kg_s=1_815.0,     # 3x SL Raptor 3 landing burn LOX flow
    feedline_length_m=45.0,               # Long internal spine feedline down to aft thrust puck!
    has_tps_windward=True,                # Conformal nosecone tip experiences high reentry aero-heating
    has_mli_insulation=True,              # Cryogenic insulation against payload bay / reentry soakback
)

SHIP_CH4_HEADER = TankGeometrySpec(
    tank_id="ship_ch4_header",
    display_name="Ship V3 Upper Nosecone CH4 Header Tank",
    stage=StageType.STARSHIP_UPPER_STAGE,
    category=TankCategory.HEADER_LANDING_TANK,
    propellant=PropellantType.LCH4,
    outer_diameter_m=3.00,                # Nested directly below LOX header inside upper nosecone
    barrel_length_m=2.00,
    barrel_wall_thickness_m=0.0044,       # 4.4 mm 30X stainless shell (toriconical knuckle rated for 9 bar proof)
    dome_wall_thickness_m=0.0050,
    bottom_dome_profile=DomeProfile.CONICAL_SUMP_DOWN,
    bottom_dome_height_m=1.05,            # Steeper 1.05 m toriconical sump reduces knuckle bending & aids flip drainage
    top_dome_profile=DomeProfile.ELLIPSOIDAL_CONVEX_UP,
    top_dome_height_m=0.75,               # 2:1 ellipsoidal top dome (Z=44.25 m, 0.55 m below LOX sump)
    z_barrel_bottom_m=41.50,              # Bottom apex Z=40.65 m, top apex Z=44.25 m
    central_bore_diameter_m=0.0,
    outlet_diameter_m=0.42,               # Dedicated 3-SL Raptor spine CH4 header downcomer (~8.3 m/s)
    num_stringers=0,
    num_slosh_baffles=2,
    baffle_radial_width_m=0.16,
    baffle_thickness_m=0.003,
    fill_fraction=0.96,
    nominal_ullage_pressure_pa=6.5e5,
    proof_pressure_pa=9.0e5,
    max_axial_g=4.2,
    max_lateral_g=2.5,
    axial_compression_load_n=0.35e6,
    peak_mass_flow_rate_kg_s=511.0,       # 3x SL Raptor 3 landing burn CH4 flow
    feedline_length_m=41.0,               # Internal spine feedline to aft thrust puck
    has_tps_windward=False,               # Mounted internally inside payload bay / nosecone truss
    has_mli_insulation=True,
)


BOOSTER_TANKS: tuple[TankGeometrySpec, ...] = (
    BOOSTER_MAIN_LOX,
    BOOSTER_MAIN_CH4,
    BOOSTER_CH4_TRANSFER_TUBE,
    BOOSTER_LOX_HEADER,
)

SHIP_TANKS: tuple[TankGeometrySpec, ...] = (
    SHIP_MAIN_LOX,
    SHIP_MAIN_CH4,
    SHIP_LOX_HEADER,
    SHIP_CH4_HEADER,
)

ALL_TANKS: tuple[TankGeometrySpec, ...] = BOOSTER_TANKS + SHIP_TANKS

_TANK_INDEX: dict[str, TankGeometrySpec] = {t.tank_id: t for t in ALL_TANKS}


def get_tank_spec(tank_id: str) -> TankGeometrySpec:
    if tank_id not in _TANK_INDEX:
        raise KeyError(f"Unknown tank_id {tank_id!r}. Available: {sorted(_TANK_INDEX)}")
    return _TANK_INDEX[tank_id]


# Standard Engineering Design Load Cases across Starship V3 Mission Envelope
FLIGHT_LOAD_CASES: tuple[FlightLoadCase, ...] = (
    FlightLoadCase(
        case_id="cryo_proof_test",
        name="Cryogenic Qualification Proof Test (8.5 bar)",
        ullage_pressure_pa=8.5e5,
        axial_g=1.0,
        lateral_g=0.0,
        ambient_temp_k=293.0,
        wall_temp_k=85.0,
        axial_load_factor=0.15,
        common_dome_delta_p_pa=2.5e5,
        description="Ground cryogenic qualification proof test at 8.5 bar ullage with 15% LN2/cryo chill fill.",
        fill_factor=0.15,
    ),
    FlightLoadCase(
        case_id="max_q_ascent",
        name="Max-Q Ascent & Flight Hydrostatic Head",
        ullage_pressure_pa=6.0e5,
        axial_g=2.4,
        lateral_g=0.4,
        ambient_temp_k=250.0,
        wall_temp_k=85.0,
        axial_load_factor=1.0,
        common_dome_delta_p_pa=1.8e5,
        description="Max-Q peak aerodynamic + compressive stack load at 2.4 g with 60% remaining propellant column.",
        fill_factor=0.60,
    ),
    FlightLoadCase(
        case_id="common_dome_reversal",
        name="Common Dome Differential / Reversal Check",
        ullage_pressure_pa=6.0e5,
        axial_g=3.0,
        lateral_g=0.5,
        ambient_temp_k=220.0,
        wall_temp_k=85.0,
        axial_load_factor=0.75,
        common_dome_delta_p_pa=-1.5e5,  # Upper CH4 ullage exceeds lower LOX ullage by 1.5 bar
        description="Off-nominal pressure differential across shared common dome at 40% fill (upper CH4 overpressure).",
        fill_factor=0.40,
    ),
    FlightLoadCase(
        case_id="reentry_landing_flip",
        name="Reentry Thermal Soak & Terminal Landing Flip",
        ullage_pressure_pa=6.5e5,
        axial_g=3.0,
        lateral_g=2.5,
        ambient_temp_k=900.0,
        wall_temp_k=450.0,              # Post-reentry warm structural skin on TPS-backed zones
        axial_load_factor=0.35,
        common_dome_delta_p_pa=1.0e5,
        description="Elevated thermal structural wall temperature with high lateral flip + landing burn loads.",
        fill_factor=0.25,
    ),
)
