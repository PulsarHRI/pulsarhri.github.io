Pulsar Rust SDK · 1.1.0
{ .pulsar-home-eyebrow }

# Rust API reference

Public API exported by **Pulsar Rust SDK `1.1.0`** (`pulsar_rs_sdk` crate):

```rust
use pulsar_rs_sdk::*;
```

Runtime semantics, wire values, and safety guarantees match [Pulsar Python SDK `3.1.0`](api_reference.md). This page documents the Rust types, signatures, and idioms.

## Key Python-to-Rust conventions

- **Errors**: fallible operations return `pulsar_rs_sdk::Result<T>` (`std::result::Result<T, SdkError>`). Inspect `err.kind()` (`SdkErrorKind`) and `err.successful_members()` (for partial command/parameter batch writes).
- **Handles**: `PcpOverUsb`, `PcpOverCan`, `VirtualWorld`, `ExecutionDomain`, `Actuator`, `PulsarActuatorReal`, `PulsarActuatorVirtual`, `ActuatorGroup`, and `Platform` are cheap `Arc`-backed handles that can be cloned across threads. `PulsarActuatorReal` and `PulsarActuatorVirtual` deref to `Actuator` (and expose `.actuator()`).
- **Maps & values**: public maps use `BTreeMap` for deterministic ordering. Numeric telemetry and parameter values use `NumericValue::{Integer(i64), Float(f64)}` with `.as_f64()`.
- **Scalar vs. mapped commands**: `set_command(f64)` sends a primary command; `set_control(&ControlValues)` sends a mapped `ControlParam -> f64` command.
- **Callbacks**: cross-thread callbacks are `Arc<dyn Fn(...) + Send + Sync + 'static>`. Share state via `Arc<Mutex<_>>` or atomics.
- **Drop safety (`1.1.0`)**: prefer explicit `disable()` + `disconnect()`. Dropping a connected handle without disconnecting applies the configured firmware safety action while in `DriveActive` (preserving any safety latch) or transitions cleanly to `InitConfig` while in `ConfigAndTelem`.
- **Naming**: `FeatureResult::ok()` (renamed from `is_ok()` in `1.1.0`), `Parameter` / `ControlParam` / `TelemetryItem` (singular enum names; canonical telemetry items only).

## Type aliases and callbacks

```rust
pub type Result<T> = std::result::Result<T, SdkError>;
pub type Telemetry = BTreeMap<TelemetryItem, NumericValue>;
pub type TelemetryBatch = BTreeMap<String, Telemetry>;
pub type ControlValues = BTreeMap<ControlParam, f64>;
pub type ControlBatch = BTreeMap<String, ControlValues>;
pub type ParameterValues = BTreeMap<Parameter, NumericValue>;

pub type ActuatorTelemetryCallback =
    Arc<dyn Fn(Option<u16>, Telemetry) + Send + Sync + 'static>;
pub type ActuatorDiagnosticCallback =
    Arc<dyn Fn(Actuator, ActuatorDiagnostic) + Send + Sync + 'static>;
pub type GroupControlCallback =
    Arc<dyn Fn(ControllerMetadata, TelemetryBatch) -> Option<ControlBatch> + Send + Sync + 'static>;
pub type GroupDiagnosticCallback =
    Arc<dyn Fn(ActuatorGroup, Actuator, ActuatorDiagnostic) + Send + Sync + 'static>;
```

## Domains

### `ExecutionDomain` and `ExecutionDomainId`

- `id() -> Result<ExecutionDomainId>` (`ExecutionDomainId::get(&self) -> u64`)
- `connect()`, `disconnect()`, `connection_state()`, `is_connected()`, `capabilities()`, `supports(Capability)`, `sync() -> Result<FeatureResult>`, `reset_telemetry_timestamp()`

### `PcpOverUsb`

- `list_ports() -> Result<Vec<String>>`
- `new() -> Result<Self>` (auto-detect), `with_port(port: &str) -> Result<Self>`
- `connect()`, `disconnect()`, `connection_state()`, `is_connected()`, `capabilities()`, `supports(Capability)`, `sync()`, `reset_telemetry_timestamp()`, `port() -> Result<Option<String>>`, `execution_domain() -> ExecutionDomain`, `domain_id() -> Result<ExecutionDomainId>`

### `PcpOverCan`

