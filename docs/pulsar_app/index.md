Pulsar App
{ .pulsar-home-eyebrow }

# Pulsar App

Pulsar App is the no-code browser interface for connecting to, configuring, commanding, and monitoring one physical PULSE actuator over direct USB.

Open Pulsar App at:

[https://app.pulsarhri.com/](https://app.pulsarhri.com/)

The app controls one physical actuator at a time. For multiple actuators, CAN FD buses, or virtual AUGUR Digital Twin actuators, use [Pulsar SDK (Python & Rust)](../sdk/index.md).

## Main capabilities

- discover and connect to one physical actuator over direct USB;
- switch between torque, velocity, position, and impedance control modes;
- adjust supported control parameters, gains, and safety limits;
- monitor live telemetry plots and diagnostics;
- check firmware status and launch the firmware update workflow.

## Requirements

- a securely mounted, powered physical PULSE actuator (48 V DC supply);
- direct USB-A to USB-C connection to the computer;
- Linux or Windows;
- **Chrome or another Chromium-based browser** (WebSerial support; Firefox is not supported);
- browser permission to access the connected serial device.

## Step-by-step quickstart

Read [Safety and prerequisites](../hardware/safety.md) before enabling output.

### 1. Connect the actuator

1. Complete [Actuator setup](../hardware/actuator_setup.md) and mount the actuator securely so it cannot move unexpectedly.
2. Connect the 48 V DC power cable and switch on the power supply.
3. Confirm the [status LED](../hardware/led.md) turns on.
4. Connect the actuator directly to the computer with a USB-C cable and confirm the LED indicates USB communication.

![Power and USB connection](../assets/images/PWR_USB_connection.png){ width="60%" }

### 2. Open Pulsar App and select the device

1. Open [https://app.pulsarhri.com/](https://app.pulsarhri.com/) in Chrome or a Chromium-based browser.
2. Grant browser permission to access the connected serial port when prompted.
3. Select the actuator under **Devices** (click refresh if it is not listed immediately).

!!! warning
    Once connected and enabled, commands can cause immediate motion. Keep people, cables, tools, and loose objects outside the operating area.

### 3. Run a first velocity or position test

**Velocity control:**

1. Select **Speed Control** and confirm the setpoint is `0 rad/s`.
2. Press **Play**.
3. Increase the setpoint gradually and observe the actuator and live telemetry plot.
4. Return the setpoint to `0` before stopping or changing mode.

**Position control:**

1. Select **Position Control** and press **SET 0 POSITION** to define the current output position as zero.
2. Press **Play** while the setpoint is `0 rad`.
3. Change the position setpoint in small increments and observe the response.

Change gains and limits only in small increments; aggressive gains can produce overshoot or unstable motion.

## Next steps

- [Direct USB · Pulsar SDK quickstart](../quickstart/sdk_usb.md)
- [Firmware updates and compatibility](../firmware/index.md)
- [Control architectures](../control_architectures/index.md)
- [CAN FD connectivity](../hardware/connectivity/can.md)
