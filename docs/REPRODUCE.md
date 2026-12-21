# Building the Wazuh offline agent kit

**Wazuh Agent 4.14.11 · release `v4.14.11-hybrid.3` · Linux x86_64**

[Install the agent](../README.md) · [Packaging decisions](ARCHITECTURE.md) · [Validation scope](VALIDATION.md) · [Source collection](SOURCES.md)

The project produces two files. `agents.bin` contains five DEBs and three RPMs. `install.sh` chooses one of them, checks the input, installs it locally and starts the agent. The same EL9 RPM serves two targets.

| Goal | Follow | Expected result |
|---|---|---|
| Recreate the published installer | [Setup](#setup) → [A. Assemble the published kit](#a-assemble-the-published-kit) | Both SHA-256 hashes match the release |
| Repeat the packaging work from vendor binaries | [Setup](#setup) → [B. Repackage the agent](#b-repackage-the-agent) | Eight packages, a separate lockfile and a local kit |
| Test either kit | [C. Run the lab](#c-run-the-lab) | Offline and connected results for nine targets |

## How the project evolved

1. **Establish a baseline.** We tried carrying whole dependency sets for several Ubuntu releases. This worked offline but installed other system packages. A separate legacy build environment also passed a C++17 smoke test with GCC 9.4.0, CMake 3.18.3 and glibc 2.17. The release uses the original Wazuh executables, so the compiler environment stayed in reserve.
2. **Test the stock packages.** A minimal Ubuntu installation exposed missing `lsb-release` and `adduser`. Inspecting the maintainer scripts showed which calls required them. ELF inspection identified another requirement, `libelf.so.1`. On minimal Enterprise Linux, a successful package transaction could still leave the control script without `ps`.
3. **Change only the affected package components.** The Ubuntu builds adapt account management and distribution detection and include a private library. The EL7 RPM stays intact. EL8 and EL9 receive private process tools and two changes to `wazuh-control`.
4. **Test a real enrollment and removal.** An enrolled RPM installation could leave a copy of the agent key. The purge routine compares the saved key with the pre-removal digest before deleting that backup. The tests also check for remaining processes, accounts and agent paths.
5. **Give operators one interface.** The kit builder reads an ordered manifest and embeds the lookup table in Bash. The host uses dpkg or rpm. No compiler, Python interpreter, Docker daemon or repository access is required on the endpoint.

## Upstream build reference

The original packaging notes record Wazuh 4.14.11 at commit `8305693956b88042917970c8d22b1277d41865cf`, dependency set `56` and GCC 9.4.0. These identify the upstream build context. Both paths below reuse compiled Wazuh executables.

Use the [recorded container IDs](../source/build/BUILD-IMAGES.txt) and [input checksums](../source/build/INPUT-SHA256SUMS) to compare build environments. The [release checksums](../SHA256SUMS) identify the distributed files.

## Setup

Run the build commands in **one Bash session on a workstation**. They work from a fresh checkout and use paths relative to it. The original workstation used macOS on Apple Silicon, Docker Desktop and Linux amd64 containers. On Linux, make sure `shasum` is available for the synthetic tests. Keep the work directory on a filesystem shared with Docker.

| Where | Tools | Network |
|---|---|---|
| Workstation, path A | Git, Bash, curl, Python 3.9+, shasum, awk | GitHub or a trusted local mirror |
| Workstation, path B | The same tools, Docker and tar | Vendor downloads and builder image creation |
| Build containers | dpkg-deb, readelf, rpm, rpm2cpio, cpio, rpmrebuild, rpmbuild | Disabled during repackaging |
| Test lab | Docker, local amd64 images, Compose v2 for a new manager | Disabled for offline tests, internal network for connected agents |
| Endpoint | Root, Bash, core utilities, native package manager and [baseline dependencies](ARCHITECTURE.md) | Access to the internal manager for enrollment and monitoring |

Commands below consolidate the recorded steps into a new workspace. The download fallbacks, directory layout and extra verification commands are maintenance aids. The documented repackaging sequence has not been replayed end to end on a fresh workstation. Historical repositories and image tags can change. Compare inputs with the recorded hashes before accepting a result.

```bash
bash
```

Run the rest inside that shell. A failed check exits it. Record the workspace path so you can inspect the artifacts and restore your variables before resuming. The following block creates a new workspace outside the checkout.

```bash
set -euo pipefail
TAG=v4.14.11-hybrid.3
PROJECT=vitalitical/wazuh-offline-agent
WORK=$(mktemp -d "$PWD/wa-build.XXXXXXXX")
git clone --depth 1 --branch "$TAG" "https://github.com/$PROJECT.git" "$WORK/repo"
cd "$WORK/repo"
ROOT=$PWD
KIT="$ROOT/source/kit"
LOCK="$KIT/packages.lock"
INPUTS="$ROOT/source/build/INPUT-SHA256SUMS"
BASE="https://github.com/$PROJECT/releases/download/v4.14.11-hybrid.2"
printf 'Workspace: %s\n' "$WORK"
git rev-parse HEAD
python3 --version
python3 "$KIT/selftest.py"
```

The self-test uses synthetic package bytes. Its bundle hash is deliberately variable. The checks cover routing, extraction, corrupt inputs, simulated package operations, purge safeguards, alert matching and the test-result verifier. A real package installation comes later.

## A. Assemble the published kit

Use this path for a byte-for-byte comparison. Download the eight files named in [packages.lock](../source/kit/packages.lock). If a trusted copy is already available, set `PACKAGES` to its absolute directory and skip the download loop.

```bash
PACKAGES="$WORK/published"
mkdir -p "$PACKAGES"
while read -r digest file; do
  curl -fL --retry 3 "$BASE/$file" -o "$PACKAGES/$file"
done < "$LOCK"
```

```bash
python3 "$KIT/build.py" "$PACKAGES"
bash -n "$KIT/dist/install.sh"
(
  cd "$KIT/dist"
  awk '$2=="install.sh" || $2=="agents.bin" {print; n++} END {if(n!=2) exit 1}' \
    "$ROOT/SHA256SUMS" | shasum -a 256 -c -
)
```

| Output in `source/kit/dist/` | Expected SHA-256 |
|---|---|
| `install.sh` | `657e08b0004d3cc1f778522df745f8430e1a201c170a32636268829707cbfe1f` |
| `agents.bin` | `abd243caf6383c70badf78859a28956bfed230cb332eb4c4f9b249327f6adec6` |

**PASS** means both files report `OK`. If either differs, check the tag, input package hashes and line endings. Continue to [the lab](#c-run-the-lab) to test the kit.

### Why the order matters

[build.py](../source/kit/build.py) uses positions in the lockfile to assign targets. Each package starts at a 65,536-byte boundary. The builder records its offset, block count, unpadded size and SHA-256, then injects that table and the entire bundle digest into [install.in](../source/kit/install.in). The installer uses `dd` and `head` to recover the exact file. Sorting a rebuilt lockfile alphabetically would change which package gets installed.

| Lockfile rows | Installer targets | Selected package |
|---|---|---|
| 1–5 | Ubuntu 16.04, 18.04, 20.04, 22.04, 24.04 in order | Corresponding Ubuntu DEB |
| 6 | RHEL 7 | Original RPM under the CentOS 7 filename |
| 7 | RHEL 8 | AlmaLinux 8 RPM |
| 8 | RHEL 9 and 10 | AlmaLinux 9 RPM |

## B. Repackage the agent

Use this path to examine or repeat the package transformations. It starts with Wazuh's official binaries. The [source collection](SOURCES.md) preserves source materials separately. It does not supply every binary input or an exact copy of the builder images.

### B1. Prepare the build containers

The audit image comes from the [committed Dockerfile](../source/build/Dockerfile.audit). The RPM image below reconstructs the recorded inline Docker build. Both builders can install tools during preparation. Endpoint dependencies are measured separately.

```bash
AUDIT=wazuh-hybrid-audit:4.14.11
RPMBUILD=wazuh-hybrid-rpm-packager:4.14.11
OFF=(docker run --rm --pull never --platform linux/amd64 --network none)
docker build --platform linux/amd64 -t "$AUDIT" -f source/build/Dockerfile.audit source/build
docker build --platform linux/amd64 -t "$RPMBUILD" - <<'DOCKER'
FROM almalinux:8
RUN dnf install -y epel-release && \
    dnf install -y --setopt=install_weak_deps=False \
      rpmrebuild rpm-build cpio diffutils findutils binutils python3 file && \
    dnf clean all
WORKDIR /work
DOCKER
"${OFF[@]}" "$RPMBUILD" bash -ec 'rpm --version; rpmbuild --version; rpmrebuild --version'
docker image inspect "$AUDIT" "$RPMBUILD" \
  --format '{{.Id}} {{.Os}}/{{.Architecture}}'
```

If you have preserved the original builder images, define the same variables but skip the two image builds. Rebuilding the tags installs tools from the currently available repositories.

The recorded RPM environment used rpm 4.14.3, rpm-build 4.14.3-34.el8_10 and rpmrebuild 2.16-3.el8. [BUILD-IMAGES.txt](../source/build/BUILD-IMAGES.txt) records local image IDs. These IDs identify historical builds and cannot be used as public pull references.

### B2. Download and verify the original Wazuh packages

Keep paths consistent with [INPUT-SHA256SUMS](../source/build/INPUT-SHA256SUMS). This historical manifest also lists Ubuntu 26.04 and two diagnostic wrappers. We select only the inputs used at each step.

```bash
UP="$WORK/hybrid-agent/upstream"
UB="$WORK/releases/ubuntu-all-4.14.11"
OUT="$WORK/rebuilt"
mkdir -p "$UP" "$UB" "$OUT"
DEB=wazuh-agent_4.14.11-1_amd64.deb
RPM=wazuh-agent-4.14.11-1.x86_64.rpm
VENDOR=https://packages.wazuh.com
curl -fLsS --retry 3 "$VENDOR/4.x/apt/pool/main/w/wazuh-agent/$DEB" -o "$UP/$DEB"
curl -fLsS --retry 3 "$VENDOR/4.x/yum/$RPM" -o "$UP/$RPM"
curl -fLsS --retry 3 "$VENDOR/key/GPG-KEY-WAZUH" -o "$UP/GPG-KEY-WAZUH"
for file in "$DEB" "$RPM"; do
  curl -fLsS --retry 3 "$VENDOR/4.x/checksums/wazuh/4.14.11/$file.sha512" \
    -o "$UP/$file.sha512"
  test "$(awk 'NR==1 {print $1}' "$UP/$file.sha512")" = \
       "$(shasum -a 512 "$UP/$file" | awk '{print $1}')"
done
(
  cd "$WORK"
  awk 'index($2,"hybrid-agent/upstream/")==1 {print; n++} END {if(n!=2) exit 1}' \
    "$INPUTS" | shasum -a 256 -c -
)
```

Check the vendor key against an independently trusted copy before import. The following import affects only the disposable container. The recorded RPM signature had short key ID `29111145`. A short ID alone cannot establish trust.

```bash
"${OFF[@]}" -v "$UP:/upstream:ro" "$RPMBUILD" bash -ec '
  rpm --import /upstream/GPG-KEY-WAZUH
  rpm -Kv "/upstream/$1"
' check "$RPM"
```

### B3. Find the actual dependencies

Read metadata and scripts before installing. This example inspects the original package contents without starting an agent.

```bash
"${OFF[@]}" -v "$UP:/upstream:ro" "$AUDIT" bash -euo pipefail -c '
  dpkg-deb -f "/upstream/$1" Package Version Depends
  dpkg-deb -R "/upstream/$1" /tmp/deb
  grep -nE "lsb_release|adduser|addgroup|deluser|delgroup" /tmp/deb/DEBIAN/{postinst,postrm}
  for obj in bin/wazuh-syscheckd lib/libfimebpf.so lib/libbpf.so; do
    readelf -Wd "/tmp/deb/var/ossec/$obj" | grep -E "NEEDED|RPATH|RUNPATH"
  done
  rpm -qpR "/upstream/$2"
  rpm -qp --scripts "/upstream/$2"
  mkdir /tmp/rpm && cd /tmp/rpm
  rpm2cpio "/upstream/$2" | cpio -idm --quiet
  grep -n "ps -p" var/ossec/bin/wazuh-control
' audit "$DEB" "$RPM"
```

The original DEB called `lsb_release` and account-management helpers. `libbpf.so` required `libelf.so.1`. The syscheck executable included `$ORIGIN/../lib` in its search path. On the RPM side, two `ps -p` calls explained why checking only `rpm -i --test` missed a runtime requirement.

To reproduce the stock-package comparison, run the following in disposable containers. Missing dependencies and a missing `ps` are diagnostic outcomes here. Compare the output with your base image version.

```bash
docker pull --platform linux/amd64 ubuntu:24.04
docker pull --platform linux/amd64 almalinux:9
"${OFF[@]}" --init -v "$UP:/in:ro" ubuntu:24.04 bash -c '
  dpkg -i "/in/$1" || echo "Stock DEB failed. Inspect dpkg diagnostics above."
' probe "$DEB"
"${OFF[@]}" --init -v "$UP:/in:ro" almalinux:9 bash -ec '
  rpm --import /in/GPG-KEY-WAZUH
  rpm -i --test "/in/$1"
  command -v ps || echo "ps absent on this image"
' probe "$RPM"
```

### B4. Build five Ubuntu DEBs

The original build reused cached libelf packages from the Ubuntu dependency collections. This block tries public locations for the same versions. For a mirror or offline cache, place each exact file under `$UB/ubuntu-VERSION/` first. The digest is checked in either case. Older binary revisions can disappear from active mirrors.

```bash
for ver in 16.04 18.04 20.04 22.04 24.04; do
  dir="$UB/ubuntu-$ver"
  mkdir -p "$dir"
  awk -v p="releases/ubuntu-all-4.14.11/ubuntu-$ver/" '
    index($2,p)==1 {print $1 "  " substr($2,length(p)+1); n++}
    END {if(n!=1) exit 1}' "$INPUTS" > "$dir/SHA256SUMS"
  name=$(awk '{print $2}' "$dir/SHA256SUMS")
  if [ ! -f "$dir/$name" ]; then
    for pool in https://archive.ubuntu.com/ubuntu/pool/main/e/elfutils \
                https://security.ubuntu.com/ubuntu/pool/main/e/elfutils \
                https://old-releases.ubuntu.com/ubuntu/pool/main/e/elfutils \
                https://launchpad.net/ubuntu/+archive/primary/+files; do
      if curl -fsSL --retry 2 "$pool/$name" -o "$dir/$name.part"; then
        if [ "$(shasum -a 256 "$dir/$name.part" | awk '{print $1}')" = \
             "$(awk '{print $1}' "$dir/SHA256SUMS")" ]; then
          mv "$dir/$name.part" "$dir/$name"
          break
        fi
      fi
    done
  fi
  (cd "$dir" && shasum -a 256 -c SHA256SUMS)
  "${OFF[@]}" -v "$UP:/upstream:ro" -v "$dir:/packages:ro" \
    -v "$ROOT/source:/src:ro" -v "$OUT:/output" \
    "$AUDIT" bash /src/deb-matrix.sh build "$ver"
  mv "$OUT/wazuh-agent_4.14.11-1+hybridtest2.ubuntu${ver}_amd64.deb" \
     "$OUT/wazuh-agent-4.14.11-ubuntu-${ver}-amd64.deb"
done
```

[deb-matrix.sh](../source/deb-matrix.sh) extracts the official DEB, copies the matching `libelf.so.1` into `/var/ossec/lib` and installs the distribution copyright notice. It replaces specific maintainer-script calls with `/etc/os-release` and the account tools supplied by `passwd`. The script declares the remaining dependencies, regenerates md5sums, checks shell syntax and compares original ELF bytes before gzip repacking.

**PASS** requires all five builds to report `ORIGINAL ELF UNCHANGED: PASS` and `PROTOTYPE BUILD: PASS`. The word “prototype” is the builder’s historical output label. The Ubuntu 26.04 recipe exists in the older script and is outside this kit.

The historical Ubuntu smoke test can also be repeated independently of the universal installer. The build script expects its original output filename. Mount the renamed package at that path in a fresh container. The smoke test diagnoses the private library and checks startup, stop, package inventory and purge.

```bash
for ver in 16.04 18.04 20.04 22.04 24.04; do
  docker pull --platform linux/amd64 "ubuntu:$ver"
  file="$OUT/wazuh-agent-4.14.11-ubuntu-${ver}-amd64.deb"
  original="wazuh-agent_4.14.11-1+hybridtest2.ubuntu${ver}_amd64.deb"
  "${OFF[@]}" --init -v "$ROOT/source:/src:ro" \
    -v "$file:/output/$original:ro" \
    "ubuntu:$ver" bash /src/deb-matrix.sh test "$ver"
done
```

The expected final result is `RESULT: PASS`. The script labels a standalone libbpf loader failure as diagnostic when running without the private search path. This loader check and ordinary FIM do not establish native eBPF Whodata support.

### B5. Extract the private process tools

The EL7 file is the original RPM. EL8 and EL9 each need their own `ps` binary and matching libprocps. The original diagnostic Dockerfiles installed procps-ng on AlmaLinux. Here we request the exact NEVRAs printed in the build logs.

```bash
cp "$UP/$RPM" "$OUT/wazuh-agent-4.14.11-centos-7-x86_64.rpm"
for el in 8 9; do
  case "$el" in
    8) nevra=procps-ng-3.3.15-14.el8.x86_64; soname=libprocps.so.7 ;;
    9) nevra=procps-ng-3.3.17-15.el9.x86_64; soname=libprocps.so.8 ;;
  esac
  image="wazuh-diagnostic-alma$el:procps"
  docker build --platform linux/amd64 -t "$image" \
    --build-arg EL="$el" --build-arg PROCPS="$nevra" - <<'DOCKER'
ARG EL
FROM almalinux:${EL}
ARG PROCPS
RUN dnf install -y --setopt=install_weak_deps=False "$PROCPS" && dnf clean all
DOCKER
  dst="$WORK/hybrid-agent/tests/runtime-el$el"
  mkdir -p "$dst"
  "${OFF[@]}" "$image" bash -euc '
    test "$(rpm -q procps-ng)" = "$1"
    mkdir -p /tmp/export/{bin,lib,licenses}
    cp -L /usr/bin/ps /tmp/export/bin/ps.real
    cp -L "/usr/lib64/$2" "/tmp/export/lib/$2"
    rpm -q procps-ng > /tmp/export/VERSION
    cp -a /usr/share/licenses/procps-ng/. /tmp/export/licenses/
    tar -C /tmp/export -cf - .
  ' extract "$nevra" "$soname" | tar -xf - -C "$dst"
  cat > "$dst/bin/ps" <<'WRAPPER'
#!/bin/sh
exec env LD_LIBRARY_PATH=/runtime/lib /runtime/bin/ps.real "$@"
WRAPPER
  chmod 755 "$dst/bin/ps"
  (
    cd "$WORK"
    awk -v p="hybrid-agent/tests/runtime-el$el/" '
      index($2,p)==1 {print; n++} END {if(n!=6) exit 1}' \
      "$INPUTS" | shasum -a 256 -c -
  )
  "${OFF[@]}" -v "$dst:/runtime:ro" "$image" /runtime/bin/ps -p 1
done
```

If the exact NEVRA has left the live repository, use a matching archived AlmaLinux repository or the original cached diagnostic image. For the cached image, skip only the `docker build` command inside the loop. A source RPM is not an installed binary payload. All six runtime file hashes for each release must match the historical inputs. The diagnostic wrapper uses `/runtime` only inside the lab. The packaging plugin creates the installed wrapper with the final path.

### B6. Rebuild and inspect the EL8 and EL9 RPMs

The [RPM plugins](../source/rpm-plugins/) copy the private runtime, register its files with RPM, add explicit baseline requirements and change the two process checks. The wrapper sets `LD_LIBRARY_PATH` for the private ps executable only. The RPM payload uses gzip for compatibility. The container has no network and the vendor inputs are mounted read-only.

```bash
for el in 8 9; do
  "${OFF[@]}" -i -e TARGET_EL="$el" \
    -v "$UP:/upstream:ro" \
    -v "$WORK/hybrid-agent/tests/runtime-el$el:/runtime:ro" \
    -v "$ROOT/source/rpm-plugins:/plugins:ro" \
    -v "$OUT:/output" "$RPMBUILD" bash -euo pipefail -s <<'RPM_SCRIPT'
INPUT=/upstream/wazuh-agent-4.14.11-1.x86_64.rpm
rpm --import /upstream/GPG-KEY-WAZUH
rpm -Kv "$INPUT"
mkdir -p /tmp/result /tmp/plugins
cp /plugins/*.sh /tmp/plugins/
chmod 755 /tmp/plugins/*.sh
rpmrebuild --package --batch --notest-install \
  --release="1.hybridtest2.el${TARGET_EL}" \
  --define="_binary_payload w9.gzdio" \
  --define="_build_id_links none" \
  --change-files=/tmp/plugins/change-files.sh \
  --change-spec-files=/tmp/plugins/change-spec-files.sh \
  --change-spec-requires=/tmp/plugins/change-spec-requires.sh \
  --directory=/tmp/result "$INPUT"
NEW="/tmp/result/x86_64/wazuh-agent-4.14.11-1.hybridtest2.el${TARGET_EL}.x86_64.rpm"
test -f "$NEW"
rpm -K "$NEW"
rpm -qpR "$NEW"
rpm -qpl "$NEW" | grep /usr/libexec/wazuh-agent/procps
for option in --scripts --triggers; do
  rpm -qp "$option" "$INPUT" > /tmp/before
  rpm -qp "$option" "$NEW" > /tmp/after
  diff -u /tmp/before /tmp/after
done
mkdir /tmp/orig /tmp/new
(cd /tmp/orig && rpm2cpio "$INPUT" | cpio -idm --quiet)
(cd /tmp/new && rpm2cpio "$NEW" | cpio -idm --quiet)
python3 - <<'PY'
from pathlib import Path
old, new = Path('/tmp/orig'), Path('/tmp/new')
count = 0
for p in old.rglob('*'):
    if p.is_symlink() or not p.is_file():
        continue
    with p.open('rb') as f:
        if f.read(4) != b'\x7fELF':
            continue
    q = new / p.relative_to(old)
    if q.is_symlink() or p.read_bytes() != q.read_bytes():
        raise SystemExit('ELF changed: ' + str(p))
    count += 1
if not count:
    raise SystemExit('No ELF files compared')
print('Original RPM ELF files unchanged:', count)
PY
cp "$NEW" "/output/wazuh-agent-4.14.11-almalinux-${TARGET_EL}-x86_64.rpm"
RPM_SCRIPT
done
```

**PASS** requires the expected package name, private files, identical installation scripts and triggers, and unchanged upstream ELF files. The extra RPM comparisons above make the audit repeatable. A successful digest check on a rebuilt RPM does not restore the upstream signature.

### B7. Assemble a separate local kit

Package timestamps, compression and RPM build metadata can change a rebuilt archive's digest. Keep the published lockfile intact. Inspect the build results and resolve any unexpected changes before creating the local manifest. The following block preserves the exact eight input names and order.

```bash
KIT="$WORK/local-kit"
mkdir -p "$KIT"
cp "$ROOT"/source/kit/*.py "$ROOT/source/kit/install.in" "$KIT/"
python3 - "$LOCK" "$OUT" "$KIT/packages.lock" <<'PY'
from pathlib import Path
import hashlib, sys
lock, folder, dest = map(Path, sys.argv[1:])
rows = [s.split() for s in lock.read_text().splitlines()]
if len(rows) != 8 or len({n for h,n in rows}) != 8:
    raise SystemExit('Expected eight distinct packages')
result = []
for old, name in rows:
    sha = hashlib.sha256((folder / name).read_bytes()).hexdigest()
    if name.endswith('centos-7-x86_64.rpm') and sha != old:
        raise SystemExit('EL7 must match the upstream RPM')
    print('MATCH' if old == sha else 'LOCAL BUILD', name, sha)
    result.append(sha + ' ' + name)
dest.write_text('\n'.join(result) + '\n')
PY
python3 "$KIT/selftest.py"
python3 "$KIT/build.py" "$OUT"
bash -n "$KIT/dist/install.sh"
(cd "$KIT/dist" && shasum -a 256 agents.bin install.sh > SHA256SUMS && shasum -a 256 -c SHA256SUMS)
```

The resulting `$WORK/local-kit/dist` contains your local build. Its manifest records what you built. The locally generated hashes do not prove equivalence to the published release. Verify functionality in the lab before distributing any local build under a separate version.

The eleven additional Enterprise Linux targets share these RPMs. Their [per-image test records](history/el-compat.json) identify the tested installer.

## C. Run the lab

`KIT` must point to the directory containing the builder and the `dist` directory you want to test. Path A leaves it at `$ROOT/source/kit`. Path B leaves it at `$WORK/local-kit`. Use a disposable lab manager. The harness creates test agents and groups, changes their shared configuration and removes those test identities.

### C1. Prepare the nine images

Only the pull step needs registry access. Skip it if the images are already cached and you want to preserve their exact IDs.

```bash
for ver in 16.04 18.04 20.04 22.04 24.04; do
  docker pull --platform linux/amd64 "ubuntu:$ver"
done
for el in 7 8 9 10; do
  docker pull --platform linux/amd64 "registry.access.redhat.com/ubi$el/ubi:latest"
done
```

The test harness uses `--pull never`, `--platform linux/amd64` and `--init`. The init process reaps child processes on shutdown. Image tags move. Compare logged IDs with [the release evidence](history/hybrid-2-evidence.json). To use an existing local tag, override the matching variable, for example `export RHEL9_IMAGE=lab/ubi9:verified`. The other variables follow the same pattern, such as `UBUNTU24_IMAGE`.

### C2. Prepare the manager

If a disposable 4.14.11 single-node deployment is already running, skip the setup block and set `MANAGER_CONTAINER` to its container name. For a new lab, review the [versioned Docker instructions](https://github.com/wazuh/wazuh-docker/blob/v4.14.11/single-node/README.md) and the [Compose configuration](https://github.com/wazuh/wazuh-docker/blob/v4.14.11/single-node/docker-compose.yml) before starting. Use an isolated machine, protect the published ports and configure lab credentials. Check the Docker host's indexer prerequisites, including `vm.max_map_count`. The Compose project name below isolates the lab resources but does not avoid host port conflicts.

```bash
git clone --depth 1 --branch v4.14.11 \
  https://github.com/wazuh/wazuh-docker.git "$WORK/wazuh-docker"
LAB="$WORK/wazuh-docker/single-node"
(
  cd "$LAB"
  docker compose -p wa414lab -f generate-indexer-certs.yml run --rm generator
  docker compose -p wa414lab up -d
  docker compose -p wa414lab ps
)
MANAGER_CONTAINER=$(cd "$LAB" && docker compose -p wa414lab ps -q wazuh.manager)
export MANAGER_CONTAINER
test -n "$MANAGER_CONTAINER"
```

The original deployment used `single-node-wazuh.manager-1`. After startup, confirm that analysisd, remoted, authd, db and apid are running. Optional daemons can be disabled. The matrix checks these five services individually and expects readable JSON alerts.

```bash
docker exec "${MANAGER_CONTAINER:-single-node-wazuh.manager-1}" \
  /var/ossec/bin/wazuh-control status || test "$?" = 1
```

### C3. Choose a test scope

For the full matrix, run this once in an interactive terminal. Use the manager API account when prompted. The password is read interactively. Keep API credentials, enrollment keys and raw logs out of Git.

```bash
python3 "$KIT/matrix.py" all
```

For a narrower check, choose one of the following alternatives.

| Goal | Workstation command |
|---|---|
| All nine offline tests, no manager needed | `python3 "$KIT/matrix.py" offline` |
| One DEB and one RPM smoke test | `python3 "$KIT/matrix.py" offline u24 r9` |
| Connected check on the same pair | `python3 "$KIT/matrix.py" e2e u24 r9` |
| Connected RHEL UBI 10 only | `python3 "$KIT/matrix.py" e2e r10` |

The [harness](../source/kit/matrix.py) starts a fresh container per scenario. Offline runs use `--network none`. Connected agents use a separate internal Docker network with the manager. Each scenario performs installation, startup, removal and a second clean installation in that container.

| Check | Required evidence |
|---|---|
| Inventory | One agent package added, no other package changes, no detected global shared-library or loader configuration changes |
| Startup | execd, agentd, syscheckd, logcollector and modulesd running |
| Enrollment | Agent connected locally and listed as Active by the manager |
| Groups | Validated `agent.conf` delivered to a test group, new log source applied, rule 5710 matched to its unique marker |
| FIM | File creation, modification and deletion matched by agent ID and path to rules 554, 550 and 553 |
| Syscollector | Nonempty OS, hardware, package and process inventories through the manager API |
| Purge | Baseline package inventory restored, tested agent paths, processes and accounts absent, temporary manager records cleaned up |

An offline scenario does not require enrollment or remote alerts. Scope here is Ubuntu and Red Hat UBI userland on amd64. Native boot, SELinux enforcing, eBPF Whodata, SCA, upgrades and ARM64 require separate validation.

### C4. Verify the record

The first line of a matrix run prints its log directory. A complete successful `all` run already invokes [verify_run.py](../source/kit/verify_run.py). To check it again, replace `RUN_ID` with the identifier printed by that run.

```bash
python3 "$KIT/verify_run.py" "$KIT/logs/RUN_ID"
```

The verifier requires all 18 results from that directory and checks the current installer, bundle, package lock, harness and verifier against `hashes.json`. A targeted test is useful for diagnosis and cannot satisfy this full-run check. Inspect `results.json`, `run.log` and the per-cycle `.diff` files locally. Normal package databases and system logs can change during removal.

If you created the dedicated Compose lab above, stop it when finished. This leaves its named volumes intact.

```bash
(cd "$LAB" && docker compose -p wa414lab down)
```

## Deliver the result

Transfer only `$KIT/dist/install.sh` and `$KIT/dist/agents.bin` to a trusted directory on the target. Compare both hashes with your trusted manifest. On the **Linux endpoint**, replace `WAZUH-SERVER-IP` with the manager address.

```bash
sha256sum install.sh agents.bin
bash ./install.sh --verify
sudo bash ./install.sh WAZUH-SERVER-IP
```

The installer checks the selected file and whole bundle, refuses an existing installation, checks native dependencies and starts the agent. The offline package check does not require manager access. Confirm enrollment on the manager after connectivity is available.

For a clean reinstallation, back up configuration and enrollment data, then run `sudo bash ./install.sh --purge` with the matching kit. This removes local configuration and can remove the saved key. Handle the previous manager registration separately before enrolling again.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Package hash differs | Compare the exact version, architecture and archive bytes. Check that the download did not return an HTML page. |
| Docker reports an image is missing | Check the local amd64 variant and tag. Use the image name with the platform flag. The recorded image ID is for comparison. |
| A package transaction succeeds but lifecycle checks fail | Check `ps -p` in the target, the private libprocps SONAME and the two control-script calls. |
| Manager has no events | Check enrollment and group assignment, then confirm that the test path is monitored and the baseline scan has finished. |
| Purge stops at a remaining directory or backup | Review the contents as sensitive data. The cleanup guard deliberately stops on unexpected files. |
| Local hashes differ after repacking | Compare ELF payloads, scripts and dependency metadata. Keep the new lockfile and run the lab for those exact outputs. |
