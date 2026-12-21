"""Shared dimensions, datum coordinates, and custom materials for the 16-inch DNA-Synthesized Laptop.

Architecture grounded in:
  hardware-production-with-dna-(dna-assembled-computer).md
  - 16-inch MacBook Pro class form factor (356 x 248 x 16.8 mm closed)
  - Target total mass: ~1.6 - 1.7 kg
  - Postage-stamp 3D monolithic CNTFET/NRAM computing core (24 x 20 mm, 50T transistors, 64 TB NRAM)
  - 85% interior volume allocated to high-density Nano-Silicon / LiCoO2 battery bays (~550 g)
  - Passive diamond-like graphene thermal bus & aluminum-graphene composite shell (zero fans/vents)
  - 16.0-inch (16:10) MLD IGZO OLED display behind sapphire-silica cover glass

All dimensions in millimetres, +Z up, -Y front (user side), +Y rear (hinge side).
No kernel objects are constructed at module import time.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Overall 16-inch Envelope
# ---------------------------------------------------------------------------
LAPTOP_W = 356.0          # X: -178.0 .. +178.0
LAPTOP_D = 248.0          # Y: -124.0 (front) .. +124.0 (rear)
CORNER_R = 14.0           # Plan-view corner radius

# Z-stack (desk plane = 0.0)
FEET_H = 1.0              # Feet protrude from Z=0.0 to Z=1.0
BOT_COVER_Z0 = 1.0        # Bottom cover outer face
BOT_COVER_T = 1.2         # Bottom cover thickness
BOT_COVER_Z1 = BOT_COVER_Z0 + BOT_COVER_T  # 2.2 mm

BASE_Z0 = 1.0             # Lower unibody skirt underside
BASE_Z1 = 12.0            # Top palm-rest deck surface
TOP_DECK_T = 1.4          # Solid top deck thickness (Z = 10.6 .. 12.0)
CAVITY_Z_TOP = BASE_Z1 - TOP_DECK_T        # 10.6 mm

LID_GAP_CLOSED = 0.30     # Air gap between palm rest (12.0) and lid gasket (12.3)
LID_Z0 = BASE_Z1 + LID_GAP_CLOSED          # 12.3 mm
LID_T = 4.5               # Lid thickness
LID_Z1 = LID_Z0 + LID_T   # 16.8 mm total closed height

# ---------------------------------------------------------------------------
# Hinge & Rear Clutch Geometry (Guaranteed clearance 0..135 deg)
# ---------------------------------------------------------------------------
HINGE_Y = 120.5           # Hinge axis Y
HINGE_Z = 12.4            # Hinge axis Z
HINGE_MIN_DEG = 0.0
HINGE_MAX_DEG = 135.0
HINGE_WORKING_DEG = 105.0
HINGE_PRESENTATION_DEG = 125.0

REAR_COVE_R = 5.8         # Cylindrical trough radius on base rear around (HINGE_Y, HINGE_Z)
CLUTCH_BARREL_R = 3.0     # Rotating center clutch barrel radius
CLUTCH_HALF_W = 128.4     # Center barrel X span: -128.4 .. +128.4
HINGE_LUG_X_IN = 130.0    # Stationary base hinge lug inner X
HINGE_LUG_X_OUT = 144.0   # Stationary base hinge lug outer X
HINGE_LUG_R = 2.6         # Base hinge barrel radius
LID_HINGE_POCKET_R = 3.2  # Concentric relief radius in lid over base hinge lugs

# Lid outer rear Y (2.3 mm behind HINGE_Y -> max radius 4.96 mm < REAR_COVE_R 5.8 mm)
LID_Y_FRONT = -LAPTOP_D / 2.0              # -124.0
LID_Y_REAR = 122.8                         # +122.8
LID_D = LID_Y_REAR - LID_Y_FRONT           # 246.8
LID_Y_CENTER = (LID_Y_FRONT + LID_Y_REAR) / 2.0  # -0.6

# ---------------------------------------------------------------------------
# Bottom Cover & Sapphire Inspection Window (over Postage-Stamp Unchip)
# ---------------------------------------------------------------------------
BOT_OPEN_W = 344.0
BOT_OPEN_D = 236.0
BOT_OPEN_R = 10.0
BOT_COVER_GAP = 0.30
BOT_COVER_W = BOT_OPEN_W - 2 * BOT_COVER_GAP   # 343.4
BOT_COVER_D = BOT_OPEN_D - 2 * BOT_COVER_GAP   # 235.4
BOT_COVER_R = BOT_OPEN_R - BOT_COVER_GAP       # 9.7

# 4 Rubber-ringed feet positions
FEET_X = 146.0
FEET_Y_FRONT = -94.0
FEET_Y_REAR = 88.0
FEET_R = 11.0
FEET_POCKET_R = 11.25
FEET_POCKET_DEPTH = 0.50  # Pocket Z = 1.0 .. 1.5

# Unchip core center & Sapphire inspection window on underside
CORE_X = 0.0
CORE_Y = 67.0             # Centered under rear-mid spine
WIN_W = 44.0              # Sapphire window width
WIN_D = 36.0              # Sapphire window depth
WIN_R = 5.0
WIN_BEZEL_W = 50.0        # Gold anodized retention bezel outer width
WIN_BEZEL_D = 42.0
WIN_BEZEL_R = 7.0

# ---------------------------------------------------------------------------
# Base Interior Cavity & Structural Graphene Rib Partitioning
# ---------------------------------------------------------------------------
CAVITY_X_HALF = 170.0     # X: -170 .. +170 (8 mm outer wall margin)
CAVITY_Y_FRONT = -116.0
CAVITY_Y_REAR = 112.0     # Leaves 2.7 mm solid structural wall before rear cove

RIB_W = 2.4               # Graphene structural rib thickness
RIB_Z0 = 2.4              # 0.2 mm clear of bottom cover inner face (2.2)
RIB_Z1 = 9.0              # 0.6 mm clear of keyboard/trackpad underside (9.6)

Y_RIB_MAIN = -16.0        # Separates front palm-rest battery bays from mid zone
Y_RIB_CORE = 38.0         # Separates center-mid battery from Unchip core bay
Y_RIB_REAR = 96.0         # Separates Unchip bay from rear passive thermal spine
X_RIB_IN = 40.0           # Inner longitudinal ribs framing central column
X_RIB_FRONT = 68.0        # Front longitudinal ribs (3 front battery bays)
X_RIB_OUT = 144.0         # Outer ribs separating mid batteries from speakers & I/O

# ---------------------------------------------------------------------------
# Postage-Stamp 3D Monolithic CNT/NRAM Computing Core ("Unchip")
# ---------------------------------------------------------------------------
UNCHIP_DIE_W = 24.0       # US postage-stamp footprint: 24 x 20 mm
UNCHIP_DIE_D = 20.0
UNCHIP_DIE_Z0 = 3.4       # 1.45 mm optical air gap above sapphire window (Z_top=1.95)
UNCHIP_DIE_Z1 = 6.2       # 2.8 mm tall 4-tier 3D monolithic CNTFET/NRAM stack

INTERPOSER_W = 38.0       # Gold/copper macro-interposer substrate
INTERPOSER_D = 30.0
INTERPOSER_Z0 = 6.2
INTERPOSER_Z1 = 7.2       # 1.0 mm ceramic-graphene interposer with ENIG gold pads

THERMAL_CAP_Z0 = 7.2
THERMAL_CAP_Z1 = 8.6      # Diamond-like graphene passive thermal collector

FLEX_Z0 = 7.35            # Gold/copper micro-flex interconnect ribbon Z span
FLEX_Z1 = 7.70

# ---------------------------------------------------------------------------
# Top Deck Human Interface: Keyboard, Trackpad, Speakers, I/O Ports
# ---------------------------------------------------------------------------
TRACKPAD_W = 156.0
TRACKPAD_D = 98.0
TRACKPAD_Y = -63.0        # Y: -112.0 .. -14.0
TRACKPAD_Z0 = 9.6
TRACKPAD_Z1 = 11.70       # 0.30 mm crisp recess below palm rest (12.0)

KB_W = 284.0
KB_D = 112.0
KB_Y = 50.0               # Y: -6.0 .. +106.0
KB_R = 4.0
KB_PLATE_Z0 = 9.6
KB_PLATE_Z1 = 10.65
KEYCAP_Z0 = 10.65
KEYCAP_Z1 = 11.92         # Flush/sub-flush with palm rest (12.0), 0.38 mm clear of lid

SPK_GRILLE_X = 157.0      # Centered at X = +-157.0 (span +-146 .. +-168)
SPK_GRILLE_W = 22.0
SPK_GRILLE_D = 110.0
SPK_GRILLE_Y = 49.0       # Y: -6.0 .. +104.0

# I/O Ports along Left (X = -178) and Right (X = +178) edges, center Z = 6.5
PORT_Z = 6.5
LEFT_PORTS = {
    "mag_power": (92.0, 14.5, 4.2),   # (Y_center, width_Y, height_Z)
    "usb4_l1":   (75.0, 9.2, 3.4),
    "usb4_l2":   (61.0, 9.2, 3.4),
    "audio_35":  (48.0, 4.2, 4.2),    # circular 3.5 mm jack (4.2 mm bore)
}
RIGHT_PORTS = {
    "hdmi_21":   (90.0, 15.2, 5.2),
    "usb4_r1":   (72.0, 9.2, 3.4),
    "sdxc":      (55.0, 25.0, 2.6),
    "dna_opt":   (38.0, 6.4, 2.8),    # Optical DNA-Bus diagnostic micro-port
}

# ---------------------------------------------------------------------------
# 16.0-inch (16:10) MLD IGZO OLED Display Stack (inside Closed Lid)
# ---------------------------------------------------------------------------
OLED_W = 344.7            # 16.0" diagonal (406.4 mm) at 16:10 aspect ratio
OLED_D = 215.4
OLED_Y_FRONT = -117.5     # 6.5 mm top bezel when open
OLED_Y_REAR = OLED_Y_FRONT + OLED_D        # +97.9 (24.9 mm bottom display chin)
OLED_Y_CENTER = (OLED_Y_FRONT + OLED_Y_REAR) / 2.0  # -9.8

GLASS_W = 346.4
GLASS_D = 230.4
GLASS_Y_FRONT = -119.5
GLASS_Y_REAR = GLASS_Y_FRONT + GLASS_D     # +110.9
GLASS_Y_CENTER = (GLASS_Y_FRONT + GLASS_Y_REAR) / 2.0  # -4.3


# ---------------------------------------------------------------------------
# Custom Materials & Realistic Densities (lazy factories, called inside bodies)
# ---------------------------------------------------------------------------
def mat_al_graphene_chassis():
    """Recycled Aluminum / Graphene-Weave Composite unibody (~1760 kg/m^3, satin titanium-graphite)."""
    from bd_materials import metals

    m = metals.custom_metal(
        "Al_Graphene_Composite",
        density=1760.0,
        family="aluminum",
        thermal_conductivity=480.0,
        modulus_of_elasticity=115.0,
        yield_strength=420.0,
    )
    m.pbr = m.pbr.override(
        color="#87919E",
        metalness=0.84,
        roughness=0.30,
        anisotropy=0.18,
    )
    return m


def mat_al_graphene_dark():
    """Dark anodized aluminum-graphene accent (clutch barrel, speaker grilles, keyboard plate)."""
    from bd_materials import metals

    m = metals.custom_metal(
        "Al_Graphene_Anodized_Dark",
        density=1750.0,
        family="aluminum",
        thermal_conductivity=480.0,
    )
    m.pbr = m.pbr.override(
        color="#2A303A",
        metalness=0.78,
        roughness=0.38,
    )
    return m


def mat_graphene_ribs():
    """Structural graphene-weave composite ribs & passive thermal bus (~1750 kg/m^3)."""
    from bd_materials import plastics

    m = plastics.custom_plastic(
        "Graphene_Weave_Ribs",
        density=1750.0,
        family="CFRP",
        thermal_conductivity=1200.0,
    )
    m.pbr = m.pbr.override(
        color="#20242C",
        metalness=0.35,
        roughness=0.38,
    )
    return m


def mat_graphene_thermal_bus():
    """High-density diamond-like graphene thermal collector & radiator bus (~2100 kg/m^3)."""
    from bd_materials import metals

    m = metals.custom_metal(
        "Graphene_Thermal_Bus",
        density=2100.0,
        family="titanium",
        thermal_conductivity=2500.0,
    )
    m.pbr = m.pbr.override(
        color="#2A323E",
        metalness=0.72,
        roughness=0.22,
        clearcoat=0.35,
    )
    return m


def mat_cnt_nram_core():
    """3D-Monolithic CNTFET / 64 TB NRAM Computing Core ('Unchip', ~1400 kg/m^3)."""
    from bd_materials import metals

    m = metals.custom_metal(
        "CNT_NRAM_3D_Monolith",
        density=1400.0,
        family="titanium",
        thermal_conductivity=3000.0,
    )
    m.pbr = m.pbr.override(
        color="#111826",
        metalness=0.94,
        roughness=0.12,
        clearcoat=0.95,
        clearcoat_roughness=0.05,
        iridescence=0.85,
        iridescence_ior=1.60,
    )
    return m


def mat_gold_metallized():
    """DNA-metallized 24K gold macro-contact pads, window bezel & helix inlay."""
    from bd_materials import metals

    m = metals.gold()
    m.pbr = m.pbr.override(
        color="#DFB85C",
        metalness=0.96,
        roughness=0.18,
    )
    return m


def mat_copper_interconnect():
    """DNA-metallized copper-gold flex interconnect bus traces."""
    from cad.build123d import materials

    m = materials.bare_copper(oxidized=False)
    m.pbr = m.pbr.override(
        color="#C97B4B",
        metalness=0.90,
        roughness=0.26,
    )
    return m


def mat_ceramic_interposer():
    """Dark high-precision ceramic-graphene interposer substrate."""
    from bd_materials import plastics

    m = plastics.custom_plastic(
        "AlN_Ceramic_Interposer",
        density=3260.0,
        family="PEEK",
        thermal_conductivity=180.0,
    )
    m.pbr = m.pbr.override(
        color="#1A2229",
        metalness=0.20,
        roughness=0.32,
    )
    return m


def mat_nano_silicon_battery():
    """High-density Nano-Silicon Anode / LiCoO2 Solid-Energy Battery Cell (~1710 kg/m^3 -> ~551 g total)."""
    from bd_materials import plastics

    m = plastics.custom_plastic(
        "NanoSi_LiCoO2_Cell",
        density=1710.0,
        family="PEEK",
    )
    m.pbr = m.pbr.override(
        color="#344356",
        metalness=0.46,
        roughness=0.40,
    )
    return m


def mat_titanium_hinge():
    """Machined Grade-5 Titanium clutch hinge brackets & shafts."""
    from bd_materials import metals

    m = metals.titanium()
    m.pbr = m.pbr.override(
        color="#707782",
        metalness=0.92,
        roughness=0.24,
    )
    return m


def mat_sapphire_window():
    """Optical-grade clear sapphire crystal inspection window (1.5 mm air gap over Unchip)."""
    from bd_materials import glass

    m = glass.custom_glass(
        "Sapphire_Crystal_Clear",
        density=3980.0,
        transparent=True,
    )
    m.pbr = m.pbr.override(
        color="#E4F0FF",
        transmission=0.95,
        ior=1.77,
        roughness=0.03,
    )
    return m


def mat_display_glass():
    """Anti-reflective obsidian sapphire-silica display cover glass (deep gloss off-state OLED look)."""
    from bd_materials import glass

    m = glass.custom_glass(
        "Sapphire_Silica_Display_Glass",
        density=2650.0,
        transparent=False,
    )
    m.pbr = m.pbr.override(
        color="#0D1016",
        metalness=0.08,
        roughness=0.04,
        clearcoat=1.0,
        clearcoat_roughness=0.02,
    )
    return m


def mat_oled_panel():
    """Molecular-Layer-Deposited (MLD) IGZO OLED active panel stack."""
    from bd_materials import plastics

    m = plastics.custom_plastic(
        "MLD_IGZO_OLED_Stack",
        density=1650.0,
        family="PC",
    )
    m.pbr = m.pbr.override(
        color="#141923",
        metalness=0.15,
        roughness=0.25,
    )
    return m


def mat_keycap():
    """Matte obsidian PBT low-profile scissor keycaps."""
    from bd_materials import plastics

    m = plastics.custom_plastic(
        "PBT_Obsidian_Keycap",
        density=1310.0,
        family="ABS",
    )
    m.pbr = m.pbr.override(
        color="#16191F",
        metalness=0.05,
        roughness=0.58,
    )
    return m


def mat_trackpad_glass():
    """Etched satin haptic Force-Touch glass trackpad."""
    from bd_materials import glass

    m = glass.soda_lime()
    m.pbr = m.pbr.override(
        color="#66707D",
        metalness=0.14,
        roughness=0.22,
        clearcoat=0.45,
    )
    return m


def mat_elastomer():
    """High-friction dark elastomer feet & lid sealing gasket."""
    from bd_materials import plastics

    m = plastics.rubber()
    m.pbr = m.pbr.override(
        color="#14161A",
        roughness=0.82,
    )
    return m


def mat_io_housing():
    """Shielded thin-wall EMI/FR4 I/O port module assembly (~1850 kg/m^3 effective density)."""
    from bd_materials import plastics

    m = plastics.custom_plastic(
        "Shielded_IO_Module",
        density=1850.0,
        family="PEEK",
    )
    m.pbr = m.pbr.override(
        color="#505660",
        metalness=0.82,
        roughness=0.30,
    )
    return m


def mat_speaker_chamber():
    """Acoustic glass-filled polymer force-cancelling speaker chamber."""
    from bd_materials import plastics

    m = plastics.custom_plastic(
        "Acoustic_Polymer_Chamber",
        density=1380.0,
        family="PA",
    )
    m.pbr = m.pbr.override(
        color="#1C2028",
        roughness=0.52,
    )
    return m
