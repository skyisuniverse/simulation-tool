# Thor-Class Edge AI GPU — Mechanical Design Showcase

Parametric 3D CAD assembly inspired by the NVIDIA Jetson AGX Thor Developer Kit (`243.2 × 112.4 × 56.9 mm`, 244 parts, `1.501 kg` estimated mass).

## Visual Gallery

Control & thermal front-iso preview
![Control & thermal front-iso preview](./tmp/hero_ctrl_preview.png)

Main I/O end rear-iso preview
![Main I/O end rear-iso preview](./tmp/hero_io_preview.png)

Removable Debug Cap lifted (debug_open pose)
![Removable Debug Cap lifted (debug_open pose)](./tmp/debug_open_preview.png)

Longitudinal Y=0 cross-section cutaway
![Longitudinal Y=0 cross-section cutaway](./tmp/section_cutaway.png)

Exploded multi-subsystem assembly view
![Exploded multi-subsystem assembly view](./tmp/exploded_view.png)

Underside exposed service bay & carrier I/O
![Underside exposed service bay & carrier I/O](./tmp/bottom_bay.png)

## Subsystem Architecture

| Subsystem | Key Hardware & Features | Source |
| --- | --- | --- |
| **Lower Chassis & Controls** | Dark anodized aluminum frame (`243.2 × 112.4 mm`), stepped side thermal bays, 4× elastomer feet, 8× brass PCB standoffs, 3× recessed aluminum tactile buttons (Power / Recovery / Reset), white LED lightpipe, dual silver trim strips, precision-cut `+X` I/O bezel | [lower_chassis.py](CAD-models/ai-gpu/src/lower_chassis.py) |
| **Reference Carrier Board** | Matte-black FR4 PCB, `+X` I/O bank (4-pin 2×2 Micro-Fit DC, QSFP28 4×25GbE cage, dual vertical USB-C, stacked HDMI + DisplayPort, 5GbE RJ45 with amber/green LEDs, dual stacked USB-A 3.2), upward Debug USB-C, 4-pin PWM fan header, VRM inductors/caps, 699-pin B2B mezzanine socket, underside 1 TB M.2 2280 NVMe SSD with finned heatsink, M.2 2230 Wi-Fi 6E card, dual 13-pin CAN, 12-pin Automation, 10-pin Audio, 10-pin JTAG, and 2-pin RTC headers | [carrier_board.py](CAD-models/ai-gpu/src/carrier_board.py) |
| **AI Compute Module (SoM)** | `100 × 87 mm` T5000-class SoM: central `43 × 43 mm` BGA interposer with MLCC ring and chamfered nickel-plated GPU IHS, 8× LPDDR5X unified memory packages (128 GB), 12-phase DrMOS + choke VRM banks, 4× corner M2.5 screws | [compute_module.py](CAD-models/ai-gpu/src/compute_module.py) |
| **130W Active Thermal Stack** | Aluminum Thermal Transfer Plate (TTP) with stepped silicone DRAM thermal pads, 4× flattened copper heatpipes, 49-fin monolithic black-anodized transverse radiator stack, circular fan shroud/stator, articulated 9-blade swept axial impeller | [thermal_system.py](CAD-models/ai-gpu/src/thermal_system.py) |
| **Upper Silver Shell & Debug Cap** | Two-tone bead-blasted silver wrap-around shroud, flush matte-black 17-slat top intake grille, internal divider bulkhead with brass inserts and spec plate, articulated removable silver debug cap with machined top accent grooves and 3× captive knurled thumbscrews | [upper_shell.py](CAD-models/ai-gpu/src/upper_shell.py) |
| **Root Assembly & Kinematics** | Full 244-part assembly with `fan_spin` revolute joint, `debug_cap_lift` linear joint (`0–48 mm`), `"closed"` / `"debug_open"` poses, `"service_inspect"` motion sequence, and `"exploded_showcase"` GLB animation | [ai_gpu_thor.py](CAD-models/ai-gpu/src/ai_gpu_thor.py) |
