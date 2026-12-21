"""Root assembly for a latest-generation flagship 6.3-inch smartphone
(inspired by iPhone 17/18 Pro industrial design).

Architecture:
- Heat-forged anodized aluminum unibody enclosure with sculpted full-width camera plateau
- Six contour-matched flush perimeter RF antenna dielectric bands
- Front Ceramic Shield 2 cover glass + 6.3" OLED panel + compact Dynamic Island TrueDepth optics
- Flush frosted Ceramic Shield rear glass inset over MagSafe / Qi2 wireless charging window
- Pro Fusion triple 48MP rear camera array (Ultra-Wide, Main Variable-Aperture, Tetraprism Telephoto),
  Adaptive True Tone flash, rear noise-cancelling mic, and LiDAR scanner
- Machined Action, Volume, Side/Power buttons, flush sapphire Camera Control slider, USB-C port,
  pentalobe security fasteners, and acoustic mesh grilles
- Internal vapor chamber, stacked logic board, steel-cased L-shaped battery, MagSafe array,
  Taptic Engine, and bottom loudspeaker enclosure
"""

import build123d as bd
from cad import model
from cad.build123d import animation

import spec
from back_glass import rear_glass_inset
from cameras import camera_system
from chassis import antenna_bands, unibody_chassis
from controls import controls_and_io
from display import front_display
from internals import internal_stack


@model
def smartphone():
    """Complete assembled latest-generation flagship smartphone."""
    chassis = unibody_chassis().shape
    antennas = antenna_bands().shape
    display = front_display().shape
    back = rear_glass_inset().shape
    cameras = camera_system().shape
    io_ctrl = controls_and_io().shape
    internals = internal_stack().shape

    assy = bd.Compound(
        children=[
            chassis,
            antennas,
            display,
            back,
            cameras,
            io_ctrl,
            internals,
        ],
        label="smartphone",
    )

    # Verify exact overall dimensional envelope against spec
    bb = assy.bounding_box()
    expected_w = spec.WIDTH + 2.0 * spec.BTN_PROTRUSION      # 73.20 mm incl. buttons
    expected_d = spec.HALF_T + spec.LENS_RING_Y_TOP          # 13.64 mm incl. camera rings
    assert abs(bb.size.X - expected_w) < 0.05, f"Envelope X mismatch: {bb.size.X} vs {expected_w}"
    assert abs(bb.size.Y - expected_d) < 0.05, f"Envelope Y mismatch: {bb.size.Y} vs {expected_d}"
    assert abs(bb.size.Z - spec.HEIGHT) < 0.05, f"Envelope Z mismatch: {bb.size.Z} vs {spec.HEIGHT}"

    # Layered explode-and-reassemble animation (baked into GLB exports)
    show = animation(assy, "explode_reveal", duration=4.0)
    show.translation("front_display", by=(0, -34, 0), start=0.3, end=1.8)
    show.translation("front_display", by=(0, 34, 0), start=2.3, end=3.8)
    show.translation("internal_stack", by=(0, -14, 0), start=0.4, end=1.8)
    show.translation("internal_stack", by=(0, 14, 0), start=2.3, end=3.7)
    show.translation("rear_glass_inset", by=(0, 26, 0), start=0.3, end=1.8)
    show.translation("rear_glass_inset", by=(0, -26, 0), start=2.3, end=3.8)
    show.translation("camera_system", by=(0, 18, 0), start=0.4, end=1.8)
    show.translation("camera_system", by=(0, -18, 0), start=2.3, end=3.7)

    return assy


if __name__ == "__main__":
    smartphone()
