<div align="center">

# Wazuh Offline Agent

![Wazuh 4.14.11](https://img.shields.io/badge/Wazuh-4.14.11-005571?style=flat-square)
![Linux x86_64](https://img.shields.io/badge/Linux-x86__64-334155?style=flat-square)
![Offline installation](https://img.shields.io/badge/Offline-installation-198754?style=flat-square)

**Install Wazuh Agent without internet access on the target machine.**

Ubuntu 16.04, 18.04, 20.04, 22.04, 24.04 LTS · RHEL 7, 8, 9, 10

[Quick install](#quick-install) · [Individual packages](#individual-packages) · [Uninstall](#uninstall)

</div>

## Quick install

**1. Download both files** and copy them into the same folder on the Linux machine.

[**Download install.sh**][script] &nbsp; + &nbsp; [**Download agents.bin**][bundle] (99 MB) · [SHA256 checksums][sums]

**2. Install the agent.** Open that folder in a terminal. Replace `WAZUH-SERVER-IP` with your Wazuh manager’s IP address or hostname.

```bash
sudo bash ./install.sh WAZUH-SERVER-IP
```

For fresh installations only. The installer detects your OS and starts the agent. Enrollment requires access to your manager.

**3. Check the connection.** After enrollment, expect `status='connected'`.

```bash
sudo grep '^status=' /var/ossec/var/run/wazuh-agentd.state
```

## Individual packages

**Skip this section if you downloaded both files above.** For a manual installation, download just the package for your system.

| Linux distribution | Download |
|:---|:---|
| Ubuntu 16.04 LTS | [Download DEB][u16] |
| Ubuntu 18.04 LTS | [Download DEB][u18] |
| Ubuntu 20.04 LTS | [Download DEB][u20] |
| Ubuntu 22.04 LTS | [Download DEB][u22] |
| Ubuntu 24.04 LTS | [Download DEB][u24] |
| RHEL 7 | [Download RPM][el7] |
| RHEL 8 | [Download RPM][el8] |
| RHEL 9 | [Download RPM][el9] |
| RHEL 10 | [Download RPM][el9] |

RHEL 7 uses the CentOS 7 file. RHEL 8 uses the AlmaLinux 8 file. RHEL 9 and 10 share the AlmaLinux 9 file.

<details>
<summary><strong>How to install a single DEB or RPM</strong></summary>

Replace the example address and filename. Run only the command for your distribution.

**Ubuntu**

```bash
sudo WAZUH_MANAGER=192.0.2.10 dpkg -i ./PACKAGE.deb
```

**RHEL**

```bash
sudo WAZUH_MANAGER=192.0.2.10 rpm -ivh ./PACKAGE.rpm
```

On a systemd host, start the service and enable it at boot.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now wazuh-agent
```

</details>

<details>
<summary><strong>Verify downloads</strong></summary>

Compare the output below with a trusted copy of [SHA256SUMS][sums] before running the installer. For an individual package, use its filename instead.

```bash
sha256sum install.sh agents.bin
```

Modified packages do not carry the original Wazuh signature.

</details>

## Uninstall

Back up your configuration and enrollment key. From the folder containing the matching `install.sh` and `agents.bin`, run the command below to remove the agent and its local configuration. The manager keeps its agent record.

```bash
sudo bash ./install.sh --purge
```

---

Tested in Ubuntu and Red Hat UBI containers with standard system tools and libraries. No extra system packages were installed on those images. [Requirements](docs/ARCHITECTURE.md) · [Compatibility](docs/VALIDATION.md) · [Sources](docs/SOURCES.md) · [Security](SECURITY.md)

Independent community project. Unaffiliated with [Wazuh](https://github.com/wazuh/wazuh).

[script]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/install.sh
[bundle]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/agents.bin
[sums]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/SHA256SUMS
[u16]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-16.04-amd64.deb
[u18]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-18.04-amd64.deb
[u20]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-20.04-amd64.deb
[u22]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-22.04-amd64.deb
[u24]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-24.04-amd64.deb
[el7]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-centos-7-x86_64.rpm
[el8]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-almalinux-8-x86_64.rpm
[el9]: https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-almalinux-9-x86_64.rpm
