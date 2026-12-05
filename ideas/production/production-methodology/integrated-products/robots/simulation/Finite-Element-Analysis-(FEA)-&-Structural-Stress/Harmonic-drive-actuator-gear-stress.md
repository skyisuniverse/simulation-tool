# Harmonic drive/actuator gear stress

From [Humanoid Robot. Simulation Considerations](../../simulation-considerations.md)

## 5. Finite Element Analysis (FEA) & Structural Stress

Moving away from real-time physics, traditional engineering simulation is required for the physical chassis and actuators.
- **What it tests**: Structural deflection, fatigue life, harmonic drive/actuator gear stress, and drop/impact survivability when the robot inevitably falls.
- **Why it's necessary**: Humanoids must be as lightweight as possible to save battery life while still carrying heavy payloads (often 20+ kg). FEA helps optimize topology to shave off every unnecessary gram.
