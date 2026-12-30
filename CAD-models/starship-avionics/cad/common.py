"""
Shared parametric dimensions, aerospace materials, and structural constants
for the Starship Avionics Mechanical Layout (3D CAD build123d models).

Units: millimetres (mm), +Z up.
Dimensions match the KiCad PCB layouts (FCU: 160x100 mm, PDU: 140x100 mm)
and the 9.0 m diameter Starship 304L stainless-steel hull.
"""

from __future__ import annotations

# Vehicle hull constants (Starship 9.0 m outer diameter)
HULL_OUTER_RADIUS = 4500.0
HULL_WALL_THICKNESS = 4.0
HULL_INNER_RADIUS = HULL_OUTER_RADIUS - HULL_WALL_THICKNESS

# FCU Conduction-Cooled 3U Chassis (houses 160x100 mm KiCad starship_fcu_voter PCB)
FCU_LENGTH = 190.0       # X (front-to-back)
FCU_WIDTH = 126.0        # Y (across width, incl. wedge-lock rails)
FCU_HEIGHT = 52.0        # Z (base plate + cavity + finned EMI lid)
FCU_WALL = 4.0
FCU_FLANGE_W = 14.0      # Side mounting flanges on +/-Y
FCU_FLANGE_T = 6.0

# PDU Smart 48V Enclosure (houses 140x100 mm KiCad starship_pdu_rio PCB)
PDU_LENGTH = 180.0
PDU_WIDTH = 130.0
PDU_HEIGHT = 62.0
PDU_FLANGE_W = 14.0
PDU_FLANGE_T = 6.0

# Core TTEthernet Switch Chassis
SW_LENGTH = 170.0
SW_WIDTH = 115.0
SW_HEIGHT = 46.0

# Optical IMU Bench + 3x FOG + 1x MEMS
IMU_BENCH_L = 240.0
IMU_BENCH_W = 220.0
IMU_BENCH_H = 18.0
FOG_SIZE = 74.0
FOG_HEIGHT = 56.0

# Segregated AFTS Vault (Hermetic Blast/EMI Enclosure)
AFTS_L = 210.0
AFTS_W = 150.0
AFTS_H = 95.0

# Starlink RF Modem / Beamformer Controller Box
STARLINK_BOX_L = 230.0
STARLINK_BOX_W = 165.0
STARLINK_BOX_H = 54.0

# Forward Avionics Bay Glycol/PCM Cold Plate
COLD_PLATE_X = 1180.0    # Horizontal span along rack width
COLD_PLATE_Y = 720.0     # Vertical/chordal span on rack face
COLD_PLATE_Z = 26.0      # Plate thickness (incl. embedded 5.5 kg paraffin PCM chambers)

# Wire-rope shock/vibration isolator clearance between hull mounting brackets and cold plate
ISOLATOR_HEIGHT = 52.0
