Firmware
{ .pulsar-home-eyebrow }

# Firmware

Keeping your PULSAR device firmware up to date provides bug fixes, improved safety behavior, and new SDK capabilities. Firmware availability and compatibility vary by actuator model.

## SDK and firmware compatibility

| SDK version | Required actuator firmware | CAN adapter firmware | Notes |
| --- | --- | --- | --- |
| **Python SDK `3.1.0` / Rust SDK `1.1.0`** *(current)* | **`>= 2.2.5`** | **`>= 2.1.3`** *(for CAN status APIs)* | Offloads active error safety (`DampedRelease`, `HoldPosition`, `LimitTorque`) and command freshness watchdog to actuator firmware; supports online writes of all 9 limit parameters and typed CAN adapter diagnostics. |
| **Python SDK `3.0.0` / Rust SDK `1.0.0`** | `< 2.2.5` (from `2.0.4`) | Any `2.x` | Use version **`3.0.0`** from the documentation version selector in the top bar for actuators running firmware older than `2.2.5`, or update the actuator firmware. |

!!! important "Firmware `>= 2.2.5` required for SDK `3.1.0` / Rust `1.1.0`"
    SDK `3.1.0` (Python) and `1.1.0` (Rust) target actuator firmware **`2.2.5` or newer** so firmware-offloaded safety actions, command freshness watchdogs, and latched fault recovery work reliably even across host crashes or disconnects. If your hardware runs an older firmware version and cannot be updated yet, select **`3.0.0`** in the site header version dropdown.

## Check for updates

Use the [firmware update portal](https://update.pulsarhri.com) to manage updates for your PULSAR devices. Other parts of the ecosystem will direct you there when an update is available.

!!! note "Compatibility"
    The update portal automatically checks firmware compatibility with your actuator model. Follow the instructions provided there.
