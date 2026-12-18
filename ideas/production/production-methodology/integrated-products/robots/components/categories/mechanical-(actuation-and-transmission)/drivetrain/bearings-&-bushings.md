# Bearings & Bushings


## are Bearings & Bushings a part of actuation or drivetrain category

From conversation with Gemini on [whether Bearings & Bushings are a part of actuation or drivetrain category](https://share.google/aimode/lb6mPmHzdJXM37T6B)

> are Bearings & Bushings
> 
> (: Crossed-roller bearings, angular contact bearings, and low-friction bushings that handle high radial, axial, and moment loads at every joint.) 
>
> a part of actuation category or drivetrain category in the context of components of a humanoid robot?

**Bearings & bushings fit better in the drivetrain (transmission/motion-support) category than in actuation**, though in modern humanoid joints they sit right on the boundary—especially when integrated inside a joint module.

### Why drivetrain is the cleaner home

- **What drivetrain covers**: The mechanical path that guides, constrains, and transmits motion—reducers/gearboxes, screws, linkages, shafts, and the bearings that support them.
- **What bearings & bushings actually do**: They don't generate force or torque on their own; they maintain alignment, stiffness, and low-friction rotation while reacting radial, axial, and moment loads.
- **Role-based nuance**: Internal rotor, wave-generator, and lead-screw support bearings belong squarely to the mechanical power-transfer path, while main output bearings bridge the drivetrain to the surrounding frame. You can see this split mapped out in the [Humanoid Robot Joint Bearings Guide](https://humanoid.guide/bearings-humanoid-robot-joints/) and [the Crossed Roller vs. Angular Contact Bearings Comparison](https://humanoidjoint.com/blog/crossed-roller-bearings-vs-angular-contact-humanoid-joints).

### When people still group them under actuation

- **BOM / module packaging**: On a bill of materials for quasi-direct-drive or harmonic joint modules, the output crossed-roller bearing is often bundled with the motor, reducer, encoder, and inverter as one "actuator" line item.

- **Non-motorized joints & linkages**: Plain bushings and rod-end bearings in fingers or dog-bone linkages are usually tracked as drivetrain/linkage hardware rather than actuators.

For a clean BOM taxonomy, keep **actuation** focused on torque/force generators (motors, drives, brakes) and **drivetrain** on reducers, screws, linkages, and bearings—just expect some overlap on integrated joint assemblies.

If you share your **top-level BOM categories** (for example, whether you also have a separate **structure** or **sensors** bucket), I can map out **where each bearing type**—output, internal reducer, screw-support, and bushing—should live for cleanest tracking.

---

[are Bearings & Bushings a component of structural-(skeleton)-(frame) or mechanical category?](https://share.google/aimode/jrU9rjlkXNqexUuSc)

...
