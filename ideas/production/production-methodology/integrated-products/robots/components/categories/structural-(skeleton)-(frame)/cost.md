# Cost

## Cost of producing a metal frame of a humanoid robot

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
