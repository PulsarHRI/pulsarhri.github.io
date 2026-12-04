Hardware
{ .pulsar-home-eyebrow }

# Safety and prerequisites

PULSE actuators can move quickly and produce substantial torque. Treat every connected actuator as capable of immediate motion.

## Before applying power

- Secure the actuator to a fixture or robot structure suitable for the expected load.
- Keep the output and attached mechanism clear of people, cables, tools, and loose objects.
- Confirm the power supply voltage, current capacity, polarity, and connector wiring.
- Provide a reliable way to remove power.
- Check mechanical travel, collisions, and cable strain before enabling drive output.

## Before running software

- Use actuator firmware **`2.2.5` or newer** with Pulsar Python SDK `3.1.0` / Rust SDK `1.1.0` (see [Firmware compatibility](../firmware/index.md)).
- Start with conservative commands, gains, limits, and telemetry rates.
- Set the current position as zero only when the resulting reference is understood.
- Do not change control parameters in large jumps while the actuator is active.
- For CAN FD, verify unique addresses and termination at both physical ends of the bus.

## Safe software lifecycle

With Pulsar SDK (Python or Rust):

1. connect;
2. configure while output is inactive (including `control_rate_hz` for the command freshness watchdog);
3. enable only when the mechanism is clear;
4. send bounded commands;
5. disable before reconfiguration or shutdown;
6. disconnect or exit the context manager cleanly.

On firmware `>= 2.2.5`, active error safety (`DampedRelease` by default) and the command freshness watchdog run directly on actuator firmware so safety persists even across host faults or unexpected disconnects. Always prefer explicit `disable()` and `disconnect()` for normal shutdown.

!!! warning
    If communication is lost, the SDK reports the actuator's operating state as `UNKNOWN` rather than claiming that unreachable hardware is safe.
