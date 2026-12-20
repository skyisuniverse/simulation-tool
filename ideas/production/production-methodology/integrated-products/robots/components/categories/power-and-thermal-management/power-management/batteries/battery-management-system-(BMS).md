# Battery management system (BMS) (in the context of a humanoid robot)

From conversation with Gemini on [Battery management system (BMS)](https://share.google/aimode/4a6ZBhyccwiOmULxn)

> what is a battery management system in the context of a humanoid robot ?

A **battery management system (BMS)** in a humanoid robot is **the hardware-and-firmware layer inside (or paired with) the battery pack that monitors cell health, enforces electrical/thermal safety limits, balances cells, and reports real-time power status to the robot's controllers**.

In bipeds, the BMS has to handle spiky, multi-axis loads—walking, recovering balance, lifting, and regenerative braking from actuators—while operating inside tight torso/chassis envelopes and often near people.


## Core Functions

- **Sensing & protection**: Tracks individual cell voltages, pack current, and temperatures (with hardware/secondary cutoffs and fuses) to guard against overvoltage, undervoltage, overcurrent, short circuits, and thermal runaway.
- **State estimation**: Computes State of Charge (SoC), State of Health (SoH), charge/discharge limits, and fault flags so planners know whether the robot can finish a task or needs a dock/swap.
- **Cell balancing**: Equalizes charge across series cells (passive bleed or active transfer) to prevent weak cells from capping usable runtime or degrading early.
- **Power & charge control**: Manages precharge sequences, charge/discharge FETs or contactors, and safe charging boundaries (such as blocking charging in freezing conditions).
- **System telemetry**: Bridges to the main compute/motion controller and chargers over buses like CAN, RS-485, or isolated I²C so faults can trigger controlled stances or safe shutdowns.

## Common Architectures & Trade-Offs

- **Centralized vs. modular/distributed**: Centralized boards are simpler/cheaper for compact packs but add harness complexity; modular or distributed topologies scale better across contoured torso packs and reduce long sense harnesses.

- **Dual-pack / hot-swap coordination**: Robots using swappable or redundant packs need pack ID, output switching, fault isolation, and state resync logic so losing one pack doesn't drop balance control.

- **BMS vs. PMS**: The BMS governs the battery pack itself; the broader **Power Management System (PMS)** handles DC-DC rails, actuator bus regulation, sleep states, and distribution to compute and sensors.

For reference topologies and IC blocks, see the [Battery management system - Wikipedia](https://en.wikipedia.org/wiki/Battery_management_system) overview and [Humanoid robot BMS design resources | TI.com](https://www.ti.com/solution/humanoid-robot-bms).

If you're sizing or wiring one for a build, share your:

- **Pack voltage and chemistry** (for example, 48–58 V Li-ion or LiPo)
- **Bus/controller setup** (CAN, isolated I²C, dual-pack swap)
- **Target topology** (centralized vs. modular)

I can map out the specific **sensing, protection, and communication blocks** you'll need.

---

From [power-management-system.md](../../power-management/power-management-system.md)

> - **Battery Management System (BMS)**: Cell monitors/AFEs, cell balancing, fuel/gas gauging, pack protectors, and isolated buses (e.g., CAN or RS-485).
