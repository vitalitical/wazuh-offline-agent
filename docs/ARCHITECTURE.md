# How the offline packages were built

[Downloads](../README.md) · [Packaging scripts](../source/) · [Validation](VALIDATION.md)

## Start with a measurable constraint

An endpoint may reach an internal manager while having no access to a package mirror. We wanted a fresh installation to add exactly one entry to the system package inventory, leave system libraries and loader configuration alone, and allow a second clean installation after removal. The reference systems were standard distribution container images with their existing userland.

An early approach collected missing packages and their transitive dependencies for each distribution. This solved network access but added system packages. A separate build environment could also compile the agent with an older toolchain. Neither approach addressed why a package script asked for an external utility at install time. We kept the build environment in reserve and examined the official 4.14.11 packages first.

## Separate installation requirements from runtime behavior

We inspected declared dependencies, installation and removal scripts, the control script, ELF library requirements and lookup paths. We then exercised installation, startup and removal on fresh images with networking disabled. This separated three different problems.

| Observation | Decision |
|---|---|
| A maintainer script needs the distribution version or an account utility | Use an equivalent facility already present in the target image. Update the declared dependency only after replacing the call. |
| A component needs a runtime library or executable absent from the base image | Include a distribution-matched copy under the package's private paths and keep its license information. |
| The official RPM works unchanged | Keep the upstream package and avoid a new build. |

We retained normal dpkg and rpm dependency checks. We did not bundle glibc or change the system loader search configuration. No new compiler or agent build was necessary for these eight inputs.

## Ubuntu — adapt the DEB around the existing agent

1. The original maintainer scripts used `lsb_release` and the `adduser` family. On minimal Ubuntu images, pulling those utilities could also pull a larger dependency tree. Read the distribution identity from `/etc/os-release` and use `groupadd`, `useradd`, `userdel` and `groupdel` from the base account tools. Cover both installation and removal.
2. Extract the matching Ubuntu elfutils library and its copyright notice. Place `libelf.so.1` under `/var/ossec/lib`. The upstream syscheck daemon has an ELF search path containing `$ORIGIN/../lib`. An isolated loader check of libbpf can behave differently. Normal FIM results do not validate the eBPF Whodata path.
3. Declare the baseline dependencies, regenerate the package checksums, check script syntax and compare the original regular ELF files byte for byte. Use compatible package compression for legacy dpkg versions. See [deb-matrix.sh](../source/deb-matrix.sh).

| Ubuntu | Private libelf source version | Minimum declared libc6 |
|---|---|---|
| 16.04 | 0.165-3ubuntu1.2 | 2.23 |
| 18.04 | 0.170-0.4ubuntu0.1 | 2.27 |
| 20.04 | 0.176-1.1ubuntu0.1 | 2.31 |
| 22.04 | 0.186-1ubuntu0.2 | 2.35 |
| 24.04 | 0.190-1.1ubuntu0.2 (libelf1t64) | 2.39 |

All listed DEBs also require debconf, passwd, procps and zlib1g. Ubuntu 24.04 additionally requires libzstd1. These requirements were already satisfied by the tested images. A stripped-down installation may be missing one of them.

## Enterprise Linux — account for the control script

The original RPM worked on the EL7 test image. The CentOS 7 download is that upstream RPM under a descriptive filename. Minimal EL8 and EL9 images exposed a different issue. A successful RPM transaction did not ensure the two process checks in `wazuh-control` could run `ps -p`.

We extracted the distro-specific procps-ng executable and library, added license and version files, and registered the files with RPM under `/usr/libexec/wazuh-agent/procps`. A wrapper scopes the private library path to the ps process. Only the two control-script checks use that wrapper. The global PATH and system ps remain unchanged.

| Target | Input | Private runtime |
|---|---|---|
| RHEL / Oracle Linux / CentOS 7 | Upstream RPM | Uses the host tools |
| RHEL / AlmaLinux / Rocky Linux / Oracle Linux 8 | EL8 RPM | procps-ng 3.3.15-14.el8, libprocps.so.7 |
| RHEL / AlmaLinux / Rocky Linux / Oracle Linux 9 and 10 | EL9 RPM | procps-ng 3.3.17-15.el9, libprocps.so.8 |

The [RPM plugins](../source/rpm-plugins/) preserve upstream requirements and declare glibc floors of 2.28 and 2.34 for EL8 and EL9 respectively, plus systemd-libs, elfutils-libelf, zlib and /usr/bin/env. UBI 10.3 passed with the EL9 package. There is no distinct EL10 binary here. Private components require their own security updates when their distribution packages change.

## Deliver one installation command

The [builder](../source/kit/build.py) checks eight input digests against an ordered lockfile. It packs the bytes at 64 KiB boundaries and writes the offsets, lengths, per-package digests and whole-bundle digest into the [installer](../source/kit/install.in). This keeps package selection and extraction possible with Bash and standard utilities. The trade-off is a larger transfer for single-platform sites.

The installer checks the architecture and OS, verifies the bundle, extracts one package and verifies its digest. It checks for an existing installation, runs the native package transaction check, installs locally and checks five daemons. Missing baseline requirements stop installation. Hosts with a running systemd use the service unit. The container checks exercised the control-script path.

## Handle the last file after enrollment

An offline removal could leave an empty directory. A connected agent could also leave `client.keys.rpmsave` after RPM removal. A package query alone missed this sensitive file. The purge path checks the installed version, refuses a pre-existing backup, hashes the regular key before RPM removal and deletes a newly created backup only if its digest matches. Remaining directories must be empty. Unexpected content stops cleanup for review.

The resulting guarantee is limited to the [checks we ran](VALIDATION.md). Package-manager history, system account databases and caches may record normal changes. Some optional monitoring commands still depend on host utilities.
