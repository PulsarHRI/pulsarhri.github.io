Hardware
{ .pulsar-home-eyebrow }

# Direct USB

Direct USB is the simplest physical connection for one actuator.

## Connect

1. Complete [Actuator setup](../actuator_setup.md).
2. Connect the actuator directly to the computer using a USB-C cable.
3. Confirm that the LED indicates USB communication; see [LED status indicators](../led.md).

![Power and USB connection](../../assets/images/PWR_USB_connection.png)

## Verify

Use either:

- [Pulsar App](../../pulsar_app/index.md); or
- [Pulsar SDK (Python & Rust)](../../sdk/index.md) with `PcpOverUsb` and actuator address `0`.

The SDK and CLI auto-detect the port when possible. If several Pulsar serial devices are connected, pass the port explicitly.

## Continue

- [Direct USB · Pulsar App (browser)](../../quickstart/pulsar_app.md)
- [Direct USB · Pulsar SDK](../../quickstart/sdk_usb.md)
- [Physical actuators (USB & CAN)](../../sdk/physical/index.md)
