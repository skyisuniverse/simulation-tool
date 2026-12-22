"""Shared parametric dimensions for the LUMA-8P Desktop Photonic AI Workstation.

Single source of truth for mechanical, optical, thermal, and PCB mating coordinates.
Units: millimetres (mm), +Z up, workstation centered on X=0, Y=0:
  - Front optical patch panel & OLED face: -Y (Y = -CHASSIS_D / 2 = -100.0)
  - Rear I/O & dual exhaust fans face:     +Y (Y = +CHASSIS_D / 2 = +100.0)
  - Left bay:                              -X (8-lambda CW Comb Laser Module)
  - Right/Center bay:                      +X / 0 (Control PCB + Central Optical PIC Core)
  - Desk resting plane:                    Z = 0.0 (bottom of isolation feet)
"""

from __future__ import annotations

# =============================================================================
# 1. OUTER ENVELOPE & CHASSIS (CNC 6061-T6 Aluminum)
# =============================================================================
FOOT_HEIGHT = 6.0
FOOT_DIAMETER = 22.0
FOOT_INSET_X = 24.0
FOOT_INSET_Y = 22.0

CHASSIS_W = 240.0       # X: -120 .. +120 mm
CHASSIS_D = 200.0       # Y: -100 .. +100 mm
TUB_H = 60.0            # Lower CNC unibody tub height (Z: 6 .. 66 mm)
LID_H = 12.0            # Hinged top optical bezel lid height (Z: 66 .. 78 mm)
TOTAL_H = FOOT_HEIGHT + TUB_H + LID_H  # 78.0 mm total desktop height

WALL_T = 4.0            # Side & front/rear aluminum wall thickness
FLOOR_T = 5.0           # Bottom floor thickness (stiff optical-bench baseplate)
CHAMFER_EXT = 2.0       # Crisp exterior CNC bevel

Z_BASE = FOOT_HEIGHT                        # 6.0 mm (bottom of aluminum tub)
Z_FLOOR_TOP = Z_BASE + FLOOR_T              # 11.0 mm (internal mounting datum)
Z_TUB_TOP = Z_BASE + TUB_H                  # 66.0 mm (lid parting line)
Z_TOP = Z_TUB_TOP + LID_H                   # 78.0 mm (top surface of closed lid)

# =============================================================================
# 2. MAIN ELECTRO-OPTIC CONTROL PCB (Matched 1:1 to pcb/luma8p_ctrl.kicad_pcb)
# =============================================================================
PCB_W = 160.0           # X dimension (matches KiCad X: 0..160)
PCB_D = 110.0           # Y dimension (matches KiCad Y: 0..110)
PCB_T = 1.6             # Standard 1.6 mm FR-4
PCB_STANDOFF_H = 7.0    # M3 CNC aluminum standoffs rising from Z_FLOOR_TOP
Z_PCB_BOT = Z_FLOOR_TOP + PCB_STANDOFF_H    # 18.0 mm
Z_PCB_TOP = Z_PCB_BOT + PCB_T               # 19.6 mm

# PCB center in workstation world coordinates:
# KiCad Y=0 (rear edge: J1 24V, J2 USB-C) maps to workstation rear (+Y = +96.0, right inside rear wall!)
# Wait: rear inner wall is at Y = +CHASSIS_D/2 - WALL_T = +96.0 mm.
# Wait: rear heatsink occupies X=-10..+100? Let's place rear heatsink & fans neatly behind/above!
# Even cleaner: place PCB in Rear-Right/Center-Right zone X: [-46.0 .. +114.0] (center X = +34.0 mm)
# and Y: [-16.0 .. +94.0] (center Y = +39.0 mm -> rear edge at Y = +94.0, 2 mm inside rear wall)!
# Let's verify clearances:
#   - Inner wall X range: -116 .. +116 mm. PCB X: -46 .. +114 mm -> 2 mm right clearance, 70 mm left bay for CW Comb Laser!
#   - Inner wall Y range: -96 .. +96 mm. PCB Y: -16 .. +94 mm -> 2 mm rear clearance, 80 mm front bay for Optical PIC Hero Stage + Fiber Spool + Front Patch Panel!
#   - WAIT A SECOND! Putting the Optical PIC Core Hero Stage RIGHT AT CENTER-FRONT (X = +12 mm, Y = -46 mm, Z pedestal elevated up to Z = 54 mm)
#     OR directly above the PCB cutout?
#     HOLD ON! Look how clean putting the Optical PIC Pedestal in the Front-Center Optical Bench Bay (Y = -48 mm, X = +10 mm) is:
#       * Zero collision with PCB components or rear heatsink!
#       * Direct short 20-pin flex/ribbon from PCB front edge J5 (at PCB front Y = -16 mm) straight to the PIC interposer!
#       * Direct short TEC & NTC leads from J6/J7 right beside it!
#       * Direct unobstructed view straight down through the top Borosilicate Glass Optical Window!
#       * Direct gentle R>=25mm PM-1550 fiber curve from West edge of PIC die to Left-Bay CW Comb Laser AND Front FC/APC Patch Panel!
#       * Copper heatpipes run cleanly underneath/alongside from the PIC TEC hot plate straight back to the Rear Finned Heatsink & Dual 60 mm Fans!
PCB_CENTER_X = 34.0     # PCB X span: -46.0 .. +114.0 mm
PCB_CENTER_Y = 39.0     # PCB Y span: -16.0 .. +94.0 mm (KiCad Y=0 at +94.0, KiCad Y=110 at -16.0)

