# PCBs

- [ ] Extract & systematize information below
  - [ ] Define neseccasry functions
  - [ ] Define justification of the suggested solution
  - [ ] Review & reiterate on solution & its justification

The architecture of **Dozens of PCBs** suggested below by Gemini is very questionable, to say at least. Is there a need for dozens really? What amount would be optimal? With what components? Specs? Features?

- [ ] Iterate on all unknown terms, create articles with definitions
- [ ] Explore new domains & their specificity, existing examples

- [ ] **or just Process (?)**
  - [ ] [Humanoid Robot Components and Suppliers: The Complete Hardware Anatomy Guide | Black Scarab](https://www.blackscarab.ai/insights/humanoid-robot-anatomy-components-suppliers-guide)
  - [ ] [PCBs for Humanoid Robotics | AdvancedPCB | AdvancedPCB](https://www.advancedpcb.com/en-us/markets/humanoid-robotics-pcb/)
  - [ ] [Introducing Figure 03](https://www.figure.ai/news/introducing-figure-03)

---

## Part 1

From conversation with Gemini on [Humanoid Robots PCBs (Part 1)](https://share.google/aimode/tvlwhk1kr2KYNLJCH)

> Consider creating a humanoid robot like Optimus or Figure. List, what types of PCBs would be required for it?

Building a humanoid robot like Tesla Optimus or Figure 02 requires a **distributed electronic architecture** combining centralized high-performance compute boards with dozens of decentralized motor and sensor PCBs.

### 1. Compute & AI Control

- **Main AI & Autonomy Board**: High-density interconnect (HDI) carrier board housing System-on-Chips (SoCs) like NVIDIA Jetson Orin or Tesla's custom FSD computer for vision processing, neural networks, and path planning.

- **Real-Time Motion Control Board**: Dedicated microcontroller/FPGA board running real-time operating systems (RTOS) to handle balance, kinematics, and low-latency joint coordination.

- **Communication & Telemetry PCB**: Manages Wi-Fi, Bluetooth, cellular (5G/LTE), and internal high-speed data buses (e.g., Automotive Ethernet, EtherCAT, or CAN-FD).

### 2. Actuation & Power Electronics

- **Joint Motor Driver PCBs (BLDC)**: Dozens of compact, circular, or ring-shaped boards integrated directly into each rotary and linear actuator; handles Field-Oriented Control (FOC), inverter MOSFETs, and current sensing.

- **Battery Management System (BMS) PCB**: High-voltage, heavy-copper board located in the torso pack to monitor cell voltages, temperature, state-of-charge, and safety contactors.

- **Power Distribution Board (PDB)**: Steps down main battery voltage (typically 48V–54V) to logic rails (24V, 12V, 5V, 3.3V) and includes e-fuses for surge and short-circuit protection.

### 3. Sensing & Perception

- **Vision & Camera Sensor PCBs**: Compact boards inside the head and torso housing CMOS image sensors, serializers (GMSL/FPD-Link), and infrared projectors for depth sensing.

- **Inertial Measurement Unit (IMU) PCB**: Precision sensor board mounted near the robot's center of mass containing accelerometers and gyroscopes for balance and orientation.

- **Tactile & Force-Torque Sensor PCBs**: Ultra-miniature rigid-flex PCBs embedded in the fingertips, palms, and ankles to read strain gauges, capacitive touch, or Hall-effect pressure sensors.

- **Joint Encoder PCBs**: Small magnetic or optical rotary encoder boards placed on actuator shafts to report exact joint angles and velocity.

### 4. Dexterous Hands & Interconnects

- **Micro-Actuator Driver PCBs**: High-density, miniature motor control boards housed inside the forearm or palm to drive the 11 to 22 degrees of freedom in each hand.

- **Rigid-Flex Interconnect PCBs**: Custom flexible circuit boards that replace bulky wiring harnesses, routing power and data safely across high-flexion joints like wrists, elbows, knees, and necks.

- **Audio & UI Interface PCBs**: Small boards in the head/chest for microphone arrays (beamforming), speaker amplifiers, and status LED indicators.

| Category | Primary PCB Material / Tech | Key Design Challenge |
| :--- | :--- | :--- |
| **Compute & Vision** | 12+ layer HDI, controlled impedance | Thermal dissipation & high-speed signal integrity |
| **Motor Drivers & BMS** | Heavy copper (2–4 oz), metal-core (IMS) | High current handling, EMI suppression & miniaturization |
| **Hands & Joints** | Polyimide Rigid-Flex | Mechanical durability across millions of bend cycles |

If you'd like to dive deeper into any part of the hardware stack, let me know which area you're focusing on:

- **Actuator electronics** (BLDC driver topologies, EtherCAT/CAN-FD daisy-chaining)
- **Power architecture** (48V BMS design, regenerative braking handling)
- **Dexterous hands** (miniaturized rigid-flex layouts, tactile sensor arrays)

---

## Part 2

From conversation with Gemini on [Humanoid Robots PCBs (Part 2)](https://share.google/aimode/xQSEKtICLpzPbELCW)

> How justified and optimal are the amounts of dozens of PCBs suggested above? Is it really optimal to have dozens of PCBs? What balance or centralization / distribution regarding the amount of PCBs and their functionality would be optimal?

Having **dozens of PCBs (typically 35 to 60+)** is not only justified—it is an engineering necessity for a high-degree-of-freedom (DoF) humanoid robot.

For a real-world commercial humanoid like Tesla Optimus or Figure 02, the optimal architecture is **highly decentralized at the edge (actuators and sensors) and strictly centralized at the core (AI compute and power)**.

### Why "Dozens" of PCBs is Optimal

If you tried to centralize motor drivers into one big torso board, the robot would fail mechanically and electrically due to three physics constraints:

1. **The Wire Harness Bottleneck**: A typical humanoid has **28 to 40+ body actuators** plus **22 to 44 hand actuators**. Each brushless motor (BLDC) requires 3 thick high-current phase wires plus 5 to 8 fine encoder/Hall-sensor wires. Routing ~400+ wires from the torso through moving shoulders, elbows, knees, and wrists would create a massive, heavy cable bundle that restricts motion and breaks from metal fatigue.

2. **Electromagnetic Interference (EMI)**: Long cables carrying high-frequency PWM switching signals to motors act as giant antennas, corrupting sensitive analog sensor readings (like IMUs and force sensors) and high-speed camera feeds.

3. **Thermal Management**: Putting 40 motor inverters on one central board concentrates hundreds of watts of heat in a single spot. Integrating a circular PCB directly onto the back of each actuator uses the motor's aluminum housing as a distributed heat sink.

### The Optimal Balance: Zonal vs. Distributed Architecture

Automotive engineering (such as Tesla’s transition to 48V zonal architecture in the Cybertruck) heavily influences modern humanoid PCB partitioning. The optimal split separates **high-power switching** from **high-level compute**:


| Subsystem | Optimal Topology | Ideal PCB Count | Why This Balance Works |
| :--- | :--- | :--- | :--- |
| **Main AI & Balance** | **Centralized** | **1–2 PCBs** (Torso/Head) | Neural networks and whole-body kinematics need ultra-low-latency access to all sensor data simultaneously. |
| **Power & Battery** | **Centralized** | **2–3 PCBs** (Torso) | Consolidates heavy copper protection circuits, contactors, and high-efficiency DC-DC converters in the safest, best-protected cavity. |
| **Limb Actuators** | **100% Distributed** | **1 per actuator** (~28–36 PCBs) | Daisy-chaining a 2-wire power bus + 2-wire data bus (CAN-FD or EtherCAT) from joint to joint cuts wiring weight by up to 70%. |
| **Dexterous Hands** | **Zonal / Semi-Centralized** | **2–4 PCBs per hand** | Individual fingers are too small for separate drivers. Putting multi-channel micro-drivers in the **palm or forearm** while keeping tiny rigid-flex sensor strips in the fingertips balances space and heat. |
| **Perception (Cameras/IMUs)** | **Distributed + Aggregated** | **4–8 PCBs** | Image sensors sit at the eyes/chest, sending raw data via coaxial cables (GMSL) to a central serializer/compute board. |

### How to Optimize & Reduce PCB Count (If Cost/Complexity is a Constraint)

While 40+ boards is optimal for mass-produced, high-performance humanoids, **if you are building a prototype or mid-tier robot**, you can safely consolidate down to **12–18 PCBs** by making smart compromises:

- **Combine Compute + Motion + Power Distribution**: Put the AI module (e.g., Jetson SOM), real-time MCU, IMU, and low-voltage DC-DC buck converters onto **one unified mainboard** in the torso.

- **Dual-Axis Motor Drivers**: For closely paired joints—such as **hip yaw/roll**, **ankle pitch/roll**, or **wrist pitch/yaw**—use a single dual-channel motor driver PCB mounted between the two motors to share microcontrollers, transceivers, and bulk capacitors.

- **Tendon-Driven Forearms**: Instead of putting tiny motors and PCBs inside the fingers, house all 12–16 hand motors on **one multi-channel driver PCB in the forearm** and actuate the fingers via synthetic tendons (Dyneema cables).

### Summary Verdict

- **Optimal for Performance & Reliability**: **35–55 PCBs** (1 driver per body joint, zonal boards in hands/forearms, 1–2 central compute/power boards).
- **Optimal for Rapid Prototyping / Lower BOM Cost**: **12–18 PCBs** (unified torso mainboard, dual-axis joint drivers, and tendon-driven forearms).

Are you designing a **custom humanoid platform** or evaluating **off-the-shelf actuator/compute architectures**? If you share your target **number of degrees of freedom (DoF)** or **budget/production scale**, I can map out an exact PCB block diagram and communication bus layout.


## Part 3. Zonal PCB Architecture For Robots

From conversation with Gemini on [Zonal PCB Architecture For Robots](https://share.google/aimode/1lTuEIy5vtFMHS2ef)

> Consider creating a humanoid robot like Optimus or Figure (latest generation). What PCB architecture could be optimal?

A **distributed, zonal PCB architecture** is the optimal choice for a modern humanoid robot like Tesla Optimus or Figure 02/03.

Routing dozens of high-current motor cables and high-speed sensor wires through flexible joints to a single central motherboard causes severe mechanical fatigue, electromagnetic interference (EMI), and excessive weight. Instead, modern humanoids divide electronics into localized nodes connected by a high-speed backbone.

### 1. Central Compute Module (The "Brain")

Located in the upper torso, this board handles AI inference, vision processing, trajectory planning, and high-level decision-making.
- **Form Factor**: System-on-Module (SoM) mounted on a custom high-density interconnect (HDI) carrier board (e.g., 10–14 layers).
- **Processing**: Dual-compute setup combining a high-TOPS AI accelerator (such as NVIDIA Jetson Thor or custom silicon) with a real-time safety MCU (e.g., TI Hercules or Infineon Aurix) for deterministic balance and emergency stops.
- **Interfaces**: High-speed PCIe Gen 4/5, MIPI CSI-2 (via GMSL2/FPD-Link deserializers for remote cameras), and dual-redundant Ethernet switches.


### 2. Zonal / Limb Hub PCBs (Mid-Level Aggregation)

Placed in stable structural areas (pelvis, shoulders, forearms), these boards aggregate data and distribute power locally to reduce wire count across major joints.
- **Function**: Acts as a protocol bridge and local power distribution unit (PDU).
- **Communication**: Converts high-speed deterministic Ethernet (EtherCAT or TSN) from the central computer into local CAN-FD or SPI buses for individual actuators.
- **Power Regulation**: Steps down main battery voltage (typically 48V–58V) to logic rails (12V, 5V, 3.3V) using isolated DC-DC converters.

### 3. Integrated Joint / Actuator PCBs (The "Muscles")

Mounted directly onto the back of each brushless DC (BLDC) motor, eliminating long 3-phase motor cables.
- **Topology**: Circular or annular (ring-shaped) PCBs with a central pass-through hole for cables and shafts.
- **Key Components**:
	- Gate drivers and GaN (Gallium Nitride) or low-RDS(on) MOSFETs for compact, high-efficiency Field-Oriented Control (FOC).
	- Dual magnetic/capacitive encoders (on-axis or off-axis) for motor rotor and output shaft position.
	- Integrated current shunts and thermistors for torque sensing and thermal protection.
- **Connectivity**: Daisy-chained power and data (e.g., 2-wire Single Pair Ethernet or CAN-FD) to minimize cable harnesses passing through rotating joints.

### 4. Head & Sensor Fusion Boards

Dedicated to low-latency perception and human-robot interaction.

- **Vision & Audio**: Multi-camera MIPI serializers (GMSL2), microphone arrays for beamforming, and speaker amplifiers.
- **Inertial Measurement**: Redundant, vibration-isolated IMUs (accelerometers + gyroscopes) placed near the center of mass (torso) and head for state estimation.

### 5. Battery Management & Power Distribution (BMS / PDU)

Housed in the central torso alongside a structural battery pack.

- **BMS PCB**: Handles cell balancing, state-of-charge estimation, and contactor control.
- **Smart PDU**: Uses eFuses (solid-state switches) instead of traditional fuses to allow software-controlled power cycling of individual limbs and overcurrent telemetry.


### Critical Design Rules for Humanoids

- **Rigid-Flex PCBs**: Essential in high-density, tight spaces like dexterous hands and wrists to replace bulky wire-to-board connectors that vibrate loose.
- **Galvanic Isolation**: Mandatory between high-voltage motor power stages and low-voltage communication lines to prevent ground loops and EMI-induced data corruption.
- **Thermal Pathing**: Actuator PCBs must use heavy copper (2oz–4oz) and thermal vias bonded directly to the aluminum actuator housing to dissipate heat without active fans in limbs.

If you'd like to dive deeper into a specific subsystem, let me know:

- Your target **actuator count and voltage** (e.g., 48V vs. higher)
- Whether you're designing **dexterous hands** (tendon-driven vs. direct drive)
- Specific **communication protocols** you prefer (EtherCAT, CAN-FD, etc.)

I can detail the exact component selection and schematic block diagrams for that section.

---

## Part 4. PCBs in Optimus

From conversation with Gemini on [PCBs in Optimus](https://share.google/aimode/3GQ0AKSEnbE15tVlH)

> how many PCBs are there in Optimus (latest gen)

Tesla has **not publicly disclosed an exact PCB count** for the latest **Optimus Gen 3 (V3)**, though hardware architecture analyses estimate **35 to 60+ distinct printed circuit boards** distributed throughout the robot based on its actuator and sensor layout.

Because Tesla tightly guards its Gen 3 bill of materials (which spans roughly 10,000 unique parts) and has not released a public teardown, the exact board count depends on how tightly Tesla consolidates driver electronics in its forearms and torso.

### Estimated PCB Breakdown by Subsystem

- **Central Compute & Safety Board (1–2 boards)**. Housed in the torso, the primary compute board integrates Tesla’s AI5 inference SoC, an ASIL-D safety MCU, and an FPGA-class inner loop for 1 kHz motion control.

- **Battery Management & Power Distribution (2–4 boards)**. Located inside the 2.3 kWh torso battery pack, a dedicated power MCU and Battery Management System (BMS) handle cell balancing, voltage regulation, and power routing to the limbs.

- **Structural Body Actuators (28 boards)**. Optimus uses 28 custom rotary and linear actuators across its neck, torso, shoulders, elbows, hips, knees, and ankles. Each integrated actuator module contains its own local custom driver PCB with an encoder and current/torque sensing.

- **Forearm & Hand Control Boards (2–20+ boards)**. Gen 3 upgrades to 22 degrees of freedom (DoF) per hand using 50 total tendon-driven micro-actuators housed in the forearms. Rather than 50 separate boards, Tesla uses multi-channel motor driver PCBs in each forearm alongside flexible PCBs (FPCs) routed through the wrists and fingers for tactile and position sensing.

- **Vision, Audio & Connectivity Modules (4–8 boards)**. Compact sensor boards in the head and torso support its 8 MP camera array, microphones, speakers, inertial measurement units (IMUs), and Wi-Fi/Bluetooth modules.

Would you like to dive deeper into a specific part of Optimus Gen 3's electronics, such as:
- The **AI5 compute and safety MCU architecture**
- How Tesla integrates **motor driver PCBs inside the 28 body actuators**
- The **flex-PCB and sensor layout** for the 22-DoF hands

[Tesla Optimus Actuators, Hands & Hardware Specs (2026)](https://optimusk.blog/blog/tesla-optimus-hardware-specs/)

## Part 5. PCBs in Figure

From conversation with Gemini on [PCBs in Figure](https://share.google/aimode/A6GPqv3cO7Kh09PtO)

> how many PCBs are there in Figure (latest gen)

Figure AI has not publicly disclosed an exact total count of printed circuit boards (PCBs) in its latest-generation humanoid robot, **Figure 03**.

Instead of publishing a complete bill of materials, [Figure AI](https://www.figure.ai/) describes Figure 03's electronics as a streamlined, distributed architecture with custom in-house boards across its subsystems:

- **Main Compute & Vision**. Houses the primary onboard compute boards (running the Helix AI system on dual low-power embedded GPUs) alongside dedicated camera and sensor boards for its 6-camera head vision system and 10 Gbps mmWave data offload hardware.

- **Battery Management & Power**. Integrates a custom in-house Battery Management System (BMS) and power distribution electronics directly into the 2.3 kWh torso battery pack, paired with inductive charging receiver circuitry in the feet.

- **Actuator & Motor Control**. Embeds local motor controller boards at the joints. Notably, Figure AI eliminated the separate forearm distribution PCB used in Figure 02 so that wrist motor controllers communicate directly with the main computer, reducing board count and wiring failure points.

- **Hands & Tactile Sensing**. Uses compact flex/rigid-flex circuits and sensor boards inside each hand to support the embedded palm cameras and 10 fingertip tactile sensors.

If you're looking for details on a specific subsystem or comparing hardware, let me know:

- **Which subsystem** you are focusing on (compute, actuators, battery/BMS, or tactile hands)
- Whether you are comparing **Figure 03 against Figure 02** or another humanoid robot

I can break down the known hardware architecture and component changes in more detail.
