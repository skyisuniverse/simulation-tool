# NEMA

From conversation with Gemini on [NEMA](https://share.google/aimode/VVc3FOC9Z2osUeTOq)

A **NEMA stepper motor** is **a stepper motor built to physical mounting standards set by the National Electrical Manufacturers Association (NEMA)**. The number in the name (like NEMA 17 or NEMA 23) roughly indicates the faceplate width in tenths of an inch—so NEMA 17 is about 1.7 inches (~42 mm) square—and locks in the bolt pattern and pilot dimensions so motors with the same frame size can swap onto the same mount.

## What NEMA Does—and Doesn't—Define

- **Defines mounting dimensions**: Faceplate size, mounting hole spacing, and pilot diameter. [NEMA stepper motor sizes chart and selection guide | ASPINA](https://us.aspina-group.com/en/learning-zone/columns/what-is/033/), [NEMA Stepper Motor Sizes, Specifications, and Frame Size Chart Explained](https://jlcmc.com/blog/nema-stepper-motor-sizes)
- **Does not set motor length or torque**: Two NEMA 17 motors can have very different body lengths ("can" lengths), current ratings, step angles (commonly 1.8° or 0.9°), and holding torques. [Amazon.com : nema stepper motor](https://www.amazon.com/nema-stepper-motor/s?k=nema+stepper+motor), [NEMA Stepper Motors - NEMA Steppers  | Electromate Inc](https://www.electromate.com/mechatronic-automation/mechatronic-automation-components/stepper-motors/nema-stepper-motors/)
- **Does not lock in shaft or wiring details**: Shaft diameter (e.g., 5 mm vs. 6.35 mm vs. 8 mm), flat/D-shaft/keyway features, and connectors (bare leads, JST, Molex, or terminal boxes) vary by model. [Stepper Motor | Nema 8 to Nema 42 Motors | StepperOnline](https://www.omc-stepperonline.com/stepper-motor)

## Common NEMA Frame Sizes

- **NEMA 8 – 11 (~20–28 mm)**: Micro/compact frames for small robotics, instruments, and light positioning.
- **NEMA 14 – 17 (~35–42 mm)**: Very common in desktop 3D printers, extruders, light linear stages, and small CNC/robotics builds.
- **NEMA 23 – 24 (~57–60 mm)**: Popular step up for desktop CNC routers, mills, laser cutters, and heavier axes.
- **NEMA 34 – 42 (~86–110 mm)**: Larger industrial frames for heavy CNC machinery and higher-torque drives.

## Quick Selection Tips

- **Match the mount and bore**: Confirm bolt-hole spacing (e.g., 31 mm diagonal on NEMA 17 vs. 47.1 mm on NEMA 23) and match your pulley/coupler bore to the exact shaft diameter.
- **Check electrical specs separately**: Pair the motor's rated current (amps) and inductance with a compatible stepper driver and power supply, and use wire gauge sized for the current.

For more on frame specs and selection, see the [NEMA Stepper Sizes Guide from MotorMicro](https://www.motormicro.com/the-complete-guide-to-nema-stepper-motor-sizes-from-nema-8-to-nema-34) or browse options on [Electromate's NEMA Stepper Motors page](https://www.electromate.com/mechatronic-automation/mechatronic-automation-components/stepper-motors/nema-stepper-motors/).

---


## NEMA 23

From conversation with Gemini on [NEMA 23](https://share.google/aimode/obpnAI2ru6GeIe9JU)

A **NEMA 23** is **a standard frame size (not a model or torque rating) for motors—most commonly stepper motors—with a mounting faceplate roughly 2.3 × 2.3 inches (about 57 × 57 mm)**. It sets the physical mounting footprint and bolt pattern, while torque, current draw, and speed depend on the specific motor length and winding. You can read more about how [NEMA 23 stepper motors compare to NEMA 17 and NEMA 34 on MOONS' Industries](https://www.moonsindustries.com/article/nema-23-vs-nema-17-and-vs-nema-34).

## Key Specs & Traits

- **Faceplate size**: ~2.3 × 2.3 in (56.4–57 mm square)
- **Typical step angle**: 1.8° (200 full steps per revolution), often microstepped via a driver
- **Holding torque**: Varies widely by body length and series—commonly roughly 0.6 to 3.4 N·m (around 85–480 oz·in) for standard/high-torque models
- **Typical current & drive**: Often ~2.8A–3A+ per phase on common CNC motors; requires a dedicated constant-current/chopper stepper driver rather than wiring directly to a power supply.

## Common Uses

- **CNC routers & milling/engraving machines**: Popular step up from NEMA 17 when you need stronger holding torque and higher load capacity on axes, lead screws, or belts.
- **Automation, packaging & robotics**: Medium-duty positioning axes and actuators.

Are you looking into **NEMA 23** for 
- a **CNC build or upgrade**, 
- **motor/driver selection**, 
- or **CAD/mechanical mounting**? 

Let me know your 

- **target torque or load**, 
- **drive voltage/controller**, 
- or **axis/mechanism type** 

so I can help narrow down specs or parts.
