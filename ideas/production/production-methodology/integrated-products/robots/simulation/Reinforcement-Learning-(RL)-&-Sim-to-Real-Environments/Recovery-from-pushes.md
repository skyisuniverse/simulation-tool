# Recovery from pushes

From [Humanoid Robot. Simulation Considerations](../../simulation-considerations.md)

## 2. Reinforcement Learning (RL) & Sim-to-Real Environments

Modern humanoids rely heavily on AI trained in parallelized virtual worlds rather than hardcoded movement scripts.
- **What it tests**: Thousands of robot instances running simultaneously at 1,000x real-time speed to learn walking, recovery from pushes, and manipulation.
- **Domain Randomization**: The simulation artificially varies gravity, payload weights, sensor noise, and motor latency so the AI policy adapts when transferred to the physical robot ("Sim-to-Real").
