Pulsar SDK
{ .pulsar-home-eyebrow }

# Command-line interface

Each SDK installs a maintenance CLI with identical subcommands:

- **Python SDK (`3.1.0`)**: `pulsar-cli`
- **Rust SDK (`1.1.0`)**: `pulsar-rs-cli`

Both binaries can coexist in the same Pixi environment without name collisions. Prefix commands with `pixi run` when using a Pixi workspace.

=== "Python"

    ```bash
    pixi run pulsar-cli --help
    ```

=== "Rust"

    ```bash
    pixi run pulsar-rs-cli --help
    ```

## Scan a CAN bus

Auto-detects the adapter when one Pulsar serial device is connected (and omits redundant adapter headers when a single adapter is present):

=== "Python"

    ```bash
    pulsar-cli scan
    pulsar-cli scan --port /dev/ttyACM0 --begin 0x10 --end 0x40 --timeout 0.12
    ```

=== "Rust"

    ```bash
    pulsar-rs-cli scan
    pulsar-rs-cli scan --port /dev/ttyACM0 --begin 0x10 --end 0x40 --timeout 0.12
    ```

On Windows, pass `--port COM3` (or the assigned COM port).

## Scan virtual assets

List packaged AUGUR Digital Twin models available on the current host (short alias `vscan` works in both CLIs):

=== "Python"

    ```bash
    pulsar-cli virtual-scan
    pulsar-cli vscan
    ```

=== "Rust"

    ```bash
    pulsar-rs-cli virtual-scan
    pulsar-rs-cli vscan
    ```

## Read parameters

Inspect aligned actuator parameters, including `CommandTimeoutS` and `CriticalErrorFallback` (firmware `>= 2.2.5`). Omit `--address` for direct USB (address `0`):

=== "Python"

    ```bash
    pulsar-cli params                                # Direct USB
    pulsar-cli params --port /dev/ttyACM0 --address 16  # CAN
    ```

=== "Rust"

    ```bash
    pulsar-rs-cli params                                   # Direct USB
    pulsar-rs-cli params --port /dev/ttyACM0 --address 16  # CAN
    ```

## Identify an actuator (blink LED)

=== "Python"

    ```bash
    pulsar-cli blink --port /dev/ttyACM0 --address 16
    ```

=== "Rust"

    ```bash
    pulsar-rs-cli blink --port /dev/ttyACM0 --address 16
    ```

## Zero the current position

Enters `CONFIG_AND_TELEM` and sets the current output position as zero:

=== "Python"

    ```bash
    pulsar-cli home                                      # Direct USB
    pulsar-cli home --port /dev/ttyACM0 --address 0x10   # CAN
    ```

=== "Rust"

    ```bash
    pulsar-rs-cli home                                      # Direct USB
    pulsar-rs-cli home --port /dev/ttyACM0 --address 0x10   # CAN
    ```

## Change a CAN address

Direct-USB address changes are unsupported. On CAN:

=== "Python"

    ```bash
    pulsar-cli change-address --port /dev/ttyACM0 NEW_ADDRESS CURRENT_ADDRESS
    ```

=== "Rust"

    ```bash
    pulsar-rs-cli change-address --port /dev/ttyACM0 NEW_ADDRESS CURRENT_ADDRESS
    ```

Run `<cli> <command> --help` for exact flags and defaults.
