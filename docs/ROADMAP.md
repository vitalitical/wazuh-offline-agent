# Roadmap

## Delivered in hybrid.3

- Added the eleven validated AlmaLinux, Rocky Linux, Oracle Linux and CentOS targets to automatic package selection.

## Delivered in hybrid.2

- [x] Offline two-file deployment for Ubuntu 16.04 through 24.04 LTS and RHEL 7–10 IDs on x86_64
- [x] Ubuntu and Red Hat UBI container validation with a live manager
- [x] Central configuration changes, Logcollector, FIM and Syscollector
- [x] Clean purge and reinstallation checks

## Next validation work

- [ ] Native RHEL and Ubuntu VMs with systemd and reboot checks
- [ ] SELinux enforcing and eBPF Whodata tests
- [ ] Check real-time file monitoring under load on UBI 10
- [ ] Signed checksums, SBOM and automated regression testing
- [ ] Evaluate additional distributions, ARM64 and later Wazuh versions

Earlier package experiments included Ubuntu 26.04, CentOS and AlmaLinux. This kit's [selection table](../README.md#individual-packages) defines the current scope.
