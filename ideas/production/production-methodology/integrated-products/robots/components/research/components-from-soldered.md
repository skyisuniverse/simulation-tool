# Humanoid robot prototype. Components from soldered.com

From conversation with Gemini on [components from soldered.com](https://share.google/aimode/9wA9i1DiCXmoacCv0)

For a humanoid robot prototype, 

- the **[Qwiic Ecosystem](https://soldered.com/blogs/learn/qwiic-ecosystem-explained)**, 
- **Microcontrollers & Dev Boards**,
- **Sensors & Modules**,
- **Actuators & Outputs**,
- and **Power & Batteries collections**
 
on Soldered offer the most useful building blocks.

Using modular Qwiic/I2C breakouts lets you rapidly test distributed sub-systems (like hand sensors, joint telemetry, and head displays) without designing custom PCBs first.

## 1. Compute & Distributed Control

- **[Microcontrollers & Dev Boards](https://soldered.com/collections/microcontrollers-dev-boards) (NULA Boards)**: Compact boards like the **[NULA Mini ESP32-C6](https://docs.soldered.com/nula-mini-esp32-c6/overview/)** work well as localized joint or limb controllers. You can use them to read local sensors and handle wireless telemetry back to a main onboard computer (like a Raspberry Pi).
  - [NULA boards](https://soldered.com/collections/nula-boards)
  - [Raspberry Pi](https://soldered.com/collections/raspberry-pi-micro-bit)
  - [Programmers & Debuggers](https://soldered.com/collections/programmers-debuggers)

- **[Communication & Expanders](https://soldered.com/collections/communication-wireless)**: An **[I2C Multiplexer (TCA9548A Breakout)](https://soldered.com/products/i2c-multiplexer-tca9548a-breakout?_pos=1&_psq=TCA9548A&_psid=10d33615c&_ss=e)** is essential for humanoid hands or limbs where you need to read multiple identical sensors (e.g., joint encoders or tactile sensors) that share the same default I2C address.
  - [Communication & Wireless](https://soldered.com/collections/communication-wireless)
  - [Expanders and Extenders](https://soldered.com/collections/expanders-and-extenders)

## 2. Sensing & Telemetry

- **Power Monitoring**: The **[Voltage & Current Sensor (INA219 Breakout)](https://soldered.com/products/voltage-current-sensor-ina219-breakout?_pos=1&_psq=INA219&_psid=d3611d7a3&_ss=e)** allows you to monitor real-time power draw and stall currents on individual limb actuators or the main battery bus.
  - [Power & Batteries](https://soldered.com/collections/power-batteries)

- **Position & Proximity**: **[Rotary Encoders (with Qwiic)](https://soldered.com/products/rotary-encoder-board-with-easyc?_pos=3&_psq=rotary&_psid=5d279be41&_ss=e)** are useful for testing joint angle feedback on prototype limbs, while **[Ultrasonic Modules (HC-SR04)](https://soldered.com/products/ultrasonic-module-hc-sr04?_pos=1&_psq=HC-SR04&_psid=2dd7dbcc5&_ss=e)** ([Ultrasonic Sensor With Qwiic](https://soldered.com/products/ultrasonic-sensor-with-qwiic?_pos=2&_psq=HC-SR04&_psid=2dd7dbcc5&_ss=e)) or **[Digital Light & Proximity Sensors (LTR-507)](https://soldered.com/products/digital-light-proximity-sensor-ltr-507-breakout?_pos=1&_psq=light&_psid=5450f4a77&_ss=e)** provide basic obstacle detection and close-range gripper sensing.
  - [Sensors & Modules](https://soldered.com/collections/sensors-modules)

- **Thermal Monitoring**: Temperature sensors (like the [DS18B20](https://soldered.com/products/waterproof-ds18b20-temperature-sensor?_pos=1&_psq=DS18B20&_psid=f3b07afa9&_ss=e) or [TMP117](https://soldered.com/products/tmp117-temperature-sensor?_pos=1&_psq=TMP117&_psid=343f765aa&_ss=e) shown in the catalog) help track heat buildup near motor drivers and batteries.
  - [Sensors: Environmental (Temp, Humidity, Gas)](https://soldered.com/collections/environmental-temp-humidity-gas)

## 3. Actuation & Head/Face UI

- **Actuators & Outputs**: Servo Motors (e.g. [TowerPro SG90](https://soldered.com/products/servo-motor-towerpro-sg90?_pos=1&_psq=SG90&_psid=0187109b9&_ss=e), [TowerPro MG958](https://soldered.com/products/servo-motor-towerpro-mg958?_pos=2&_psq=servo&_psid=337700d56&_ss=e), [TowerPro MG995](https://soldered.com/products/servo-motor-towerpro-mg995-180-degrees?_pos=5&_psq=servo&_psid=337700d56&_ss=e)) are suitable for lightweight, small-scale linkages such as finger actuation, neck pan/tilt mechanisms, or a miniature desktop prototype.
  - [Actuators & Outputs](https://soldered.com/collections/actuators-outputs)

- **Displays & Status Indicators**: A [0.96" OLED Display (SSD1306)](https://soldered.com/products/display-oled-i2c-white-0-96-ssd1306?_pos=1&_psq=SSD1306&_psid=0431c209c&_ss=e) or **Inkplate e-Paper module** can serve as a low-power status screen on the torso or expressive eyes on the robot's head. **[WS2812B Addressable RGB LED strips](https://soldered.com/products/addressable-rgb-led-strip-ws2812-5v-ip20?_pos=2&_psq=WS2812B&_psid=95b1eab19&_ss=e)** are great for clear visual state feedback (booting, error states, battery level).
  - [Inkplate (displays)](https://soldered.com/collections/inkplate-e-paper-displays)
  - [LEDs & Lighting](https://soldered.com/collections/leds-lightning)

## 4. Power Distribution & Prototyping

- **Power & Batteries**: **[Step-Down Modules (LM2596S)](https://soldered.com/products/step-down-module-with-lm2596s?_pos=1&_psq=LM2596S&_psid=c2158024d&_ss=e)** help regulate higher battery voltages down to the 5V or 3.3V rails required by logic boards and servos. [Li-Po batteries](https://soldered.com/collections/batteries-holders) and protected [chargers](https://soldered.com/collections/battery-chargers-management) are useful for powering isolated, low-draw subsystems during bench testing.
  - [Power & Batteries](https://soldered.com/collections/power-batteries)
  - [Voltage Regulators & Converters](https://soldered.com/collections/voltage-regulators-converters)

- **Qwiic Cables & Adapters**: Using standardized [Qwiic cables](https://soldered.com/collections/qwiic-cables-adapters) and Raspberry Pi [Qwiic Adapters](https://soldered.com/collections/qwiic-cables-adapters) speeds up wiring harnesses across joints during early mechanical assembly.
  - [Qwiic Cables & Adapters](https://soldered.com/collections/qwiic-cables-adapters)
  - [Qwiic Ecosystem](https://soldered.com/collections/qwiic-ecosystem)

## Prototype Caveat

While these components are ideal for **electronics integration**, **sensor testing**, and **small-scale or upper-body prototypes**, full-scale bipedal walking requires high-torque brushless (BLDC) actuators, dedicated FOC motor controllers, and high-discharge battery management systems beyond standard hobbyist breakouts.

To narrow down exact parts from their catalog, let me know:

- **Prototype scale** (desktop/miniature vs. full-size upper body or full humanoid)
- **Primary focus** (dexterous hands, sensor suite, torso/head UI, or full-body control)
