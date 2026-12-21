"""Station 8: Articulated Carbon-Carbon Heat-Pipe Waste-Heat Rejection Radiator Wing.

Rejects ~25 MWth of low-grade closed-cycle Brayton waste heat to deep space.
Built in its stowed 0-degree position (angle = 0 deg, hinged at R = 1,750 mm,
Z = 1,310 mm, extending vertically upward to Z = 4,410 mm so all 3 wings tuck
inside Starship Block 3's 9 m aft skirt during launch and atmospheric reentry).

In the root assembly, 3 copies are placed at 0, 120, and 240 deg and connected
to the Aft Nozzle Structural Ring via coupled RevoluteJoints (0 deg stowed ->
88 deg deployed outward into deep space).
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec


def _make_radiator_frame():
    """Titanium structural hinge knuckle, rotary coolant swivel spine & perimeter frame."""
    rx = spec.RADIATOR_HINGE_R        # 1,750 mm
    rz = spec.RADIATOR_HINGE_Z        # 1,310 mm
    w = spec.RADIATOR_WIDTH           # 860 mm
    t = spec.RADIATOR_THICKNESS       # 46 mm
    z_frame_bot = rz + 74.0           # 1,384 mm (>24 mm rotational clearance past rounded clevis eye!)
    z_frame_top = rz + spec.RADIATOR_LENGTH  # 4,410 mm
    frame_h = z_frame_top - z_frame_bot
    bar_w = 48.0

    with bd.BuildPart() as bp:
        # Central hinge knuckle & rotary NaK coolant swivel hub (Y = +/-88 mm inside +/-93 clevis)
        with bd.Locations(bd.Pos(rx, 0, rz) * bd.Rot(90, 0, 0)):
            bd.Cylinder(36.0, 176.0)
        # Transition neck linking hinge knuckle cleanly up to lower frame beam
        with bd.Locations(bd.Pos(rx, 0, rz + 40.0)):
            bd.Box(t, 150.0, 74.0)

        # Hinge pivot pin running cleanly through knuckle (protrudes into clevis ears)
        with bd.Locations(bd.Pos(rx, 0, rz) * bd.Rot(90, 0, 0)):
            bd.Cylinder(21.0, 270.0)

        # Perimeter structural frame (left/right vertical rails + bottom/top/intermediate crossbars)
        for sy in (-w / 2.0 + bar_w / 2.0, w / 2.0 - bar_w / 2.0):
            with bd.Locations(bd.Pos(rx, sy, z_frame_bot)):
                bd.Box(t, bar_w, frame_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

        # Central NaK heat-transfer supply/return header spine pipe along vertical centerline
        with bd.Locations(bd.Pos(rx, 0, z_frame_bot)):
            bd.Cylinder(30.0, frame_h - 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

        # 5x horizontal structural crossbars dividing wing into 4 radiative heat-pipe bays
        for k in range(5):
            cz = z_frame_bot + k * (frame_h - bar_w) / 4.0 + bar_w / 2.0
            with bd.Locations(bd.Pos(rx, 0, cz)):
                bd.Box(t, w, bar_w)

    part = bp.part
    part.material = metals.titanium()
    part.color = spec.COLOR_TITANIUM
    part.label = "radiator_ti_frame"
    return part


def _make_radiator_panel_core():
    """High-emissivity Carbon-Carbon heat-pipe finned radiator panels (4 segmented bays)."""
    rx = spec.RADIATOR_HINGE_R
    rz = spec.RADIATOR_HINGE_Z
    w = spec.RADIATOR_WIDTH
    z_frame_bot = rz + 74.0
    z_frame_top = rz + spec.RADIATOR_LENGTH
    frame_h = z_frame_top - z_frame_bot
    bar_w = 48.0
    bay_span = (frame_h - bar_w) / 4.0
    panel_w_half = (w / 2.0) - bar_w - 3.0       # 379 mm each side of centerline
    spine_clear = 32.0                            # 2 mm clear of R = 30 mm central header pipe

    with bd.BuildPart() as bp:
        for bay in range(4):
            bz_bot = z_frame_bot + bay * bay_span + bar_w + 2.0
            bz_top = z_frame_bot + (bay + 1) * bay_span - 2.0
            bh = bz_top - bz_bot
            bz_mid = (bz_bot + bz_top) / 2.0

            # Left and Right Carbon-Carbon radiating plates on either side of central coolant pipe
            side_w = panel_w_half - spine_clear
            for sign in (-1.0, 1.0):
                cy = sign * (spine_clear + side_w / 2.0)
                with bd.Locations(bd.Pos(rx, cy, bz_mid)):
                    bd.Box(16.0, side_w, bh)

                # 4x parallel horizontal NaK heat-pipe tubes embossed across each bay plate
                for pipe_i in range(4):
                    pz = bz_bot + (pipe_i + 0.5) * bh / 4.0
                    with bd.Locations(bd.Pos(rx, cy, pz) * bd.Rot(90, 0, 0)):
                        bd.Cylinder(14.0, side_w - 4.0)

    part = bp.part
    part.material = plastics.cfrp()
    part.color = spec.COLOR_CARBON_CARBON
    part.label = "radiator_cc_heatpipes"
    return part


@model
def radiator_wing():
    """Single articulated Carbon-Carbon Heat-Pipe Radiator Wing (built at 0 deg stowed)."""
    frame = _make_radiator_frame()
    core = _make_radiator_panel_core()

    assy = bd.Compound(children=[frame, core], label="radiator_wing")
    bb = assy.bounding_box()
    assert abs(bb.max.Z - (spec.RADIATOR_HINGE_Z + spec.RADIATOR_LENGTH)) < 1e-3, bb
    return assy


if __name__ == "__main__":
    radiator_wing()
