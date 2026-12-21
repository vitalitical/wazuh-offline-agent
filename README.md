<div align="center">

# Wazuh Offline Agent

![Agent 4.14.11](https://img.shields.io/badge/Wazuh_Agent-4.14.11-05668D?style=flat-square)
![Linux x86_64](https://img.shields.io/badge/Linux-x86__64-374151?style=flat-square)
![Offline install](https://img.shields.io/badge/Installation-Offline-16794A?style=flat-square)

Install **Wazuh Agent** on air-gapped Ubuntu and Enterprise Linux servers without internet access or a local package mirror. One command detects your Linux version, selects the bundled DEB or RPM, and starts the agent. Monitoring requires a connection to your Wazuh manager.

**Ubuntu LTS** 16.04 · 18.04 · 20.04 · 22.04 · 24.04 &nbsp;&nbsp; **RHEL / Oracle Linux** 7–10 · **AlmaLinux / Rocky Linux** 8–10 · **CentOS** 7

[Installer](#1-download-both-files) &nbsp; · &nbsp; [Individual packages](#individual-packages) &nbsp; · &nbsp; [Uninstall](#uninstall)

</div>

## 1. Download both files

Copy both files to **the same folder** on the Linux machine. The bundle includes every supported package.

| Download | Size | SHA-256 |
|:---|---:|:---|
| [**↓ install.sh**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.3/install.sh) | 7.3 KiB | `657e08b0004d3cc1f778522df745f8430e1a201c170a32636268829707cbfe1f` |
| [**↓ agents.bin**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/agents.bin) | 99 MiB | `abd243caf6383c70badf78859a28956bfed230cb332eb4c4f9b249327f6adec6` |

<details>
<summary>Verify the downloads</summary>

In that folder, run the following command and compare both hashes with the table above or a trusted copy of [SHA256SUMS](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.3/SHA256SUMS).

```bash
sha256sum install.sh agents.bin
```

</details>

## 2. Install the agent

Open a terminal in that folder. Replace `WAZUH-SERVER-IP` with your Wazuh manager’s IP address or hostname.

```bash
sudo bash ./install.sh WAZUH-SERVER-IP
```

The installer detects your OS, installs the package and starts the agent. No internet access is required. For enrollment, the agent must be able to reach your manager.

**Confirm enrollment** by checking that the agent appears as **Active** in the Wazuh dashboard.

---

## Individual packages

For manual installation, download **one package** for your OS. If you used the installer above, you’re done.

| Distribution | Download | SHA-256 |
|:---|:---:|:---|
| Ubuntu 16.04 | [**↓ DEB**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-16.04-amd64.deb "wazuh-agent-4.14.11-ubuntu-16.04-amd64.deb") | `1018947b888098c8880ef73c244ddfde6c4309cf9af27ba6c3767c4db9327cc4` |
| Ubuntu 18.04 | [**↓ DEB**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-18.04-amd64.deb "wazuh-agent-4.14.11-ubuntu-18.04-amd64.deb") | `b0af61a0a3bd6aa75e51b3560c3671a02558b2da1cbb810698f1f79d1c022342` |
| Ubuntu 20.04 | [**↓ DEB**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-20.04-amd64.deb "wazuh-agent-4.14.11-ubuntu-20.04-amd64.deb") | `33a77859d42f3fa77395b37c78e3037f9fd42be80572fb113791ac1bfac32535` |
| Ubuntu 22.04 | [**↓ DEB**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-22.04-amd64.deb "wazuh-agent-4.14.11-ubuntu-22.04-amd64.deb") | `3c3c87afb760a4533182cf385ddae0e8db32abe70a5e5a0f3169f5a6478038c4` |
| Ubuntu 24.04 | [**↓ DEB**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-ubuntu-24.04-amd64.deb "wazuh-agent-4.14.11-ubuntu-24.04-amd64.deb") | `5c91027d33af383b14d484afac976aeb32a5ae006fd9aa1f76226f7931acfe3d` |
| RHEL 7, Oracle Linux 7, CentOS 7 | [**↓ RPM**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-centos-7-x86_64.rpm "wazuh-agent-4.14.11-centos-7-x86_64.rpm") | `17362b1e88be0e53704c9c98664c5a92c560ab0abee8e08fcf6c95d6b7f4f316` |
| RHEL 8, AlmaLinux 8, Rocky Linux 8, Oracle Linux 8 | [**↓ RPM**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-almalinux-8-x86_64.rpm "wazuh-agent-4.14.11-almalinux-8-x86_64.rpm") | `eb923b917e78f7d40d9be86b20db257b7d4b4bb67fdb68eee99587664308dec0` |
| RHEL, AlmaLinux, Rocky Linux and Oracle Linux 9 / 10 | [**↓ RPM**](https://github.com/vitalitical/wazuh-offline-agent/releases/download/v4.14.11-hybrid.2/wazuh-agent-4.14.11-almalinux-9-x86_64.rpm "wazuh-agent-4.14.11-almalinux-9-x86_64.rpm") | `cac2e53e7724673a0522017e0235d975dfd893881d151bbe0f204e1ac1c12d80` |

The RPM filenames reflect their build targets. RHEL 7 uses the CentOS 7 RPM, RHEL 8 uses the AlmaLinux 8 RPM, and RHEL 9 and 10 share the AlmaLinux 9 RPM.

<details>
<summary><strong>Ubuntu · Install a DEB manually</strong></summary>

Replace `WAZUH-SERVER-IP` and `PACKAGE.deb` with your manager address and the downloaded filename. On a systemd host, run the following from the package folder.

```bash
sudo WAZUH_MANAGER=WAZUH-SERVER-IP dpkg -i ./PACKAGE.deb
sudo systemctl daemon-reload
sudo systemctl enable --now wazuh-agent
```

</details>

<details>
<summary><strong>Enterprise Linux · Install an RPM manually</strong></summary>

Replace `WAZUH-SERVER-IP` and `PACKAGE.rpm` with your manager address and the downloaded filename. On a systemd host, run the following from the package folder.

```bash
sudo WAZUH_MANAGER=WAZUH-SERVER-IP rpm -ivh ./PACKAGE.rpm
sudo systemctl daemon-reload
sudo systemctl enable --now wazuh-agent
```

</details>

## Uninstall

<details>
<summary>Remove the agent and its local configuration</summary>

Back up the configuration and enrollment key first. In the folder with the matching `install.sh` and `agents.bin`, run the command below. The agent record stays on the manager.

```bash
sudo bash ./install.sh --purge
```

</details>

---

**Compatibility** · Fresh installations on Linux x86_64. Tested in Ubuntu, Red Hat UBI, AlmaLinux, Rocky Linux, Oracle Linux and CentOS containers with no additional system packages installed.

[Requirements](docs/ARCHITECTURE.md) · [Compatibility details](docs/VALIDATION.md) · [Source files](docs/SOURCES.md) · [Security](SECURITY.md)

Independent community project. Modified packages do not carry the original [Wazuh](https://github.com/wazuh/wazuh) signature.
