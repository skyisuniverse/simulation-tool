"""Side tactile buttons, capacitive sapphire Camera Control slider,
USB-C receptacle with gold contacts, pentalobe security screws, and acoustic meshes.
"""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import geom
import spec


def _side_button(label, side, z_center, height_z):
    """Build a machined anodized capsule side button with rounded outer tactile edge."""
    hw = spec.HALF_W
    if side == "left":
        x0 = -hw - spec.BTN_PROTRUSION
        x1 = -hw + spec.BTN_DEPTH_IN
        outer_idx = 0
    else:
        x0 = hw - spec.BTN_DEPTH_IN
        x1 = hw + spec.BTN_PROTRUSION
        outer_idx = -1

    btn = geom.capsule_x(height_z, spec.BTN_THK_Y, x0, x1, cy=0.0, cz=z_center)
    outer_face = btn.faces().sort_by(bd.Axis.X)[outer_idx]
    btn = btn.fillet(0.32, outer_face.edges())
    btn.label = label
    btn.material = materials.bead_blasted(substrate=metals.aluminum())
    btn.material.pbr = btn.material.pbr.override(roughness=0.28, metalness=0.88)
    btn.color = spec.COL_ALUMINUM_BODY
    return btn


def _security_screw(label, cx):
    """Flush pentalobe-style security fastener flanking the USB-C port."""
    head = geom.cylinder_z(spec.SCREW_HEAD_D / 2.0, 0.04, spec.SCREW_DEPTH, cx=cx, cy=0.0)
    # Recessed star-like micro-drive socket
    with bd.BuildSketch(bd.Plane.XY.offset(0.02)) as sk:
        with bd.Locations((cx, 0.0)):
            bd.RegularPolygon(0.28, 5)
    socket = bd.extrude(sk.sketch.face(), amount=0.22)
    screw = head - socket
    screw.label = label
    screw.material = metals.titanium()
    screw.material.pbr = screw.material.pbr.override(roughness=0.25, metalness=0.90)
    screw.color = spec.COL_LENS_RING
    return screw


