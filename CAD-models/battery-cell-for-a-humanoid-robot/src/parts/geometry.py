"""Shared parametric layout calculations and 2D/3D profile primitives.

Coordinate convention:
- Units: millimetres, +Z up.
- X: cell width (long horizontal axis, centered at 0).
- Y: cell thickness (module stacking/compression axis, centered at 0).
- Z = 0: bottom flat thermal-interface face of the aluminum can.
"""

from __future__ import annotations

from dataclasses import dataclass

import build123d as bd


@dataclass(frozen=True)
class CellSpec:
    """Resolved dimensions for the HBC-40P humanoid robot prismatic cell."""

    # Primary user-tunable parameters
    width: float = 120.0            # Outer can X width (mm)
    thickness: float = 22.0         # Outer can Y thickness (mm)
    can_height: float = 86.0        # Can + welded lid top Z height (mm)
    can_wall: float = 0.80          # Deep-drawn Al 3003 side wall thickness (mm)
    terminal_pitch: float = 77.0    # Center-to-center distance between + and - terminals (mm)

    # Secondary engineering constants
    can_floor: float = 1.20         # Bottom thermal-spreader floor thickness (mm)
    can_corner_r: float = 4.0       # Outer vertical corner fillet radius (mm)
    can_bottom_r: float = 2.0       # Outer bottom perimeter fillet radius (mm)
    lid_thickness: float = 1.80     # Laser-welded top cover thickness (mm)
    lid_recess_depth: float = 0.50  # Anti-rotation insulator pocket depth in lid (mm)
    weld_bevel: float = 0.25        # Top perimeter laser-weld groove chamfer (mm)

    # Outer dielectric PET film sleeve
    pet_thickness: float = 0.25     # Blue high-dielectric PET insulation film (mm)
    pet_z_bottom: float = 2.20      # Starts above bottom fillet to expose bare Al thermal pad
    pet_z_top_margin: float = 0.60  # Stops below top laser-weld rim

    # Top protective dielectric shroud (CCS interface)
    shroud_thickness: float = 0.80
    shroud_vent_lip_h: float = 0.60
    shroud_vent_lip_w: float = 1.00
    ccs_pin_d: float = 2.40
    ccs_pin_h: float = 1.40

    # High-current terminals (+Al 1060 / -Cu C11000)
    term_pad_x: float = 22.0
    term_pad_y: float = 12.4
    term_pad_r: float = 2.0
    term_pad_h: float = 5.0         # Busbar block height above insulator flange
    term_shaft_d: float = 9.0
    term_rivet_d: float = 12.0
    term_rivet_h: float = 0.70
    term_m4_bore_d: float = 3.30    # M4x0.7 tap minor diameter
    term_m4_depth: float = 5.50

    # PPS terminal insulator & FKM compression seal
    ins_flange_x: float = 25.4
    ins_flange_y: float = 15.4
    ins_flange_r: float = 2.6
    ins_flange_h: float = 1.50      # Z: 86.00 -> 87.50
    ins_skirt_h: float = 1.50       # Anti-short perimeter wall above flange (Z: 87.50 -> 89.00)
    ins_pocket_clr: float = 0.10    # Radial clearance around terminal block
    ins_foot_clr: float = 0.10      # Radial clearance in lid anti-rotation pocket
    ins_bore_d: float = 12.6        # Lid through-bore diameter for grommet/seal
    seal_h: float = 0.60            # FKM Viton lower compression seal height
    pol_tab_ext: float = 4.0        # Polarity tab extension outward from flange
    pol_tab_y: float = 6.4

    # Safety burst vent (central)
    vent_open_x: float = 24.0
    vent_open_y: float = 10.0
    vent_flange_x: float = 26.4
    vent_flange_y: float = 12.4
    vent_step_depth: float = 0.60
    vent_plate_t: float = 0.50
    vent_diaphragm_t: float = 0.24

    # Electrolyte fill port (-X) & stainless thermistor/datum collar (+X)
    port_x_offset: float = 19.5
    port_bore_d: float = 3.60
    port_cbore_d: float = 6.40
    port_cbore_depth: float = 0.60
    plug_head_d: float = 6.20
    plug_head_h: float = 0.55

    # Internal architecture
    baffle_thickness: float = 1.50  # PP top isolation baffle below lid
    collector_thickness: float = 1.20
    liner_thickness: float = 0.30   # Internal Mylar cup liner
    liner_wall_clr: float = 0.10    # Fit clearance inside aluminum can
    cushion_thickness: float = 0.50 # Bottom vibration/shock silicone cushion pad
    roll_gap_y: float = 0.30        # Electrolyte wicking gap between front & rear jelly rolls
    roll_liner_clr_y: float = 0.35  # Swelling & electrolyte margin inside liner (each Y side)
    roll_liner_clr_x: float = 2.20  # Separator overhang margin inside liner (each X side)
    tab_headspace: float = 5.40     # Vertical headspace between jelly-roll top and collector bottom

    # Derived coordinates & clearances
    @property
    def inner_w(self) -> float:
        return self.width - 2.0 * self.can_wall

    @property
    def inner_t(self) -> float:
        return self.thickness - 2.0 * self.can_wall

    @property
    def inner_r(self) -> float:
        return max(1.0, self.can_corner_r - self.can_wall)

    @property
    def z_lid_bot(self) -> float:
        return self.can_height - self.lid_thickness

    @property
    def z_lid_top(self) -> float:
        return self.can_height

    @property
    def z_baffle_bot(self) -> float:
        return self.z_lid_bot - self.baffle_thickness

    @property
    def z_collector_bot(self) -> float:
        return self.z_baffle_bot - self.collector_thickness

    @property
    def z_rivet_bot(self) -> float:
        return self.z_collector_bot - self.term_rivet_h

    @property
    def z_roll_top(self) -> float:
        return self.z_collector_bot - self.tab_headspace

    @property
    def z_liner_bot(self) -> float:
        return self.can_floor

    @property
    def z_cushion_bot(self) -> float:
        return self.z_liner_bot + self.liner_thickness

    @property
    def z_roll_bot(self) -> float:
        return self.z_cushion_bot + self.cushion_thickness

    @property
    def z_ins_flange_top(self) -> float:
        return self.z_lid_top + self.ins_flange_h

    @property
    def z_term_top(self) -> float:
        return self.z_ins_flange_top + self.term_pad_h

    @property
    def term_x(self) -> float:
        return self.terminal_pitch / 2.0

    @property
    def liner_outer_w(self) -> float:
        return self.inner_w - 2.0 * self.liner_wall_clr

    @property
    def liner_outer_t(self) -> float:
        return self.inner_t - 2.0 * self.liner_wall_clr

    @property
    def liner_inner_w(self) -> float:
        return self.liner_outer_w - 2.0 * self.liner_thickness

    @property
    def liner_inner_t(self) -> float:
        return self.liner_outer_t - 2.0 * self.liner_thickness

    @property
    def roll_t(self) -> float:
        """Thickness (Y) of each of the two parallel flat-wound jelly rolls."""
        return (self.liner_inner_t - 2.0 * self.roll_liner_clr_y - self.roll_gap_y) / 2.0

    @property
    def roll_w(self) -> float:
        """Width (X) of each jelly roll."""
        return self.liner_inner_w - 2.0 * self.roll_liner_clr_x

    @property
    def roll_h(self) -> float:
        """Active vertical height (Z) of each jelly roll."""
        return self.z_roll_top - self.z_roll_bot

    @property
    def roll_center_y(self) -> float:
        """Absolute Y offset of each jelly roll center."""
        return (self.roll_gap_y + self.roll_t) / 2.0

    def validate(self) -> None:
        """Ensure parametric constraints remain physically valid."""
        assert self.width >= 90.0, f"Cell width {self.width} too small for terminal/vent layout"
        assert self.thickness >= 18.0, f"Cell thickness {self.thickness} too small for terminals"
        assert self.can_height >= 60.0, f"Can height {self.can_height} too small"
        assert self.can_wall >= 0.4 and self.can_wall <= 2.0, f"Invalid can wall {self.can_wall}"
        assert self.roll_t >= 4.0, f"Jelly roll thickness {self.roll_t} too thin"
        assert self.roll_h >= 25.0, f"Jelly roll height {self.roll_h} too short"
        # Ensure terminal insulator clears fill/datum ports and outer lid edge
        port_edge = self.port_x_offset + self.port_cbore_d / 2.0
        ins_inboard = self.term_x - self.ins_flange_x / 2.0
        ins_outboard = self.term_x + self.ins_flange_x / 2.0 + self.pol_tab_ext
        assert ins_inboard - port_edge >= 2.0, (
            f"Terminal insulator too close to fill/datum port ({ins_inboard - port_edge:.2f} mm)"
        )
        assert (self.inner_w / 2.0) - ins_outboard >= 1.5, (
            f"Terminal polarity tab too close to can rim ({self.inner_w/2 - ins_outboard:.2f} mm)"
        )