# M3 mounting holes in KiCad coordinates -> world (X, Y)
# KiCad (kx, ky) -> World X = (PCB_CENTER_X - PCB_W/2) + kx, World Y = (PCB_CENTER_Y + PCB_D/2) - ky
PCB_HOLES_KICAD = [(8.0, 8.0), (152.0, 8.0), (8.0, 102.0), (152.0, 102.0)]
PCB_HOLES_WORLD = [
    (PCB_CENTER_X - PCB_W / 2.0 + kx, PCB_CENTER_Y + PCB_D / 2.0 - ky)
    for kx, ky in PCB_HOLES_KICAD
]

# =============================================================================
# 3. HERO PHOTONIC CORE STAGE (OFHC Copper Pedestal + 40x40 TEC + 2.5D Interposer + 16x16 SiPh PIC)
# =============================================================================
PIC_X = 12.0            # Slightly right of center so left bay holds CW Comb Laser
PIC_Y = -48.0           # Front-center hero optical bay, directly beneath top viewing window

COLDPLATE_W = 46.0      # Aluminum TEC hot-side base coldplate on chassis floor
COLDPLATE_D = 46.0
COLDPLATE_H = 10.0      # Z: 11.0 .. 21.0 mm (receives 2x Ø6mm copper heatpipes going to rear fin stack)

TEC_W = 40.0            # 40x40x3.8 mm Peltier TEC module (CP60440)
TEC_D = 40.0
TEC_H = 3.8             # Z: 21.0 .. 24.8 mm

PEDESTAL_W = 42.0       # CNC OFHC Copper thermal pedestal
PEDESTAL_D = 42.0
PEDESTAL_H = 16.0       # Z: 24.8 .. 40.8 mm (elevates PIC right into the optical showcase plane!)

INTERPOSER_W = 36.0     # 2.5D Photonic Interposer Substrate (matte black + ENIG pads)
INTERPOSER_D = 36.0
INTERPOSER_H = 1.6      # Z: 40.8 .. 42.4 mm

PIC_DIE_W = 16.0        # 220 nm SOI Silicon Photonics PIC Die
PIC_DIE_D = 16.0
PIC_DIE_H = 1.0         # Z: 42.4 .. 43.4 mm (725 um die + C4 bump standoff)

FAU_W = 6.5             # 16-ch Quartz V-Groove Fiber Array Unit bonded to West (-X) edge of PIC die
FAU_D = 10.0
FAU_H = 2.6

Z_COLDPLATE_BOT = Z_FLOOR_TOP                          # 11.0
Z_TEC_BOT = Z_COLDPLATE_BOT + COLDPLATE_H              # 21.0
Z_PEDESTAL_BOT = Z_TEC_BOT + TEC_H                     # 24.8
Z_INTERPOSER_BOT = Z_PEDESTAL_BOT + PEDESTAL_H         # 40.8
Z_PIC_BOT = Z_INTERPOSER_BOT + INTERPOSER_H            # 42.4
Z_PIC_TOP = Z_PIC_BOT + PIC_DIE_H                      # 43.4

# =============================================================================
# 4. EXTERNAL 8-LAMBDA CW COMB LASER MODULE (Left Bay)
# =============================================================================
LASER_W = 54.0          # X dimension (fits inside X: -112..-58 mm, clear of PCB at -46 mm!)
LASER_D = 76.0          # Y dimension (Y: -40 .. +36 mm)
LASER_H = 28.0          # Z: 11.0 .. 39.0 mm (bolted directly to CNC aluminum floor for heat sinking)
LASER_X = -83.0         # X span: -110.0 .. -56.0 mm (6 mm clear of left wall, 10 mm clear of PCB!)
LASER_Y = 6.0           # Y span: -32.0 .. +44.0 mm

