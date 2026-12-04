# PULSAR HRI Developer Hub

This repository contains the public [PULSAR HRI Developer Hub](https://pulsarhri.github.io/).

The current documentation covers:

- PULSE actuator hardware, setup, USB, and CAN FD;
- Pulsar App browser workflows;
- Pulsar Python SDK (`3.1.0`) and Pulsar Rust SDK (`1.1.0`) for physical and virtual actuators;
- AUGUR Digital Twin and co-simulation (inverse-dynamics and compliant-shaft coupling);
- actuator control architectures;
- firmware compatibility, CAD, datasheets, support, and FAQ.

## Documentation versions

The published site uses `mike` to keep documentation generations available:

- `3.1.0` — current Developer Hub, Pulsar Python SDK `3.1.0`, and Pulsar Rust SDK `1.1.0` (actuator firmware `>= 2.2.5`);
- `3.0.0` — preserved Pulsar SDK `3.0.0` documentation (actuator firmware `< 2.2.5`);
- `2.0.4` — preserved legacy `pcp_api` documentation and downloads.

Use the version selector in the site header to switch versions.

## Serve locally with Pixi

Install the locked documentation environment:

```bash
pixi install
```

### Preview only the current source

```bash
pixi run serve
```

Open `http://127.0.0.1:8000`. This uses plain MkDocs and intentionally does **not** show the documentation-version selector.

### Preview all documentation versions

```bash
pixi run serve-versions
```

This prepares `2.0.4`, `3.0.0`, and `3.1.0` in the local `gh-pages` branch, starts Mike, and prints the local URL. Open that URL to use the version selector in the site header.

The preparation step is local only and does not push `gh-pages`.

### Validate the site

```bash
pixi run build
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for virtual-environment commands and publication details.