- `list_ports() -> Result<Vec<String>>`
- `new() -> Result<Self>` (auto-detect), `with_port(port: &str) -> Result<Self>`
- `scan() -> Result<Vec<u16>>`, `scan_range(start: u16, end: u16, timeout_s: f64) -> Result<Vec<u16>>`
- `scan_devices(timeout_s: f64) -> Result<Vec<(u16, DeviceInfo)>>`
- `read_adapter_info(timeout_s: f64) -> Result<DeviceInfo>`
- `read_can_status(page: u8, timeout_s: f64) -> Result<CanStatusPage>`
- `read_can_status_snapshot(timeout_s: f64, generation_retries: usize) -> Result<CanAdapterStatus>`
- `set_can_brs_enabled(enabled: bool) -> Result<()>`
- `connect()`, `disconnect()`, `connection_state()`, `is_connected()`, `capabilities()`, `supports(Capability)`, `sync()`, `reset_telemetry_timestamp()`, `port()`, `execution_domain()`, `domain_id()`
- Helper: `pub const fn uint32_counter_delta(current: u32, previous: u32) -> u32`

### `VirtualWorld`

- `new() -> Result<Self>`, `with_assets_path(path: impl AsRef<Path>) -> Result<Self>`, `with_options(time_step_hz: f64, assets_path: Option<&Path>) -> Result<Self>`
- `scan() -> Result<Vec<String>>`, `scan_installed() -> Result<Vec<(String, bool)>>`
- `step() -> Result<()>`
- `step_with_loads(loads_by_address: &BTreeMap<u16, f64>) -> Result<()>`
- `step_with_loads_and_names(loads_by_address: &BTreeMap<u16, f64>, loads_by_name: &BTreeMap<String, f64>) -> Result<()>`
- `time_step_hz() -> f64`, `time_step_s() -> f64`, `simulation_step_count() -> Result<u64>`, `simulation_time_s() -> Result<f64>`
- `connect()`, `disconnect()`, `connection_state()`, `is_connected()`, `capabilities()`, `supports(Capability)`, `sync()`, `reset_telemetry_timestamp()`, `execution_domain()`, `domain_id()`

## Actuators

### `Actuator`

Backend-neutral actuator handle (both `PulsarActuatorReal` and `PulsarActuatorVirtual` deref to `Actuator`):

- **Identity & state**: `domain()`, `address() -> Result<u16>`, `capabilities()`, `supports(Capability)`, `connection_state()`, `is_connected()`, `status() -> Result<ActuatorStatus>`, `mode() -> Result<Option<Mode>>`, `info() -> Result<DeviceInfo>`, `dropped_telemetry_packets() -> Result<u64>`
- **Lifecycle & control**: `connect()`, `disconnect()`, `configure(&ControlConfiguration)`, `set_mode(Mode)`, `switch_to(State)`, `request_state(State)`, `sync()`, `enable()`, `disable()`, `set_command(f64)`, `set_control(&ControlValues)`
- **Telemetry & callbacks**: `read_telemetry(&[TelemetryItem]) -> Result<Telemetry>`, `set_telemetry_callback(Option<ActuatorTelemetryCallback>)`, `set_diagnostic_callback(Option<ActuatorDiagnosticCallback>)`
- **Parameters & optional features**: `read_parameters(&[Parameter]) -> Result<ParameterValues>`, `set_parameters(&ParameterValues)` *(all 9 limit parameters writable during `DriveActive`)*, `set_torque_gain_preset(TorqueGainPreset)`, `set_velocity_gain_preset(VelocityGainPreset)`, `zero_position()`, `identify()`, `set_address(u16)`, `save_parameters()`, `enter_bootloader()`
- **Safety & recovery**: `set_error_action(ControllerErrorAction)`, `set_diagnostic_action(DiagnosticFlag, ControllerErrorAction)`, `set_diagnostic_damping(Option<f64>)`, `clear_faults() -> Result<bool>`, `resume()`, `recover()`, `override_diagnostic_safety(&[DiagnosticFlag])`

### `PulsarActuatorReal` and `RealActuatorOptions`

```rust
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub struct RealActuatorOptions {
    pub commands_timeout_ms: Option<u32>,
    pub commands_timeout_action: Option<ControllerErrorAction>,
    pub auto_clear_faults: bool,
}
```

Constructors:

