# Stepper motor

From conversation with Gemini on [stepper motor](https://share.google/aimode/Y9ZgtCJcFDiaZDNLT)

A **stepper motor** is **a brushless DC electric motor that divides a full rotation into a large number of equal, discrete steps**, allowing for precise position and speed control without needing a feedback sensor.

## How It Works

- **Electromagnetic Pulses**: Inside the motor, a central toothed rotor (usually containing a permanent magnet) is surrounded by stationary electromagnetic coils (the stator).

- **Step-by-Step Rotation**: A driver circuit energizes these coils in a specific sequence, pulling the rotor's teeth into alignment one step at a time.

- **Open-Loop Control**: Because each electrical pulse moves the shaft by a fixed angle (commonly **1.8° per step**, or 200 steps per revolution), a controller can track exact position simply by counting pulses.

## Common Types

| Type | Key Characteristics | Typical Use Cases |
| :--- | :--- | :--- |
| **Hybrid** | Combines permanent magnet and variable reluctance designs; high torque and fine step resolution (1.8° or 0.9°). | 3D printers, CNC machines, robotics |
| **Permanent Magnet (PM)** | Lower cost and lower resolution (typically 7.5° to 15° per step); good holding torque. | Printers, scanners, HVAC valves |
| **Variable Reluctance (VR)** | Plain iron rotor without magnets; fast response, low torque, no detent torque when unpowered. | Industrial indexing, specialized positioning |

## Key Specifications & Sizes

- **NEMA Frame Sizes**: Standardized by faceplate dimensions rather than power (e.g., NEMA 17 has a 1.7 × 1.7-inch faceplate, while NEMA 23 is 2.3 × 2.3 inches). Longer motor bodies within the same NEMA size generally provide higher torque.

- **Holding Torque**: The maximum torque the motor can resist while energized and stationary (measured in N·cm or oz·in).

- **Microstepping**: A driver technique that splits full steps into smaller increments (such as 1/16 or 1/32 step) for smoother, quieter motion.

- **Closed-Loop Steppers**: Hybrid steppers fitted with an encoder to detect and correct missed steps under heavy loads.

## Pros vs. Cons

- **Advantages**: High positioning accuracy, full torque at standstill (holding torque), high reliability (no brushes to wear out), and simple open-loop control.

- **Limitations**: Torque drops significantly at high speeds, motors draw full current even when stationary (generating heat), and open-loop setups can lose position if overloaded.

If you are selecting or setting up a stepper motor, let me know:

- Your **application** (such as a CNC router, 3D printer, or robotic joint)
- Required **load or torque**
- Any **controller or driver** you plan to use

I can help you size the motor and match the right electronics.

---

What is step?
