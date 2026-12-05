# Sensory input inside the 3D environment

From [Humanoid Robot. Simulation Considerations](../../simulation-considerations.md)

## 4. Synthetic Sensor & Perception Simulation

To navigate and interact autonomously, the robot's "brain" needs realistic sensory input inside the 3D environment.
- **What it tests**: Ray-traced RGB cameras, depth sensors, LiDAR point clouds, IMUs (Inertial Measurement Units), and force-torque sensors at the wrists and ankles.
- **Why it's necessary**: Engineers can test vision-language-action (VLA) models in varied lighting, glare, occlusion, and cluttered warehouse/home layouts without manually staging physical rooms.