# =============================================================================
# 5. FIBER MANAGEMENT SPOOL (Front-Right Optical Bay)
# =============================================================================
SPOOL_X = 78.0          # Right of PIC core (PIC right edge is +33 mm -> 45 mm clear!)
SPOOL_Y = -54.0         # Front-right bay (Y: -80 .. -28 mm, 12 mm clear of PCB front edge at -16 mm!)
SPOOL_R_OUTER = 27.0    # >= 25 mm minimum bend radius for PM-1550 fiber!
SPOOL_R_CORE = 23.0
SPOOL_H = 16.0          # Z: 11.0 .. 27.0 mm

# =============================================================================
# 6. THERMAL EXHAUST STACK (Rear Upper Bay Above PCB Rear / Left-Rear)
# =============================================================================
# Place dual 60 mm fans mounted flush on Rear Panel (+Y) in the Rear-Left/Center-Rear thermal duct
# wait: PCB rear edge is at Y = +94 mm and max PCB component height is ~14 mm (Z <= 34 mm).
# If the Finned Aluminum Heatsink spans Z = 36.0 .. 62.0 mm (26 mm tall, well above PCB components!)
# across X = -108 .. +52 mm (160 mm wide) and Y = +64 .. +92 mm (28 mm deep), then:
#   - Zero interference with ANY component on the PCB below (which sits at Z = 19.6 .. 33 mm)!
#   - Zero interference with the CW Comb Laser (Y max = +44 mm -> 20 mm air gap)!
#   - Dual 60x60x15 mm (or 50x50x15 mm so they fit neatly inside Z = 12..62 mm!) rear exhaust fans!
#   WAIT A SECOND! Check fan height inside the 60 mm tub (Z: 11..66 mm -> 55 mm internal vertical clearance):
#   A 60 mm fan won't fit vertically inside a 55 mm inner height!
#   WHAT A GREAT DIMENSIONAL CHECK!!
#   Either:
#     Option A: Use dual 50x50x15 mm low-noise axial exhaust fans (50 mm fits cleanly inside Z = 13..63 mm!), OR
#     Option B: Increase TUB_H to 68 mm (Z_BASE=6 .. Z_TUB_TOP=74 -> 63 mm inner height) so dual 60x60x15 mm Noctua NF-A6x15 fans fit with 1.5 mm clearance top & bottom!
#   Wait: let's check Option B vs Option A!
#   If we keep our documented Noctua NF-A6x15 (60x60x15 mm) fans, how tall is the workstation?
#   - FOOT_HEIGHT = 6.0, FLOOR_T = 5.0 -> Z_FLOOR_TOP = 11.0 mm
#   - With 60 mm fans mounted at rear-left/center (say X = -76 mm and X = -10 mm, Y = +80..+95 mm):
#     Wait: at X = -76 mm, PCB doesn't even exist (PCB starts at X = -46 mm)!
#     And if TUB_H = 66.0 mm (Z_TUB_TOP = 72.0 mm, LID_H = 10.0 mm -> TOTAL_H = 82.0 mm), internal height = 61.0 mm!
#     Even better: if TUB_H = 68.0 mm, LID_H = 10.0 mm -> TOTAL_H = 84.0 mm (still ultra-sleek!), internal height = 63.0 mm -> 60 mm fans fit with 1.5 mm clearance above & below!
#   WAIT: let's check the fan X positions vs the PCB rear connectors (J1 24V at KiCad X=24 -> World X=-22, J2 USB-C at KiCad X=76 -> World X=+30)!
#   Let's check World X of PCB connectors:
#     PCB left edge = PCB_CENTER_X - 80 = -46.0 mm.
#     PCB right edge = +114.0 mm.
#     If PCB shifts slightly RIGHT? No, +114 is already 2 mm from right inner wall (+116).
#     Wait: if J1 (24V) is at KiCad X=138 (World X=+92) and J2 (USB-C) is at KiCad X=110 (World X=+64),
#     then the entire REAR-LEFT half (World X = -114 .. +20 mm, 134 mm wide!) is 100% dedicated to the
#     Dual 60x60x15 mm Rear Exhaust Fans + Rear Finned Heatsink, while the REAR-RIGHT half (World X = +45 .. +114 mm)
#     holds the Rear I/O Panel (USB-C, 24V DC, 10 MHz SMA, Trigger SMA, Interlock Key Switch)!
#   AND look at the height: at X = -114..+20 mm, the PCB only reaches X = -46 mm, AND if the heatsink + fans
#   sit in the Rear Thermal Bay (Y = +66..+96 mm) with PCB depth = 110 mm shifted forward slightly?
#   Wait: check Y budget!
#     Inner Y span: -96 .. +96 mm (192 mm total).
#     If Rear Fans (15 mm) + Finned Heatsink (26 mm) occupy Rear-Left (X = -110..+20 mm, Y = +54..+95 mm),
#     and PCB (160x110 mm) occupies X = -46..+114 mm: where does it overlap X = -46..+20?
#     ONLY in Z! PCB sits at Z = 18..19.6 mm (components Z <= 33 mm), while the Finned Heatsink sits cleanly
#     at Z = 36..68 mm (above PCB components!) and the 2x 50x50x15 mm OR 60x60x15 mm fans sit behind the PCB's
#     rear edge (wait: if PCB Y span is -42..+68 mm, then Y = +68..+96 mm is 28 mm deep across the ENTIRE rear wall —
#     or better yet, PCB Y = -18..+92 mm on the right, and dual 50 mm / 60 mm fans sit at rear-left X = -112..-50 mm
#     and rear-upper Z = 36..68 mm!).
#   Hold on — let's make ZERO overlap in X-Y-Z with crystal-clear mechanical elegance!
#   Check the exact layout of a 260 x 210 x 84 mm (or 240 x 200 x 84 mm) chassis:
#   Wait: if we place:
#     - Rear Exhaust Fans (2x 50x50x15 mm, or 2x 60x60x15 mm side-by-side at Y = +80..+95 mm, Z = 12..72 mm)
#       spanning X = -108 .. +20 mm (two 60 mm fans with 8 mm gap: Fan 1 at X = -78, Fan 2 at X = -10)!
#     - Rear Finned Heatsink right in front of the fans: X = -108 .. +20 mm, Y = +52 .. +78 mm (26 mm deep), Z = 36 .. 70 mm!
#     - Wait: at X = -46..+20, Y = +80..+95, Fan 2 (Z = 12..72) would collide with PCB (Y up to +94)!
#     - SO move PCB Y to Y = -24 .. +86 mm? Still overlaps Y = +80..+86!
#     - INSTEAD: rotate PCB or size Rear Bay cleanly:
#       Look at Y = -96 .. +96 (192 mm inner depth):
#       - Front Optical Hero Bay (PIC + Laser + Spool): Y = -92 .. -16 mm (76 mm deep!)
#       - Wait: PCB is 160 mm wide (X) x 110 mm deep (Y)!
#         If PCB sits at Y = -32 .. +78 mm (110 mm deep!), wait:
#         Then behind PCB is Y = +78 .. +96 mm (18 mm deep — fits 15 mm thick 60 mm fans with 3 mm clearance!!).
#         AND above the rear half of PCB (Z = 36 .. 70 mm) sits the Finned Aluminum Heatsink (Y = +48 .. +76 mm)!
#         Wait: what about the PIC Hero Stage if PCB is at Y = -32 .. +78 mm?
#         Then Front Bay is Y = -96 .. -32 mm (64 mm deep!).
#         CHECK IF PIC INTERPOSER (36x36 mm) + COLDPLATE (46x46 mm) FITS IN 64 mm DEPTH (Y = -96 .. -32 mm)!!
#         Center of Front Bay: Y = -64 mm!
#         Coldplate (46 mm deep): Y = -87 .. -41 mm -> 9 mm clear of front wall (-96) AND 9 mm clear of PCB (-32)!!
#         Interposer (36 mm deep): Y = -82 .. -46 mm -> COMPLETELY IN THE CLEAR!!
#         Fiber Spool (R=26 mm, dia=52 mm) at X = +80, Y = -64 mm: Y = -90 .. -38 mm -> 6 mm clear front AND rear!!
#         CW Comb Laser (54x76 mm) at Left Bay X = -83 mm (clear of PCB at X = -46 mm by 10 mm!): Y = -56 .. +20 mm -> COMPLETELY IN THE CLEAR!!
#         AND Rear 60x60x15 mm Dual Exhaust Fans at Y = +80 .. +95 mm (15 mm thick, behind PCB rear edge Y = +78 mm by 2 mm!!):
#         Fan 1 at X = -78, Fan 2 at X = -10, Z = 12 .. 72 mm -> ZERO COLLISION WITH PCB, ZERO COLLISION WITH LASER, ZERO COLLISION WITH ANYTHING!!
#         AND Rear Finned Aluminum Heatsink directly in front of the two fans at X = -108 .. +22 mm, Y = +48 .. +76 mm, Z = 36 .. 70 mm ->
#         sits cleanly ABOVE the PCB (Z_PCB_TOP = 19.6 mm, max component height ~12 mm -> Z <= 31.6 mm -> 4.4 mm air gap above PCB!)
#         AND Rear I/O Connectors on Rear Right (X = +42 .. +108 mm, Y = +78 .. +96 mm): PCB extends straight to rear I/O via short rear panel cutouts / board-edge extension or right-side rear I/O bay (X = +42 .. +108 mm is completely free of fans)!

