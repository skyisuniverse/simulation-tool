"""SpaceX Starship Universal Static Fire Test Pad — Root Assemblies & Configurations.

A multi-article static fire test complex combining Starbase Pad 2's deep water-cooled flame trench
& showerhead deluge plate, Massey's roll-on Ship static fire adapter, and McGregor's vertical
single/multi-Raptor engine test bay with close-coupled run tanks.

Configurations (@model documents):
  - static_fire_pad: Full test complex in ready state (Main Universal Stand + Dedicated Vertical Raptor
                     Bay with active Raptor SL + Umbilical Tower + Cryo Farm + Deluge Farm + Site).
  - pad_super_heavy_test: Full pad actively configured for a 33-engine Super Heavy Booster static fire.
  - pad_starship_ship_test: Full pad fitted with the Modular Ship Adapter Ring for a 6-engine Starship
                            Upper Stage static fire (3 SL + 3 RVac inside blast shrouds, SQD mated).
  - main_stand_closeup: Focused engineering assembly of the Main Test Stand, Water-Cooled J-Deflector,
                        20 Articulated Hold-Down Clamps, and Modular Ship Adapter Ring.
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state, posed

from cryo_tank_farm import cryo_tank_farm
from deluge_system import deluge_system
from flame_deflector import flame_deflectors, main_flame_deflector
from foundation_trench import foundation_trench
from lib import dimensions as D
from raptor_test_stand import raptor_test_stand
from site_structures import site_structures
from test_articles import starship_ship_aft, super_heavy_booster_aft
from test_mount import main_test_stand, ship_adapter_ring
from umbilical_tower import umbilical_tower


def _assemble_base_pad(tower_pose=None, mount_pose=None):
    """Collect all 7 pad infrastructure subsystems into world coordinates."""
    foundation = foundation_trench().shape
    deflectors = flame_deflectors().shape

    if mount_pose is not None:
        mount = posed(main_test_stand(), mount_pose)
    else:
        mount = main_test_stand().shape

    if tower_pose is not None:
        tower = posed(umbilical_tower(), tower_pose)
    else:
        tower = umbilical_tower().shape

    raptor_bay = bd.Pos(D.RAPTOR_BAY_X, D.RAPTOR_BAY_Y, 0.0) * raptor_test_stand().shape
    raptor_bay.label = "raptor_test_bay"

    cryo = cryo_tank_farm().shape
    deluge = deluge_system().shape
    site = site_structures().shape

    return [foundation, deflectors, mount, tower, raptor_bay, cryo, deluge, site]


@model
def static_fire_pad():
    """Complete Starship Universal Static Fire Test Pad Complex (full pad kinematics)."""
    parts = _assemble_base_pad()
    pad = bd.Compound(children=parts, label="static_fire_pad")

    mechanism_state(
        pad,
        "standby_open",
        hold_down_clamps=D.CLAMP_RETRACT_ANGLE,
        bqd_swing=D.BQD_RETRACT_ANGLE,
        sqd_swing=D.SQD_RETRACT_ANGLE,
        raptor_hoist=-1000.0,
    )
    mechanism_state(
        pad,
        "booster_fire_ready",
        hold_down_clamps=0.0,
        bqd_swing=0.0,
        sqd_swing=D.SQD_RETRACT_ANGLE,
        raptor_hoist=3600.0,
    )
    mechanism_state(
        pad,
        "ship_fire_ready",
        hold_down_clamps=0.0,
        bqd_swing=D.BQD_RETRACT_ANGLE,
        sqd_swing=0.0,
        raptor_hoist=3600.0,
    )
    configuration_sequence(
        pad,
        "pad_test_cycle",
        [
            (0.0, "standby_open"),
            (2.5, "booster_fire_ready"),
            (4.5, "booster_fire_ready"),
            (7.0, "ship_fire_ready"),
            (9.0, "standby_open"),
        ],
    )
    return pad


@model
def pad_super_heavy_test():
    """Universal Static Fire Pad configured with a 33-engine Super Heavy Booster locked for static fire."""
    parts = _assemble_base_pad()
    booster = super_heavy_booster_aft().shape
    parts.append(booster)
    pad = bd.Compound(children=parts, label="pad_super_heavy_test")

    mechanism_state(
        pad,
        "firing_locked",
        hold_down_clamps=0.0,
        bqd_swing=0.0,
        sqd_swing=D.SQD_RETRACT_ANGLE,
    )
    mechanism_state(
        pad,
        "post_test_release",
        hold_down_clamps=D.CLAMP_RETRACT_ANGLE,
        bqd_swing=D.BQD_RETRACT_ANGLE,
        sqd_swing=D.SQD_RETRACT_ANGLE,
    )
    return pad


@model
def pad_starship_ship_test():
    """Universal Static Fire Pad configured with Modular Ship Adapter & 6-engine Starship Upper Stage."""
    parts = _assemble_base_pad(tower_pose="ship_mated")
    adapter = ship_adapter_ring().shape
    ship = starship_ship_aft().shape
    parts.extend([adapter, ship])
    pad = bd.Compound(children=parts, label="pad_starship_ship_test")

    mechanism_state(
        pad,
        "ship_firing_locked",
        hold_down_clamps=0.0,
        bqd_swing=D.BQD_RETRACT_ANGLE,
        sqd_swing=0.0,
    )
    mechanism_state(
        pad,
        "ship_qd_retracted",
        hold_down_clamps=0.0,
        bqd_swing=D.BQD_RETRACT_ANGLE,
        sqd_swing=D.SQD_RETRACT_ANGLE,
    )
    return pad


@model
def main_stand_closeup():
    """Focused close-up assembly of the Main Test Stand, Water-Cooled J-Deflector, and Ship Adapter."""
    mount = main_test_stand().shape
    deflector = main_flame_deflector().shape
    adapter = ship_adapter_ring().shape
    return bd.Compound(
        children=[deflector, mount, adapter],
        label="main_stand_closeup",
    )


if __name__ == "__main__":
    static_fire_pad()
    pad_super_heavy_test()
    pad_starship_ship_test()
    main_stand_closeup()
