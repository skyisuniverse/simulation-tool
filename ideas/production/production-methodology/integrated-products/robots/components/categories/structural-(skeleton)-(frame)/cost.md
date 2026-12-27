# Cost

## Cost of producing a metal frame of a humanoid robot (with U.S. prices)

> Calculate, what would be the cost of producing a metal frame (the metal skeleton) for a [robot](https://github.com/skyisuniverse/simulation-tool/blob/main/ideas/production/production-methodology/integrated-products/robots/humanoid-robot-producible-with-CNC-plasma-machine.md) given the attached [CAD-models](https://github.com/skyisuniverse/simulation-tool/tree/main/CAD-models/robot-with-metal-components-CNC-plasma-machine) with a CNC plasma cutting machine (e.g. https://jdsgarage.bigcartel.com/product/xl-cnc-plasma-table, https://www.youtube.com/@jdsgarage701 ) and average retail metal prices in the U.S.

Producing the VULCAN-P1 **humanoid robot metal frame** in-house on a DIY CNC plasma table costs approximately **$660 to $905 USD** in raw steel, plasma consumables, and welding supplies (excluding the initial machine purchase).

## 1. Sheet Metal Requirements & Retail Cost

Per the nesting script (`plasma_sheet_6mm_a36` and `plasma_sheet_3mm_11ga`), the entire 162-plate steel skeleton nests onto **two standard 4' × 8' (1219.2 × 2438.4 mm) mild steel sheets**:

| Sheet Specification | Plates Nested | U.S. Retail Price (4' × 8' Sheet) | Source / Notes |
| :--- | :--- | :--- | :--- |
| **6.0 mm (1/4") A36 Hot-Rolled Plate** | 87 heavy structural plates | **$410 – $565** | [King Metals](https://www.kingmetals.com/ECItemMainPage.aspx?ItemNumber=6696&srsltid=AY6E963ZfDXkaX_ROf3w62O9_awuj_mO9Wc1ly5spAFWS6KFXqogB-YF) ($412.80) to [M&K Metal Co.](https://www.mkmetal.net/hot-rolled-steel-sheet-plate) ($563.83) |
| **3.0 mm (11 ga) Hot-Rolled Sheet** | 75 truss & armor plates | **$170 – $205** | [Orlando Aluminum](https://orlandoaluminum.com/product/11-gauge-steel-sheet-metal-hot-roll-4-x-8/) ($170.00) to [King Metals](https://www.kingmetals.com/ECItemMainPage.aspx?ItemNumber=14324&srsltid=AY6E960hbVaxBKxydWQPhP6pZU6MvA9_wqmHtiktqN0uu3mvvhf7Ba-q) ($202.16) |
| **Total Raw Steel Cost** | 162 plates | **$580 – $770** | Before local pickup or LTL freight shipping |

(Note: If you build the compact 24" × 48" version of the [JD's Garage XL CNC Plasma Table](https://jdsgarage.bigcartel.com/product/xl-cnc-plasma-table), every individual plate fits the bed, though you will need to shear or pre-cut each 4' × 8' sheet into four 2' × 4' blanks before loading.)

## 2. Operating, Consumables & Fabrication Costs

Cutting 162 parts involves hundreds of pierces (outer profiles, bolt circles, tab slots, and truss lightening pockets) plus tab-and-slot welding:

- **Plasma Consumables (Nozzles, Electrodes, Swirl Rings)**: **$35 – $65** (roughly 2–3 consumable sets for ~1.5–2 hours of arc-on time across 1/4" and 11 ga steel).

- **Electricity & Compressed Air**: **$5 – $10** (power for the plasma cutter, air compressor, and table motors).

- **Welding Wire/Gas & Grinding Discs**: **$40 – $60** (ER70S-6 MIG wire, shielding gas, flap discs for dross/mill-scale cleanup, and optional primer/paint for the orange and charcoal armor panels).

## 3. Total Cost Summary

| Cost Category | Estimated Cost (USD) |
| :--- | :--- |
| **Raw Mild Steel (Two 4' × 8' Sheets)** | $580 – $770 |
| **Plasma Consumables & Power** | $40 – $75 |
| **Welding & Finishing Supplies** | $40 – $60 |
| **Total Direct Frame Production Cost** | **$660 – $905** |

**Optional Upfront Machine Build Cost**: If you do not yet own the plasma table, JD's Garage estimates **$700 – $1,100** in components plus **$50** for the digital plans (excluding the compatible low-frequency blowback-start plasma cutter itself).

If you'd like to refine this estimate further, let me know:

- Whether you need to factor in **equipment depreciation / plasma cutter purchase**
- If you want to add **powder coating or outsourcing quotes** instead of DIY cutting and welding

---

## Cost of producing a metal frame of a humanoid robot (non-U.S. prices)

> Calculate, what would be the cost of producing a metal frame (the metal skeleton) for a [robot](../../../humanoid-robot-producible-with-CNC-plasma-machine.md) given the attached [CAD-models](../../../../../../../../CAD-models/robot-with-metal-components-CNC-plasma-machine) with a CNC plasma cutting machine (e.g. https://jdsgarage.bigcartel.com/product/xl-cnc-plasma-table, https://www.youtube.com/@jdsgarage701 ) and prices from: ***

Producing the VULCAN-P1 steel frame from your CAD files costs approximately *** (~$209 USD) in consumed sheet metal, or *** (~$498 USD) up front if you must purchase full standard stock sheets from *** (non-US based steel manufacturer, indicated prices are outside U.S.). Including welding wire, plasma consumables, and paint, total DIY frame fabrication runs roughly **$250–$300 USD** (prorated) or **$540–$590 USD** (full stock sheets).

## 1. CAD Cut-List Summary

Per your nesting script, the entire 162-plate robot frame fits onto two **4' × 8' (1219.2 × 2438.4 mm)** mild steel sheets, with every individual part fitting inside the **24" × 48" (610 × 1219 mm)** cutting envelope of a compact [JD's Garage XL CNC Plasma Table](https://jdsgarage.bigcartel.com/product/xl-cnc-plasma-table):

- **6.0 mm (1/4") Structural Steel (`plasma_sheet_6mm_a36`)**: 87 heavy structural plates (pelvis, waist, torso spine/ribs, leg spars, ankle/hip gimbals, shoulder yokes, foot plates) nested on one 4' × 8' sheet (~2.97 m²).
- **3.0 mm (11 ga) Structural & Armor Steel (`plasma_sheet_3mm_11ga`)**: 75 lighter plates (upper arm, forearm, palm/fingers, head/neck, chest/limb armor panels) nested on one 4' × 8' sheet (~2.97 m²).

## 2. Raw Steel Cost (***)

*** stocks 3.0 mm sheets in standard 1250 × 2500 mm format, while 6.0 mm hot-rolled plate is listed in large **1500 × 6000 mm** industrial sheets:


| Material Gauge | CAD Requirement | Caucas Metal Stock Size | Stock Weight | Stock Price (USD) | Effective Cost (USD)* |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 3.0 mm Hot-Rolled | 1 × 4'×8' sheet (2.97 m²) | 3.0 × 1250 × 2500 mm (3.13 m²) | 73.59 kg | ~$66.26 | ~$66.26 |
| 6.0 mm Hot-Rolled | 1 × 4'×8' sheet (2.97 m²) | 6.0 × 1500 × 6000 mm (9.00 m²) | 423.90 kg | ~$432.69 | ~$142.93 (prorated 33%) |
| Total Steel | 162 Plates | — | — | ~$498.95 (full sheets) | ~$209.19 (prorated) |

## 3. Consumables, Hardware & Equipment Context

- **Shop Consumables (~$40–$90 USD)**: Includes plasma torch nozzles/electrodes (cutting 162 parts with hundreds of pierce points for slots and bolt holes), MIG welding wire/shielding gas for tab-and-slot weldments, flap discs for dross cleanup, and charcoal/orange powder coat or enamel paint.

- **Exclusions**: This frame estimate covers only the cut and welded steel skeleton. Actuators, bearings, M6/M8 joint fasteners, wiring, and compute hardware are separate.

- **Machine Amortization (if not yet built)**: Building a [JD's Garage XL CNC Plasma Table](https://www.jdsgaragecnc.com/product/xl-cnc-plasma-table) costs **$50 USD** for plans plus roughly **$700–$1,100 USD** in table components (excluding a compatible low-frequency blowback-start plasma cutter).

Would you like me to:

- Estimate the cost of **M6/M8 fasteners, bearings, and actuators** for the 30 joints
- Break down the **cutting time and gas/power usage** on a plasma table
- Check **local supplier options** for cutting the 6 mm plate to bed size

---

> What would be the weight of the produced robot metal frame (metal skeleton) ?

The net weight of the finished **VULCAN-P1 steel frame** (all 162 cut and welded plates, excluding motors, bearings, and bolts) is approximately **68.0 kg (~150 lbs)**.

## 1. Weight Breakdown by Material Gauge

Using standard A36/mild steel density (7,850 kg/m³), your CAD geometry breaks down as follows:

- **6.0 mm (1/4") Structural Steel (87 plates)**: **~49.3 kg** (~108.6 lbs)
- **3.0 mm (11 ga) Truss & Armor Steel (75 plates)**: **~18.7 kg** (~41.3 lbs)
- **Total Net Skeleton Weight**: **~68.0 kg** (~150 lbs)

*(Note: While the two 4' × 8' raw input sheets weigh **~210 kg** combined before cutting, roughly **142 kg** is removed as skeleton scrap and internal truss/bore cutouts.)*

## 2. Weight Breakdown by Subassembly

| Subassembly | Key Gauges Used | Estimated Weight (kg) | Estimated Weight (lbs) |
| :--- | :--- | :--- | :--- |
| **Legs & Feet (Left + Right)** | Mostly 6.0 mm spars/gimbals + 3.0 mm guards | ~31.1 kg | ~68.6 lbs |
| **Torso & Rear Backpack** | 6.0 mm spine/ribs + 3.0 mm chest & pack | ~14.1 kg | ~31.0 lbs |
| **Pelvis & Waist Turntable** | 6.0 mm chassis/clevises + 3.0 mm shields | ~10.5 kg | ~23.1 lbs |
| **Arms & 3-Finger Grippers (Left + Right)** | 6.0 mm shoulder yokes + 3.0 mm limbs/hands | ~8.9 kg | ~19.6 lbs |
| **Head & 2-DOF Neck** | 100% 3.0 mm plates | ~3.4 kg | ~7.6 lbs |
| **Total Bare Frame** | **162 Plates** | **~68.0 kg** | **~150.0 lbs** |

*(Keep in mind that adding 24+ joint actuators, harmonic/planetary gearboxes, crossed-roller bearings, fasteners, battery pack, and wiring will typically add another **35–55 kg** to the complete assembled robot.)*

Would you like me to:

- Estimate **actuator torque requirements** (e.g., knee, hip, and shoulder pitch) based on these link weights
- Calculate **weight savings** if you switch the 6.0 mm plates to **4.0 mm steel** or **6061-T6 aluminum**
- Compute the **center of mass (CoM)** height in the default `stand` pose

---

> > (Keep in mind that adding 24+ joint actuators, harmonic/planetary gearboxes, crossed-roller bearings, fasteners, battery pack, and wiring will typically add another 35–55 kg to the complete assembled robot.)
>
> Calculate, what the weight would be, if the humanoid robot would be assembled entirely? Including all component that you listed, with nvidia jetson thor for AI compute, a camera (that would be the most suitable for general purpose humanoid robot from https://www.realsenseai.com/products/ ), etc. (assume available components from https://www.yahboom.net/home, https://soldered.com/, https://www.mcmaster.com/, etc. (and stores alike)

The completely assembled VULCAN-P1 **humanoid robot**—including the 162-plate steel skeleton, 26 joint actuators, NVIDIA Jetson Thor compute, RealSense depth vision, battery pack, bearings, and wiring—will weigh approximately **111.6 kg (~246 lbs)** (within a realistic build range of **105–118 kg** depending on battery capacity and actuator selection).


## 1. Best-Fit Vision & Compute Selection

- **Primary Depth Camera — [RealSense D585 Pro](https://www.realsenseai.com/products/) (~0.35 kg)**: Built specifically for humanoids and physical AI, it features a wide **120° × 100° global shutter**, integrated IMU, dual IR projectors, and a 10 cm to 10 m+ range that handles both whole-body navigation and close-range grasping. (Alternative: the [RealSense D455](https://www.realsenseai.com/products/) at **0.38 kg** if you prefer standard USB 3.1 over GMSL2).
- **AI Compute — NVIDIA Jetson AGX Thor (~1.94 kg)**: The full Jetson Thor Developer Kit (module + reference carrier board + active thermal assembly) weighs **1.94 kg**, or ~0.65–0.85 kg if using a bare Thor T5000 module on a compact third-party carrier board like the AVerMedia D331 (0.25 kg PCB) with a custom heatsink.

## 2. Full Assembled Weight Breakdown

Based on the joint bore/BCD sizes defined in your CAD (`BORE_HIP`, `BORE_WAIST`, `BORE_SHOULDER`, `BORE_ELBOW`, `BORE_WRIST`, `BORE_FINGER`), here is the component mass tally:


| Subsystem | Selected Components & Reference Sources | Qty | Weight (kg) | Weight (lbs) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Metal Skeleton** | 162 CNC plasma-cut plates (87 × 6.0 mm + 75 × 3.0 mm steel) | 162 | **68.00 kg** | **149.9 lbs** |
| **2. Joint Actuators (26 Motors)** | - **Legs & Waist (14 DOF)**: High-torque QDD planetary actuators (~140–170 Nm peak, e.g., CubeMars AKE90-8 / Kikobot QD06 @ ~1.40–1.45 kg)<br>- **Arms (8 DOF)**: Medium QDD actuators (shoulder/elbow/wrist @ ~0.65 kg avg, e.g., AKE80-8 / AKE60-8)<br>- **Neck (2 DOF)**: Compact QDD/servo actuators (~0.35 kg each)<br>- **3-Finger Grippers (2 coupled)**: Linear/rotary micro-actuators (~0.25 kg per hand) | 14<br>8<br>2<br>2 | **26.20 kg**<br>(19.80 kg)<br>(5.20 kg)<br>(0.70 kg)<br>(0.50 kg) | **57.8 lbs** |
| **3. Bearings & Fasteners** | Crossed-roller / thin-section joint bearings + M6/M8 alloy steel bolts, washers, locknuts & dowel pins (McMaster-Carr) | ~350+ | **4.60 kg** | **10.1 lbs** |
| **4. Compute & Sensors** | - NVIDIA Jetson AGX Thor Dev Kit (1.94 kg)<br>- RealSense D585 Pro depth camera (~0.35 kg)<br>- Auxiliary Electronics: Yahboom ROS2 IMU/LiDAR/CAN-FD hub + Soldered Qwiic sensor breakouts & status LEDs (~0.25 kg) | 1<br>1<br>Lot | **2.54 kg** | **5.6 lbs** |
| **5. Battery & Power System** | - **48V 20Ah (~1 kWh) LiFePO4 / Li-ion pack** sized for a ~110 kg bipedal load (~7.50 kg)<br>- **Power Distribution & Harness**: BMS, DC-DC buck converters (48V->19V/12V/5V), e-stop relay, and heavy-gauge silicone CAN/power wiring (~2.80 kg) | 1<br>Lot | **10.30 kg** | **22.7 lbs** |
| **Total Assembled Robot** | **Complete Operational Humanoid** | — | **~111.64 kg** | **~246.1 lbs** |

## 3. Key Engineering Takeaway

Because the **68.0 kg steel frame** accounts for **~61% of the robot's total mass**, dynamic walking will push standard quasi-direct-drive (QDD) knee and hip-pitch actuators near their thermal limits. If you plan to make it walk dynamically rather than stand or perform upper-body manipulation on a gantry, consider replacing the 6.0 mm steel plates in the legs and pelvis with **6061-T6 aluminum** (cutting frame weight by ~35–40 kg down to **~75 kg total**).

Would you like me to:

- Calculate the **total BOM cost** across actuators, Jetson Thor, RealSense D585 Pro, and hardware
- Check **peak knee and hip torque requirements** for a **111.6 kg** robot during a squat or stride
- Compare **weight and cost** if the 6.0 mm plates are cut from **aluminum** instead of mild steel

---

> The completely assembled VULCAN-P1 humanoid robot—including the 162-plate steel skeleton, 26 joint actuators, NVIDIA Jetson Thor compute, RealSense depth vision, battery pack, bearings, and wiring—will weigh approximately 111.6 kg (~246 lbs) (within a realistic build range of 105–118 kg depending on battery capacity and actuator selection).
>
> Given the suggested build, how much weight could it handle (e.g. for lifting weights, moving physical objects in space) ?

With the suggested build (~111.6 kg total robot weight using QDD actuators), the VULCAN-P1 can lift approximately **6 to 10 kg (13–22 lbs) per arm**—or **12 to 18 kg (26–40 lbs) with both arms together**—when holding objects close to its chest, dropping to roughly **3 to 5 kg (7–11 lbs) per arm** at full horizontal reach.

However, **dynamic walking stability and gripper friction**—not just arm motor torque—will be your primary bottlenecks when moving heavy objects.

## 1. Payload Capacity by Lifting Scenario

Based on your CAD's exact arm geometry (**280 mm upper arm + 260 mm forearm + ~100 mm palm/gripper = ~640 mm total reach**) and the medium QDD actuators sized for `BORE_SHOULDER` (24 mm) and `BORE_ELBOW` (20 mm), here is what the robot can physically handle:

| **Manipulation Scenario** | **Single-Arm Limit** | **Dual-Arm (Bimanual) Limit** | **Primary Bottleneck** |
| :--- | :--- | :--- | :--- |
| **Static Hold Close to Torso** (elbows bent 90°, upper arms vertical) | **~8–10 kg** (18–22 lbs) | **~15–18 kg** (33–40 lbs) | Gripper friction & elbow continuous torque |
| **Full Horizontal Arm Extension** (arms straight out at 90° forward, ~0.64 m lever) | **~3.5–5 kg** (8–11 lbs) | **~7–10 kg** (15–22 lbs) | Shoulder pitch peak torque (~35–45 Nm) & forward tipping |
| **Dynamic Walking While Carrying** (moving objects across a room) | **~3–4 kg** (7–9 lbs) | **~5–8 kg** (11–18 lbs) | **Knee/hip thermal limits & ankle tip-over margin** |
| **Pushing / Sliding Carts or Crates** (horizontal force at waist height) | **~10–15 kgf** | **~20–30 kgf** | Foot sole traction on floor & ankle pitch torque |

## 2. Why These Limits Exist (4 Physical Bottlenecks)

**1. Shoulder & Elbow Lever Arm (`arm.py`):**

  - Each bare steel arm + actuators weighs **~7.3 kg** with a center of mass roughly **0.28 m** from the shoulder pitch axis. Just holding its own arm straight out requires **~20 Nm** of torque.

  - With typical medium QDD shoulder actuators (~40–50 Nm peak, ~18–22 Nm continuous), you have roughly **20–30 Nm of spare peak torque**, which translates to **3.5–5 kg** at a **0.64 m** lever arm—and less for sustained holds before the motor overheats.

**2. Smooth Steel Gripper Friction (`build_finger_plate`):**

  - Your 3-jaw interdigitating fingers are flat-cut **3.0 mm steel** with no high-friction elastomer pads. Bare steel-on-steel or steel-on-plastic has a low coefficient of friction (μ ≈ 0.15–0.25).

  - Unless you bolt **vulcanized rubber or silicone grip pads** onto the M6 holes on the finger pads (`HOLE_M6` at `zp - 28` and `zp - 48`), smooth objects heavier than **3–5 kg** will slip out of the pinch grasp even if the arm can lift them.

**3. Whole-Body Tipping & Foot Footprint (`foot.py`):**

  - Your sole plate spans **250 mm front-to-back** (`Y = -158` to `+92 mm`, with **158 mm** ahead of the ankle center).

  - Because the robot already weighs **111.6 kg**, holding a **15 kg** load **0.50 m** in front of the ankles shifts the combined Center of Mass (CoM) forward by **~60 mm**—eating up nearly **40% of your forward toe stability margin** before taking a single step.

**4. Leg Thermal Overhead During Walking (`leg.py`):**

  - Carrying a **10 kg** box brings total system weight to **~122 kg**. During a single-leg stance phase in walking or crouching (crouch state at 84° knee flexion), knee pitch actuators experience **130–160 Nm** of torque, leaving little thermal headroom for prolonged walking with heavy loads.

  
## 3. Easy Upgrades to Double Payload Capacity

- **Add Rubber Gripper Pads**: Bolt textured polyurethane or silicone pads to the existing M6 holes on `hand_finger_front`, `hand_finger_rear`, and `hand_thumb` to triple grip friction.
- **Use Harmonic Drive Actuators at the Shoulders**: Swapping the shoulder pitch joints to compact strain-wave (harmonic) actuators (e.g., ~80–100 Nm peak in a similar ~0.8 kg package) raises full-reach lifting capacity to **~10–12 kg per arm** without overheating.
- **Bolt a Counterweight or Heavy Battery at the Rear**: Placing the **7.5 kg battery pack** inside the rear backpack (`torso_backpack`) naturally offsets forward arm payloads and improves bimanual lifting stability.

Would you like me to:

- Calculate the exact **joint-by-joint torque table** (shoulder, elbow, hip, knee, ankle) for lifting a specific target weight
- Recommend **specific commercial QDD or harmonic actuators** that match your CAD's `BCD_SHOULDER` (58 mm) and `BCD_HIP` (96 mm) bolt patterns
- Estimate the **total BOM cost** for the complete assembled robot

---

> > Because the 68.0 kg steel frame accounts for ~61% of the robot's total mass, dynamic walking will push standard quasi-direct-drive (QDD) knee and hip-pitch actuators near their thermal limits. If you plan to make it walk dynamically rather than stand or perform upper-body manipulation on a gantry, consider replacing the 6.0 mm steel plates in the legs and pelvis with 6061-T6 aluminum (cutting frame weight by ~35–40 kg down to ~75 kg total).
>
>
> If the weight of the frame was optimized to the suggested ~75 kg total, how much weight could the robot handle (e.g. for lifting weights, moving physical objects in space) ?

Reducing the total robot mass from **111.6 kg** to **~75 kg** increases dynamic walking payload capacity by roughly **60–80%**—allowing the robot to carry **10 to 15 kg (22–33 lbs)** while walking across a room—while keeping stationary arm lifting capacity at roughly **7 to 12 kg (15–26 lbs) per arm** (or **15 to 22 kg bimanually**).

Cutting **~36.6 kg** out of the legs, pelvis, and structural plates relieves the lower-body thermal bottleneck, though arm reach torque and foot balance still set the upper ceiling.

## 1. Payload Comparison: 111.6 kg (All-Steel) vs. 75 kg (Aluminum-Optimized)

| **Manipulation Scenario** | **111.6 kg Steel Build** | **75 kg Optimized Build** | **Why It Changes** |
| :--- | :--- | :--- | :--- |
| **Dynamic Walking While Carrying** *(moving objects across a room)* | 5–8 kg (bimanual) | 10–15 kg (22–33 lbs) | **Biggest gain**: Legs shed ~25 kg of dead weight, freeing knee/hip thermal & torque headroom. |
| **Static Hold Close to Torso** *(elbows bent 90°, upper arms vertical)* | 15–18 kg (bimanual) | 18–22 kg (40–48 lbs) | Lighter torso/legs give better stance margin; limited mainly by elbow torque & grip pads. |
| **Full Horizontal Arm Extension** *(arms straight out at 90°, ~0.64 m lever)* | 3.5–5 kg (per arm)<br>7–10 kg (bimanual) | 4.5–6 kg (per arm)<br>9–12 kg (bimanual) | Slight gain (~1 kg/arm) from lighter aluminum shoulder/arm links; still limited by shoulder pitch torque (~40–50 Nm). |
| **Squat / Floor Pickup (`crouch` pose)** *(lifting a box from low height)* | ~5 kg (knees near peak limit) | 12–16 kg (26–35 lbs) | Knee pitch actuators no longer spend 80% of their torque just lifting the heavy steel torso/pelvis. |

## 2. How the 75 kg Optimization Shifts the Bottlenecks

- **Massive Leg & Squat Headroom**: In the all-steel build, the legs, feet, and pelvis alone weigh **~41.6 kg**. Switching those 6.0 mm steel plates to **6061-T6 aluminum** (density 2,700 kg/m³ vs. 7,850 kg/m³—65% lighter) drops lower-body frame weight to ~14.5 kg. Your knee and hip QDD actuators (~140–170 Nm) now have **~45–55 Nm of spare torque per leg** during walking and crouching.
- **Faster CoM Shift (Watch Tipping)**: Because the robot itself is 33% lighter (**75 kg** instead of **111.6 kg**), a heavy **15 kg** object held out front pulls the combined Center of Mass forward more aggressively (~85 mm shift at 0.50 m reach vs. ~60 mm on the 111.6 kg build). Keeping the **7.5 kg battery pack** mounted in the rear backpack (torso_backpack) becomes essential as a counterweight.
- **Arm Motors Still Cap Extended Reach**: Even with aluminum arm plates, each complete arm + actuators still weighs ~5.8–6.2 kg (most of the mass is in the motors, not the 3.0 mm sheet metal). To lift **15+ kg at full arm extension**, you would still need higher-ratio harmonic/strain-wave actuators (~80–100 Nm) at the shoulder pitch joints rather than standard QDD motors.

## 3. Practical Build Note for Aluminum Conversion

If you switch the 6.0 mm steel plates to 6.0 mm 6061-T6 aluminum:

- **Cutting**: A standard air plasma cutter can cut 6.0 mm aluminum, though dross/bevel is slightly rougher than mild steel (using nitrogen or clean dry air helps).
- **Joining**: Aluminum cannot be MIG-welded to steel, and 6061-T6 loses temper strength if welded without heat treatment. Instead of welding the tab-and-slot joints, use **bolted gusset brackets**, **cross-pinned tabs**, **or structural epoxy + M5/M6 fasteners**—or keep **3.0 mm mild steel** for welded subassemblies and use **6061-T6 aluminum** for bolted clevis plates and spars.

Would you like me to:

- Identify which exact plates in your CAD give the highest weight savings if switched to aluminum while keeping weldable steel joints elsewhere
- Calculate the updated steel + aluminum material cost from local suppliers
- Size the exact shoulder and knee actuator torque specs needed for a 15 kg bimanual lift-and-walk target

---

> > Reducing the total robot mass from 111.6 kg to ~75 kg increases dynamic walking payload capacity by roughly 60–80%—allowing the robot to carry 10 to 15 kg (22–33 lbs) while walking across a room—while keeping stationary arm lifting capacity at roughly 7 to 12 kg (15–26 lbs) per arm (or 15 to 22 kg bimanually).
>
> What could the maximum weight that the robot could handle be (e.g. for lifting weights, moving physical objects in space), given all possible upgrades? e.g. choosing better / more powerful actuators, motors, components, etc.?

With maximum-tier upgrades—such as **100:1 harmonic/strain-wave actuators**, a **rear-mounted heavy counterweight battery**, **high-friction gripper pads**, and keeping the **high-strength steel frame** (which actually *helps* prevent tipping when lifting heavy loads)—the VULCAN-P1 can handle up to **25 to 35 kg (55–77 lbs) bimanually** (or **12 to 18 kg per arm**) during stationary lifts, and **15 to 22 kg (33–48 lbs)** while walking slowly.

Beyond **~35 kg**, the robot will physically tip over onto its toes regardless of how strong the motors are, unless you bolt the feet to the floor or lengthen the sole plates.

## 1. Maximum Upgraded Payload by Scenario

Assuming you upgrade the joints to industrial-grade harmonic/cycloidal actuators (while preserving your CAD's existing `BCD_HIP`, `BCD_SHOULDER`, and `BCD_ELBOW` mounting footprints):

| **Manipulation Scenario** | **Standard QDD Build (~75 kg Al)** | **Max-Upgraded Build (~95–105 kg)** | **Absolute Physical Ceiling** |
| :--- | :--- | :--- | :--- |
| **Static Hold Close to Torso** *(elbows bent 90°, load against chest)* | **18–22 kg** *(bimanual)* | **28–35 kg** *(62–77 lbs)* | **Forward tip-over margin** (`Y = -158 mm` toe edge) & M6/M8 shear bolts |
| **Full Horizontal Arm Extension** *(arms straight out at 90°, ~0.64 m lever)* | **9–12 kg** *(bimanual)* | **14–18 kg** *(31–40 lbs)* | **Tipping moment** (~18 kg at 0.64 m shifts CoM past the toes) |
| **Walking While Carrying** *(slow, controlled gait)* | **10–15 kg** *(bimanual)* | **15–22 kg** *(33–48 lbs)* | **Ankle pitch torque** & single-leg stance balance |
| **Gantry / Floor-Bolted Industrial Arm Mode** *(feet anchored, no tip-over limit)* | *~22 kg (bimanual)* | **40–50 kg** *(88–110 lbs)* | **3.0 mm arm truss buckling** & `BORE_ELBOW` / `BORE_WRIST` shaft shear |


## 2. The 5 Upgrades Required to Hit This Ceiling

**1. Swap QDD Motors for Harmonic/Cycloidal Actuators:**

  - **Shoulders & Elbows**: Replace ~45 Nm QDD motors with **100:1 strain-wave (harmonic) actuators** (e.g., Harmonic Drive FHA-C / eRob80H or 90H series). In a similar ~0.9–1.3 kg footprint that fits your `BCD_SHOULDER` (58 mm) pattern, these deliver **90 to 130 Nm of peak torque**—enough to hold **15+ kg per arm** at full extension without overheating.

  - **Hips, Knees & Ankles**: Upgrade `BCD_HIP` (96 mm) joints to **250–350 Nm cycloidal or high-ratio planetary/harmonic actuators** (e.g., Unitree B2/H1-class or industrial 100:1 drives) so the knees and ankles can support ~100 kg of robot + 30 kg of payload during single-leg stance.

**2. Use Steel as a Deliberate Counterweight (Keep the Heavier Frame):**

  - For maximum lifting, **a heavier robot is more stable**. Keeping the **68 kg steel frame** (or steel lower body + aluminum arms) and mounting a **12–15 kg high-capacity battery pack** in the rear backpack (`torso_backpack` at `Y = +108 mm`) shifts the resting Center of Mass backward, giving you an extra **~10–12 kg** of forward lifting capacity before the heels lift off the ground.

**3. Replace the 3-Finger Gripper Actuation with a Power-Screw / High-Ratio Drive + Rubber Pads:**

  - Your CAD's `BORE_FINGER` (8.0 mm) and 3.0 mm steel jaws (`arm.py`) can easily survive **500+ N** of clamping force, but a tiny direct-drive micro-motor will slip.

  - Drive the coupled `gear_pair` linkage using a **lead-screw / ball-screw linear actuator** or a **worm-gear motor** (which is self-locking and draws zero power while holding), and bolt **high-friction polyurethane pads** (`Shore 70A–80A`) into the existing `HOLE_M6` ports on the fingers.

**4. Upgrade Fasteners to Grade 12.9 Alloy Steel + Precision Dowel Pins:**

  - Under a 35 kg load, dynamic shock loads on the shoulder yoke (`BCD_SHOULDER`, 6× M8) and hip clevises (`BCD_HIP`, 6× M8) increase sharply. Use **ISO Class 12.9 socket head cap screws** with **hardened steel dowel pins** in the clevis plates so shear loads aren't carried solely by bolt threads.

**5. Reinforce the Wrist Deck & Rotor (`arm.py`):**

  - In `arm.py`, `forearm_wrist_deck` and `hand_wrist_rotor` step down to `4× M6` on a `36 mm` bolt circle (`BORE_WRIST_EFF = 16.0 mm`). Switching these two 3.0 mm plates to **6.0 mm steel** (using your heavy sheet) prevents plate flexing when twisting or hoisting 25+ kg loads.

## 3. Why ~35 kg Is the Hard Limit (Even With Infinite Motor Torque)

Your foot sole plate (`foot.py`) extends **158 mm forward** from the ankle center (`Y = -158 mm`) and **92 mm backward** (`Y = +92 mm`).

- If a **100 kg** robot holds a **35 kg** object at **0.45 m** in front of its ankles, the combined Center of Mass moves forward by:
\(\Delta Y=\frac{35\text{\ kg}\times 450\text{\ mm}}{100\text{\ kg}+35\text{\ kg}}\approx 117\text{\ mm}\)

- Leaving only **41 mm** of margin before the CoM crosses the front edge of the toes (`158 mm`) and the robot tips forward—meaning any sudden stop or step while carrying >22–25 kg will cause a forward fall unless you extend the toe plate length in `foot.py`.

Would you like me to:

- Recommend **specific high-torque harmonic/cycloidal actuator models** (with prices and weights) that match your CAD's bolt circles
- Calculate the **exact sole plate extension** needed in foot.py to safely lift 40–50 kg without tipping
- Estimate the **total cost** of this max-upgraded high-payload build

---

> The initial Overall Envelope was560 × 299 × 1,724 mm. What if the robot would be bigger, e.g. height of the robot would be 2 meters (assume all other components scaled accordingly) ? What would be the weight of the metal frame then? (The robot could have better specs due to being able to include more/bigger components?). What could the maximum weight that the robot could handle be (e.g. for lifting weights, moving physical objects in space), given all possible upgrades? e.g. choosing better / more powerful actuators, motors, components, etc.?

Scaling the VULCAN-P1 up to **2,000 mm (2.0 m)**—a **1.16× linear scale factor**—increases the bare steel skeleton weight to roughly **80 to 90 kg** (or **~106 kg** if plate thicknesses also scale 1.16×) and raises total assembled robot mass to **~135–155 kg**. With maximum-tier industrial harmonic/cycloidal actuators and upgraded electronics, a 2.0 m build can handle **45 to 60 kg (99–132 lbs) bimanually** in stationary lifts and **25 to 35 kg (55–77 lbs)** while walking.


## 1. Geometric & Frame Weight Scaling (1.724 m → 2.000 m)

Scaling uniformly by \(s = \frac{2000}{1724} \approx 1.160\):
- **New Overall Envelope: 650 × 347 × 2,000 mm**
- **New Arm Reach**: Upper arm (~325 mm) + forearm (~302 mm) + hand (~116 mm) = **~743 mm** per arm.
- **New Foot Sole Footprint**: **290 mm** front-to-back (`Y = -183 mm` toe to `+107 mm` heel), giving **25 mm** more forward anti-tip leverage than the 1.724 m build.
Because plate area scales by s² (1.16² ≈ 1.346×), the bare frame weight depends on whether you keep standard sheet gauges or step up to thicker plates:

| Frame Gauge Strategy | Scaling Law | Bare Skeleton Weight | CNC Plasma Bed Fit (24" × 48") |
| :--- | :--- | :--- | :--- |
| **Keep Standard 6.0 mm & 3.0 mm Gauges** (recommended) | Area scales 1.346×, thickness constant | **~91.5 kg** *(~202 lbs)* | **All 162 plates still fit** (largest part grows from ~470 mm to ~545 mm, still < 610 mm bed width). |
| **Keep Standard Gauges + Extra Truss Pockets** (weight-optimized) | Area scales ~1.22× net | **~83.0 kg** *(~183 lbs)* | Fits 24" × 48" bed; easily offset by larger actuator housings. |
| **Full Isometric Scaling (7.0 mm & 3.5 mm plates)** | Volume scales 1.16³ ≈ 1.561× | **~106.2 kg** *(~234 lbs)* | Requires non-standard metric plate stock (~7 mm) and adds unnecessary dead weight. |

## 2. Full Assembled Weight at 2.0 m (Max-Spec Build)

The larger torso (torso_backpack grows to ~250 × 175 × 300 mm) and larger joint clevises allow you to fit **110–142 mm frame-size harmonic/cycloidal actuators** and a **48V–72V, 2.0–2.5 kWh battery pack**:

- **Steel Skeleton (6.0 mm & 3.0 mm gauges)**: ~88.0 kg
- **26 Upgraded Industrial Actuators**: ~36.5 kg *(140–180 Nm harmonic arms; 350–500 Nm cycloidal/harmonic legs & waist)*
- **Battery Pack & High-Current Bus (48V/72V 2.2 kWh)**: ~15.5 kg *(mounted in the rear backpack as a counterweight)*
- **Compute, Vision & Wiring (Jetson AGX Thor + RealSense D585 Pro + dual-redundant CAN-FD/EtherCAT)**: ~7.5 kg *(including M8/M10 Class 12.9 fasteners & crossed-roller bearings)*
- **Total Assembled Robot Mass: ~147.5 kg (~325 lbs)**

## 3. Maximum Upgraded Payload Capacity (2.0 m Build)

With larger actuator bolt circles (`BCD_HIP` growing from 96 mm to ~112 mm, `BCD_SHOULDER` from 58 mm to ~68 mm), a heavier 147.5 kg base, and a 183 mm forward toe margin:

| **Manipulation Scenario** | **Max-Upgraded 1.724 m Build (~100 kg)** | **Max-Upgraded 2.000 m Build (~147.5 kg)** | **Primary Bottleneck at 2.0 m** |
| :--- | :--- | :--- | :--- |
| **Static Hold Close to Torso** *(elbows bent 90°, load against chest)* | **28–35 kg** *(bimanual)* | **45–60 kg** *(99–132 lbs)* | Forward tip-over limit (`Y = -183 mm` toe edge) & M8/M10 clevis shear |
| **Full Horizontal Arm Extension** *(arms straight out, ~0.74 m lever)* | **14–18 kg** *(bimanual)* | **22–28 kg** *(48–62 lbs)* | **Tipping moment** (~26 kg at 0.74 m shifts CoM to the toe edge) & ~160 Nm shoulder torque |
| **Walking While Carrying** *(slow, controlled industrial gait)* | **15–22 kg** *(bimanual)* | **25–35 kg** *(55–77 lbs)* | Ankle pitch continuous torque & dynamic single-leg balance |
| **Gantry / Floor-Bolted Industrial Mode** *(feet anchored, no tipping)* | **40–50 kg** *(bimanual)* | **65–80 kg** *(143–176 lbs*) | 3.0 mm arm truss buckling & wrist/elbow shaft shear |

## 4. Key Trade-Offs of Scaling to 2.0 Meters

- **Better Component Packaging & Thermal Mass**: The larger torso and limb cavities easily accommodate dual-battery hot-swap packs, liquid or high-airflow cooling for the Jetson Thor and leg drivers, and larger crossed-roller bearings that handle heavy radial/moment loads without slop.
- **Higher Sheet Count**: Because part area increases by **35%**, the 162 plates will no longer fit onto just two 4' × 8' sheets—you will need roughly **three 4' × 8' sheets** (two 6.0 mm sheets and one-and-a-half 3.0 mm sheets), raising raw steel cost **(~$280–$350 USD)** prorated.
- **Higher Fall Energy & Actuator Cost**: A 147.5 kg, 2.0 m tall steel robot carries significantly higher kinetic energy if it falls, and stepping up from 90 mm to 120–140 mm industrial harmonic/cycloidal actuators roughly **doubles actuator cost** compared to the 1.724 m build.

Would you like me to:

- Calculate the **updated CNC nesting sheet count and Caucas Metal steel cost** for the 2.0 m scaled frame
- Specify the **exact harmonic/cycloidal actuator models and torque ratings** for each joint at 2.0 m scale
- Identify **which 3.0 mm plates (like the wrist deck and arm spars) should be thickened to 6.0 mm** to safely handle 50+ kg loads
