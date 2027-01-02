"""Nova XR — Parametric pancake-optics VR/MR headset root assembly with kinematics,
couplings, named ergonomic states, playable motion sequences, exploded GLB showcase,
and an engineering cutaway view.
"""

import build123d as bd
from cad import model
from cad.build123d import (
    animation,
    configuration_sequence,
    mechanism_state,
    rack_and_pinion_pair,
)

import dims
import facial_interface as fi_mod
import front_glass as fg_mod
import head_strap as hs_mod
import internal_core as ic_mod
import optics_module as opt_mod
import visor_chassis as vc_mod

# ---------------------------------------------------------------------------
# User-tunable ergonomic parameters (editable directly in the CAD Viewer)
# ---------------------------------------------------------------------------
IPD_MM = model.param("ipd", 64.0, min=58.0, max=72.0, step=0.5, unit="mm")
STRAP_EXTENSION_MM = model.param("strap_extension", 15.0, min=0.0, max=35.0, step=1.0, unit="mm")
STRAP_TILT_DEG = model.param("strap_tilt", 0.0, min=-10.0, max=22.0, step=1.0, unit="deg")


def _attach_vr_kinematics(
    visor_frame,
    crown_dial,
    ipd_wheel,
    opt_left,
    opt_right,
    strap_arms,
    spk_left,
    spk_right,
    rear_cradle,
    fit_dial_grp,
    static_children,
):
    """Wire all kinematic joints, couplings, named mechanism states, and sequences on the VR headset."""
    # Compute initial joint offsets from user-tunable parameters
    ipd_pos0 = (IPD_MM - dims.IPD_NOMINAL) / 2.0
    ipd_ang0 = ipd_pos0 / dims.IPD_DIAL_MM_PER_DEG
    ext_pos0 = STRAP_EXTENSION_MM - dims.STRAP_EXT_NOMINAL
    dial_ang0 = ext_pos0 / dims.FIT_DIAL_MM_PER_DEG
    tilt0 = STRAP_TILT_DEG

    # 1. Digital Crown / Immersion Dial on top-right brow (RevoluteJoint about Z)
    cx, cy, cz = dims.CROWN_POS
    j_crown = bd.RevoluteJoint(
        "crown_dial",
        visor_frame,
        axis=bd.Axis((cx, cy, cz), (0, 0, 1)),
        angular_range=(-180.0, 180.0),
    )
    bd.RigidJoint("crown_dial", crown_dial, j_crown.location)
    j_crown.connect_to(crown_dial.joints["crown_dial"], angle=0.0)

    # 2. Coupled Symmetric IPD Mechanism: bottom thumbwheel + left/right pancake optical stacks
    ix, iy, iz = dims.IPD_WHEEL_POS
    j_ipd_dial = bd.RevoluteJoint(
        "ipd_dial",
        visor_frame,
        axis=bd.Axis((ix, iy, iz), (0, 0, 1)),
        angular_range=(dims.IPD_DIAL_MIN_DEG, dims.IPD_DIAL_MAX_DEG),
    )
    bd.RigidJoint("ipd_dial", ipd_wheel, j_ipd_dial.location)
    j_ipd_dial.connect_to(ipd_wheel.joints["ipd_dial"], angle=ipd_ang0)

    # Left optical stack slides outward along +X, right optical stack slides outward along -X
    ax_ipd_l = bd.Axis((dims.IPD_NOMINAL / 2.0, opt_mod.RAIL_Y_REAR, opt_mod.RAIL_Z), (1, 0, 0))
    j_ipd_l = bd.LinearJoint(
        "ipd_left",
        visor_frame,
        axis=ax_ipd_l,
        linear_range=(dims.IPD_SLIDE_MIN, dims.IPD_SLIDE_MAX),
    )
    bd.RigidJoint("ipd_left", opt_left, bd.Location(ax_ipd_l.position))
    j_ipd_l.connect_to(opt_left.joints["ipd_left"], position=ipd_pos0)

    ax_ipd_r = bd.Axis((-dims.IPD_NOMINAL / 2.0, opt_mod.RAIL_Y_REAR, opt_mod.RAIL_Z), (-1, 0, 0))
    j_ipd_r = bd.LinearJoint(
        "ipd_right",
        visor_frame,
        axis=ax_ipd_r,
        linear_range=(dims.IPD_SLIDE_MIN, dims.IPD_SLIDE_MAX),
    )
    bd.RigidJoint("ipd_right", opt_right, bd.Location(ax_ipd_r.position))
    j_ipd_r.connect_to(opt_right.joints["ipd_right"], position=ipd_pos0)

    # 3. Coaxial Temple Tilt Hinge (RevoluteJoint along +X: +angle lifts head strap UPWARD for donning)
    ax_tilt = bd.Axis((0.0, dims.TEMPLE_HINGE_Y, dims.TEMPLE_HINGE_Z), (1, 0, 0))
    j_tilt = bd.RevoluteJoint(
        "strap_tilt",
        visor_frame,
        axis=ax_tilt,
        angular_range=(dims.TEMPLE_TILT_MIN_DEG, dims.TEMPLE_TILT_MAX_DEG),
    )
    bd.RigidJoint("strap_tilt", strap_arms, j_tilt.location)
    j_tilt.connect_to(strap_arms.joints["strap_tilt"], angle=tilt0)

    # 4. Left & Right Off-Ear Spatial Audio Speaker Pod Pivots (children of strap_arms)
    for side, sx, spk in (("left", 1.0, spk_left), ("right", -1.0, spk_right)):
        jname = f"speaker_{side}_pivot"
        spk_base_axis = bd.Axis(
            (sx * hs_mod.SPEAKER_HINGE_X, hs_mod.SPEAKER_HINGE_Y, hs_mod.SPEAKER_HINGE_Z),
            (1, 0, 0),
        )
        j_spk = bd.RevoluteJoint(
            jname,
            strap_arms,
            axis=spk_base_axis.located(strap_arms.location),
            angular_range=(dims.SPEAKER_PIVOT_MIN_DEG, dims.SPEAKER_PIVOT_MAX_DEG),
        )
        bd.RigidJoint(jname, spk, strap_arms.location.inverse() * j_spk.location)
        j_spk.connect_to(spk.joints[jname], angle=0.0)

    # 5. Telescoping Rear Occipital Cradle & Counterweight Battery Slide (LinearJoint along strap +Y)
    slide_base_axis = bd.Axis((0.0, hs_mod.SLEEVE_Y_END, hs_mod.RAIL_Z), (0, 1, 0))
    j_slide = bd.LinearJoint(
        "strap_slide",
        strap_arms,
        axis=slide_base_axis.located(strap_arms.location),
        linear_range=(dims.STRAP_SLIDE_MIN, dims.STRAP_SLIDE_MAX),
    )
    bd.RigidJoint("strap_slide", rear_cradle, bd.Location(slide_base_axis.position))
    j_slide.connect_to(rear_cradle.joints["strap_slide"], position=ext_pos0)

    # 6. Rear Knurled Fit-Adjustment Dial (RevoluteJoint on rear_cradle, coupled to strap_slide!)
    dial_base_axis = bd.Axis((0.0, hs_mod.FIT_DIAL_Y, hs_mod.FIT_DIAL_Z), (0, 1, 0))
    j_fit_dial = bd.RevoluteJoint(
        "fit_dial",
        rear_cradle,
        axis=dial_base_axis.located(rear_cradle.location),
        angular_range=(dims.FIT_DIAL_MIN_DEG, dims.FIT_DIAL_MAX_DEG),
    )
    bd.RigidJoint("fit_dial", fit_dial_grp, rear_cradle.location.inverse() * j_fit_dial.location)
    j_fit_dial.connect_to(fit_dial_grp.joints["fit_dial"], angle=dial_ang0)

    # Compose top-level assembly Compound AFTER all connect_to calls
    assembly = bd.Compound(
        children=[
            visor_frame,
            *static_children,
            crown_dial,
            ipd_wheel,
            opt_left,
            opt_right,
            strap_arms,
            spk_left,
            spk_right,
            rear_cradle,
            fit_dial_grp,
        ],
        label="nova_xr_vr_headset",
    )

    # 7. Mechanical Couplings (rack-and-pinion for symmetric IPD and rear BOA/ratchet strap fit)
    rack_and_pinion_pair(
        assembly,
        "ipd_adjust",
        ipd_dial=1.0,
        ipd_left=dims.IPD_DIAL_MM_PER_DEG,
        ipd_right=dims.IPD_DIAL_MM_PER_DEG,
    )
    rack_and_pinion_pair(
        assembly,
        "strap_fit",
        fit_dial=1.0,
        strap_slide=dims.FIT_DIAL_MM_PER_DEG,
    )

    # 8. Named Mechanism States (coupling deltas computed safely relative to as-built parameters!)
    c_ipd_narrow = dims.IPD_DIAL_MIN_DEG - ipd_ang0
    c_ipd_nom = -ipd_ang0
    c_ipd_wide = dims.IPD_DIAL_MAX_DEG - ipd_ang0

    c_fit_compact = dims.FIT_DIAL_MIN_DEG - dial_ang0
    c_fit_nom = -dial_ang0
    c_fit_large = dims.FIT_DIAL_MAX_DEG - dial_ang0

    mechanism_state(
        assembly,
        "nominal",
        ipd_adjust=c_ipd_nom,
        strap_fit=c_fit_nom,
        strap_tilt=0.0,
        crown_dial=0.0,
        speaker_left_pivot=0.0,
        speaker_right_pivot=0.0,
    )
    mechanism_state(assembly, "narrow_ipd_58mm", ipd_adjust=c_ipd_narrow)
    mechanism_state(assembly, "wide_ipd_72mm", ipd_adjust=c_ipd_wide)
    mechanism_state(assembly, "compact_fit", strap_fit=c_fit_compact)
    mechanism_state(assembly, "large_fit", strap_fit=c_fit_large)
    mechanism_state(
        assembly,
        "donning_open",
        strap_fit=c_fit_large,
        strap_tilt=18.0,
        speaker_left_pivot=15.0,
        speaker_right_pivot=15.0,
    )
    mechanism_state(
        assembly,
        "comfort_immersion",
        ipd_adjust=c_ipd_wide * 0.5,
        strap_fit=c_fit_nom,
        strap_tilt=-6.0,
        crown_dial=120.0,
        speaker_left_pivot=-8.0,
        speaker_right_pivot=-8.0,
    )

    # 9. Playable Configuration Sequences (live motions in viewer & baked into GLB)
    configuration_sequence(
        assembly,
        "fit_and_ipd_demo",
        [
            (0.0, "nominal"),
            (1.5, "narrow_ipd_58mm"),
            (3.0, "wide_ipd_72mm"),
            (4.5, "compact_fit"),
            (6.0, "large_fit"),
            (7.5, "nominal"),
        ],
    )
    configuration_sequence(
        assembly,
        "donning_cycle",
        [
            (0.0, "nominal"),
            (1.8, "donning_open"),
            (3.2, "comfort_immersion"),
            (4.8, "nominal"),
        ],
    )

    # 10. Exploded Showcase GLB Animation (reveals internal optics, PCB, copper vapor chamber & blowers)
    show = animation(assembly, "exploded_showcase", duration=7.0)
    show.pose(at={0.0: "nominal", 2.5: "wide_ipd_72mm", 4.5: "narrow_ipd_58mm", 7.0: "nominal"})
    show.translation("front_visor_optics/front_visor_glass", by=(0, -75, 0), start=0.5, end=2.5)
    show.translation("front_visor_optics/visor_glass_gasket", by=(0, -60, 0), start=0.6, end=2.5)
    show.translation("front_visor_optics/inner_optical_bezel", by=(0, -45, 0), start=0.8, end=2.6)
    show.translation("front_visor_optics/brow_status_led", by=(0, -45, 0), start=0.8, end=2.6)
    show.translation("front_visor_optics/tracking_sensor_array", by=(0, -32, 0), start=0.9, end=2.7)
    show.translation("internal_electronics_core", by=(0, -18, 0), start=1.1, end=2.8)
    show.translation("facial_interface", by=(0, 48, 0), start=0.7, end=2.6)
    show.translation("front_visor_optics/front_visor_glass", by=(0, 75, 0), start=4.8, end=6.8)
    show.translation("front_visor_optics/visor_glass_gasket", by=(0, 60, 0), start=4.8, end=6.7)
    show.translation("front_visor_optics/inner_optical_bezel", by=(0, 45, 0), start=4.6, end=6.5)
    show.translation("front_visor_optics/brow_status_led", by=(0, 45, 0), start=4.6, end=6.5)
    show.translation("front_visor_optics/tracking_sensor_array", by=(0, 32, 0), start=4.5, end=6.4)
    show.translation("internal_electronics_core", by=(0, 18, 0), start=4.4, end=6.2)
    show.translation("facial_interface", by=(0, -48, 0), start=4.7, end=6.6)

    return assembly


