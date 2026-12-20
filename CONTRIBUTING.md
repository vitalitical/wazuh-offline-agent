# Contributing

Contributions and independent compatibility reports are welcome.

## Getting started

- [Build the kit](docs/REPRODUCE.md) and review the [packaging decisions](docs/ARCHITECTURE.md).
- Run `python3 source/kit/selftest.py` from the repository root for synthetic checks without Docker or a live manager.
- Check [tested platforms](docs/VALIDATION.md), the [roadmap](docs/ROADMAP.md) and the [changelog](CHANGELOG.md) before proposing a change.

## Areas of interest

- Linux distribution compatibility
- Offline installation
- Packaging improvements
- Automated testing
- Native systemd and SELinux validation
- Dependency analysis

## Submitting changes

1. Open an issue describing the proposed change.
2. Fork the repository.
3. Create a dedicated branch.
4. Include reproducible test results.
5. Submit a pull request.

## Project principles

- Preserve upstream Wazuh binaries where possible.
- Avoid unnecessary system package installations.
- Do not replace system-wide libraries.
- Do not disable operating system security controls.
- Preserve upstream licensing and attribution.
- Keep installation straightforward.

This is an independent community project and is not
officially affiliated with Wazuh.
