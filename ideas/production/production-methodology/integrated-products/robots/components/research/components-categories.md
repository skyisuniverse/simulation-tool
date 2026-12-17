# Humanoid robot. Categories of components

## ToDo

- [ ] Link with [existing research articles](ideas/production/production-methodology/integrated-products/robots/components/research)

---

From conversation with Gemini on [categories of components for a humanoid robot](https://share.google/aimode/V5RlAGBuITCsfeyKY)

> Consider a humanoid robot like Optimus or Figure (latest generation). List all categories of components necessary to build it and describe their functional purpose

Building a modern, general-purpose humanoid robot (like Tesla Optimus Gen 2/3 or Figure 02/03) requires integrating **seven core hardware and software subsystems**.

Here is a complete breakdown of the component categories required and their functional roles:

## 1. Structural & Mechanical Chassis

The physical skeleton that bears loads, protects internal electronics, and provides mounting points for joints.

- **Endoskeleton / Frame**: High-strength, lightweight load-bearing structures (typically aerospace-grade aluminum alloys, titanium, or carbon-fiber composites) forming the torso, pelvis, limbs, and neck.

- **Bearings & Bushings**: Crossed-roller bearings, angular contact bearings, and low-friction bushings that handle high radial, axial, and moment loads at every joint.

- **Outer Shell & Cosmesis**: Impact-resistant polymer or composite covers that protect internal wiring from dust/moisture, prevent pinch points, and give the robot an approachable aesthetic.

## 2. Actuation & Drivetrain (The "Muscles")

The systems that convert electrical energy into precise physical force and joint movement.

- **Rotary Actuators**: Brushless DC (BLDC) frameless torque motors paired with high-ratio gearboxes (harmonic drives or planetary gearboxes) used in hips, shoulders, elbows, and wrists.

- **Linear Actuators**: BLDC motors paired with planetary roller screws or ball screws that mimic muscle contraction, providing high-force, compact actuation for knees, ankles, and torso pitch/roll.

- **Transmission & Tendon Mechanisms**: Timing belts, linkages, four-bar mechanisms, and synthetic tendons (e.g., Dyneema) that route power from motors to distal joints—especially critical in slim forearms and fingers.

## 3. Dexterous End-Effectors (Hands)

Specialized sub-assemblies designed to replicate human manipulation.

- **Micro-Actuators**: Miniature coreless or brushless motors housed in the forearm or palm to drive individual finger joints (typically 11 to 22 degrees of freedom per hand).

- **Tactile & Force-Torque Sensors**: High-density capacitive, piezoresistive, or optical skin sensors on the fingertips and palm to detect slip, pressure, and object texture. 

## 4. Sensing & Perception (The "Senses")

The hardware that allows the robot to understand both its own body state (proprioception) and the outside world (exteroception).

- **Vision Systems**: Multi-camera arrays (wide-angle RGB, stereo depth cameras, and infrared/ToF sensors) mounted in the head and torso for 360-degree spatial awareness, object recognition, and depth estimation.

- **Inertial Measurement Units (IMUs)**: High-precision **gyroscopes** and **accelerometers** (usually placed in the pelvis/torso and head) that track orientation, balance, and angular velocity in real time.

- **Joint Encoders & Torque Sensors**: Dual absolute/incremental **magnetic** or **optical** **encoders** on every joint to measure exact angles, paired with **strain gauges** or **current sensors** to measure external forces and collisions.

- **Audio Hardware**: Far-field microphone arrays for voice commands and environmental sound localization, paired with speakers for human-robot communication.


## 5. Compute & Electronics Architecture (The "Brain & Nervous System")

The distributed processing and communication network that runs AI models and low-level control loops.

- **Central AI Compute Module**: High-TOPS system-on-chips (SoCs) or custom inference accelerators (e.g., NVIDIA Jetson Thor or Tesla FSD-derived chips) running vision-language-action (VLA) models and path planning.

- **Real-Time Motion Controllers**: Deterministic microcontrollers (MCUs) and FPGAs executing high-frequency (1 kHz+) balance, inverse kinematics, and whole-body control loops.

- **Motor Driver & Zonal PCBs**: Distributed power-stage boards mounted directly inside or near actuators to handle field-oriented control (FOC), current sensing, and thermal monitoring.

- **High-Speed Communication Bus**: Low-latency, noise-immune internal networking (such as EtherCAT, CAN-FD, or automotive Ethernet) linking the central computer to every joint and sensor.

## 6. Power & Thermal Management

The energy storage, distribution, and heat-dissipation systems required for untethered operation.

- **Battery Pack**: High-energy-density lithium-ion (e.g., 2170 or 4680 cylindrical cells) integrated into the torso, paired with a Battery Management System (BMS) for cell balancing and safety.

- **Power Distribution Unit (PDU)**: DC-DC converters, voltage regulators, and solid-state relays that step down high pack voltage (typically 48V–800V) to logic levels (12V, 5V, 3.3V) and manage emergency stop (E-Stop) circuits.

- **Thermal Management**: Heat pipes, aluminum heat sinks, thermal interface pads, and low-noise blowers/liquid cooling loops to dissipate heat from dense compute modules and high-torque motors.

## 7. Software & AI Stack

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
