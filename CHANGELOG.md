# Changelog

## Unreleased

- Consolidated build instructions and separated historical test records from current compatibility information.

## v4.14.11-hybrid.3

- Added automatic RPM selection for AlmaLinux and Rocky Linux 8–10, Oracle Linux 7–10 and CentOS 7. The bundle and package digests match hybrid.2.

## [v4.14.11-hybrid.2](https://github.com/vitalitical/wazuh-offline-agent/releases/tag/v4.14.11-hybrid.2)

- Added a shared offline installer for Ubuntu LTS 16.04 through 24.04 and RHEL 7 through 10 on x86_64.
- Bundled five DEBs and three RPMs. RHEL 9 and 10 share the EL9 package.
- Added local purge handling for the matching enrollment key backup left by RPM.
- Documented [container validation](docs/VALIDATION.md) on Ubuntu and Red Hat UBI.

## hybrid.1 · Earlier package work

- Adapted Ubuntu packages with a private libelf runtime and EL8/EL9 packages with private process tools.
- Recorded [individual package tests](docs/history/hybrid-1-testing.md).
