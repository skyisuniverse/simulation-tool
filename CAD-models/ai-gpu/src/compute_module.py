"""100 x 87 mm T5000-class AI Compute Module (SoM) with Blackwell-class GPU, 128GB LPDDR5X & 12-phase VRM."""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import specs as S


def _box_bounds(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _build_som_pcb():
    """100 x 87 x 2.0 mm high-density SoM PCB with 4 corner mounting screws."""
    corners = [
        (S.SOM_X_MIN + 4.5, -S.SOM_WIDTH / 2.0 + 4.5),
        (S.SOM_X_MIN + 4.5,  S.SOM_WIDTH / 2.0 - 4.5),
        (S.SOM_X_MAX - 4.5, -S.SOM_WIDTH / 2.0 + 4.5),
        (S.SOM_X_MAX - 4.5,  S.SOM_WIDTH / 2.0 - 4.5),
    ]
    with bd.BuildSketch(bd.Plane.XY.offset(S.Z_SOM_BOT)) as sk:
        with bd.Locations((S.SOM_X_CENTER, 0.0)):
            bd.RectangleRounded(S.SOM_LENGTH, S.SOM_WIDTH, 2.0)
        for cx, cy in corners:
            with bd.Locations((cx, cy)):
                bd.Circle(1.3, mode=bd.Mode.SUBTRACT)
    pcb = bd.extrude(sk.sketch.face(), S.Z_SOM_THICK)
    pcb.label = "som_pcb"
    pcb.material = materials.soldermask("#15201D", finish="matte")

    screws = []
    for idx, (cx, cy) in enumerate(corners, 1):
        head = bd.Pos(cx, cy, S.Z_SOM_TOP) * bd.Cylinder(
            2.2, 1.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        head = head.chamfer(0.25, None, [head.edges().sort_by(bd.Axis.Z)[-1]])
        head.label = f"som_screw_{idx}"
        head.material = metals.stainless()
        screws.append(head)

    return bd.Compound(children=[pcb, *screws], label="som_pcb_group")


def _build_gpu_package():
    """Central 44x44 mm AI GPU / SoC BGA substrate, nickel-plated IHS lid, and decoupling MLCC ring."""
    cx = S.SOM_X_CENTER
    # Organic BGA interposer substrate (Z = 21.5..22.7)
    sub = _box_bounds(cx - 21.5, cx + 21.5, -21.5, 21.5, S.Z_SOM_TOP, S.Z_SOM_TOP + 1.2)
    sub.label = "gpu_bga_substrate"
    sub.material = materials.soldermask("#125243", finish="glossy")

    # Nickel-plated copper Integrated Heat Spreader (IHS) / GPU silicon lid (Z = 22.7..24.5)
    ihs = _box_bounds(cx - 16.0, cx + 16.0, -14.0, 14.0, S.Z_SOM_TOP + 1.2, S.Z_GPU_TOP)
    top_edges = ihs.edges().filter_by_position(bd.Axis.Z, S.Z_GPU_TOP - 0.05, S.Z_GPU_TOP + 0.05)
    ihs = ihs.chamfer(0.45, None, top_edges)
    ihs.label = "gpu_ihs_die"
    ihs.material = metals.stainless()
    ihs.material.pbr = ihs.material.pbr.override(roughness=0.18, metalness=0.95)
    ihs.color = "#D8DDE4"

    # Perimeter SMD ceramic MLCC decoupling capacitors around the IHS on the BGA substrate
    mlccs = []
    for i in range(8):
        ox = cx - 14.0 + i * 4.0
        for sy in (-18.2, 18.2):
            c = _box_bounds(ox - 1.1, ox + 1.1, sy - 0.65, sy + 0.65, S.Z_SOM_TOP + 1.2, S.Z_SOM_TOP + 2.0)
            c.material = materials.ceramic("tan")
            mlccs.append(c)
    for j in range(6):
        oy = -11.0 + j * 4.4
        for sx in (cx - 19.0, cx + 19.0):
            c = _box_bounds(sx - 0.65, sx + 0.65, oy - 1.1, oy + 1.1, S.Z_SOM_TOP + 1.2, S.Z_SOM_TOP + 2.0)
            c.material = materials.ceramic("tan")
            mlccs.append(c)
    mlcc_grp = bd.Compound(children=mlccs, label="gpu_substrate_mlccs")

    return bd.Compound(children=[sub, ihs, mlcc_grp], label="ai_gpu_soc_package")


def _build_lpddr5x_memory():
    """8x LPDDR5X unified memory packages (128 GB total) flanking the GPU along +/-Y."""
    chips = []
    idx = 0
    for sy in (-32.0, 32.0):
        for dx in (-21.0, -7.0, 7.0, 21.0):
            idx += 1
            cx = S.SOM_X_CENTER + dx
            ic = _box_bounds(cx - 5.8, cx + 5.8, sy - 7.0, sy + 7.0, S.Z_SOM_TOP, S.Z_DRAM_TOP)
            ic.label = f"lpddr5x_ic_{idx}"
            ic.material = materials.mold_compound()
            ic.color = "#22252A"
            chips.append(ic)
    return bd.Compound(children=chips, label="lpddr5x_128gb_array")


def _build_som_vrms():
    """12-phase SoM power delivery VRM inductors and DrMOS stages flanking the GPU along +/-X."""
    parts = []
    choke_idx = 0
    for side, (ind_x, mos_x) in (
        ("west", (S.SOM_X_CENTER - 39.0, S.SOM_X_CENTER - 31.0)),
        ("east", (S.SOM_X_CENTER + 39.0, S.SOM_X_CENTER + 31.0)),
    ):
        for i in range(6):
            choke_idx += 1
            cy = -20.5 + i * 8.2
            ind = _box_bounds(ind_x - 3.0, ind_x + 3.0, cy - 3.0, cy + 3.0, S.Z_SOM_TOP, S.Z_SOM_TOP + 2.5)
            ind.label = f"som_vrm_inductor_{choke_idx}"
            ind.material = materials.mold_compound()
            ind.color = "#343840"
            parts.append(ind)

            mos = _box_bounds(mos_x - 2.3, mos_x + 2.3, cy - 2.3, cy + 2.3, S.Z_SOM_TOP, S.Z_SOM_TOP + 1.0)
            mos.label = f"som_drmos_{choke_idx}"
            mos.material = materials.mold_compound()
            mos.color = "#1B1E23"
            parts.append(mos)
    return bd.Compound(children=parts, label="som_12phase_vrm")


@model
def compute_module():
    """Complete 100x87 mm T5000-class AI Compute Module (SoM)."""
    return bd.Compound(
        children=[
            _build_som_pcb(),
            _build_gpu_package(),
            _build_lpddr5x_memory(),
            _build_som_vrms(),
        ],
        label="compute_module",
    )


if __name__ == "__main__":
    compute_module()
