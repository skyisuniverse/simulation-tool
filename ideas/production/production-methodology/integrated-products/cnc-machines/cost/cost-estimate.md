# Cost Estimate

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