def rounded_rect_prism(
    width: float,
    depth: float,
    height: float,
    radius: float,
    z_bottom: float = 0.0,
    x: float = 0.0,
    y: float = 0.0,
) -> bd.Solid:
    """Create a Z-extruded rounded rectangle solid centered at (x, y) from z_bottom."""
    r = min(radius, width / 2.0 - 0.01, depth / 2.0 - 0.01)
    sk = bd.RectangleRounded(width, depth, r)
    solid = bd.extrude(sk, amount=height, dir=(0, 0, 1))
    if x != 0.0 or y != 0.0 or z_bottom != 0.0:
        solid = bd.Pos(x, y, z_bottom) * solid
    return solid


def stadium_prism(
    length: float,
    width: float,
    height: float,
    z_bottom: float = 0.0,
    x: float = 0.0,
    y: float = 0.0,
) -> bd.Solid:
    """Create a Z-extruded stadium (obround/slot) solid oriented along X."""
    sk = bd.SlotOverall(length, width)
    solid = bd.extrude(sk, amount=height, dir=(0, 0, 1))
    if x != 0.0 or y != 0.0 or z_bottom != 0.0:
        solid = bd.Pos(x, y, z_bottom) * solid
    return solid


def cylinder_z(
    diameter: float,
    height: float,
    z_bottom: float = 0.0,
    x: float = 0.0,
    y: float = 0.0,
) -> bd.Solid:
    """Create a Z-aligned cylinder from z_bottom to z_bottom + height."""
    cyl = bd.Cylinder(
        radius=diameter / 2.0,
        height=height,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    if x != 0.0 or y != 0.0 or z_bottom != 0.0:
        cyl = bd.Pos(x, y, z_bottom) * cyl
    return cyl
