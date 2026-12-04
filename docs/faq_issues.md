Developer Hub
{ .pulsar-home-eyebrow }

# FAQ and Support

## Support { #support }

For product and integration support, contact PULSAR HRI:

- Email: [support.dt@pulsarhri.com](mailto:support.dt@pulsarhri.com)
- Monday–Thursday: 08:00–17:00 GMT
- Friday: 08:00–13:00 GMT

Include the actuator model, firmware version, host operating system, connection type, and a concise description of what happened.

For Developer Hub bugs or documentation requests, open an issue:

[github.com/PulsarHRI/pulsarhri.github.io/issues](https://github.com/PulsarHRI/pulsarhri.github.io/issues)

Do not post credentials, private packages, serial numbers, or other sensitive information in a public issue.

## Frequently asked questions

### Which interface should I use first?

Use [Pulsar App](pulsar_app/index.md) for one physical actuator without code, direct USB with [Pulsar SDK (Python or Rust)](quickstart/sdk_usb.md) for single-actuator programming, CAN FD for several physical actuators, and `VirtualWorld` when no hardware is available and you want to develop against AUGUR Digital Twins.

### Which firmware is required by Pulsar SDK?

**Pulsar Python SDK `3.1.0`** and **Pulsar Rust SDK `1.1.0`** require physical actuator firmware **`2.2.5` or newer** (and CAN adapter firmware **`2.1.3` or newer** for typed CAN adapter diagnostics). For actuators running firmware below `2.2.5`, select version **`3.0.0`** in the documentation version dropdown or [update firmware](firmware/index.md).

### Where are the Rust SDK docs?

**Pulsar Rust SDK `1.1.0`** is documented side-by-side with Python throughout [Pulsar SDK (Python & Rust)](sdk/index.md), with installation instructions in [Install](sdk/install.md) and a dedicated [Rust API reference](sdk/rust_api_reference.md).

### Is macOS supported?

No. Currently supported hosts are Linux `x86_64`, Linux `aarch64`, and Windows `x86_64`.

### Does Pulsar App control virtual actuators?

No. Pulsar App controls one physical actuator at a time over direct USB. Use [Pulsar SDK](sdk/index.md) for multiple actuators, CAN FD, or virtual actuators.

### Do you support EtherCAT?

EtherCAT support is planned for Q1 2027 through native board integration, or through an EtherCAT-to-CAN adapter for CAN-based PULSE actuators.

## Known limitations

- **Co-simulation ergonomics:** a future bulk exchange helper may return elapsed ticks and telemetry directly while retaining the low-level `VirtualWorld.step()` API.

For help with a current application, use [Support](#support) or open an issue in the [Developer Hub repository](https://github.com/PulsarHRI/pulsarhri.github.io/issues).