@model
def vr_headset():
    """Complete Nova XR standalone pancake-optics VR headset with working kinematics."""
    visor_frame = vc_mod.visor_frame_body().shape
    bulkhead = vc_mod.optical_bulkhead().shape
    hardware = vc_mod.visor_chassis_hardware().shape
    front_optics = fg_mod.front_glass_assembly().shape
    ipd_rails = opt_mod.ipd_rail_frame().shape
    core = ic_mod.internal_electronics_core().shape
    face_iface = fi_mod.facial_interface().shape

    crown_dial = vc_mod.crown_dial_part().shape
    ipd_wheel = vc_mod.ipd_wheel_part().shape
    opt_left = opt_mod.optics_left().shape
    opt_right = opt_mod.optics_right().shape
    strap_arms = hs_mod.strap_arms_assembly().shape
    spk_left = hs_mod.speaker_pod_left().shape
    spk_right = hs_mod.speaker_pod_right().shape
    rear_cradle = hs_mod.rear_cradle_assembly().shape
    fit_dial_grp = hs_mod.fit_dial_part().shape

    return _attach_vr_kinematics(
        visor_frame=visor_frame,
        crown_dial=crown_dial,
        ipd_wheel=ipd_wheel,
        opt_left=opt_left,
        opt_right=opt_right,
        strap_arms=strap_arms,
        spk_left=spk_left,
        spk_right=spk_right,
        rear_cradle=rear_cradle,
        fit_dial_grp=fit_dial_grp,
        static_children=[bulkhead, hardware, front_optics, ipd_rails, core, face_iface],
    )