@model
def controls_and_io():
    """All external tactile controls, Camera Control slider, USB-C port, screws, and meshes."""
    hw = spec.HALF_W

    # 1. Left-side tactile buttons (-X)
    action_btn = _side_button("action_button", "left", spec.ACTION_BTN_Z, spec.ACTION_BTN_H)
    vol_up = _side_button("volume_up_button", "left", spec.VOL_UP_Z, spec.VOL_BTN_H)
    vol_down = _side_button("volume_down_button", "left", spec.VOL_DOWN_Z, spec.VOL_BTN_H)

    # 2. Right-side Side/Power button (+X)
    power_btn = _side_button("power_button", "right", spec.POWER_BTN_Z, spec.POWER_BTN_H)

    # 3. Lower-right Camera Control capacitive sapphire slider & stainless trim ring (+X)
    bezel_h = spec.CAM_CTRL_H + 2.0 * spec.CAM_CTRL_BEZEL_W
    bezel_y = spec.CAM_CTRL_THK_Y + 2.0 * spec.CAM_CTRL_BEZEL_W
    ctrl_bezel = (
        geom.capsule_x(bezel_h, bezel_y, hw - 1.80, hw - 0.01, cy=0.0, cz=spec.CAM_CTRL_Z)
        - geom.capsule_x(
            spec.CAM_CTRL_H + 0.08, spec.CAM_CTRL_THK_Y + 0.08,
            hw - 1.90, hw + 0.20, cy=0.0, cz=spec.CAM_CTRL_Z,
        )
    )
    ctrl_bezel.label = "camera_control_bezel"
    ctrl_bezel.material = metals.stainless()
    ctrl_bezel.material.pbr = ctrl_bezel.material.pbr.override(roughness=0.18, metalness=0.94)
    ctrl_bezel.color = spec.COL_ALUMINUM_CHAMFER

    ctrl_sapphire = geom.capsule_x(
        spec.CAM_CTRL_H, spec.CAM_CTRL_THK_Y,
        hw - 1.75, hw - spec.CAM_CTRL_RECESS,
        cy=0.0, cz=spec.CAM_CTRL_Z,
    )
    outer_face = ctrl_sapphire.faces().sort_by(bd.Axis.X)[-1]
    ctrl_sapphire = ctrl_sapphire.fillet(0.14, outer_face.edges())
    ctrl_sapphire.label = "camera_control_sapphire"
    ctrl_sapphire.material = glass.borosilicate()
    ctrl_sapphire.material.pbr = ctrl_sapphire.material.pbr.override(
        roughness=0.05, metalness=0.08, transmission=0.0, clearcoat=1.0
    )
    ctrl_sapphire.color = spec.COL_SAPPHIRE_CTRL

    # 4. Bottom USB-C receptacle (steel shroud, dark LCP contact tongue, gold pins)
    usbc_shroud = (
        geom.capsule_z(spec.USBC_W, spec.USBC_H_Y, 0.14, spec.USBC_DEPTH, cx=0.0, cy=0.0)
        - geom.capsule_z(spec.USBC_W - 0.56, spec.USBC_H_Y - 0.56, 0.0, spec.USBC_DEPTH + 0.2, cx=0.0, cy=0.0)
    )
    usbc_shroud.label = "usbc_shroud"
    usbc_shroud.material = metals.stainless()
    usbc_shroud.material.pbr = usbc_shroud.material.pbr.override(roughness=0.26, metalness=0.90)
    usbc_shroud.color = "#8A9099"

    usbc_tongue = geom.capsule_z(6.60, 0.64, 1.15, spec.USBC_DEPTH - 0.05, cx=0.0, cy=0.0)
    usbc_tongue.label = "usbc_tongue"
    usbc_tongue.material = plastics.peek()
    usbc_tongue.material.pbr = usbc_tongue.material.pbr.override(roughness=0.50, metalness=0.02)
    usbc_tongue.color = "#1B1E23"

    gold_mat = materials.enig()
    usbc_contacts_front = bd.Pos(0.0, -0.36, 3.60) * bd.Box(5.60, 0.05, 4.40)
    usbc_contacts_front.label = "usbc_contacts_front"
    usbc_contacts_front.material = gold_mat

    usbc_contacts_rear = bd.Pos(0.0, 0.36, 3.60) * bd.Box(5.60, 0.05, 4.40)
    usbc_contacts_rear.label = "usbc_contacts_rear"
    usbc_contacts_rear.material = gold_mat

    # 5. Dual bottom security screws
    screw_left = _security_screw("bottom_screw_left", -spec.SCREW_X)
    screw_right = _security_screw("bottom_screw_right", spec.SCREW_X)

    # 6. Bottom internal acoustic mesh backing plates behind speaker/mic perforations
    mesh_mat = metals.stainless()
    mesh_mat.pbr = mesh_mat.pbr.override(roughness=0.72, metalness=0.40)

    mesh_left = bd.Pos(-14.90, 0.0, 3.45) * bd.Box(8.80, 2.80, 0.36)
    mesh_left.label = "bottom_mic_acoustic_mesh"
    mesh_left.material = mesh_mat
    mesh_left.color = spec.COL_MESH_DARK

    mesh_right = bd.Pos(14.90, 0.0, 3.45) * bd.Box(8.80, 2.80, 0.36)
    mesh_right.label = "bottom_speaker_acoustic_mesh"
    mesh_right.material = mesh_mat
    mesh_right.color = spec.COL_MESH_DARK

    return bd.Compound(
        children=[
            action_btn,
            vol_up,
            vol_down,
            power_btn,
            ctrl_bezel,
            ctrl_sapphire,
            usbc_shroud,
            usbc_tongue,
            usbc_contacts_front,
            usbc_contacts_rear,
            screw_left,
            screw_right,
            mesh_left,
            mesh_right,
        ],
        label="controls_and_io",
    )


if __name__ == "__main__":
    controls_and_io()
