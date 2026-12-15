<div align="center">

# Wazuh Offline Agent

**Download. Install. Monitor. No internet required.**

![Version](https://img.shields.io/badge/Wazuh-4.14.11-005571?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Linux-FCC624?style=flat-square)
![Architecture](https://img.shields.io/badge/Architecture-x86__64-blue?style=flat-square)
![Compatibility](https://img.shields.io/badge/Tested_systems-9%2F9-success?style=flat-square)
![Offline](https://img.shields.io/badge/Deployment-Offline-success?style=flat-square)

Ready-to-install Wazuh agent packages for isolated Linux environments.

[Downloads](#downloads) |
[Extended compatibility](#extended-compatibility) |
[Installation](#installation) |
[Compatibility](#compatibility) |
[Releases](https://github.com/vitalitical/wazuh-offline-agent/releases)

</div>

---

## Downloads

Select your Linux distribution and download the corresponding package.

| Distribution | Architecture | Format | Package | Tested |
|:---|:---:|:---:|:---:|:---:|
| Ubuntu 16.04 | amd64 | DEB | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-ubuntu-16.04-amd64.deb) | PASS |
| Ubuntu 18.04 | amd64 | DEB | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-ubuntu-18.04-amd64.deb) | PASS |
| Ubuntu 20.04 | amd64 | DEB | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-ubuntu-20.04-amd64.deb) | PASS |
| Ubuntu 22.04 | amd64 | DEB | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-ubuntu-22.04-amd64.deb) | PASS |
| Ubuntu 24.04 | amd64 | DEB | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-ubuntu-24.04-amd64.deb) | PASS |
| Ubuntu 26.04 | amd64 | DEB | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-ubuntu-26.04-amd64.deb) | PASS |
| CentOS 7 | x86_64 | RPM | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-centos-7-x86_64.rpm) | PASS |
| AlmaLinux 8 | x86_64 | RPM | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-almalinux-8-x86_64.rpm) | PASS |
| AlmaLinux 9 | x86_64 | RPM | [Download](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-almalinux-9-x86_64.rpm) | PASS |

[Download SHA256 checksums](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/SHA256SUMS)

## Extended compatibility

The RPM packages target the corresponding Enterprise Linux
major versions (EL7, EL8 and EL9).

Compatibility with additional RHEL-compatible distributions
is expected but has not yet been independently validated.

| Distribution | Target | Minimum glibc | Package | Status |
|:---|:---:|:---:|:---:|:---:|
| RHEL 7 | EL7 | 2.17 | [Download RPM](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-centos-7-x86_64.rpm) | Expected |
| Oracle Linux 7 | EL7 | 2.17 | [Download RPM](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-centos-7-x86_64.rpm) | Expected |
| RHEL 8 | EL8 | 2.28 | [Download RPM](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-almalinux-8-x86_64.rpm) | Expected |
| Rocky Linux 8 | EL8 | 2.28 | [Download RPM](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-almalinux-8-x86_64.rpm) | Expected |
| Oracle Linux 8 | EL8 | 2.28 | [Download RPM](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-almalinux-8-x86_64.rpm) | Expected |
| RHEL 9 | EL9 | 2.34 | [Download RPM](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-almalinux-9-x86_64.rpm) | Expected |
| Rocky Linux 9 | EL9 | 2.34 | [Download RPM](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-almalinux-9-x86_64.rpm) | Expected |
| Oracle Linux 9 | EL9 | 2.34 | [Download RPM](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.1/wazuh-agent-4.14.11-almalinux-9-x86_64.rpm) | Expected |

### Compatibility levels

- **Tested:** Installation and functional validation completed.
- **Expected:** Likely compatible based on the distribution family and ABI.
- **Not validated:** No compatibility guarantee.

Always select the RPM matching your Enterprise Linux major version.

Before installing on an untested RPM-based system, run:

    sudo rpm -ivh --test ./PACKAGE.rpm

A successful transaction test does not guarantee full runtime compatibility.

### Other Linux distributions

CentOS Stream 8/9, Scientific Linux 7 and other matching
Enterprise Linux derivatives are candidates for further validation.

Ubuntu-based distributions, including Linux Mint, Pop!_OS
and elementary OS, require additional installer validation.
The current DEB installation scripts target Ubuntu directly.

Debian, Fedora, Amazon Linux, openSUSE, EL6, EL10 and ARM64
are not currently validated.

### Compatibility references

- [AlmaLinux ABI compatibility](https://wiki.almalinux.org/FAQ.html)
- [RHEL 8 Application Compatibility Guide](https://access.redhat.com/kb/rhel8-abi-compatibility)
- [RHEL 9 Application Compatibility Guide](https://access.redhat.com/kb/rhel9-abi-compatibility)
- [Rocky Linux releases](https://docs.rockylinux.org/releases/)

## Installation

Transfer the downloaded package to your target machine.

No internet access, Docker, compilation or additional package installation is required on the tested baseline systems.

### Ubuntu

    sudo WAZUH_MANAGER="MANAGER_IP" dpkg -i ./PACKAGE.deb

### CentOS / AlmaLinux

    sudo WAZUH_MANAGER="MANAGER_IP" rpm -ivh ./PACKAGE.rpm

Replace PACKAGE with the downloaded filename and MANAGER_IP with your Wazuh Manager address.

### Start the agent

On a systemd-based host:

    sudo systemctl daemon-reload
    sudo systemctl enable --now wazuh-agent

### Verify installation

    sudo /var/ossec/bin/wazuh-control status

### Verify connection

    sudo cat /var/ossec/var/run/wazuh-agentd.state

### Uninstall

Ubuntu:

    sudo dpkg --purge wazuh-agent

CentOS / AlmaLinux:

    sudo rpm -e wazuh-agent

## Features

- Native DEB and RPM packages.
- Offline installation.
- Original upstream Wazuh ELF binaries.
- No global shared library replacements.
- Standard Wazuh installation paths and service names.
- Same-version reinstallation with configuration preservation.
- Compatibility with legacy and modern Linux distributions.

## Compatibility

All tests were performed using x86_64 Docker environments and Wazuh Manager 4.14.11.

| Validation | Result |
|:---|:---:|
| Offline installation | 9/9 |
| Manager registration | 9/9 |
| Logcollector | 9/9 |
| Real-time FIM events | 27/27 |
| Syscollector API checks | 36/36 |
| Applicable SCA policies | 8/8 |
| Same-version reinstall | 9/9 |
| Clean reinstall | 9/9 |
| Additional system packages installed | 0 |

## How it works

The packages retain original Wazuh binaries while adapting package installation scripts and including selected private runtime dependencies where necessary.

System-wide libraries are not replaced.

The installation path remains `/var/ossec`.

## Known limitations

- Ubuntu 26.04 has no validated SCA policy in this release.
- Native systemd, SELinux and eBPF Whodata validation remains pending.
- Additional distributions listed under Extended compatibility remain unvalidated.
- Upgrade scenarios are not tested.
- Some monitoring features may require additional host utilities.
- Legacy operating systems may no longer receive security updates.
- Modified packages do not retain upstream package signatures.
- SHA256 checksums verify integrity, not publisher authenticity.

## Source and licenses

See [source](source/) and [third-party notices](THIRD-PARTY-NOTICES.md).

## Disclaimer

This is an independent, unofficial packaging project.

Wazuh is developed by [Wazuh](https://github.com/wazuh/wazuh).
This project is not affiliated with or endorsed by Wazuh, Inc.
