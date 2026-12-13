# AI Model Considerations (for Humanoid Robots)

From conversation with Gemini on [Vision-Language-Action (VLA) models for Humanoid Robots](https://share.google/aimode/6W6FUWEpRueGUQzsa)

> if I would assemble a robot like optimus or figure (latest gen) from DIY made components, would it be possible to enable its operation in a real physical world with using some AI model? (language + vision + etc.?)

**Yes, it is possible to operate a DIY humanoid robot in the real world using existing open-weight Vision-Language-Action (VLA) models and reinforcement learning, though the hardware's mechanical precision will be your biggest bottleneck.**

You do not need to build a foundation AI model from scratch. The modern robotics stack separates high-level reasoning from low-level motor control, allowing you to combine off-the-shelf AI models with custom-built hardware.


## 1. The AI Control Stack (The "Brain")

To make a robot see, understand language, and move in the physical world, you run a hierarchical two-system architecture:
- **System 2: High-Level Reasoning (VLM / VLA)**
	- **What it does**: Takes camera feeds and voice/text commands (e.g., "Pick up the red cup"), understands the scene, and breaks the goal down into spatial trajectories or sub-tasks.
	- **Available Models**: Open-weight Vision-Language-Action (VLA) models like **OpenVLA**, **Octo**, or fine-tuned multimodal models (like **Qwen2.5-VL** or **PaliGemma** adapted for robotics) can run locally on an onboard edge GPU (e.g., NVIDIA Jetson AGX Orin) or stream over local Wi-Fi from a desktop GPU.

- **System 1: Low-Level Locomotion & Balance (RL Policy)**
  - **What it does**: Keeps the robot upright, walks, and executes smooth joint movements at high frequencies (50Hz–500Hz). VLAs are too slow for balance.
  - **How you get it**: You train a Reinforcement Learning (RL) policy in a physics simulator (**NVIDIA Isaac Lab** / **Isaac Gym** or **MuJoCo**) using a digital twin (URDF/MJCF) of your exact DIY robot, then transfer that neural network directly to the real robot (Sim-to-Real).


## 2. Critical Hardware Requirements for AI Compatibility

Even the best AI model will fail if the physical robot cannot execute the commands reliably. To match the capabilities of platforms like Optimus or Figure, your DIY build needs specific hardware traits:
- **Quasi-Direct Drive (QDD) Actuators**: Standard hobby servos or high-ratio gearboxes lack backdrivability and break on impact. You need brushless DC (BLDC) motors paired with low-ratio planetary or cycloidal gearboxes (e.g., 6:1 to 10:1) and Field-Oriented Control (FOC) drivers (like ODrive or Moteus) to allow compliant, torque-controlled movement.
- **Low-Latency Communication**: The central compute unit must talk to every motor controller at 500Hz–1,000Hz. This requires a real-time bus like **CAN-FD** or **EtherCAT**, rather than standard USB or slow serial connections.
- **Proprioceptive & Visual Sensors**: At minimum, you need a high-frequency **IMU (Inertial Measurement Unit)** in the torso for balance, absolute encoders on every joint, and stereo RGB-D cameras (like Intel RealSense or OAK-D) in the head for spatial awareness.

## 3. The Reality Gap: DIY vs. Commercial (Optimus / Figure)

While the AI software stack is accessible, bridging the hardware gap introduces specific challenges:


| Subsystem | Commercial (Optimus / Figure) | DIY Equivalent | Main Bottleneck |
| :--- | :--- | :--- | :--- |
| **Compute** | Custom AI inference chips / dual Orin | NVIDIA Jetson AGX Orin (64GB) | Thermal throttling and battery draw |
| **Actuation** | Custom frameless torque motors + harmonic/roller screws | Off-the-shelf BLDC + 3D-printed/CNC cycloidal drives | Backlash, weight-to-torque ratio, and heat |
| **Hands** | 11–22 DoF tendon-driven tactile hands | 5–6 DoF 3D-printed tendon hands (e.g., LEAP Hand) | Lack of high-resolution tactile skin sensors |
| **Data** | Massive teleoperation fleets for VLA fine-tuning | Teleoperation via VR headset (Apple Vision Pro / Meta Quest) | Hours required to collect custom manipulation data |




### Recommended Next Steps to Prototype

1. **Build the Digital Twin First**: Before machining or printing parts, create a URDF model of your design and verify that an RL walking policy can stabilize it in **Isaac Lab** or **MuJoCo**.

2. **Start with Teleoperation**: Use a VR headset and motion controllers to teleoperate your physical robot. Recording 50–100 demonstrations of a simple task (like folding a towel or sorting parts) is enough to fine-tune an open-weight VLA model for your specific robot's proportions.

If you'd like to dive deeper into a specific part of the build, let me know:

- **Target scale** (full-size ~170cm vs. desktop/kid-sized ~100cm)
- **Primary focus** (bipedal walking/locomotion vs. dexterous hand manipulation)
- **Available fabrication tools** (3D printer, CNC router, metalworking)

I can recommend specific open-source actuator designs, compute boards, and sim-to-real repositories that fit your setup.
