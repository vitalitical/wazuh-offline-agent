# Build and source information

**[Step-by-step build guide](../docs/REPRODUCE.md)** — assemble the published kit or repeat the DEB/RPM packaging.

## Packaging strategy

Upstream-first hybrid packaging.

The distributed packages retain upstream Wazuh 4.14.11 ELF
binaries. No additional agent compilation was performed.

## Upstream source

Wazuh version: 4.14.11
Commit: 8305693956b88042917970c8d22b1277d41865cf
Dependencies version: 56
Upstream compiler configuration: GCC 9.4.0

## Ubuntu packages

The original amd64 DEB is adapted separately for each
supported Ubuntu release.

Changes include:

- Distribution detection through os-release.
- Native system account management utilities.
- Private libelf runtime.
- Explicit baseline package dependencies.
- Compatible package compression.
- Regenerated package checksums.

See deb-matrix.sh for the implementation.

## Enterprise Linux packages

The original upstream RPM is used directly on CentOS 7.

EL8 and EL9 packages include a private procps runtime
matching the target distribution.

The original Wazuh ELF payload is retained.

See rpm-plugins/ for the packaging transformations.

RPM build tools:

- AlmaLinux 8 build environment
- rpm-build
- rpmrebuild
- cpio
- gzip

The package rebuild uses rpmrebuild with:

    --batch
    --notest-install
    --define="_binary_payload w9.gzdio"
    --define="_build_id_links none"

## Verification

Original packaging inputs are recorded in:

    build/INPUT-SHA256SUMS

The final binary packages are identified by SHA256SUMS
in the repository root.

## Source materials

The release source archive includes collected upstream
sources, dependency archives, distribution source packages,
toolchain sources and local packaging modifications.

The collection is not a claim of independently verified
bit-for-bit reproducible upstream builds.

