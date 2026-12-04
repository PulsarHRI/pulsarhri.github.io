AUGUR Digital Twin
{ .pulsar-home-eyebrow }

# Co-simulation coupling

AUGUR can be coupled to any multibody simulator (such as MuJoCo) that exchanges joint states and shaft loads with the virtual actuator models.

Pulsar SDK supports **two coupling architectures**, depending on your robot and scene requirements:

| Approach | Best suited for | Simulator stepping |
| --- | --- | --- |
| **[Inverse-dynamics coupling](#inverse-dynamics-coupling-fixed-base-robots)** | Fixed-base robots where every actuated joint is owned by AUGUR and zero shaft compliance is desired. | Impose $(q, \dot q, \ddot q)$ and evaluate inverse dynamics (`mj_inverse`). |
| **[Compliant-shaft coupling](#compliant-shaft-coupling-floating-base-contacts-and-free-bodies)** | **Floating-base robots** (humanoids, quadrupeds, mobile manipulators), **stiff contacts**, **free objects (`freejoint`)**, **heavy links**, and **mixed non-Pulsar actuators** (e.g. grippers). | Normal forward dynamics (`mj_step()`) coupled through a stiff torsional spring-damper. |

Both approaches share the same core boundary rule: **AUGUR owns what is inside the actuator envelope** (motor rotor inertia, reflected gearbox inertia $J_{\text{eq}}$, internal friction, FOC current loop, firmware control modes, and limits), while **the external simulator owns everything attached to the actuator** (link inertia, gravity, mechanism compliance, contacts, free bodies, and external forces). Do not duplicate motor rotor inertia (`armature="0"`), reflected gearbox inertia, or internal drivetrain losses in the external simulator.

---

## Inverse-dynamics coupling (fixed-base robots)

In inverse-dynamics coupling, there is one strict ownership rule:

- **AUGUR owns and integrates each coupled actuator's position and velocity.**
- **The external simulator owns the robot links, inertia, gravity, contacts, constraints, and other mechanism dynamics.**

Do not let both systems integrate the same joint. The simulator calculates the load for an AUGUR-owned joint without forward-integrating that joint or applying a second actuator model to it.

### AUGUR's interface

Each virtual actuator acts as a stateful function:

$$
\left(x_{a,k+1}, q_{k+1}, \dot q_{k+1}\right)
= F_{\mathrm{AUGUR}}\left(u_k, \tau_{L,k}, \Delta t_c\right),
$$

where:

- $x_a$ is AUGUR's internal actuator state (matching all values reported by the physical actuator);
- $u$ is the command sent through Pulsar SDK;
- $\tau_L$ is the external load at the actuator output shaft, in N·m (positive load opposes positive output motion);
- $q$ and $\dot q$ are output-shaft position and velocity, in rad and rad/s;
- $\Delta t_c$ is the coupling interval.

Use the same positive direction for the AUGUR output shaft and the corresponding robot joint. Pass the simulator's required joint load to AUGUR in that natural joint sign; no additional sign inversion is needed.

### Robot dynamics

For $n$ coupled joints:

$$
M(q)\ddot q + h(q, \dot q) = \tau_L + \tau_{\mathrm{ext}},
$$

where $M(q)$ is the joint-space mass matrix, $h(q, \dot q)$ contains gravity, Coriolis, centrifugal, passive, constraint, and contact terms, and $\tau_{\mathrm{ext}}$ contains separately applied generalized forces. The external simulator evaluates inverse dynamics:

$$
\tau_L = M(q)\ddot q + h(q, \dot q) - \tau_{\mathrm{ext}}.
$$

### Coupling timestep

AUGUR's internal timestep is

$$
\Delta t_a = 50\ \mu\mathrm{s} = \frac{1}{20{,}000}\ \mathrm{s}.
$$

Choose a coupling interval that is an integer multiple of this timestep:

$$
\Delta t_c = N\Delta t_a, \qquad N \in \mathbb{N}^{+}.
$$

For example, configuring `telemetry_rate_hz = 1000` sets $\Delta t_c = 0.001\ \mathrm{s}$ ($N = 20$ AUGUR ticks per `VirtualWorld.step()` call). All actuators in one `VirtualWorld` advance together.

### Exchange algorithm

During exchange $k$, AUGUR uses the load calculated at the previous exchange:

1. Hold $\tau_{L,k-1}$ constant and advance every virtual actuator by $\Delta t_c$.
2. Read the new output-shaft state $q_k$ and $\dot q_k$ from AUGUR.
3. Optionally estimate acceleration using the validated first-order 10 Hz low-pass filter (initialized with $\dot q_{-1} = 0$, $\ddot q_{-1} = 0$):

   $$
   \ddot q_k^{\mathrm{raw}} = \frac{\dot q_k-\dot q_{k-1}}{\Delta t_c}, \qquad
   \alpha = 1-e^{-2\pi(10)\Delta t_c}, \qquad
   \ddot q_k = \ddot q_{k-1} + \alpha\left(\ddot q_k^{\mathrm{raw}}-\ddot q_{k-1}\right).
   $$

4. Impose $q_k$, $\dot q_k$, and $\ddot q_k$ on the corresponding robot joints without forward-integrating those joints in the external simulator.
5. Refresh kinematics, contacts, and constraints, then evaluate inverse dynamics.
6. Read the required joint load $\tau_{L,k}$, subtracting any separately applied generalized forces already included in the simulator result.
7. Pass $\tau_{L,k}$ to AUGUR for the next exchange.

$$
\tau_{L,k-1}
\xrightarrow{\ F_{\mathrm{AUGUR}}\ }
(q_k,\dot q_k)
\xrightarrow{\ \mathrm{differentiate/filter\ if\ needed}\ }
\ddot q_k
\xrightarrow{\ \mathrm{robot\ inverse\ dynamics}\ }
\tau_{L,k}.
$$

### Scope of inverse-dynamics coupling

This partition covers **fixed-base robots** where every independently actuated coordinate is owned by AUGUR. Floating-base robots, free objects with contact dynamics, very heavy links ($M_{\text{link}} \gg J_{\text{eq}}$), or mixed actuator ownership require forward-integrated simulator dynamics — use **compliant-shaft coupling** below for those scenes.

---

## Compliant-shaft coupling (floating base, contacts, and free bodies)

Use **compliant-shaft (virtual coupling) co-simulation** when your scene needs normal simulator forward dynamics (`mj_step()` in MuJoCo), including:

- **floating-base robots** (humanoids, quadrupeds, mobile manipulators);
- **free bodies (`<freejoint/>`)**, grasped objects, and object-to-object collisions;
- **stiff contacts** (standard MuJoCo `solref="0.02 1"`);
- **heavy robot links** ($M_{\text{link}} \gg J_{\text{eq}}$) without mass-ratio instability;
- **non-Pulsar actuators** (e.g. standard MuJoCo grippers or passive joints) in the same scene.

### How compliant-shaft coupling works

Instead of imposing joint positions with inverse dynamics, each AUGUR output shaft $(q_{\text{dt}}, v_{\text{dt}})$ is coupled to its matching simulator joint $(q_{\text{mj}}, v_{\text{mj}})$ through a stiff torsional spring-damper representing gearbox and shaft compliance:

$$
\tau_c = K_c (q_{\text{dt}} - q_{\text{mj}}) + B_c (v_{\text{dt}} - v_{\text{mj}}).
$$

At every exchange step (e.g. `1,000 Hz`, $\Delta t_c = 1.0\ \mathrm{ms}$, `20` AUGUR ticks):

1. Read $(q_{\text{dt}}, v_{\text{dt}})$ from AUGUR and $(q_{\text{mj}}, v_{\text{mj}})$ from MuJoCo, and compute $\tau_c$.
2. Advance `VirtualWorld` with external load **`+tau_c`** (positive load opposes positive Digital Twin motion).
3. Apply **`+tau_c`** to the matching MuJoCo joint (`data.qfrc_applied[dof] = tau_c`, assigning rather than accumulating `+=`, or via a `gear="1"` motor) and call **`mj_step(model, data)`** (sub-stepping if `model.opt.timestep < dt`).

### Model setup rules

1. **Set `armature="0"`** on every Pulsar-actuated joint — AUGUR already models rotor and reflected gearbox inertia ($J_{\text{eq}}$).
2. **Do not duplicate internal actuator friction or drivetrain damping** in the simulator.
3. **Match units and positive joint direction**: radians, rad/s, and N·m. Pass **`+tau_c`** to both AUGUR's external load and MuJoCo's joint force.
4. **Match initial joint states before step 1**: AUGUR starts at `q_dt = 0.0 rad`, `v_dt = 0.0 rad/s`. Start MuJoCo at `0.0` (or track `q_offset = q_mj_init` and use `q_mj - q_offset` in $\tau_c$) to avoid a startup torque impulse.

### Recommended starting gains by actuator model

Because the spring-damper connects $J_{\text{eq}}$ and $M_{\text{link}}$ in series, the reduced coupling inertia is bounded above by $J_{\text{eq}}$ regardless of link mass ($J_{\text{red}} \le J_{\text{eq}}$). Explicit stability requires $\omega_n \Delta t_c \le 0.6\text{–}0.8$ with $\omega_n = \sqrt{K_c / J_{\text{eq}}}$ and $B_c = 2 \zeta \sqrt{K_c J_{\text{eq}}}$ ($\zeta \approx 0.7\text{–}1.0$):

| Model | Reflected inertia $J_{\text{eq}}$ (kg·m²) | `1,000 Hz` ($\Delta t_c = 1.0\ \mathrm{ms}$): $K_c$ / $B_c$ | `2,000 Hz` ($\Delta t_c = 0.5\ \mathrm{ms}$): $K_c$ / $B_c$ |
| --- | ---: | ---: | ---: |
| `P90` | `0.000256` | `100` N·m/rad / `0.25` N·m·s/rad | `400` N·m/rad / `0.50` N·m·s/rad |
| `P100` | `0.000583` | `220` N·m/rad / `0.57` N·m·s/rad | `880` N·m/rad / `1.15` N·m·s/rad |
| `PULSE98-30G` | `0.008075` | `3,000` N·m/rad / `7.9` N·m·s/rad | `12,000` N·m/rad / `15.8` N·m·s/rad |
| `PULSE98-55G` | `0.03230` | `12,000` N·m/rad / `31.5` N·m·s/rad | `48,000` N·m/rad / `63.0` N·m·s/rad |
| `PULSE115-60G` | `0.01303` | `5,000` N·m/rad / `13.0` N·m·s/rad | `20,000` N·m/rad / `26.0` N·m·s/rad |
| `PULSE115-110G` | `0.05211` | `20,000` N·m/rad / `51.5` N·m·s/rad | `80,000` N·m/rad / `103.0` N·m·s/rad |

*(Values target $\omega_n \Delta t_c \approx 0.61\text{–}0.62$ and $\zeta \approx 0.80$. Scaling the exchange rate by $s$ scales maximum stable $K_c$ by $s^2$ and $B_c$ by $s$.)*

### Compliant-shaft exchange loop

Setting `telemetry_rate_hz = 1000.0` configures one `VirtualWorld.step(...)` call to advance exactly `20` internal ticks (`1.0 ms`):

=== "Python"

    ```python
    import mujoco
    from pulsar_sdk import (
        ControlConfiguration,
        ControlParams,
        Mode,
        PulsarActuatorVirtual,
        TelemetryItems,
        VirtualWorld,
    )

    KC = 5_000.0  # PULSE115-60G @ 1,000 Hz
    BC = 13.0

    model = mujoco.MjModel.from_xml_path("robot_scene.xml")
    data = mujoco.MjData(model)
    model.opt.timestep = 0.001  # match dt = 1.0 ms (or 0.0005 with 2 sub-steps)

    joint_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, "shoulder")
    qpos_adr = model.jnt_qposadr[joint_id]
    dof_adr = model.jnt_dofadr[joint_id]
    model.dof_armature[dof_adr] = 0.0  # AUGUR already owns rotor + gearbox inertia

    world = VirtualWorld()
    shoulder = PulsarActuatorVirtual(world, model="PULSE115-60G", address=1)

    with shoulder:
        shoulder.configure(
            ControlConfiguration(
                Mode.IMPEDANCE,
                (TelemetryItems.POSITION, TelemetryItems.VELOCITY),
                telemetry_rate_hz=1_000.0,
            )
        )
        shoulder.enable()
        shoulder.set_command({
            ControlParams.COMMAND: 0.25,
            ControlParams.IMPEDANCE_STIFFNESS: 400.0,
            ControlParams.IMPEDANCE_DAMPING: 12.0,
            ControlParams.IMPEDANCE_INERTIA: 1.0,
        })

        data.qpos[qpos_adr] = 0.0
        data.qvel[dof_adr] = 0.0
        mujoco.mj_forward(model, data)

        for _ in range(1_000):  # 1.0 s of co-simulation
            telem = shoulder.read_telemetry(
                (TelemetryItems.POSITION, TelemetryItems.VELOCITY)
            )
            q_dt = float(telem[TelemetryItems.POSITION])
            v_dt = float(telem[TelemetryItems.VELOCITY])

            tau_c = KC * (q_dt - float(data.qpos[qpos_adr])) + BC * (
                v_dt - float(data.qvel[dof_adr])
            )

            # Advances 1.0 ms (20 AUGUR ticks) at 1,000 Hz telemetry cadence
            world.step(loads_by_address={1: tau_c})

            data.qfrc_applied[dof_adr] = tau_c
            mujoco.mj_step(model, data)

        shoulder.disable()
    ```

=== "Rust"

    ```rust
    use std::collections::BTreeMap;

    use pulsar_rs_sdk::{
        PulsarActuatorVirtual, TelemetryItem, VirtualWorld,
    };

    const KC: f64 = 5_000.0; // PULSE115-60G @ 1,000 Hz
    const BC: f64 = 13.0;

    fn coupling_step(
        world: &VirtualWorld,
        joint: &PulsarActuatorVirtual,
        joint_addr: u16,
        q_mj: f64,
        v_mj: f64,
    ) -> pulsar_rs_sdk::Result<f64> {
        // 1. Read Digital Twin shaft state
        let telem = joint.read_telemetry(&[TelemetryItem::Position, TelemetryItem::Velocity])?;
        let q_dt = telem[&TelemetryItem::Position].as_f64();
        let v_dt = telem[&TelemetryItem::Velocity].as_f64();

        // 2. Compute compliant-shaft coupling torque
        let tau_c = KC * (q_dt - q_mj) + BC * (v_dt - v_mj);

        // 3. Advance VirtualWorld by one 1,000 Hz exchange interval (20 ticks = 1.0 ms)
        let loads = BTreeMap::from([(joint_addr, tau_c)]);
        world.step_with_loads(&loads)?;

        // 4. Assign +tau_c to MuJoCo (data.qfrc_applied[dof] = tau_c) and call mj_step()
        Ok(tau_c)
    }
    ```

For multi-joint robots, compute $\tau_c$ for every coupled joint, pass all loads in a single `world.step(loads_by_address=...)` / `world.step_with_loads(...)` (or `loads_by_name` / `step_with_loads_and_names(...)`) call, assign all coupled `data.qfrc_applied[dof]` entries, and step MuJoCo once per exchange (or sub-step `round(dt / model.opt.timestep)` times for stiff free-body contacts).

Because $K_c$ sits in series with impedance stiffness $K$, the effective link stiffness is $K_{\text{eff}} = (K \cdot K_c) / (K + K_c)$. Raise the exchange rate to `2,000 Hz` if stiffer tracking under high loads is required.

---

## Validation

Validate every robot model and coupling implementation with:

1. **No-load motion** matching the standalone AUGUR actuator;
2. **Joint-load direction and magnitude checks** (gravity / passivity in `TORQUE` mode with `0.0 N·m` command);
3. **Constant external torque tests**;
4. **Trajectory convergence** as the exchange rate increases (e.g. 500, 1,000, and 2,000 Hz);
5. **Bounded uncommanded energy** and passive settling;
6. **Multi-joint cross-inertial coupling**;
7. **Finite contact loads**, bounded penetration, and converging contact trajectories (and free-body momentum transfer when using compliant-shaft coupling);
8. **Joint-limit and collision behavior**.

See [Robot modelling](robot_modelling.md) for constructing the external robot model in URDF, MJCF, SDF, OpenUSD, or another simulator format.
