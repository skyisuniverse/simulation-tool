# PCBs

Conversation with Gemini on [Roadster PCBs](https://share.google/aimode/PFrIo7Rm8fM8sYZd3)

> Consider creating a car like Tesla Roadster. List, what types of PCBs would be required for it?

To build a high-performance electric vehicle (EV) like the Tesla Roadster, you need dozens of specialized Printed Circuit Boards (PCBs) designed to handle extreme temperatures, high voltages, constant vibration, and high-speed data processing.

These PCBs fall into **five main functional categories**:

## 1. High-Voltage Powertrain & Battery Management

Because an electric supercar operates on high-voltage architecture (typically 400V to 800V+), these boards require heavy copper layers, wide trace spacing for electrical isolation, and high thermal conductivity.

- **Battery Management System (BMS) Master & Slave PCBs**: Monitor individual cell voltages, temperatures, and state-of-charge across thousands of battery cells, managing cell balancing and safety cutoffs.

- **Traction Inverter Gate Driver & Control PCBs**: Convert DC battery power into three-phase AC power to drive the electric motors at extreme RPMs. They use thick-copper or Insulated Metal Substrate (IMS) designs to dissipate intense heat from SiC (Silicon Carbide) MOSFETs.

- **DC-DC Converter PCBs**: Step down high-voltage battery power to 12V or 48V to run standard vehicle electronics.

- **On-Board Charger (OBC) PCBs**: Manage AC-to-DC power conversion when plugged into Level 1 or Level 2 charging stations, as well as communication protocols for DC fast charging.

## 2. Autonomous Driving & Compute (ADAS)

High-performance EVs rely on centralized computing for driver assistance, stability control, and telemetry.

- **Autopilot / FSD Computer Board**: A complex High-Density Interconnect (HDI) multi-layer PCB housing powerful System-on-Chips (SoCs), high-speed memory (GDDR/LPDDR), and neural network accelerators.
- **Sensor Fusion & Camera PCBs**: Rigid-flex PCBs mounted inside compact housings around the car's perimeter for optical cameras, ultrasonic sensors, and radar modules.

## 3. Infotainment, Cockpit & Connectivity

- **Central Touchscreen & Instrument Cluster PCBs**: HDI boards driving high-resolution displays, haptic feedback, and graphics processing.
- **Telematics & Connectivity PCBs**: RF (Radio Frequency) and microwave boards using specialized laminates (like Rogers material) to handle 5G/LTE cellular data, Wi-Fi, Bluetooth, GPS/GNSS, and Ultra-Wideband (UWB) phone-key access.
- **Audio Amplifier PCBs**: Class-D amplifier boards optimized for low electromagnetic interference (EMI) and high efficiency.

## 4. Body Control & Chassis Systems

- **Body Control Modules (BCMs)**: Zonal controller PCBs that manage power windows, active aerodynamics (like retractable spoilers), LED matrix headlights, taillights, and motorized door latches.
- **Thermal Management PCBs**: Control the complex network of heat pumps, coolant valves, radiator fans, and cabin HVAC systems needed to keep both the battery pack and passengers at optimal temperatures.
- **Airbag & Restraint Control Module (RCM)**: Ultra-reliable PCBs equipped with accelerometers, gyroscopes, and backup capacitors to deploy airbags in milliseconds during a crash.

## 5. Actuation & Safety-Critical Systems

- **Electric Power Steering (EPS) & Brake-by-Wire PCBs**: Redundant, ASIL-D (highest automotive safety rating) compliant boards that translate driver inputs into precise mechanical steering and regenerative/friction braking.
- **Active Suspension Control PCBs**: Process real-time road data to adjust damping stiffness for track vs. street driving.

## Key PCB Manufacturing Requirements

Unlike consumer electronics, automotive PCBs for a car like the Roadster must meet **AEC-Q100/Q200** and **IPC Class 3** standards, requiring:

- **High-Tg FR-4 & Metal-Core (Aluminum/Copper) substrates** to survive under-hood and inverter heat.
- **Heavy Copper (3 oz to 10+ oz)** for high-current power distribution.
- **Conformal coating or potting** to protect against moisture, road salt, and vibration.

If you're exploring this for a specific project, let me know:

- Which **subsystem** you want to focus on (e.g., BMS, inverter, or infotainment)
- Your target **voltage architecture** (400V vs. 800V)

I can break down the exact **circuit topologies**, **key IC components**, or **PCB stackup specs** for that board.
