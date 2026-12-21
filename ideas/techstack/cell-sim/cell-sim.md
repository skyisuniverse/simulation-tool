# cell-sim

[atopile/cell-sim](https://github.com/atopile/cell-sim)

> # Cell Simulator
>
>This cell-sim is designed to mimic a LiPo battery pack for develpoment of the surrounding electronics, like a BMS.
>
> - 16 channels
> - Open-Source hardware design, you can embed onto your own HIL setup
> - ⚡️ 0-4.5V and 0-500mA per channel
> - DMM muxed to each channel for arbitarily precise measurment
> - Open-circuit simulation on each channel
> - 📏 16bit ADC feedback for voltage and current
> - 🔌 USB w/ Python software interface (+ 100MBit Ethernet + WiFi waiting for firmware support)

---

From conversation with Gemini on [atopile/cell-sim](https://share.google/aimode/hNWw9YvD1KLeBPSLa)

> what is cell-sim ? https://github.com/atopile/cell-sim

cell-sim is **an open-source hardware battery cell simulator** designed by [atopile](https://github.com/atopile) to mimic a LiPo battery pack for testing and developing **Battery Management Systems (BMS)** and other electronics.

## Key Hardware Features

- **16 Independent Channels**: Outputs 0–4.5V (0.5V–4.4V via API) and 0–500mA per channel.
- **Precision Sensing**: Includes onboard 16-bit ADCs for voltage/current feedback, plus a multiplexed DMM connector to route any channel to an external digital multimeter.
- **Fault & Load Simulation**: Features per-channel relays to simulate open-circuit/open-wire faults and MOSFET load switches to quickly discharge output capacitors during voltage drops.
- **HIL Integration**: Built on an ESP32 and controlled over USB via a Python API, making it suitable for Hardware-in-the-Loop (HIL) test setups.

## Included Repository Files

- **Hardware ( `elec/` & `mech/`)**: Complete open-source circuit designs written in `ato` (`ato.yaml`) alongside manufacturing files (`cellsim.gerbers.zip`, BOM, and placement files) ready for JLCPCB.

- **Firmware (`firmware/`)**: PlatformIO-based firmware for the onboard ESP32.

- **Software (`lib/` & `example_set_voltages.py`)**: A Python library (`CellSim`) for automating channel states, voltage sweeps, and DMM switching.

Would you like to explore a specific part of the **cell-sim** repository—such as the 
- **atopile (`elec/`) circuit architecture**, 
- **Python HIL scripting**, 
- or **manufacturing setup**

— so I can break down how it works?
