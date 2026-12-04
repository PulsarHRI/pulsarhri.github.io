Pulsar SDK
{ .pulsar-home-eyebrow }

# Examples

Complete, runnable examples for both **Pulsar Python SDK (`3.1.0`)** and **Pulsar Rust SDK (`1.1.0`)** are maintained in the examples repository:

- **Repository**: [github.com/PulsarHRI/pulsar-sdk-examples](https://github.com/PulsarHRI/pulsar-sdk-examples)
- **Python SDK (`3.1.0`) examples**: [python-sdk/](https://github.com/PulsarHRI/pulsar-sdk-examples/tree/main/python-sdk)
- **Rust SDK (`1.1.0`) examples**: [rust-sdk/](https://github.com/PulsarHRI/pulsar-sdk-examples/tree/main/rust-sdk)

The repository covers lifecycle, USB & CAN discovery, CAN adapter diagnostics, control modes & feedforwards, online limit updates, telemetry & callback controllers, firmware safety & fault recovery, multi-bus groups & platforms, pure virtual & mixed setups, plus a **dual-arm 4DoF MuJoCo sim-to-real demo** with online switching.

---

## Compact snippets

### Telemetry logging (USB)

=== "Python"

    ```python
    import csv
    from time import sleep

    from pulsar_sdk import (
        ControlConfiguration,
        Mode,
        PcpOverUsb,
        PulsarActuatorReal,
        TelemetryItems,
    )

    items = (TelemetryItems.POSITION, TelemetryItems.VELOCITY)
    actuator = PulsarActuatorReal(PcpOverUsb(), address=0)

    with actuator, open("telemetry.csv", "w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("position_rad", "velocity_rad_s"))

        def log_sample(_address, telemetry):
            writer.writerow((telemetry[items[0]], telemetry[items[1]]))

        actuator.configure(
            ControlConfiguration(Mode.VELOCITY, items, 100, control_rate_hz=50.0)
        )
        actuator.set_telemetry_callback(log_sample)
        actuator.enable()
        for _ in range(100):
            actuator.set_command(0.0)
            sleep(0.02)
        actuator.disable()
        actuator.set_telemetry_callback(None)
    ```

=== "Rust"

    ```rust
    use std::sync::{Arc, Mutex};
    use std::thread::sleep;
    use std::time::Duration;

    use pulsar_rs_sdk::{
        ControlConfiguration, Mode, PcpOverUsb, PulsarActuatorReal, TelemetryItem,
    };

    let usb = PcpOverUsb::new()?;
    let actuator = PulsarActuatorReal::on_usb(&usb)?;
    let samples: Arc<Mutex<Vec<(f64, f64)>>> = Arc::new(Mutex::new(Vec::new()));
    let log_buf = Arc::clone(&samples);

    actuator.connect()?;
    let cfg = ControlConfiguration::new(
        Mode::Velocity,
        [TelemetryItem::Position, TelemetryItem::Velocity],
        100.0,
    )?
    .with_control_rate_hz(50.0)?;
    actuator.configure(&cfg)?;
    actuator.set_telemetry_callback(Some(Arc::new(move |_addr, telem| {
        if let (Some(p), Some(v)) = (
            telem.get(&TelemetryItem::Position),
            telem.get(&TelemetryItem::Velocity),
        ) {
            log_buf.lock().unwrap().push((p.as_f64(), v.as_f64()));
        }
    })))?;

    actuator.enable()?;
    for _ in 0..100 {
        actuator.set_command(0.0)?;
        sleep(Duration::from_millis(20));
    }
    actuator.disable()?;
    actuator.set_telemetry_callback(None)?;
    actuator.disconnect()?;
    println!("Logged {} samples", samples.lock().unwrap().len());
    ```

### Two CAN domains in one platform

Each USB-to-CAN adapter gets its own `PcpOverCan` domain (so addresses may repeat across buses), while `Platform` coordinates lifecycle and safety across both arms:

=== "Python"

    ```python
    from pulsar_sdk import (
        ActuatorGroup,
        ControlConfiguration,
        ControlParams,
        Mode,
        PcpOverCan,
        Platform,
        PulsarActuatorReal,
        TelemetryItems,
    )

    right_can = PcpOverCan("<right-adapter-port>")
    left_can = PcpOverCan("<left-adapter-port>")

    right_arm = ActuatorGroup(
        "right_arm",
        {
            "shoulder": PulsarActuatorReal(right_can, address=23),
            "elbow": PulsarActuatorReal(right_can, address=24),
        },
    )
    left_arm = ActuatorGroup(
        "left_arm",
        {
            "shoulder": PulsarActuatorReal(left_can, address=23),
            "elbow": PulsarActuatorReal(left_can, address=24),
        },
    )
    robot = Platform({"right_arm": right_arm, "left_arm": left_arm})
    config = ControlConfiguration(
        mode=Mode.IMPEDANCE,
        telemetry_items=(TelemetryItems.POSITION, TelemetryItems.VELOCITY),
        telemetry_rate_hz=500,
        control_rate_hz=500,
    )

    def controller(metadata, telemetry):
        return {
            name: {ControlParams.COMMAND: values[TelemetryItems.POSITION]}
            for name, values in telemetry.items()
        }

    with robot:
        robot.configure({"right_arm": config, "left_arm": config})
        robot.zero_position()
        robot.set_control_callback(controller)
        robot.enable()
        # Run application loop here
        robot.disable()
    ```

=== "Rust"

    ```rust
    use std::collections::BTreeMap;
    use std::sync::Arc;

    use pulsar_rs_sdk::{
        ActuatorGroup, ControlConfiguration, ControlParam, Mode, PcpOverCan,
        Platform, PulsarActuatorReal, TelemetryItem,
    };

    let right_can = PcpOverCan::with_port("<right-adapter-port>")?;
    let left_can = PcpOverCan::with_port("<left-adapter-port>")?;

    let right_arm = ActuatorGroup::new(
        "right_arm",
        [
            ("shoulder".into(), PulsarActuatorReal::on_can(&right_can, 23)?.actuator().clone()),
            ("elbow".into(), PulsarActuatorReal::on_can(&right_can, 24)?.actuator().clone()),
        ],
    )?;
    let left_arm = ActuatorGroup::new(
        "left_arm",
        [
            ("shoulder".into(), PulsarActuatorReal::on_can(&left_can, 23)?.actuator().clone()),
            ("elbow".into(), PulsarActuatorReal::on_can(&left_can, 24)?.actuator().clone()),
        ],
    )?;
    let robot = Platform::new([
        ("right_arm".into(), right_arm),
        ("left_arm".into(), left_arm),
    ])?;

    let config = ControlConfiguration::new(
        Mode::Impedance,
        [TelemetryItem::Position, TelemetryItem::Velocity],
        500.0,
    )?
    .with_control_rate_hz(500.0)?;

    robot.connect()?;
    robot.configure(&BTreeMap::from([
        ("right_arm".into(), config.clone()),
        ("left_arm".into(), config),
    ]))?;
    robot.zero_position()?;
    robot.set_control_callback(Some(Arc::new(|_meta, telem| {
        let batch = telem
            .into_iter()
            .filter_map(|(name, vals)| {
                let pos = vals.get(&TelemetryItem::Position)?.as_f64();
                Some((name, BTreeMap::from([(ControlParam::Command, pos)])))
            })
            .collect();
        Some(batch)
    })))?;
    robot.enable()?;
    // Run application loop here
    robot.disable()?;
    robot.disconnect()?;
    ```

### Mixed physical and virtual platform

=== "Python"

    ```python
    from pulsar_sdk import (
        ActuatorGroup,
        ControlConfiguration,
        ControlParams,
        Mode,
        PcpOverUsb,
        Platform,
        PulsarActuatorReal,
        PulsarActuatorVirtual,
        TelemetryItems,
        VirtualWorld,
    )

    physical = ActuatorGroup(
        "physical",
        {"joint": PulsarActuatorReal(PcpOverUsb(), address=0)},
    )
    world = VirtualWorld()
    virtual = ActuatorGroup(
        "virtual",
        {"joint": PulsarActuatorVirtual(world, model="PULSE115-60G", address=1)},
    )
    robot = Platform({"physical": physical, "virtual": virtual})
    config = ControlConfiguration(
        Mode.VELOCITY, (TelemetryItems.VELOCITY,), 100, control_rate_hz=100
    )

    def controller(_metadata, _telemetry):
        return {"joint": {ControlParams.COMMAND: 0.0}}

    with robot:
        robot.configure({"physical": config, "virtual": config})
        robot.set_control_callback(controller)
        robot.enable()

        # Physical telemetry arrives from USB; step the virtual world explicitly:
        for _ in range(100):
            world.step()

        robot.disable()
    ```

=== "Rust"

    ```rust
    use std::collections::BTreeMap;
    use std::sync::Arc;

    use pulsar_rs_sdk::{
        ActuatorGroup, ControlConfiguration, ControlParam, Mode, PcpOverUsb,
        Platform, PulsarActuatorReal, PulsarActuatorVirtual, TelemetryItem,
        VirtualWorld,
    };

    let usb = PcpOverUsb::new()?;
    let physical = ActuatorGroup::new(
        "physical",
        [("joint".into(), PulsarActuatorReal::on_usb(&usb)?.actuator().clone())],
    )?;

    let world = VirtualWorld::new()?;
    let virtual_group = ActuatorGroup::new(
        "virtual",
        [(
            "joint".into(),
            PulsarActuatorVirtual::new(&world, "PULSE115-60G", Some(1))?
                .actuator()
                .clone(),
        )],
    )?;

    let robot = Platform::new([
        ("physical".into(), physical),
        ("virtual".into(), virtual_group),
    ])?;
    let config = ControlConfiguration::new(Mode::Velocity, [TelemetryItem::Velocity], 100.0)?
        .with_control_rate_hz(100.0)?;

    robot.connect()?;
    robot.configure(&BTreeMap::from([
        ("physical".into(), config.clone()),
        ("virtual".into(), config),
    ]))?;
    robot.set_control_callback(Some(Arc::new(|_meta, _telem| {
        Some(BTreeMap::from([(
            "joint".into(),
            BTreeMap::from([(ControlParam::Command, 0.0)]),
        )]))
    })))?;
    robot.enable()?;
    for _ in 0..100 {
        world.step()?;
    }
    robot.disable()?;
    robot.disconnect()?;
    ```

!!! warning
    Validate motion examples on your target mechanism with conservative commands and limits before running real hardware.
