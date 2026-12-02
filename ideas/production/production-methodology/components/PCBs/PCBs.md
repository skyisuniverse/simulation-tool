# PCBs (Printed Circuit Boards)

## Part 1. Text-to-cad (KiCad) designable hardware

From conversation with Gemini on [Hardware designable with text-to-cad (kicad)](https://share.google/aimode/Y5TmkC1RxBEAXT9yF)

With **text-to-cad** (and its KiCad integration), you can design a wide range of physical hardware spanning mechanical parts, electronics, and robotics.

Specifically, the tool supports designing:

- **Circuit Boards (via KiCad)**: You can generate KiCad schematics and PCB layouts (such as sensor boards) that are placed, routed, checked with Electrical and Design Rule Checks (ERC/DRC), and exported as ready-to-order fabrication files.
- **3D Mechanical Parts & Assemblies**: Using Python scripts (build123d and OpenCASCADE), you can create individual components (like brackets and housings) as well as multi-part mechanisms with working joints and animations.
- **Sheet Metal & Flat-Pattern Parts**: You can design parts intended for laser cutting, waterjet cutting, or bending, exporting them as DXF profiles and flat patterns.
- **Robotics & Simulation Hardware**: You can generate robot and world descriptions for motion planning and simulation, exporting to formats like URDF (for ROS), SRDF (for MoveIt), and MJCF (for MuJoCo).

### Supported Manufacturing & Validation Workflows

Beyond the initial design, the tool prepares your hardware for real-world production by running:

- **Manufacturing & Stress Checks**: Verifies if a part can be 3D printed, CNC machined, molded, or bent, and runs finite element stress analysis (via CalculiX) to test load limits.

- **Fabrication & Slicing**: Pre-checks files for services like [SendCutSend](https://sendcutsend.com/), slices 3D models with [OrcaSlicer](https://www.orcaslicer.com/) ([github](https://github.com/OrcaSlicer/OrcaSlicer)), and connects directly to [Bambu Studio](https://bambulab.com/en/download/studio) or [Bambu Connect](https://wiki.bambulab.com/en/software/bambu-connect).

- **Documentation & Visuals**: Generates dimensioned engineering drawings (PDFs) and photorealistic Blender renders.

Are you looking to design a **specific type of project** (like a custom PCB enclosure or a robotic arm), or would you like to know how to **set up the KiCad workflow** with a specific AI agent?

## Part 2. KiCad (types of circuit boards)

From conversation with Gemini on [KiCad (types of circuit boards)](https://share.google/aimode/Y5TmkC1RxBEAXT9yF)

> Circuit Boards (via KiCad): You can generate KiCad schematics and PCB layouts (such as sensor boards) that are placed, routed, checked with Electrical and Design Rule Checks (ERC/DRC), and exported as ready-to-order fabrication files.
>
> what types of circuit boards?

Because the [pcb](https://github.com/earthtojake/text-to-cad/tree/main/skills/pcb) skill works directly with **native KiCad files** (`.kicad_sch` and `.kicad_pcb`) and KiCad's underlying APIs, it is not limited to a pre-defined list of board templates. You can design virtually **any standard rigid circuit board** that KiCad supports—from simple 2-layer breakouts to complex multi-layer systems.

[text-to-cad/pcb.md](https://github.com/earthtojake/text-to-cad/blob/main/apps/docs/content/skills/pcb.md)

[pcb | text-to-cad](https://www.texttocad.dev/docs/pcb)

[text-to-cad/pcb/SKILL.md](https://github.com/earthtojake/text-to-cad/blob/main/skills/pcb/SKILL.md)

[kicad.org](https://www.kicad.org/)

[text-to-cad/board-api.md](https://github.com/earthtojake/text-to-cad/blob/main/skills/pcb/references/board-api.md)

Common board types and architectures you can build include:

- **Sensor & Breakout Boards**: Compact modules integrating environmental, motion (IMU), or optical sensors with standard interfaces like I2C, SPI, or UART.

  [Made with kicad | KiCad](https://www.kicad.org/made-with-kicad/)

  [Development Board Projects | KiCad](https://www.kicad.org/made-with-kicad/categories/Development-Board/)

- **Microcontroller & IoT Development Boards**: Custom boards built around chips like ESP32, STM32, AVR, or RP2040, complete with USB-C power/data, voltage regulators, crystal oscillators, and programming headers.

- **Carrier Boards, Shields & HATs**: Add-on boards and pinout adapters designed to mate with existing ecosystems like Raspberry Pi HATs, Arduino shields, or System-on-Module (SoM) carriers.

- **Power & Motor Control Boards**: DC-DC converters, battery management/charging circuits, LED drivers, or brushless DC (BLDC) motor controllers with high-current trace sizing.

- **Custom-Shaped & Enclosure-Fitted PCBs**: Boards with non-rectangular outlines, rounded/chamfered corners, mounting holes, and cutouts tailored to fit directly inside 3D-printed or machined mechanical enclosures (exported as STEP/GLB files for fit checks).

## Technical Capabilities & Layer Support

- **Layer Counts & Construction**: Defaults to standard 2-layer boards (1.6 mm thickness), while supporting multi-layer stackups, custom board outlines (`Edge.Cuts`), copper pours/ground planes, vias, and keepout zones.

- **Manufacturing Readiness**: Automatically validates your design against fabrication house limits (such as [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities), [PCBWay](https://www.pcbway.com/capabilities.html), or [OSH Park](https://docs.oshpark.com/services/)), checking decoupling capacitor placement, track widths for current load, and BOM sourcing.

  [text-to-cad/checks.md](https://github.com/earthtojake/text-to-cad/blob/main/skills/pcb/references/checks.md)
  
  [text-to-cad/pcb](https://qai.io/skills/earthtojake/text-to-cad/pcb)

If you have a specific circuit idea in mind, tell me:

- The **main components or microcontroller** you want to use
- Any **size or enclosure constraints**

I can help you structure the prompt or requirements for it.
