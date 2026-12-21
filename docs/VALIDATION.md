# Compatibility

Wazuh Agent 4.14.11 for Linux x86_64 was tested in containers with the following operating system versions.

| Distribution | Container versions | Offline installation | Manager connection |
|---|---|---|---|
| Ubuntu LTS | 16.04, 18.04, 20.04, 22.04, 24.04 | Passed | Passed |
| Red Hat Universal Base Image (UBI) | 7.9, 8.10, 9.9, 10.3 | Passed | Passed |

| Additional EL distribution | Container versions | Offline installation | Connected end-to-end |
|---|---|---|---|
| AlmaLinux | 8.10, 9.9, 10.3 | Passed | Passed |
| Rocky Linux | 8.10, 9.9, 10.3 | Passed | Passed |
| Oracle Linux | 7.9, 8.10, 9.9, 10.3 | Passed | Passed |
| CentOS Linux | 7 | Passed | Passed |

The [22 additional test results](history/el-compat.json) used the hybrid.3 installer bytes and the hybrid.2 bundle. Each run included removal and a second installation. The Ubuntu and UBI table records earlier runs with the hybrid.2 installer.

## What was checked

- **Offline installation** — install with networking disabled, start all five daemons and confirm that only the agent was added to the package inventory.
- **Enrollment** — connect to an internal Wazuh 4.14.11 manager and confirm Active status.
- **Central configuration** — assign an agent group, update `agent.conf` and verify that Logcollector reads the newly configured file.
- **Monitoring** — confirm log events, file creation, modification and deletion alerts, and Syscollector data for the OS, hardware, packages and processes.
- **Removal and reinstallation** — check the package inventory, agent paths, accounts and processes after removal, then install again on the same container.

## Scope

UBI tests exercise the RHEL userland inside a container. Native boot, systemd, SELinux enforcing, eBPF Whodata, SCA, upgrades and ARM64 are outside this validation. Check the [baseline requirements](ARCHITECTURE.md) for minimal images.

[Download packages](../README.md#individual-packages) · [Machine-readable test records](history/hybrid-2-evidence.json)

## Test records

Each record includes the SHA-256 of its test runner. The [archived runner](https://github.com/vitalitical/wazuh-offline-agent/blob/v4.14.11-hybrid.2/source/kit/matrix_initial.py) and [current runner](../source/kit/matrix.py) correspond to the two entries in the evidence file. Use the current runner for new tests.

The [earlier package report](history/hybrid-1-testing.md) covers a different set of distributions.

## Debian package probes

From the repository root, set `KIT` to a local hybrid.2 or hybrid.3 directory containing both release files. On the build workstation run:

```bash
python3 source/kit/test_deb_candidates.py prepare deb11 deb12 deb13 --jobs 2
python3 source/kit/test_deb_candidates.py all deb11 deb12 deb13 --jobs 2 --dist "$KIT" --upstream-deb "$UPSTREAM_DEB"
```

Set `UPSTREAM_DEB` to the original Wazuh 4.14.11-1 amd64 DEB. Omit that option to exercise the Ubuntu packages in the bundle. Those packages check Ubuntu identity in their configuration script. Each probe reads the actual OS identity, installs locally with native dependency checks, and saves results under `deb-test-logs/`. An offline failure skips the connected test for that image. For Mint 20–22, provide a trusted local amd64 image using `MINT20_IMAGE`, `MINT21_IMAGE` or `MINT22_IMAGE` and select the corresponding target (for example, `mint22`). Debian and Mint are experimental targets.
