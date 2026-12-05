# Center-of-mass (CoM) shifting

From [Humanoid Robot. Simulation Considerations](../../simulation-considerations.md)

## 1. Rigid-Body Dynamics & Contact Physics (Locomotion)

This is the core simulation required to keep a bipedal robot upright and moving.
- **What it tests**: Ground reaction forces, friction coefficients, foot-to-ground impact, center-of-mass (CoM) shifting, and joint torque limits.
- **Why it's necessary**: Humanoids are inherently unstable inverted pendulums. Engineers must simulate walking on uneven terrain, stairs, and slippery surfaces to prevent falls before testing on expensive hardware.
