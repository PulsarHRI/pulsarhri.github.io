Pulsar SDK
{ .pulsar-home-eyebrow }

# Physical actuators (USB & CAN)

`PulsarActuatorReal` controls physical PULSE actuators (firmware **`>= 2.2.5`**) through either a direct USB domain (`PcpOverUsb`) or a CAN FD adapter domain (`PcpOverCan`).

Read [Safety and prerequisites](../../hardware/safety.md) before enabling physical hardware.

---

## Direct USB

Use `PcpOverUsb` for one actuator connected directly to the computer. Its address is always `0`.

=== "Python"

    ```python
    from time import sleep

    from pulsar_sdk import ControlConfiguration, Mode, PcpOverUsb, PulsarActuatorReal

    # Auto-detect when one Pulsar serial device is connected,
    # or pass "/dev/ttyACM0" (Linux) / "COM3" (Windows).
    usb = PcpOverUsb()
    actuator = PulsarActuatorReal(usb, address=0)

    with actuator:
        actuator.configure(ControlConfiguration(Mode.VELOCITY, control_rate_hz=50.0))
        actuator.enable()
        for _ in range(100):
            actuator.set_command(1.0)
            sleep(0.02)
        actuator.disable()
    ```

=== "Rust"

    ```rust
    use std::thread::sleep;
    use std::time::Duration;

    use pulsar_rs_sdk::{ControlConfiguration, Mode, PcpOverUsb, PulsarActuatorReal};

    // Auto-detect with PcpOverUsb::new(), or specify PcpOverUsb::with_port("/dev/ttyACM0") / "COM3".
    let usb = PcpOverUsb::new()?;
    let actuator = PulsarActuatorReal::on_usb(&usb)?;

    actuator.connect()?;
    let cfg = ControlConfiguration::new(Mode::Velocity, [], 0.0)?
        .with_control_rate_hz(50.0)?;
    actuator.configure(&cfg)?;
    actuator.enable()?;
    for _ in 0..100 {
        actuator.set_command(1.0)?;
        sleep(Duration::from_millis(20));
    }
    actuator.disable()?;
    actuator.disconnect()?;
    ```

See [Direct USB hardware connectivity](../../hardware/connectivity/usb.md) for wiring details.

---

## CAN FD

Use `PcpOverCan` for one or more actuators connected through a Pulsar USB-to-CAN adapter. Several actuators on the same bus must share the **same** `PcpOverCan` instance. Valid CAN addresses lie in `16..16382` and must be unique within each domain.

### Discover ports, addresses, and device info

Use `list_ports()` to enumerate adapters, `scan()` for address lists, and `scan_devices()` (`3.1.0` / `1.1.0`) to retrieve each responding actuator's `DeviceInfo` (model, firmware version, serial number, `pcb_revision`, and `mcu_uid`) in one broadcast ping:

=== "Python"

    ```python
    from pulsar_sdk import PcpOverCan

    ports = PcpOverCan.list_ports()
    print("Detected ports:", ports)

    with PcpOverCan(ports[0]) as can:
        for address, info in can.scan_devices():
            print(
                f"addr={address} model={info.model} fw={info.firmware_version} "
                f"pcb={info.pcb_revision} uid={info.mcu_uid}"
            )
    ```

=== "Rust"

    ```rust
    use pulsar_rs_sdk::PcpOverCan;

    let ports = PcpOverCan::list_ports()?;
    println!("Detected ports: {ports:?}");

    let can = PcpOverCan::with_port(&ports[0])?;
    can.connect()?;
    for (address, info) in can.scan_devices(0.12)? {
        println!(
            "addr={address} model={} fw={:?} pcb={:?} uid={:?}",
            info.model, info.firmware_version, info.pcb_revision, info.mcu_uid
        );
    }
    can.disconnect()?;
    ```

### Connect actuators on CAN

=== "Python"

    ```python
    from pulsar_sdk import PcpOverCan, PulsarActuatorReal

    can = PcpOverCan("/dev/ttyACM0")  # or "COM3" on Windows, or PcpOverCan() to auto-detect
    shoulder = PulsarActuatorReal(can, address=16)
    elbow = PulsarActuatorReal(can, address=17)
    ```

=== "Rust"

    ```rust
    use pulsar_rs_sdk::{PcpOverCan, PulsarActuatorReal};

    let can = PcpOverCan::with_port("/dev/ttyACM0")?; // or PcpOverCan::new()?
    let shoulder = PulsarActuatorReal::on_can(&can, 16)?;
    let elbow = PulsarActuatorReal::on_can(&can, 17)?;
    ```