- `PulsarActuatorReal::on_usb(&PcpOverUsb) -> Result<Self>`
- `PulsarActuatorReal::on_usb_with_options(&PcpOverUsb, RealActuatorOptions) -> Result<Self>`
- `PulsarActuatorReal::on_usb_with_diagnostics(&PcpOverUsb, &BTreeMap<DiagnosticFlag, ControllerErrorAction>, Option<f64>) -> Result<Self>`
- `PulsarActuatorReal::on_can(&PcpOverCan, u16) -> Result<Self>`
- `PulsarActuatorReal::on_can_with_options(&PcpOverCan, u16, RealActuatorOptions) -> Result<Self>`
- `PulsarActuatorReal::on_can_with_diagnostics(&PcpOverCan, u16, &BTreeMap<DiagnosticFlag, ControllerErrorAction>, Option<f64>) -> Result<Self>`
- `.actuator(&self) -> &Actuator`

### `PulsarActuatorVirtual`

- `PulsarActuatorVirtual::new(&VirtualWorld, model: &str, address: Option<u16>) -> Result<Self>`
- `PulsarActuatorVirtual::with_diagnostics(&VirtualWorld, model: &str, address: Option<u16>, &BTreeMap<DiagnosticFlag, ControllerErrorAction>, Option<f64>) -> Result<Self>`
- `.actuator(&self) -> &Actuator`

## Groups and platforms

### `ActuatorGroup`

- `ActuatorGroup::new(name: impl Into<String>, actuators: impl IntoIterator<Item = (String, Actuator)>) -> Result<Self>`
- `ActuatorGroup::with_options(name, actuators, telemetry_timeout_s: f64, controller_timeout_s: Option<f64>, policy: ControllerErrorPolicy) -> Result<Self>`
- **Inspect**: `name() -> &str`, `actuators() -> &BTreeMap<String, Actuator>`, `domain()`, `domain_id()`, `connection_state()`, `is_connected()`, `controller_state()`, `controller_error_policy()`, `status() -> Result<GroupStatus>`
- **Lifecycle**: `connect()`, `disconnect()`, `close()`, `close_with_disconnect(bool)`, `configure(&ControlConfiguration)`, `set_mode(Mode)`, `switch_to(State)`, `request_state(State)`, `sync()`, `reset_telemetry_timestamp()`, `enable()`, `disable()`, `zero_position() -> Result<BTreeMap<String, FeatureResult>>`
- **Commands & parameters**: `set_commands(&ControlBatch)`, `read_parameters(&BTreeMap<String, Vec<Parameter>>)`, `set_parameters(&BTreeMap<String, ParameterValues>)`, `set_parameters_unified(&ParameterValues)`, `set_torque_gain_presets(...)`, `set_torque_gain_preset(TorqueGainPreset)`, `set_velocity_gain_presets(...)`, `set_velocity_gain_preset(VelocityGainPreset)`, `save_parameters()`
- **Callbacks, safety & recovery**: `set_control_callback(Option<GroupControlCallback>)`, `set_diagnostic_callback(Option<GroupDiagnosticCallback>)`, `set_error_action(ControllerErrorAction)`, `set_diagnostic_action(DiagnosticFlag, ControllerErrorAction)`, `clear_faults() -> Result<bool>`, `resume()`, `recover()`, `raise_for_host_error()`

### `Platform`

- `Platform::new(groups: impl IntoIterator<Item = (String, ActuatorGroup)>) -> Result<Self>`
- **Inspect**: `groups() -> &BTreeMap<String, ActuatorGroup>`, `domains() -> Result<Vec<ExecutionDomain>>`, `domain_ids() -> Result<Vec<ExecutionDomainId>>`, `connection_state()`, `is_connected()`, `status() -> Result<BTreeMap<String, GroupStatus>>`
- **Lifecycle**: `connect()`, `disconnect()`, `close()`, `configure(&BTreeMap<String, ControlConfiguration>)`, `set_modes(&BTreeMap<String, Mode>)`, `switch_to(State)`, `request_state(State)`, `sync() -> Result<Vec<(ExecutionDomain, FeatureResult)>>`, `reset_telemetry_timestamp()`, `enable()`, `disable()`, `zero_position()`
- **Commands & parameters**: `set_commands(&BTreeMap<String, ControlBatch>)`, `read_parameters(...)`, `set_parameters(...)`, `set_parameters_unified(&ParameterValues)`, `set_torque_gain_presets(...)`, `set_torque_gain_preset(...)`, `set_velocity_gain_presets(...)`, `set_velocity_gain_preset(...)`, `save_parameters()`
- **Callbacks, safety & recovery**: `set_control_callback(Option<GroupControlCallback>)`, `set_diagnostic_callback(Option<GroupDiagnosticCallback>)`, `set_error_action(ControllerErrorAction)`, `set_diagnostic_action(DiagnosticFlag, ControllerErrorAction)`, `clear_faults() -> Result<bool>`, `resume()`, `recover()`, `raise_for_host_error()`

