# Deformable objects (cloth, cables, cardboard boxes)

From [Humanoid Robot. Simulation Considerations](../../simulation-considerations.md)

## 3. Grasp, Manipulation, and Soft-Body Physics

Hands with 11 to 22 degrees of freedom (DoF) require specialized micro-physics.
- **What it tests**: Multi-finger contact dynamics, object slippage, deformable objects (cloth, cables, cardboard boxes), and tactile sensor feedback.
- **Why it's necessary**: Standard rigid-body engines often struggle with complex finger-to-object friction, making specialized contact solvers essential for factory or household tasks.
