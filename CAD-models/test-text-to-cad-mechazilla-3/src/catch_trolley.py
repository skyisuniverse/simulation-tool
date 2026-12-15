"""Translating Catch & Lift Trolleys (Port & Starboard) riding atop each V2 Chopstick Arm.

Each trolley translates horizontally along its chopstick's twin top stainless rails to
horizontally align a caught Super Heavy booster or Starship over the Pad B OLM center.
Features:
- 4 rail-clasping guide bogie trucks with 15-25 mm running clearance over the chopstick rails
- Heavy welded box-frame carriage bridge saddle
- Twin vertical hydraulic shock-absorber / load-cell damper struts
- Cushioned top catch-pin receiving saddle deck overhanging slightly inboard
- Inboard hydraulic stabilizer / alignment push-off ram & capture cheek.

Built in arm-local coordinates centered at X = 0 (placed at TROLLEY_X0_LOCAL in the assembly),
with Z = TROLLEY_RAIL_Z_LOCAL = 1350 mm as the rail top datum.
"""

import build123d as bd
from cad import model

import spec as S


def _build_trolley(side_sign, label_prefix):
    """Build one translating catch trolley. side_sign = +1 for Port (+Y), -1 for Starboard (-Y)."""
    parts = []
    y_out = 0.0
    y_in = -side_sign * S.ARM_INBOARD_SPAN_Y  # -1400 for Port, +1400 for Starboard
    y_mid = 0.5 * (y_out + y_in)

    z_rail_top = S.TROLLEY_RAIL_Z_LOCAL  # 1350 mm
    z_clear = 15.0                       # Running clearance above rail top -> bottom of deck at 1365 mm
    z_deck_bot = z_rail_top + z_clear    # 1365 mm
    deck_h = 460.0
    z_deck_top = z_deck_bot + deck_h     # 1825 mm

    t_len = S.TROLLEY_LENGTH             # 4400 mm

    # --- 1. Main Welded Carriage Saddle Deck straddling both linear rails ---
    deck_w = S.ARM_INBOARD_SPAN_Y + 620.0  # 2020 mm
    saddle = bd.Pos(0.0, y_mid, z_deck_bot) * bd.Box(
        t_len, deck_w, deck_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(saddle, f"{label_prefix}_saddle_frame", S.mat_dark_steel))

    # --- 2. Four Rail-Guide Skate Cheeks (flanking each 270 mm wide rail head with 25 mm clearance) ---
    # Rail head spans Y_rail +- 135 mm, Z in [1170, 1350].
    # Cheeks hang down from z_deck_bot (1365) to Z = 1140, placed at Y_rail +- (160 + 70) = +-230 mm (width 140 mm)
    for y_r, rname in ((y_out, "outboard"), (y_in, "inboard")):
        for sx, xname in ((-1.0, "rear"), (1.0, "front")):
            bx = sx * (t_len / 2.0 - 700.0)
            for dy_sign, cname in ((-1.0, "a"), (1.0, "b")):
                cheek = bd.Pos(bx, y_r + dy_sign * 230.0, 1140.0) * bd.Box(
                    960.0, 140.0, z_deck_bot - 1140.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
                parts.append(S.apply_look(cheek, f"{label_prefix}_skate_{rname}_{xname}_{cname}", S.mat_gunmetal_steel))

                # Visible roller wheel axle boss sitting cleanly flush outside each skate cheek (Y=300..350)
                wheel = (
                    bd.Pos(bx, y_r + dy_sign * 326.0, 1255.0)
                    * bd.Rot(90.0, 0.0, 0.0)
                    * bd.Cylinder(95.0, 50.0)
                )
                parts.append(S.apply_look(wheel, f"{label_prefix}_roller_{rname}_{xname}_{cname}", S.mat_bronze))

    # --- 3. Twin Vertical Hydraulic Shock-Absorber & Load-Cell Catch Columns ---
    # Absorb the impact energy when Super Heavy / Starship catch pins drop onto the chopsticks!
    damper_h = 680.0
    z_pad_bot = z_deck_top + damper_h  # 2505 mm

    for sx, xname in ((-1.0, "rear"), (1.0, "front")):
        dx = sx * 1250.0
        for y_d, yname in ((y_out, "outboard"), (y_in, "inboard")):
            # Lower hydraulic damper cylinder barrel
            barrel = bd.Pos(dx, y_d, z_deck_top) * bd.Cylinder(
                220.0, 380.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(barrel, f"{label_prefix}_damper_barrel_{xname}_{yname}", S.mat_gunmetal_steel))

            # Upper polished stainless hydraulic shock piston rod
            rod = bd.Pos(dx, y_d, z_deck_top + 380.0) * bd.Cylinder(
                145.0, damper_h - 380.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(rod, f"{label_prefix}_damper_piston_{xname}_{yname}", S.mat_machined_steel))

    # --- 4. Top Cushioned Catch-Pin Receiving Deck (silver/white catch track rail seen in Image 2!) ---
    # Heavy welded shock-mounted lifting beam spanning above the 4 dampers, overhanging slightly inboard
    catch_beam_w = S.ARM_INBOARD_SPAN_Y + 520.0
    catch_y_c = y_mid - side_sign * 60.0
    catch_beam = bd.Pos(0.0, catch_y_c, z_pad_bot) * bd.Box(
        t_len - 200.0, catch_beam_w, 340.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(catch_beam, f"{label_prefix}_catch_beam", S.mat_machined_steel))

    # High-friction dark elastomeric catch-pin contact pad strip on top surface
    pad_top = bd.Pos(0.0, y_in - side_sign * 20.0, z_pad_bot + 340.0) * bd.Box(
        t_len - 500.0, 760.0, 110.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(pad_top, f"{label_prefix}_catch_pin_pad", S.mat_rubber))

    # --- 5. Inboard Stabilizer / Alignment Push-Off Ram Housing (holds rocket steady against wind) ---
    # Mounted on top of the catch beam outboard half, aiming an alignment actuator pad toward the rocket
    stab_housing = bd.Pos(0.0, y_out - side_sign * 120.0, z_pad_bot + 340.0) * bd.Box(
        1300.0, 620.0, 580.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(stab_housing, f"{label_prefix}_stabilizer_housing", S.mat_safety_accent))

    # Hydraulic alignment ram rod pointing inboard toward the rocket skin (cleanly above elastomeric pad!)
    ram_len = 520.0
    ram_y = y_out - side_sign * (430.0 + ram_len / 2.0)
    ram_z = z_pad_bot + 660.0
    ram_rod = (
        bd.Pos(0.0, ram_y, ram_z)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(115.0, ram_len)
    )
    parts.append(S.apply_look(ram_rod, f"{label_prefix}_stabilizer_ram", S.mat_machined_steel))

    # Flat alignment pusher shoe at tip of ram (Z_bot = z_pad_bot + 480 > 450 pad top -> 30 mm clear!)
    shoe_y = y_out - side_sign * (430.0 + ram_len + 60.0)
    shoe = bd.Pos(0.0, shoe_y, ram_z) * bd.Box(860.0, 120.0, 360.0)
    parts.append(S.apply_look(shoe, f"{label_prefix}_stabilizer_shoe", S.mat_rubber))

    return bd.Compound(children=parts, label=label_prefix)


@model
def catch_trolley_port():
    """Port (+Y) translating catch & lift trolley."""
    return _build_trolley(+1.0, "catch_trolley_port")


@model
def catch_trolley_starboard():
    """Starboard (-Y) translating catch & lift trolley."""
    return _build_trolley(-1.0, "catch_trolley_starboard")


if __name__ == "__main__":
    catch_trolley_port()
    catch_trolley_starboard()
