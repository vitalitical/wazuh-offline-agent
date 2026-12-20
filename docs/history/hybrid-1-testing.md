# Earlier package validation · hybrid.1

> Historical report. The platform list and release status below describe the earlier package tests. See [current compatibility](../VALIDATION.md) for the two-file installer.

## Test environment

- Wazuh Agent 4.14.11
- Linux x86_64
- Docker-based isolated environments
- ARM64 host with amd64 emulation
- No additional system package installations on tested baselines

## Validated distributions

| Distribution | Installation | Registration | FIM | Syscollector | Reinstall |
|---|---|---|---|---|---|
| Ubuntu 16.04 | PASS | PASS | PASS | PASS | PASS |
| Ubuntu 18.04 | PASS | PASS | PASS | PASS | PASS |
| Ubuntu 20.04 | PASS | PASS | PASS | PASS | PASS |
| Ubuntu 22.04 | PASS | PASS | PASS | PASS | PASS |
| Ubuntu 24.04 | PASS | PASS | PASS | PASS | PASS |
| Ubuntu 26.04 | PASS | PASS | PASS | PASS | PASS |
| CentOS 7 | PASS | PASS | PASS | PASS | PASS |
| AlmaLinux 8 | PASS | PASS | PASS | PASS | PASS |
| AlmaLinux 9 | PASS | PASS | PASS | PASS | PASS |

## Test results

| Test | Result |
|---|---|
| Offline installation | 9/9 |
| Manager registration | 9/9 |
| Logcollector and FIM events | 36/36 |
| Inventory and applicable SCA API checks | 44/44 |
| Same-version reinstallation | 9/9 |
| Clean reinstallation cycles | 18/18 |
| Package download integrity | 9/9 |

## Known limitations

- Native systemd environments require independent validation.
- SELinux enforcing validation remains pending.
- eBPF Whodata validation did not pass.
- Standalone libbpf dependency resolution remains unresolved.
- Ubuntu 26.04 requires an applicable SCA policy.
- Additional Enterprise Linux distributions remain untested.
- Container-based testing does not guarantee native server compatibility.

## Release status

Binary packages are temporarily held pending completion
of corresponding source distribution and release verification.

Independent technical reviews and compatibility reports
are welcome.
