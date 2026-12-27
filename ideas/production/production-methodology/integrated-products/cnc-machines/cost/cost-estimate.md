# Cost Estimate

## Part 0

From conversation with Gemini on [XL CNC Plasma Table - Plan option](https://share.google/aimode/o0zKyiYswIFuiWZtU)

> https://www.jdsgaragecnc.com/product/xl-cnc-plasma-table features a $465 option with "Plans + metal plates + printed parts & belt tensioners". Does it cover everything necessary to build a plasma cutting CNC machine? (what about a plasma cutter? etc.?)

> **No, the $465 package does not include everything needed to build a complete, working CNC plasma machine**. It covers only the digital plans and custom-fabricated structural parts, leaving out the plasma cutter, steel frame tubing, and all motion/control electronics.

## What Is Included ($465 Package)

- **Digital Files**: 180+ pages of build instructions, dimension calculator, metal drawings, STL files, and bill of materials (BOM).
- **Precut Metal Plates**: Custom gantry and mounting plates.
- **3D-Printed Parts & Hardware**: All required printed brackets/mounts and belt tensioners.

## What Is Still Required (Not Included)

- **Plasma Cutter**: You must purchase a compatible **low-frequency, blowback-start** plasma cutter separately (high-frequency start units are incompatible).
- **Air Compressor & Dryer**: Needed to supply clean, dry compressed air to the plasma cutter.
- **Structural Frame & Slat Bed**: 2 × 2-inch (or 50 × 50 mm) square steel tubing for the main frame and steel flat bars for the sacrificial cutting slats.
- **Motion & Drive Hardware**: Stepper motors (NEMA 23), timing belts, pulleys, linear bearings/rollers, lead screw (for the Z-axis), and fasteners.
- **Electronics & Control Box**: ESP32 controller board, stepper drivers, power supply, limit/homing switches, opto-isolators, wiring, drag chains, and an optional Torch Height Controller (THC).

According to the listing, sourcing these remaining build components adds approximately $700–$1,100 USD (excluding the plasma cutter and air supply).


## Part 1

From conversation with Gemini on cost of metal for production of metal parts for a humanoid robot

> ...
>
>  If you do not yet own the plasma table, building the JD's Garage XL costs **$50 USD** for digital plans plus **$700–$1,100 USD** in build components (excluding the compatible low-frequency blowback-start plasma cutter).

From conversation with Gemini on [the structure of $700–$1,100 USD cost in build components for an **XL CNC Plasma Table**](https://share.google/aimode/tnwZHyccEvWUGy5Rx)

> > Machine Amortization (Optional): If you do not yet own the plasma table, building the JD's Garage XL costs $50 USD for digital plans plus $700–$1,100 USD in build components (excluding the compatible low-frequency blowback-start plasma cutter).
>
> Explain the cost $700–$1,100 USD in build components (excluding the compatible low-frequency blowback-start plasma cutter)

The **$700–$1,100 USD** estimate listed by [JD's Garage](https://www.jdsgaragecnc.com/product/xl-cnc-plasma-table) covers the mechanical, structural, and electronic parts needed to assemble the CNC table itself. The wide price range comes down to **how large you build the table** (`24 × 48 in` up to `60 × 120 in`) and **whether you fabricate parts yourself or buy pre-made kits**.

Based on the [JD's Garage XL specifications](https://www.jdsgaragecnc.com/product/xl-cnc-plasma-table) and builder parts lists shared in the [DIY CNC Plasma Build Guide on Facebook](https://www.facebook.com/fb-answers/cnc-plasma-diy-build-guide/), the cost breaks down across five main categories:

### 1. Control Box & Electronics (~$250–$350 USD)

- **Motors & Drivers**: Four stepper motors (three high-torque NEMA 23 motors for dual Y-axis and X-axis movement, plus a NEMA 17 lead-screw motor for the floating Z-axis) paired with four external stepper drivers (such as DM556 drivers).

- **Controller & Isolation**: An [ESP32](https://www.espressif.com/en/products/socs/esp32) microcontroller running FluidNC/GRBL firmware, a breakout board, opto-isolator modules (to protect the controller from plasma electrical interference), and 5V relays to fire the plasma torch.

- **Power & Enclosure**: A high-voltage DC power supply (typically 48V for higher motor torque), a separate 5V power supply, an emergency stop (E-stop) button, aviation connectors, shielded wiring, and a metal electrical enclosure.

### 2. Motion Drive & Hardware (~$150–$220 USD)

- **Belts & Pulleys**: Heavy-duty GT2 timing belts (10 mm width) and pulleys for the X and dual Y axes.
- **Bearings & Rollers**: Carriage bearings, double-supported bearings for the Y-axis belt drives, and hardware/bolts to let the gantry roll smoothly along the steel tube rails.
- **Sensors & Cable Management**: Homing/limit micro-switches (for X, Y1, Y2, and Z automatic squaring) and plastic drag chains to keep cables out of the cutting zone.

### 3. Structural Frame & Slat Bed (~$150–$300 USD)

- **Main Frame & Gantry**: 50 × 50 mm (2 × 2 in) square steel tubing. The cost scales directly with your chosen bed size (610 × 1,220 mm vs. 1,520 × 3,025 mm).
- **Cutting Bed**: Steel slats (flat bars) and a water pan or support frame to hold the sheet metal being cut.

### 4. Custom Brackets & 3D-Printed Parts ($0–$260 USD)

This is the biggest swing factor in the $700 vs. $1,100 total:

- **DIY Route (~$30–$60 USD in filament/scrap)**: If you own a 3D printer and cut/drill the metal mounting gussets yourself using the plan drawings, your out-of-pocket cost is minimal.

- **Pre-Made Kit Route (~$420–$450 USD)**: If you buy the optional [XL Precut Metal Plates](https://www.jdsgaragecnc.com/category/xl-plasma-table) (**$190 USD**) and [XL 3D Printed Parts](https://www.jdsgaragecnc.com/category/xl-plasma-table) (**$230+ USD**) directly from [JD's Garage](https://www.jdsgaragecnc.com/), you save fabrication time but push the total build cost toward the $1,000–$1,100+ mark.

### 5. Optional Add-Ons (Extra Cost)

- **Torch Height Controller (THC)**: JD's Garage lists their add-on THC at **$160 USD**, which automatically adjusts the torch height over warped sheet metal.

- **Rotary Tube-Notching Axis**: Plans are included in the XL download, though adding the chuck and extra hardware adds to the parts bill.

*(Note for sourcing outside U.S.: Because JD's Garage only ships physical precut metal and printed kits within the USA and Canada, building the XL locally (outside U.S.) means buying the 50 × 50 mm tubing from a local supplier, 3D printing the STL files locally, and ordering the electronics/motion kit internationally.)*

Would you like to:

- Estimate the **local steel** cost for the 50 × 50 mm table frame based on your desired cutting area?
- Compare **outsourcing the robot DXF cuts** to a local CNC plasma shop in your area versus building the machine yourself?

## Part 2

From conversation with Gemini on [costs besides $1100](https://share.google/aimode/GsGuHosVKCt7fjkHE)

Yes—beyond the $700–$1,100 USD component budget and the $50 plans, you will need roughly $600 to $1,500+ USD in additional equipment, software, and shipping/customs costs to have a functioning machine.

Here is what is excluded from [JD's Garage](https://www.youtube.com/@jdsgarage701)'s $700–$1,100 build estimate:

### 1. Required Cutting & Air Equipment (~$450–$1,100+ USD)

- **Compatible Plasma Cutter (~$350–$900 USD)**: You must buy a **low-frequency**, **blowback-start** plasma cutter with a CNC interface port (such as a [PrimeWeld Cut60](https://primeweld.com/products/cut-60-220v-110v-60-amp-plasma-cutter), [Lotos LTP5500D CNC](https://uwelding.com/products/ltp5500d-cnc), or [Everlast PowerPlasma](https://everlastwelders.eu/product/powerplasma-62i/)). High-frequency start cutters will destroy the [ESP32 controller](https://en.wikipedia.org/wiki/ESP32).

- **Air Compressor (~$100–$250 USD)**: Plasma cutting requires a continuous supply of clean, dry compressed air (typically 4–5+ CFM at 60–75 PSI) that a tiny hobby airbrush compressor cannot provide.

- **Air Dryer / Moisture Trap (~$30–$60 USD)**: Water in the air line ruins plasma consumables and causes rough cuts.


### 3. Software & Control Computer ($0–$200+ USD)

- **Control Laptop/PC ($0–$150 USD)**: You need a dedicated laptop or mini-PC next to the machine to send G-code to the ESP32 controller (via [FluidNC](http://wiki.fluidnc.com/en/home) or [OpenBuilds CONTROL](https://github.com/OpenBuilds/OpenBuilds-CONTROL)).
- **CAD/CAM Software ($0–$150 USD)**: You can use free tools like [SheetCam](https://sheetcamshop.myshopify.com/pages/download-sheetcam) (free trial up to 180 lines of G-code, ~$150 USD for a full license), [Fusion 360](https://www.autodesk.com/products/fusion-360/overview) (free personal tier), or [JD's Garage](https://www.jdsgaragecnc.com/products)'s own GarageCAM to convert your robot's DXF files into plasma toolpaths with lead-ins and kerf compensation.

### 4. Workshop Tools & Consumables (~$50–$150 USD)

- **Assembly Tools**: If you do not already own them, you will need a welder (to weld the `50 × 50 mm` steel frame and water pan), an angle grinder, a drill with metal bits, and basic crimping/soldering tools for the control box.
- **Plasma Consumables & PPE**: Spare nozzles/electrodes, a **Shade 5–8** plasma cutting visor/goggles, welding gloves, and water-table additive (to prevent the steel slats from rusting).

### Realistic All-In Budget Summary

If you are starting from scratch with no existing plasma cutter or compressor, expect a total out-of-pocket investment of roughly **$1,400 to $2,600 USD** to get your first robot part cut.

Would you like to:

- Get a list of **recommended low-frequency blowback plasma cutters** that work with the JD's Garage XL?
- Compare local CNC plasma/laser cutting services if you only need to cut one or two robot frames?

## Part 3

From conversation with Gemini on [open source alternatives for CAD/CAM Software ?](https://share.google/aimode/8ADX6cgH2t5kSCJh2)

> are there open source alternatives for CAD/CAM Software ?

**Yes—you can run an end-to-end open-source software stack on macOS, Linux, or Windows to design parts, nest DXF files, generate plasma G-code, and control the JD's Garage XL table at zero licensing cost.**

Since plasma cutting requires specific features—such as **kerf compensation** (offsetting the cut path by half the plasma arc width), **lead-ins/lead-outs** (piercing outside the part edge so pierce holes don't ruin dimensions), and **pierce delays**—you will combine two or three specialized open-source tools rather than relying on a single program.

### 1. Open-Source CAD (Creating & Editing DXF Files)

- [FreeCAD](https://www.freecad.org/) (3D & 2D Parametric CAD): Runs natively on macOS, Windows, and Linux. You can model 3D sheet-metal parts, unfold bends with the SheetMetal workbench, and export clean 2D DXF files.
- [LibreCAD](https://librecad.org/) or [QCAD Community Edition](https://www.qcad.org/en/) (**2D Drafting**): Lightweight, fast 2D CAD tools ideal for inspecting, scaling, or fixing broken polylines in DXF files before sending them to CAM.

### 2. Open-Source Nesting (Packing Parts onto Steel Sheets)

Before generating G-code, nesting arranges your robot's parts tightly on a 1250 × 2500 mm sheet to minimize steel waste:

- [Deepnest](https://deepnest.io/): A widely used desktop nesting application (Windows, macOS, Linux) that imports DXF/SVG files, packs parts automatically with configurable spacing, and exports a nested DXF.
- [Kenzap Nesting](https://github.com/kenzap/nesting-app): A cross-platform open-source desktop DXF nesting tool supporting multi-shape detection, margins, and common-line cutting.

### 3. Open-Source CAM (Converting DXF to Plasma G-Code)

- [FreeCAD CAM Workbench](https://wiki.freecad.org/CAM_Workbench): Supports 2D profile toolpaths with inside/outside contour offsets (kerf compensation), lead-in/lead-out dressups, and GRBL/FluidNC post-processors.
- [DXF2GCODE](https://github.com/dxf2gcode/dxf2gcode): A dedicated Python-based 2D DXF-to-G-code converter (Windows, macOS, Linux) that handles layer-based cut rules, route optimization, lead-in moves, and customizable post-processors.
- [bCNC](https://github.com/vlachoudis/bCNC): Combines a GRBL G-code sender with built-in 2D CAM features, allowing you to import DXF files, generate offset toolpaths, and run the machine from one interface.

### 4. Open-Source Machine Controller & Sender

The [JD's Garage XL](https://www.jdsgaragecnc.com/product/xl-cnc-plasma-table) uses an **ESP32 microcontroller**, which pairs natively with open-source firmware and senders:

- [FluidNC](http://wiki.fluidnc.com/en/home) **(Firmware)**: The standard open-source ESP32 CNC firmware that handles dual-motor Y-axis auto-squaring, homing switches, and torch relay triggering.
- [CNCjs](https://cnc.js.org/) or [Universal Gcode Sender (UGS)](https://winder.github.io/ugs_website/) **(Sender)**: Cross-platform open-source G-code senders that connect to the ESP32 over USB or Wi-Fi to visualize toolpaths, jog the gantry, and execute jobs.

### Recommended Open-Source Workflow

1. **Export & Clean**: Export flat parts as DXF (from FreeCAD, LibreCAD, or your existing CAD workflow).
2. **Nest**: Pack the DXF parts onto your sheet size in [Deepnest](https://www.deepnest.net/en/) or [Kenzap Nesting](https://apps.microsoft.com/detail/9nbr7z0phs02?hl=en-US&gl=GE).
3. **Toolpath**: Import the nested DXF into **FreeCAD CAM** or [DXF2GCODE](https://sourceforge.net/projects/dxf2gcode/), set inner holes to cut *before* outer perimeters, add arc lead-ins, and export `.gcode` using a GRBL post-processor (adding torch on/off commands `M3`/`M5` and pierce delay `G4 P...`).
4. **Cut**: Load the G-code into [CNCjs](https://github.com/cncjs/cncjs) or [bCNC](https://github.com/vlachoudis/bcnc) connected to [FluidNC](https://github.com/bdring/FluidNC).

*(Note: While open-source CAM tools are completely free, configuring plasma-specific post-processors—such as pierce delays and Torch Height Controller (THC) pauses—takes initial setup compared to paid plasma-specific CAM software like SheetCam.)*

Would you like to:
- Get a sample **GRBL/FluidNC plasma post-processor script** or **G-code template** (with pierce delay and `M3`/`M5` torch triggers) for DXF2GCODE or FreeCAD?
- Look into **scriptable/CLI workflows** (e.g., automating DXF-to-G-code generation directly from your CAD repository)?

## Part 4

> > Since plasma cutting requires specific features—such as kerf compensation (offsetting the cut path by half the plasma arc width), lead-ins/lead-outs (piercing outside the part edge so pierce holes don't ruin dimensions), and pierce delays—you will combine two or three specialized open-source tools rather than relying on a single program.
>
> Could Google Antigravity (with access to Gemini Neon) with Text-to-cad be a replacement for the multiple open-source tools you suggested? Would it suffice?

Yes, for CAD, nesting, and basic G-code generation, but it still requires a separate G-code sender to drive the hardware—and needs programmatic verification to prevent costly cutting mistakes.

Using [Google Antigravity](https://antigravity.google/) (orchestrated by [Gemini Neon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/)) alongside [text-to-cad](https://www.texttocad.dev/) replaces the GUI-based CAD, nesting, and CAM layers by shifting the workflow from manual clicking to **code-based parametric generation**. However, it does not replace the real-time machine controller.

### 1. What It Replaces Well (CAD, Nesting & CAM)

Because Antigravity agents can write, execute, and verify code in a loop, they can handle the mathematical steps that traditional GUI tools perform:

- **CAD Generation (`text-to-cad` + Python/CAD libraries)**: Instead of drawing parts manually in FreeCAD or LibreCAD, text-to-cad generates the parametric 3D models and exports flat 2D projections (.dxf or .step).

- **Algorithmic Nesting (Python)**: An Antigravity agent can use open-source Python geometry libraries (such as `shapely`, `rectpack`, or `pyclipper`) to pack your robot's DXF contours onto a 1250 × 2500 mm sheet with exact part spacing. 
  - (Usually it is done automatically (e.g. in my prompts for creating a design producible with a Plasma CNC cutting machine such DXF contours with placements of contours on metal sheets was done automatically))
    - Even if it is not done automatically, the requirement for it to be done can be specified as a rule for AI Agents in Antigravity
    - If there is a need to specify this behavior in more detail, any necessary instructions can be specified in rules for AI Agents in Antigravity with all necessary details (including particular packages to be used, etc.)
    - Ideally, in order to prevent any possible misconceptions / inconsistencies by AI Agents, it could be nice to develop and test the entire workflow, including packages that specify everything explicitly (workflows, formats, orders, placement logic, standards - whatever needs to be standardized), including committing and changelogs if necessary

- **Plasma CAM & G-Code Generation (Python)**: Using [ezdxf](https://github.com/mozman/ezdxf) and `pyclipper`, an agent can write a custom Python post-processor that:
	- Classifies inner holes vs. outer perimeters (cutting holes first).
	- Applies **kerf compensation** by offsetting polygons outward/inward by half the plasma kerf width (~0.6–0.8 mm).
	- Injects **arc or linear lead-ins** outside the part boundary.
	- Outputs clean **FluidNC/GRBL G-code** with torch triggers (`M3`/`M5`), pierce heights, and pierce delays (`G4 P...`).

### 2. Where It Does NOT Suffice (Machine Control & Safety)

- **Real-Time Machine Control**: An AI agent cannot stream G-code directly to the JD's Garage XL's ESP32 over USB/Wi-Fi in real time or handle manual jogging, homing ($H), and work-zero setup (G92). You still need a lightweight sender like [CNCjs](https://cnc.js.org/) or the [FluidNC WebUI](http://wiki.fluidnc.com/en/features/webui) (which runs directly in your browser from the ESP32—requiring zero desktop software installation).
- **Spatial Edge Cases in Complex Geometry**: While LLMs and code-based CAD excel at parametric parts, pure LLM-generated G-code without deterministic geometric checks can occasionally misidentify nested islands (e.g., a washer inside a hole inside a plate) or generate self-intersecting offsets on tight corners.

### 3. Recommended Verification Loop to Make It Reliable

If you use Antigravity + `text-to-cad` as your unified CAD/CAM pipeline, enforce two automated checks in your agent workflow before sending G-code to the plasma table:

- **Deterministic Geometry Check**: Have the agent parse the generated `.gcode` file back into polygons (using `shapely`) and verify that every cut path maintains minimum clearance and no kerf offset collapses small bolt holes.

- **Visual Dry-Run**: Load the resulting `.gcode` into the [FluidNC WebUI](https://www.youtube.com/shorts/dzEw3kl93EM) or [NCViewer](https://ncviewer.com/) to visually inspect the lead-ins and cut order before striking an arc.

Would you like me to:

- Outline a **Python script architecture** (using `ezdxf` and `pyclipper`) that your Antigravity agent can use to convert `text-to-cad` DXFs directly into FluidNC plasma G-code?
- Detail the **G-code header/footer and pierce sequence** required by the JD's Garage XL ESP32 controller?

## Part 5

> What software was used in https://www.youtube.com/@jdsgarage701 ? They had a very simple setup

On the [JD's Garage YouTube channel](https://www.youtube.com/@jdsgarage701), they keep their workflow simple by pairing GarageCAM (their custom DXF-to-G-code generator) with [OpenBuilds CONTROL](https://github.com/OpenBuilds/OpenBuilds-CONTROL) (a free, open-source G-code sender).

[Fusion 360 CAM Setup for CNC Plasma Cutter | Updated for 2025](https://www.youtube.com/watch?v=hlhqQGxHTYU)

[Why We Stopped Using Fusion 360 for CNC Plasma](https://www.youtube.com/watch?v=XnnukSUERKw)


### 1. Current Simple Setup (Featured in Recent Videos)

- **CAM (DXF to G-Code)** — [GarageCAM](https://www.youtube.com/playlist?list=UUVCZmmwa3ckZCzPk6OKODBg): In their December 2026 video ("[Why We Stopped Using Fusion 360 for CNC Plasma](https://www.youtube.com/watch?v=XnnukSUERKw)", JD's Garage introduced **GarageCAM**. It replaces complex CAD/CAM software by taking an existing DXF file and converting it into ready-to-cut plasma G-code in under a minute—automatically handling kerf compensation, lead-ins, and pierce settings without manual toolpath configuration.
- **Machine Control (G-Code Sender)** — [OpenBuilds CONTROL](https://github.com/OpenBuilds/OpenBuilds-CONTROL): They use [OpenBuilds CONTROL](https://github.com/openbuilds/openbuilds-control/releases) to connect to the table's ESP32 controller over USB or Wi-Fi, flash the firmware, jog the gantry, set work zero, and stream the G-code job.
- **Controller Firmware** — [grblHAL](https://www.grbl.org/) / [FluidNC](https://github.com/bdring/FluidNC): The ESP32 runs pre-configured GRBL-based firmware (`grblHAL` or `FluidNC`) included with their build plans. ([xl-cnc-plasma-table](https://jdsgarage.bigcartel.com/product/xl-cnc-plasma-table))

### 2. Earlier Setups Shown on Their Channel

Before launching GarageCAM, their older tutorials demonstrated two alternative workflows using OpenBuilds CONTROL as the sender:

- Fusion 360 (Free Personal Tier): Used to both draw parts and generate plasma toolpaths with a custom OpenBuilds GRBL post-processor.
- [FreeCAD](https://www.freecad.org/) + [SheetCAM](https://www.langmuirsystems.com/products/sheetcam): Used as an offline alternative—drawing in FreeCAD, exporting a DXF, and generating G-code in SheetCAM.

Would you like to:
- Check GarageCAM's pricing and compatibility with your custom robot DXF files?
- See how to replicate **GarageCAM's one-click DXF-to-G-code workflow** inside your **Google Antigravity + OpenBuilds CONTROL** setup?