### CAN adapter identity & bus status diagnostics (`>= 2.1.3` adapter firmware)

Query the USB-to-CAN adapter itself (read-only local endpoint; does not interrupt actuator traffic):

=== "Python"

    ```python
    from pulsar_sdk import PcpOverCan, uint32_counter_delta

    with PcpOverCan() as can:
        adapter = can.read_adapter_info()
        print("Adapter:", adapter.model, adapter.firmware_version)

        snap1 = can.read_can_status_snapshot()
        print(
            "Load 100ms:", snap1.load.load_100ms_percent,
            "Load 1s:", snap1.load.load_1s_percent,
            "TX/RX errors:", snap1.load.tx_errors, snap1.load.rx_errors,
            "Generations match:", snap1.generations_match,
        )

        # Compute wrap-safe uint32 counter deltas within one connection session:
        snap2 = can.read_can_status_snapshot()
        rx_delta = uint32_counter_delta(
            snap2.can_counters.rx_frames,
            snap1.can_counters.rx_frames,
        )
        print("RX frames delta:", rx_delta)
    ```

=== "Rust"

    ```rust
    use pulsar_rs_sdk::{PcpOverCan, uint32_counter_delta};

    let can = PcpOverCan::new()?;
    can.connect()?;

    let adapter = can.read_adapter_info(0.1)?;
    println!("Adapter: {} {:?}", adapter.model, adapter.firmware_version);

    let snap1 = can.read_can_status_snapshot(0.1, 2)?;
    println!(
        "Load 100ms: {:?}%, Load 1s: {:?}%, TX/RX errors: {}/{}, generations_match={}",
        snap1.load.load_100ms_percent(),
        snap1.load.load_1s_percent(),
        snap1.load.tx_errors,
        snap1.load.rx_errors,
        snap1.generations_match,
    );

    let snap2 = can.read_can_status_snapshot(0.1, 2)?;
    let rx_delta = uint32_counter_delta(
        snap2.can_counters.rx_frames,
        snap1.can_counters.rx_frames,
    );
    println!("RX frames delta: {rx_delta}");
    can.disconnect()?;
    ```

Individual pages (`0` = load/queues/health, `1` = CAN counters, `2` = USB/serial counters) can also be read via `read_can_status(page)`. Snapshots reuse cached readings inside the adapter's nominal `100 ms` update cadence. Invalid utilization windows report `None` rather than `0`.

### CAN bit-rate switching (BRS)

BRS is enabled by default and verified during actuator handshake. Coordinate bus-wide changes while drive output is inactive:

=== "Python"

    ```python
    with can:
        can.set_can_brs_enabled(True)
    ```

=== "Rust"

    ```rust
    can.connect()?;
    can.set_can_brs_enabled(true)?;
    ```

More than eight registered actuators on one bus is allowed, though the SDK logs a bus-utilization warning. Select only the telemetry signals you need and verify load with the [CAN bus utilization tool](../../hardware/connectivity/can_bus_utilization.md).

---

## Per-actuator watchdog and fault options

By default on firmware `>= 2.2.5`, connecting applies `DampedRelease` and a `500 ms` command freshness timeout (automatically resized by `control_rate_hz` during `configure()`). Override these per actuator when constructing `PulsarActuatorReal`:

=== "Python"

    ```python
    from pulsar_sdk import ControllerErrorAction, PcpOverCan, PulsarActuatorReal

    can = PcpOverCan()
    actuator = PulsarActuatorReal(
        can,
        address=16,
        commands_timeout_ms=200,
        commands_timeout_action=ControllerErrorAction.HOLD_POSITION,
        auto_clear_faults=False,
    )
    ```

=== "Rust"

    ```rust
    use pulsar_rs_sdk::{
        ControllerErrorAction, PcpOverCan, PulsarActuatorReal, RealActuatorOptions,
    };

    let can = PcpOverCan::new()?;
    let options = RealActuatorOptions {
        commands_timeout_ms: Some(200),
        commands_timeout_action: Some(ControllerErrorAction::HoldPosition),
        auto_clear_faults: false,
    };
    let actuator = PulsarActuatorReal::on_can_with_options(&can, 16, options)?;
    ```

Set `commands_timeout_ms` to `0` (or `control_rate_hz = 0.0`) to disable the command-freshness watchdog when sending non-periodic/one-shot commands. See [Lifecycle, safety, and recovery](../lifecycle_recovery.md) for complete safety policy and recovery details.
