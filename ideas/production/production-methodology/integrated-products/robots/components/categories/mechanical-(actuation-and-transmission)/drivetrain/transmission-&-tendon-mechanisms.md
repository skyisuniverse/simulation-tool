# Transmission & Tendon Mechanisms

From conversation with Gemini on [Transmission & Tendon Mechanisms](https://share.google/aimode/H5BY7jWYGIYwD0Xsz)

> are **Transmission & Tendon Mechanisms** 
> 
> (: Timing belts, linkages, four-bar mechanisms, and synthetic tendons (e.g., Dyneema) that route power from motors to distal joints—especially critical in slim forearms and fingers.) 
> 
> a part of actuation category or drivetrain category in the context of humanoid robot components? or other?

**Transmission & Tendon Mechanisms are classified under the Mechanical / Drivetrain category, which functions as a sub-domain of the broader Actuation system.**

In humanoid robotics, engineers separate the **source** of power from the **delivery** of power:

- **Actuation (The Power Source)**: Strictly refers to the prime movers—the electric motors, motor drivers/inverters, and encoders that convert electrical energy into raw mechanical rotation or linear force.

- **Drivetrain / Transmission (The Power Delivery)**: Includes timing belts, linkages, four-bar mechanisms, gearboxes, ball screws, and synthetic tendons (like Dyneema). Their job is to route, redirect, or multiply that raw motor torque from a heavy, proximal area (like the upper arm or forearm) out to a slim, distal joint (like a wrist or finger).

## How Engineering BOMs Organize Them

Depending on how granular your Bill of Materials (BOM) is, teams generally categorize these components in one of two ways:

| BOM Structure | Category Name | What Goes Inside |
| :--- | :--- | :--- |
| **High-Level (Broad)** | **Actuation** | Motors, drivers, gearboxes, belts, linkages, tendons, and joint bearings combined into one master group. |
| **Granular (Subsystem)** | **Drivetrain / Transmission** | Separated from **Motors/Electronics**. Groups all physical power-transfer hardware (belts, pulleys, tendons, linkages, gearheads) together because they share mechanical maintenance, tensioning, and CAD assembly workflows. |

**Practical Rule of Thumb**: If you are organizing your robot's architecture for CAD, procurement, or simulation, put **motors and drivers** under **Actuation (or Mechatronics)**, and keep **belts**, **linkages**, and **tendons** under **Mechanical / Drivetrain**. This keeps electrical/control integration cleanly separated from mechanical assembly and tensioning.

If you are organizing a BOM or CAD assembly tree for your build, let me know:

- **Which joints** you are designing (e.g., dexterous hands, wrists, or leg linkages)
- **Your preferred CAD/BOM granularity** (high-level vs. subsystem-level)

I can help map out a clean category structure for your full parts list.