@model
def vr_headset_cutaway():
    """Engineering cutaway view removing the wearer's left (+X) half of the front visor glass,
    inner bezel, and upper front chassis shell to showcase the internal optics & thermal core.
    """
    cut_box = bd.Pos(48.0, -35.0, 2.0) * bd.Box(96.0, 62.0, 94.0)

    visor_frame = vc_mod.visor_frame_body().shape - cut_box
    visor_frame.label = "visor_unibody_frame_cutaway"
    visor_frame.material = vc_mod.visor_frame_body().shape.material
    visor_frame.color = dims.COL_TITANIUM

    # Section only the front glass, gasket, and inner optical bezel on +X; keep sensors/PCB/optics whole!
    fg = fg_mod.front_glass_assembly().shape
    fg_cut_children = []
    for child in fg.children:
        if child.label in ("front_visor_glass", "visor_glass_gasket", "inner_optical_bezel", "brow_status_led"):
            cut_part = child - cut_box
            if cut_part.solids():
                cut_part.label = child.label
                cut_part.material = child.material
                cut_part.color = child.color
                fg_cut_children.append(cut_part)
        else:
            fg_cut_children.append(child)
    front_cut = bd.Compound(children=fg_cut_children, label="front_visor_optics_cutaway")

    return bd.Compound(
        children=[
            visor_frame,
            vc_mod.optical_bulkhead().shape,
            vc_mod.visor_chassis_hardware().shape,
            front_cut,
            vc_mod.crown_dial_part().shape,
            vc_mod.ipd_wheel_part().shape,
            opt_mod.ipd_rail_frame().shape,
            opt_mod.optics_left().shape,
            opt_mod.optics_right().shape,
            ic_mod.internal_electronics_core().shape,
            fi_mod.facial_interface().shape,
            hs_mod.strap_arms_assembly().shape,
            hs_mod.speaker_pod_left().shape,
            hs_mod.speaker_pod_right().shape,
            hs_mod.rear_cradle_assembly().shape,
            hs_mod.fit_dial_part().shape,
        ],
        label="nova_xr_vr_headset_cutaway",
    )


if __name__ == "__main__":
    vr_headset()
    vr_headset_cutaway()