## Records and structs

- **`ControlConfiguration`**: `new(mode, telemetry_items, telemetry_rate_hz)`, `with_control_rate_hz(f64)`, `mode()`, `telemetry_items()`, `telemetry_rate_hz()`, `control_rate_hz()`, `actual_telemetry_rate_hz()`
- **`ControllerErrorPolicy`**: `new(action, damping, fallback)`, `Default`, `action()`, `damping()`, `fallback()` *(default damping `10.0` when `None`)*
- **`FeatureResult`**: fields `status`, `message`, `acknowledged`; methods `ok() -> bool`, `supported() -> bool`, `unsupported() -> bool`
- **`DeviceInfo`**: `model`, `serial_number`, `firmware_version`, `model_version`, `control_model_crc`, `pcb_revision: Option<u16>`, `mcu_uid: Option<[u32; 3]>`
- **`ControllerMetadata`**: `callback_count`, `elapsed_time_ms`, `mode`, `group_name`
- **`ActuatorDiagnostic`**: `address`, `flags: BTreeMap<DiagnosticFlag, String>`, `severity`, `device_timestamp_ms`, `raw_bits: u32`, `unknown_bits: Vec<u8>`; methods `bit_numbers() -> Vec<u8>`, `error_bit_numbers() -> Vec<u8>`
- **`SafetyMemberAttempt` / `SafetyAttempt`**: `action`, `transmitted`, `acknowledged`, `guaranteed`, `message`, plus `member_attempts: Vec<SafetyMemberAttempt>` on `SafetyAttempt`
- **`HostError`**: `code: HostErrorCode`, `message`, `actuator_addresses`, `safety_attempt`
- **`CanResetEvent`**: `host_monotonic_s: f64`, `device_timestamp_ms: Option<u32>`
- **`ActuatorStatus`**: `operating_state`, `last_operating_state`, `connection_state`, `health`, `recovery`, `diagnostic`, `host_error`, `safety_attempt`, `inhibited_by`, `can_reset_events`; methods `can_configure()`, `commands_effective()`, `output_enabled()`
- **`GroupStatus`**: `connection_state`, `controller_state`, `operating_state`, `actuator_statuses`, `stale_names`, `stale_addresses`, `wait_reason`, `last_host_error`, `dropped_batches`, `timestamp_skew_ms`
- **`CanAdapterStatus` / `CanStatusPage`**: `CanStatusPage::{Load(CanStatusPage0), CanCounters(CanStatusPage1), UsbCounters(CanStatusPage2)}`; `CanStatusPage0` methods: `monitoring_enabled()`, `short_valid()`, `long_valid()`, `short_incomplete()`, `long_incomplete()`, `saturated()`, `stale()`, `load_100ms_percent() -> Option<f64>`, `load_1s_percent() -> Option<f64>`, `host_age_ms() -> f64`

## Enumerations

