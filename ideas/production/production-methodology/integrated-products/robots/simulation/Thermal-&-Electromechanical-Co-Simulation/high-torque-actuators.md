# High-torque actuators

From [Humanoid Robot. Simulation Considerations](../../simulation-considerations.md)

## 6. Thermal & Electromechanical Co-Simulation

Packing dozens of high-torque actuators and onboard AI compute into a human-sized torso generates significant heat.
- **What it tests**: Heat dissipation from motors and GPUs, battery discharge curves under peak loads, and actuator efficiency.
- **Why it's necessary**: Prevents thermal throttling or motor burnout during sustained tasks like lifting heavy objects or walking uphill.
