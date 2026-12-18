# End Effectors

## What are end-effectors

From the conversation with Gemini on [what are end-effectors in the context of humanoid robots](https://share.google/aimode/weZk5sPTVoaKyT1Xs)

In humanoid robotics, **end effectors** (also called **end-of-arm tooling** or **EOAT**) are **the devices mounted at the very end of a robotic arm—usually at the wrist—that actually touch, grip, modify, or sense the environment**. While industrial robots often use fixed tools, humanoids most commonly use anthropomorphic hands so they can work with tools and spaces built for people. (Locomotion hardware like humanoid feet or wheels is generally excluded from the term.) For a deeper overview of the [Robot End Effector Guide](https://en.wikipedia.org/wiki/Robot_end_effector) on Wikipedia or [Humanoid End Effectors Glossary](https://thehumanoid.ai/glossary/end-effectors/), see those references.

## Common Types in Humanoid Builds

- **Dexterous multi-finger hands**: 4–5 fingered assemblies (often ~12–20+ degrees of freedom) designed for power grasps, precision pinches, and in-hand reorientation.

- **Simple or parallel grippers**: Two- or three-finger jaws used when speed, payload, or reliability matters more than human-like dexterity.

- **Soft and specialty grippers**: Silicone/elastomer fingers, suction/vacuum cups, or magnetic mounts for fragile, irregular, smooth, or ferrous objects.

- **Process tools & sensors**: Swappable screwdrivers, welders, spray nozzles, grinders, or wrist-mounted inspection cameras/scanners—often paired with quick-change couplers.

## Key Engineering Trade-Offs

- **Sensing & compliance**: 6-axis wrist force/torque sensors, fingertip tactile arrays, and passive/active compliance let the robot slip-detect, absorb impacts, and adapt to unknown contours.

- **Mass & power budget**: Heavy, high-DOF hands add distal inertia that stresses forearm/shoulder actuators, routing harnesses, and battery runtime.

- **Specialization vs. generality**: Dedicated tools are usually faster and cheaper on predictable lines, whereas hands trade peak force and simplicity for versatility.

## Synonyms & Related Terms

- End-of-arm tooling (EOAT) / tool head
- Manipulator / robotic hand / gripper (when referring specifically to grasping hardware)
- Terminal device or wrist-mounted module

If you share your target **payload**, **task environment** (warehouse, lab, factory), and **wrist interface/budget**, I can narrow down **actuator architectures** (tendon, linkage, direct-drive) and **sensor placement**.

---

## legs end-effectors

[are legs end-effectors in the context of humanoid robots](https://share.google/aimode/EiQ5Cxshafjcq05qn)