All enum variants use `UpperCamelCase` matching the exact wire values documented in the [Python API reference](api_reference.md#enumerations):

- `ConnectionState`: `Disconnected`, `Connecting`, `Connected`, `Partial`, `Disconnecting`, `Faulted`
- `ControllerState`: `Stopped`, `Active`, `WaitingForTelemetry`, `Faulted`
- `State`: `Unknown`, `InitConfig`, `ConfigAndTelem`, `DriveActive`
- `HealthState`: `Healthy`, `HostFault`, `ActuatorFault`
- `RecoveryAction`: `None`, `Resume`, `Recover`, `Reconnect`
- `Mode`: `Torque`, `Velocity`, `Position`, `Impedance`
- `TorqueGainPreset` / `VelocityGainPreset`: `Aggressive`, `Balanced`, `Soft`
- `FeatureStatus`: `Ok`, `Unsupported`, `Failed`, `Unconfirmed`
- `ControllerErrorAction`: `DriveInactive`, `HoldPosition`, `DampedRelease`, `DefaultSafety`, `InitConfig`, `LimitTorque`, `DoNothing`
- `DiagnosticFlag` (`is_error() -> bool`): `Overtemperature`, `PositionReferenceMaximum`, `PositionReferenceMinimum`, `VelocityTelemetryMaximum`, `BusVoltageOutOfRange`, `TorqueReferenceMaximum`, `TorqueTelemetryMaximum`, `PositionTelemetryMaximum`, `PositionTelemetryMinimum`, `ControlOverrun`, `CommunicationOverrun`, `CanReset`, `CommandTimeout`, `CurrentMaximum`, `InvalidLimits`, `CriticalLatched`, `BusVoltageCriticalRange`, `InternalEncoderError`, `ExternalEncoderError`
- `DiagnosticSeverity`: `Info`, `Warning`, `Error`
- `HostErrorCode`: `ControllerException`, `InvalidControllerOutput`, `ConnectionLost`, `SafetyActionFailed`, `StaleTelemetry`, `CommandTransmissionFailed`, `ControllerTimeout`

### `Parameter` { #parameter }

`ImpedanceDamping`, `ImpedanceStiffness`, `TorqueLimit`, `PositionLimitMax`, `PositionLimitMin`, `VelocityLimitMax`, `VelocityLimitMin`, `PositionProfileVelocityMax`, `PositionProfileVelocityMin`, `VelocityProfileAccelerationMax`, `VelocityProfileAccelerationMin`, `VelocityKp`, `VelocityKi`, `PositionKp`, `Mode`, `Command`, `TorqueGainPreset`, `VelocityGainPreset`, `RatedVelocityRadS`, `MaximumTorqueNm`, `DirectionInverted`, `FeedforwardGain`, `VelocityFilterCutoff`, `CurrentFilterCutoff`, `FirmwareVersion`, `PcpAddress`, `SerialNumber`, `DeviceModel`, `ControlModelCrc`, `CanBrsEnabled`, `TelemetryRateHz`, `CommandTimeoutS`, `CriticalErrorFallback`.

### `TelemetryItem`

Canonical variants only: `InternalEncoderPosition`, `InternalEncoderRaw`, `ExternalEncoderPosition`, `ExternalEncoderRaw`, `Velocity`, `PhaseACurrent`, `PhaseBCurrent`, `PhaseCCurrent`, `TorqueSensorMeasurement`, `TorqueSensorRaw`, `PositionCommanded`, `Position`, `VelocityCommanded`, `DAxisCurrentCommanded`, `DAxisCurrentActual`, `QAxisCurrentCommanded`, `QAxisCurrentActual`, `DAxisVoltageCommanded`, `QAxisVoltageCommanded`, `TorqueCommanded`, `TorqueEstimate`, `PhaseAVoltageCommanded`, `PhaseBVoltageCommanded`, `PhaseCVoltageCommanded`, `BusPower`, `BusCurrent`, `ThreePhaseElectricalPower`, `MechanicalPower`, `InverterEfficiency`, `MotorEfficiency`, `InternalEncoderErrorCount`, `ExternalEncoderErrorCount`, `ControlOverrunCount`, `DiagnosticFlags`, `TimestampMs`, `PeriodicMessageCount`, `BusVoltage`, `PcbTemperature`, `MotorTemperature`, `InternalPositionActual`.

### `ControlParam`

`Command`, `DAxisCurrentKp`, `DAxisCurrentKi`, `QAxisCurrentKp`, `QAxisCurrentKi`, `FeedforwardGain`, `VelocityKi`, `VelocityKp`, `TorqueFeedforward`, `PositionKp`, `ImpedanceStiffness`, `ImpedanceDamping`, `ImpedanceInertia`, `ImpedanceVelocityCommanded`, `ImpedanceAccelerationCommanded`.

### `Capability`

Bitflag struct with `NONE`, `IDENTIFY`, `PERSIST_PARAMETERS`, `BOOTLOADER`, `EXPLICIT_STEP`, `EXTERNAL_LOAD`, `DISCOVERY`, `COMMAND_TIMEOUT`, `CRITICAL_ERROR_FALLBACK`, `CLEAR_ERRORS`, `ADDRESS_CHANGE`, `CAN_BRS` and methods `bits()`, `from_bits_retain()`, `contains()`, `intersects()`, `is_empty()`, plus `|` and `&`.

## Errors

`SdkError` exposes `.kind() -> SdkErrorKind` and `.successful_members() -> &[String]`:

- `SdkErrorKind::InvalidArgument`
- `SdkErrorKind::ConnectionFailed`
- `SdkErrorKind::InvalidLifecycle`
- `SdkErrorKind::ResourceBusy`
- `SdkErrorKind::ControllerFault`
- `SdkErrorKind::CommandTransmission`
- `SdkErrorKind::UnsupportedOperation`
- `SdkErrorKind::Native`

Utility function: `native_abi_version() -> Result<u32>`.
