# Humanoid robot. Categories of components

## ToDo

- [ ] Link with [existing research articles](ideas/production/production-methodology/integrated-products/robots/components/research)
- [ ] Create a list of components (& components categories)
- [ ] List all types of actuators for robots 
  - [ ] & provide description for each
- [ ] Define all components of the Actuation System for a humanoid robot
  - [ ] repeat the prompt for each System and Sub-System until all components are defined
  - [ ] & provide description for each
- [ ] Create a glossary for all definitions in the article

- [ ] (Antigravity prompt): 
  - > Create a design of a dexterous hand for a humanoid robot with 5 fingers made entirely with (metal) components producible with a CNC Plasma Cutting machine (e.g. https://jdsgarage.bigcartel.com/product/xl-cnc-plasma-table, https://www.youtube.com/@jdsgarage701) (assume whatever small size of components in order to make a high-quality hand)

- [ ] [Crossed-Roller Bearings](https://www.youtube.com/watch?v=54DPrr9SVro). Explore all types of bearings / joints for a humanoid robot. List all types of joints. List all types of parts / mechanisms for joining / manipulating parts. What are optimal ways / parts? (Once defined, explored how those can be produced (with a CNC-plasma cutting machine?))

---

## Categories of components

From conversation with Gemini on [categories of components for a humanoid robot](https://share.google/aimode/V5RlAGBuITCsfeyKY)

> Consider a humanoid robot like Optimus or Figure (latest generation). List all categories of components necessary to build it and describe their functional purpose

Building a modern, general-purpose humanoid robot (like Tesla Optimus Gen 2/3 or Figure 02/03) requires integrating **seven core hardware and software subsystems**.

Here is a complete breakdown of the component categories required and their functional roles:

### 1. Structural & Mechanical Chassis

The physical skeleton that bears loads, protects internal electronics, and provides mounting points for joints.

- **Endoskeleton / Frame**: High-strength, lightweight load-bearing structures (typically aerospace-grade aluminum alloys, titanium, or carbon-fiber composites) forming the torso, pelvis, limbs, and neck.

- **Bearings & Bushings**: Crossed-roller bearings, angular contact bearings, and low-friction bushings that handle high radial, axial, and moment loads at every joint.

- **Outer Shell & Cosmesis**: Impact-resistant polymer or composite covers that protect internal wiring from dust/moisture, prevent pinch points, and give the robot an approachable aesthetic.

### 2. Actuation & Drivetrain (The "Muscles")

The systems that convert electrical energy into precise physical force and joint movement.

- **Rotary Actuators**: Brushless DC (BLDC) frameless torque motors paired with high-ratio gearboxes (harmonic drives or planetary gearboxes) used in hips, shoulders, elbows, and wrists.

- **Linear Actuators**: BLDC motors paired with planetary roller screws or ball screws that mimic muscle contraction, providing high-force, compact actuation for knees, ankles, and torso pitch/roll.

- **Transmission & Tendon Mechanisms**: Timing belts, linkages, four-bar mechanisms, and synthetic tendons (e.g., Dyneema) that route power from motors to distal joints—especially critical in slim forearms and fingers.

### 3. Dexterous End-Effectors (Hands)

Specialized sub-assemblies designed to replicate human manipulation.

- **Micro-Actuators**: Miniature coreless or brushless motors housed in the forearm or palm to drive individual finger joints (typically 11 to 22 degrees of freedom per hand).

- **Tactile & Force-Torque Sensors**: High-density capacitive, piezoresistive, or optical skin sensors on the fingertips and palm to detect slip, pressure, and object texture. 

### 4. Sensing & Perception (The "Senses")

The hardware that allows the robot to understand both its own body state (proprioception) and the outside world (exteroception).

- **Vision Systems**: Multi-camera arrays (wide-angle RGB, stereo depth cameras, and infrared/ToF sensors) mounted in the head and torso for 360-degree spatial awareness, object recognition, and depth estimation.

- **Inertial Measurement Units (IMUs)**: High-precision **gyroscopes** and **accelerometers** (usually placed in the pelvis/torso and head) that track orientation, balance, and angular velocity in real time.

- **Joint Encoders & Torque Sensors**: Dual absolute/incremental **magnetic** or **optical** **encoders** on every joint to measure exact angles, paired with **strain gauges** or **current sensors** to measure external forces and collisions.

- **Audio Hardware**: Far-field microphone arrays for voice commands and environmental sound localization, paired with speakers for human-robot communication.


### 5. Compute & Electronics Architecture (The "Brain & Nervous System")

The distributed processing and communication network that runs AI models and low-level control loops.

- **Central AI Compute Module**: High-TOPS system-on-chips (SoCs) or custom inference accelerators (e.g., NVIDIA Jetson Thor or Tesla FSD-derived chips) running vision-language-action (VLA) models and path planning.

- **Real-Time Motion Controllers**: Deterministic microcontrollers (MCUs) and FPGAs executing high-frequency (1 kHz+) balance, inverse kinematics, and whole-body control loops.

- **Motor Driver & Zonal PCBs**: Distributed power-stage boards mounted directly inside or near actuators to handle field-oriented control (FOC), current sensing, and thermal monitoring.

- **High-Speed Communication Bus**: Low-latency, noise-immune internal networking (such as EtherCAT, CAN-FD, or automotive Ethernet) linking the central computer to every joint and sensor.

### 6. Power & Thermal Management

The energy storage, distribution, and heat-dissipation systems required for untethered operation.

- **Battery Pack**: High-energy-density lithium-ion (e.g., 2170 or 4680 cylindrical cells) integrated into the torso, paired with a Battery Management System (BMS) for cell balancing and safety.

- **Power Distribution Unit (PDU)**: DC-DC converters, voltage regulators, and solid-state relays that step down high pack voltage (typically 48V–800V) to logic levels (12V, 5V, 3.3V) and manage emergency stop (E-Stop) circuits.

- **Thermal Management**: Heat pipes, aluminum heat sinks, thermal interface pads, and low-noise blowers/liquid cooling loops to dissipate heat from dense compute modules and high-torque motors.

### 7. Software & AI Stack

The digital intelligence that brings the hardware to life.

- **Low-Level Control & Locomotion**: Model Predictive Control (MPC) and Reinforcement Learning (RL) policies trained in physics simulators to maintain bipedal balance, walk over uneven terrain, and recover from pushes.

- **Perception & World Modeling**: Neural networks that fuse camera and sensor feeds into real-time 3D occupancy maps and semantic scene understanding.

- **Task Planning & Foundation Models**: Multimodal AI models that translate natural language instructions into step-by-step manipulation trajectories and adapt to novel objects.

---

Since you're exploring humanoid robot hardware, we can dive deeper into any of these areas:

- **Bill of Materials (BOM) & Prototyping**: Which of these components can be fabricated in-house vs. sourced off-the-shelf for a prototype
- **Actuator Sizing & Selection**: Torque, speed, and gearbox calculations for specific joints (e.g., knee vs. wrist)
- **Control & Electronics**: How to wire and program a distributed CAN-FD/EtherCAT motor network

Let me know which area you'd like to focus on next!

---

## Stores

From conversation with Gemini on [stores for humanoid robot components](https://share.google/aimode/R4zjRBbIe9WOoDtr5)

> Create a list of components and provide links to where those can be bought, indicate average market price ranges

While commercial humanoids like Tesla Optimus and Figure 02 rely on custom in-house parts for mass production, you can source functionally equivalent off-the-shelf components for prototyping or small-batch builds from industrial suppliers and robotics distributors.

Below is a categorized Bill of Materials (BOM) with direct supplier links and typical unit pricing.

### 1. Actuation & Drivetrain

- **Quasi-Direct Drive (QDD) Rotary Actuators**. Brushless motors integrated with low-ratio planetary gearboxes for high backdrivability and dynamic impact absorption (hips, shoulders, elbows).
  - *Where to buy*: [CubeMars QDD Catalog](https://www.cubemars.com/categorys/quasi-direct-drive-motor) (AKE series) or Aldexa Robotics (87mm 30 Nm units).
  - *Average Price Range*: **$120 – $485 per joint** depending on torque rating (e.g., CubeMars AKE40-6 at ~$120 up to AKE90-8 at ~$484).

- **Planetary Roller Screws (Linear Actuators)**. High-force, compact lead screw assemblies used with frameless motors to actuate knees, ankles, and torso pitch/roll.
  - *Where to buy*: [Artix Motion](https://artixmotion.com.au/products/inverted-planetary-roller-screw) (inverted roller screws) or [Auto Linear Motion (ALM)](https://www.autolinearmotion.com/roller-screw-planetary-roller-screw-for-electric-actuator.html) for custom lengths.
  - *Average Price Range*: **$150 – $1,400 per assembly** (standard screw/nut pairs start around $150–$800, while complete servo-integrated electric cylinders run $1,000–$1,400+).

- **FOC Brushless Motor Drivers**. Compact, distributed motor controllers mounted inside joints to run Field-Oriented Control over CAN-FD.
	- *Where to buy*: [mjbots Robotic Systems](https://mjbots.com/products/moteus-r4-11) (moteus r4.11) or [ODrive Robotics](https://shop.odriverobotics.com/collections/motor-controllers) (ODrive S1 / Pro).
	- *Average Price Range*: **$89 – $229 per axis** (ODrive Micro at $89, moteus r4.11 at $94, ODrive Pro at $229).

### 2. Dexterous End-Effectors (Hands)

- **Multi-DOF Bionic Hands**. Pre-assembled 5-finger robotic hands with integrated micro-actuators and optional fingertip tactile arrays.
  - *Where to buy*: [FOXTECH Store](https://store.foxtech.com/robot/dexterous-hand/) (Inspire Biohand series) or [Robotix Market](https://robotixmarket.com/collections/robotic-hands) (Linkerbot, BrainCo, Unitree, and Robotera hands).
  - *Average Price Range*: **$2,300 – $17,000+ per hand** (entry-level 6-active-DOF hands like [Linker Hand O6](https://aifitlab.com/products/linkerbot-linker-hand-o6) start around $2,313, mid-range tactile hands like [Inspire RH56E2](https://en.inspire-robots.com/product/rh56e2/) run ~$6,950–$7,500, and high-DOF research hands like Robotera XHAND1 reach $15,800–$17,000).

### 3. Sensing & Perception

- **Stereo Depth & RGB Cameras**. Global-shutter binocular cameras with built-in depth ASICs and IMUs for spatial mapping and object manipulation.
	- *Where to buy*: [Orbbec Store](https://store.orbbec.com/) ([Gemini 335L](https://store.orbbec.com/products/gemini-335l)) or [RealSense Store](https://www.realsenseai.com/) (Depth Camera [D455](https://store.realsenseai.com/buy-realsense-depth-camera-d455.html) / [D456](https://store.realsenseai.com/buy-realsense-depth-camera-d456.html)).
	- *Average Price Range*: **$359 – $499 per camera** (Orbbec Gemini 335L at $359; RealSense D455 at $419; ruggedized [D457](https://store.realsenseai.com/buy-realsense-depth-camera-d457.html)/[D555](https://www.realsenseai.com/product-family/555-series/) at $499). ([D585 Pro](https://www.realsenseai.com/product-family/pro-series/) ?)

- **Tactical-Grade Inertial Measurement Units (IMUs)**. Low-drift 3-axis **gyroscopes** and **accelerometers** mounted in the pelvis/torso for real-time balance estimation.
  - *Where to buy*: [VectorNav](https://www.vectornav.com/) ([VN-100 SMD/Rugged](https://www.vectornav.com/products/detail/vn-100)) or authorized distributors like [NavtechGPS](https://www.navtechgps.com/vn-100-rugged-development-kit/).
  - *Average Price Range*: **$225 – $1,525 per unit** (standalone modules/surplus start around $225–$500, while full factory-calibrated ruggedized dev kits cost $1,200–$1,525).

### 4. Central AI Compute

- **Edge AI Robotics Compute Modules**. High-TOPS System-on-Modules (SoMs) capable of running Vision-Language-Action (VLA) models and real-time sensor fusion locally.
  - *Where to buy*: [NVIDIA Embedded](https://developer.nvidia.com/embedded/jetson-developer-kits) ([Jetson AGX Orin](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/)) or distributors like [Yahboom](https://www.yahboom.store/products/jetson-agx-thor) and Silicon Highway ([Jetson AGX Thor](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/)).
  - *Average Price Range*: **$2,490 – $8,000 per dev kit** ([Jetson AGX Orin](https://www.yahboom.store/products/jetson-agx-orin) 64GB runs ~$2,490–$3,350; next-gen [Jetson AGX Thor](https://www.yahboom.store/products/jetson-agx-thor) 128GB kits run ~$5,500–$8,000).

### 5. Mechanical Bearings & Hardware

- **Crossed-Roller Bearings**. High-rigidity, thin-section bearings engineered to handle simultaneous radial, axial, and moment loads in robotic joints.
  - *Where to buy*: [MISUMI USA](https://us.misumi-ec.com/vona2/result/list/cross-roller-bearings/) (THK and IKO series) or [McMaster-Carr](https://www.mcmaster.com/products/crossed-roller-bearings/?s=crossed-roller-bearings).
  - *Average Price Range*: **$190 – $800+ per bearing** (standard THK RB/RU series for arm/leg joints typically cost $230–$550 depending on bore diameter).

### 6. Estimated Prototype Total

Because a full humanoid requires **24 to 30+ actuated body joints** (excluding hands), sourcing off-the-shelf industrial hardware typically puts the raw component cost of a full-scale prototype between **$20,000 and $45,000+**, with actuators and dexterous hands accounting for over 70% of the budget.

To narrow down exact part numbers and vendor options, let me know:

- **Target robot scale** (full-size ~170 cm adult humanoid vs. smaller ~120 cm desktop/research biped)
- **Budget tier** (academic/hobbyist prototype vs. commercial-grade hardware)
- **Specific subsystem** you want to spec first (e.g., leg actuator sizing, battery pack & BMS, or wiring harness)
