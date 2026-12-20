# Validation record · 4.14.11 hybrid.2

**Nine offline scenarios and nine connected scenarios passed across two runs.** The first run passed 17 of 18 scenarios. One targeted rerun passed the remaining scenario. The original failure is retained in [the test record](evidence.json).

| Container userland | Offline | Connected, first run | Connected, retest |
|---|---|---|---|
| Ubuntu 16.04 | PASS | PASS | — |
| Ubuntu 18.04 | PASS | PASS | — |
| Ubuntu 20.04 | PASS | PASS | — |
| Ubuntu 22.04 | PASS | PASS | — |
| Ubuntu 24.04 | PASS | PASS | — |
| RHEL UBI 7.9 | PASS | PASS | — |
| RHEL UBI 8.10 | PASS | PASS | — |
| RHEL UBI 9.9 | PASS | PASS | — |
| RHEL UBI 10.3 | PASS | FAIL in cycle 2 | PASS in both cycles |

## Why UBI 10 was repeated

The first connected run timed out waiting for rule 554 in the second installation cycle. The follow-up changed the test harness to wait for additional FIM readiness messages and capture more diagnostic lines. The installer, bundle, package lockfile and UBI 10 image ID were unchanged. The rerun received all three FIM alerts in both cycles. The cause of the original timeout remains unconfirmed.

## What each passing scenario covered

- **Offline** — fresh linux/amd64 container with an init process and networking disabled. Verify package selection and checksums, install locally, check five daemons and confirm the only package inventory addition is wazuh-agent.
- **Connected** — separate container on an internal Docker network with a Wazuh 4.14.11 manager. Verify enrollment, Active status and connection, then assign a test group. Apply two agent.conf revisions in cycle one and one revision after reinstall. Match each log marker to rule 5710 on the manager.
- **Monitoring** — match file creation, modification and deletion to rules 554, 550 and 553 by path and agent. Require nonempty OS, hardware, package and process data from Syscollector. Counts confirm data arrived, without asserting complete inventory equivalence.
- **Lifecycle** — purge and repeat on the same container. Check both removals against the initial package inventory, selected library and loader paths, agent directories, account entries and processes. The lab also removes its own temporary manager records and groups.

Containers share the Docker host kernel. Native boot and systemd behavior, SELinux enforcing, eBPF Whodata, SCA, in-place upgrades, other architectures and every possible minimal OS configuration are outside this result.

## Review the evidence

The [machine-readable record](evidence.json) includes the two independent result maps, test input hashes and image IDs. Sensitive raw logs are excluded. The original [single-run verifier](../source/kit/verify_run.py) still requires a complete passing matrix from one run. This release uses explicitly documented combined evidence.
