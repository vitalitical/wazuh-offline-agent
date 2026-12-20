# Wazuh Offline Agent

**Wazuh Agent 4.14.11 · Linux x86_64 · Ubuntu 16.04–24.04 LTS and RHEL 7–10**

Install on an isolated endpoint with one command. The installer selects a local DEB or RPM. It uses the system package manager without fetching dependencies, adding repositories or replacing global libraries.

[**Download install.sh**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/install.sh) · [**Download agents.bin**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/agents.bin) · [SHA256SUMS](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/SHA256SUMS) · [Release](https://github.com/vitalitical/wazuh-offline-agent/releases/tag/v4.14.11-hybrid.2)

> Independent community build. Tested in Ubuntu and Red Hat Universal Base Image (UBI) containers. Check the [validation scope](docs/VALIDATION.md) before deploying on native hosts.

## Quick start

1. Download **both files** above on a connected machine. Transfer them together to a trusted directory on the endpoint. Keep the filenames unchanged.
2. Verify both files against the [checksums](SHA256SUMS) obtained through a trusted channel. On Linux, if you copied the manifest too, run the following in that directory.

```bash
awk '$2=="install.sh" || $2=="agents.bin"' SHA256SUMS | sha256sum -c -
bash ./install.sh --verify
```

3. Confirm both filenames show `OK` and the installer reports `INTEGRITY: PASS`. Replace the example address with your **internal Wazuh manager** and run the same command on every supported target.

```bash
sudo bash ./install.sh 192.0.2.10
```

The target needs Bash, standard core utilities, dpkg or rpm, [baseline packages](docs/ARCHITECTURE.md) and a clean installation path. Allow space for the kit, two temporary copies of one package in `/tmp` and the installed agent. Docker, Python and a compiler are unnecessary on the endpoint.

## Confirm enrollment

`START: PASS` checks five local processes. Enrollment and monitoring also require network access to the manager. This workflow assumes the manager accepts enrollment by address with its normal settings. After enrollment, check for `status='connected'` and confirm the agent is Active on the manager.

```bash
sudo /var/ossec/bin/wazuh-control status
sudo grep '^status=' /var/ossec/var/run/wazuh-agentd.state
```

## Packages by platform

The two-file kit already contains every package below. The individual files are for manual deployment or inspection. An RPM filename indicates its packaging origin. The installer routes by the endpoint's OS ID and version.

| Target | Container tested | Individual package | Offline | Manager |
|---|---|---|---|---|
| Ubuntu 16.04 | Ubuntu 16.04 | [DEB · Ubuntu 16.04](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-16.04-amd64.deb) | PASS | PASS |
| Ubuntu 18.04 | Ubuntu 18.04 | [DEB · Ubuntu 18.04](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-18.04-amd64.deb) | PASS | PASS |
| Ubuntu 20.04 | Ubuntu 20.04 | [DEB · Ubuntu 20.04](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-20.04-amd64.deb) | PASS | PASS |
| Ubuntu 22.04 | Ubuntu 22.04 | [DEB · Ubuntu 22.04](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-22.04-amd64.deb) | PASS | PASS |
| Ubuntu 24.04 | Ubuntu 24.04 | [DEB · Ubuntu 24.04](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-24.04-amd64.deb) | PASS | PASS |
| RHEL 7 | UBI 7.9 | [RPM · EL7](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-centos-7-x86_64.rpm) | PASS | PASS |
| RHEL 8 | UBI 8.10 | [RPM · EL8](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-almalinux-8-x86_64.rpm) | PASS | PASS |
| RHEL 9 | UBI 9.9 | [RPM · EL9](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-almalinux-9-x86_64.rpm) | PASS | PASS |
| RHEL 10 | UBI 10.3 | [RPM · EL9](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-almalinux-9-x86_64.rpm) | PASS | PASS on retest |

Only the listed Ubuntu releases and RHEL IDs are selected automatically. RHEL 10 uses the EL9 RPM. Other distribution IDs, including AlmaLinux and CentOS, are outside this installer's selection table. A package working in UBI does not establish native RHEL certification or support for every minor release. Consider the security lifecycle of legacy operating systems.

## Clean removal and reinstallation

**Back up configuration and enrollment data first.** Purge stops the local agent, removes its package and configuration, and can delete the saved enrollment key. Keep both kit files together. Use the matching version.

```bash
sudo bash ./install.sh --purge
```

The manager record is separate. Resolve any old registration or name conflict on the manager before repeating the installation command. The lab created fresh identities for each cycle. The installer refuses existing installations and does not perform upgrades.

## Trust and project information

Modified packages lack the original upstream signature. Checksums detect changes relative to the manifest. Authenticate your copy of the installer and manifest independently before running code as root.

[How we reduced dependencies](docs/ARCHITECTURE.md) · [Test results](docs/VALIDATION.md) · [Sources and build](docs/SOURCES.md) · [Third-party notices](THIRD-PARTY-NOTICES.md) · [Security](SECURITY.md) · [Report compatibility](https://github.com/vitalitical/wazuh-offline-agent/issues/new/choose)

Wazuh is developed by [Wazuh](https://github.com/wazuh/wazuh). This project is independent and has no endorsement from Wazuh, Inc. or Red Hat.