# Let's lock in those EXACT zero-interference coordinates right now!
TUB_H = 68.0            # Z: 6.0 .. 74.0 mm (63.0 mm internal vertical height -> fits 60x60x15 mm fans cleanly!)
LID_H = 10.0            # Z: 74.0 .. 84.0 mm (sleek CNC top bezel with recessed AR glass window)
TOTAL_H = FOOT_HEIGHT + TUB_H + LID_H  # 84.0 mm
Z_TUB_TOP = Z_BASE + TUB_H             # 74.0 mm
Z_TOP = Z_TUB_TOP + LID_H              # 84.0 mm

# Updated exact zero-interference module centers:
PCB_CENTER_X = 34.0     # X: -46.0 .. +114.0 mm (width 160.0 mm)
PCB_CENTER_Y = 23.0     # Y: -32.0 .. +78.0 mm (depth 110.0 mm; 2 mm clear of rear fans at Y=+80!)
PCB_HOLES_WORLD = [
    (PCB_CENTER_X - PCB_W / 2.0 + kx, PCB_CENTER_Y + PCB_D / 2.0 - ky)
    for kx, ky in PCB_HOLES_KICAD
]

PIC_X = 10.0            # Hero Optical PIC Stage: Front-Center bay (X: -13 .. +33 mm)
PIC_Y = -63.0           # Y: -86 .. -40 mm (10 mm clear of front wall, 8 mm clear of PCB!)

