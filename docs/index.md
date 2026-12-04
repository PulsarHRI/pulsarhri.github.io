Build with
{ .pulsar-home-eyebrow }

# PULSAR HRI's ECOSYSTEM { .pulsar-home-title }

The PULSAR HRI Developer Hub brings together the whole ecosystem of hardware, software, control, and simulation information enabling Developers to build highly dynamic robotics systems for human-robot interaction.

See full catalogue of products and more at [pulsarhri.com](https://pulsarhri.com/)
{ .pulsar-home-intro }

## Choose your path { .pulsar-home-paths }

| I want to… | Start here |
| --- | --- |
| Move one physical actuator without code | [Pulsar App · direct USB](quickstart/pulsar_app.md) |
| Control one physical actuator with Python or Rust | [Pulsar SDK · direct USB](quickstart/sdk_usb.md) |
| Control several physical actuators on CAN FD | [Pulsar SDK · CAN FD](quickstart/sdk_can.md) |
| Develop with virtual actuators (no hardware required) | [Pulsar SDK · virtual actuators](quickstart/sdk_virtual.md) |
| Design a robotic platform | [Hardware](hardware/index.md) and [AUGUR Digital Twin](augur/index.md) |

### Ecosystem Map { .pulsar-home-areas }

![PULSAR HRI SDK ecosystem map showing the hardware, software, control, and simulation components and how they connect.](assets/images/pulsar_docs_sdk_3_0_ecosystem_map.png){ .pulsar-home-ecosystem loading="lazy" }

### Actuators and Logic { .pulsar-home-areas }

-   ### Hardware (Real)

    Mount and power an actuator, understand its interfaces, and connect by USB or CAN FD.

    [Explore hardware](hardware/index.md)

-   ### AUGUR Digital Twin (Virtual)

    Run validated virtual actuator models and couple them to external robot simulators.

    [Explore AUGUR Digital Twin](augur/index.md)

-   ### Firmware

    Check SDK-to-firmware compatibility, update actuators, and access the firmware update portal.

    [Explore firmware](firmware/index.md)

-   ### Control

    The physical firmware and AUGUR Digital Twin models run the same low-level control algorithms at 20 kHz.

    [Explore Control](control_architectures/index.md)

## Software Interfaces { .pulsar-home-areas }

-   ### Pulsar App

    Use the no-code browser GUI to connect, configure, command, and inspect one physical actuator over USB.

    [Open Pulsar App documentation](pulsar_app/index.md)

-   ### Pulsar Python SDK (`3.1.0`)

    Build Python applications for physical and virtual actuators, from one device to multi-domain robot platforms.

    [Explore Pulsar Python SDK](sdk/index.md)

-   ### Pulsar Rust SDK (`1.1.0`)

    Build safe, native Rust applications sharing the same execution domains, lifecycle, safety, and digital-twin model as Python.

    [Explore Pulsar Rust SDK](sdk/index.md)

## Compatibility at a glance

- **Two official SDKs**: **Pulsar Python SDK `3.1.0`** (`pulsar-sdk`) and **Pulsar Rust SDK `1.1.0`** (`pulsar-rs-sdk`). Both share the same conceptual model, lifecycle, safety guarantees, and digital twins.
- **Physical actuator firmware requirement**: **`2.2.5` or newer** for SDK `3.1.0` / Rust `1.1.0` (firmware below `2.2.5` should use SDK `3.0.0` from the version selector or [update firmware](firmware/index.md)).
- **Supported hosts**: **Linux x86_64**, **Linux ARM64**, and **Windows x86_64**.
- **Language runtimes**: **Python 3.10–3.13** and **Rust 1.85+**.
- macOS is not currently supported.
- The Pulsar App controls one physical actuator at a time.

Need help? Visit [Support](faq_issues.md#support) or [FAQ and Support](faq_issues.md).

![pulse98 actuators with virtual glow.](assets/images/actuators_digital_twin_transition_5loops.gif){ .pulsar-home-animation loading="lazy" }