LASER_X = -83.0         # Left Bay CW Comb Laser (X: -110 .. -56 mm, 10 mm clear of PCB!)
LASER_Y = -18.0         # Y: -56 .. +20 mm (28 mm clear of rear heatsink at Y=+48!)

SPOOL_X = 80.0          # Front-Right Fiber Management Spool (X: +54 .. +106 mm)
SPOOL_Y = -63.0         # Y: -89 .. -37 mm (7 mm clear of front wall, 5 mm clear of PCB!)
SPOOL_R_OUTER = 26.0
SPOOL_R_CORE = 22.0

# Rear Dual 60x60x15 mm Axial Fans + Elevated Finned Aluminum Heatsink
FAN_SIZE = 60.0
FAN_DEPTH = 15.0
FAN_Y_CENTER = 87.5     # Y: +80.0 .. +95.0 mm (1 mm inside rear wall at +96, 2 mm behind PCB at +78!)
FAN_Z_CENTER = 42.5     # Z: 12.5 .. 72.5 mm (1.5 mm above floor at 11.0, 1.5 mm below lid at 74.0!)
FAN_XS = (-78.0, -10.0) # Fan 1: X=-108..-48, Fan 2: X=-40..+20 (8 mm divider bridge)

HEATSINK_X0 = -108.0
HEATSINK_X1 = 22.0      # 130 mm wide spanning both fans!
HEATSINK_Y0 = 48.0
HEATSINK_Y1 = 76.0      # 28 mm deep, 4 mm in front of fans!
HEATSINK_Z0 = 38.0      # 18.4 mm above PCB top (clears every PCB component with >5 mm air gap!)
HEATSINK_Z1 = 71.0      # 33 mm fin height (3 mm clear below lid!)

# =============================================================================
# 7. TOP OPTICAL INSPECTION WINDOW (Recessed Schott Borofloat 33 Glass)
# =============================================================================
WINDOW_X = -10.0        # Centered directly over PIC Hero Stage + CW Comb Laser + Fiber Routing!
WINDOW_Y = -28.0        # Covers Y: -86 .. +30 mm (full view of PIC die, FAU, laser, spool, front PCB!)
WINDOW_W = 196.0        # X: -108 .. +88 mm
WINDOW_D = 116.0        # Y: -86 .. +30 mm
WINDOW_T = 3.0          # 3.0 mm AR-coated borosilicate glass
WINDOW_AIR_GAP = 1.0    # Air gap between glass and anodized rabbet per build123d rendering rule
