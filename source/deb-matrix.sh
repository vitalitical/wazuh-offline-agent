#!/bin/bash
set -Eeuo pipefail
export LC_ALL=C

MODE=${1:-}
TARGET=${2:-}
case "$TARGET" in
    16.04) ELF_PKG=libelf1_0.165-3ubuntu1.2_amd64.deb; ELF_DOC=libelf1; GLIBC=2.23; ZSTD= ;;
    18.04) ELF_PKG=libelf1_0.170-0.4ubuntu0.1_amd64.deb; ELF_DOC=libelf1; GLIBC=2.27; ZSTD= ;;
    20.04) ELF_PKG=libelf1_0.176-1.1ubuntu0.1_amd64.deb; ELF_DOC=libelf1; GLIBC=2.31; ZSTD= ;;
    22.04) ELF_PKG=libelf1_0.186-1ubuntu0.2_amd64.deb; ELF_DOC=libelf1; GLIBC=2.35; ZSTD= ;;
    24.04) ELF_PKG=libelf1t64_0.190-1.1ubuntu0.2_amd64.deb; ELF_DOC=libelf1t64; GLIBC=2.39; ZSTD=", libzstd1" ;;
    26.04) ELF_PKG=libelf1t64_0.194-4_amd64.deb; ELF_DOC=libelf1t64; GLIBC=2.43; ZSTD=", libzstd1" ;;
    *) echo "Unsupported Ubuntu version: $TARGET" >&2; exit 2 ;;
esac
PKG_VERSION="4.14.11-1+hybridtest2.ubuntu$TARGET"
OUT="/output/wazuh-agent_${PKG_VERSION}_amd64.deb"
DEPS="libc6 (>= $GLIBC), debconf, passwd, procps, zlib1g$ZSTD"
export TARGET PKG_VERSION DEPS

build() {
    local work root elf pkg out elf_file
    work=$(mktemp -d)
    trap "rm -rf -- '$work'" EXIT
    root="$work/agent"
    pkg=/upstream/wazuh-agent_4.14.11-1_amd64.deb
    elf="/packages/$ELF_PKG"
    out="$OUT"
    test -f "$elf"
    (cd /packages; awk -v file="$ELF_PKG" '$2 == file || $2 == "./" file {print; n++} END {if(n!=1) exit 1}' SHA256SUMS | sha256sum -c -)
    dpkg-deb -R "$pkg" "$root"
    dpkg-deb -x "$elf" "$work/elf"
    elf_file=$(find "$work/elf" -name libelf.so.1 -print -quit)
    test -n "$elf_file" && test -f "$elf_file"
    test ! -e "$root/var/ossec/lib/libelf.so.1"
    install -m 0644 "$elf_file" "$root/var/ossec/lib/libelf.so.1"
    install -D -m 0644 "$work/elf/usr/share/doc/$ELF_DOC/copyright" "$root/usr/share/doc/wazuh-agent/private-libelf.copyright"
    sha256sum "$pkg" "$elf"
    python3 - "$root" <<'PY'
import sys, pathlib, hashlib, re, os
root = pathlib.Path(sys.argv[1])
ctrl = root / 'DEBIAN'
def replace_exact(text, old, new, n=1):
    if text.count(old) != n:
        raise SystemExit(f'Unexpected upstream content: {old!r}, count={text.count(old)} (expected {n})')
    return text.replace(old, new)
p = ctrl / 'postinst'
s = p.read_text()
s = replace_exact(s, 'OS=$(lsb_release -si)\n    VER=$(lsb_release -sr)', '''. /etc/os-release
    case "${ID:-}" in
        ubuntu) OS=Ubuntu; VER="${VERSION_ID:?}" ;;
        *) echo "Unsupported distribution for this test package" >&2; exit 1 ;;
    esac''')
s = replace_exact(s, 'addgroup --system ${GROUP}', 'groupadd --system "${GROUP}"')
s = replace_exact(s, 'adduser --system --home ${DIR} --shell ${OSMYSHELL} --ingroup ${GROUP} ${USER}', 'useradd --system --no-create-home --home-dir "${DIR}" --shell "${OSMYSHELL}" --gid "${GROUP}" "${USER}"')
for u in ('ossec', 'ossecm', 'ossecr'):
    s = replace_exact(s, f'deluser {u} >', f'userdel {u} >')
s = replace_exact(s, 'delgroup ossec >', 'groupdel ossec >')
p.write_text(s)
p = ctrl / 'postrm'
s = p.read_text()
s = replace_exact(s, 'addgroup --system ossec', 'groupadd --system ossec')
s = replace_exact(s, 'adduser --system --home /var/ossec --shell ${OSMYSHELL} --ingroup ossec ossec', 'useradd --system --no-create-home --home-dir /var/ossec --shell "${OSMYSHELL}" --gid ossec ossec')
s = replace_exact(s, 'deluser wazuh', 'userdel wazuh', 2)
s = replace_exact(s, 'delgroup wazuh', 'groupdel wazuh', 2)
p.write_text(s)
p = ctrl / 'control'
s = p.read_text()
s = replace_exact(s, 'Version: 4.14.11-1\n', 'Version: ' + os.environ['PKG_VERSION'] + '\n')
s, n = re.subn(r'^Depends:.*$', 'Depends: ' + os.environ['DEPS'], s, flags=re.M)
assert n == 1, 'Expected one Depends line'
p.write_text(s)
with (ctrl / 'md5sums').open('w') as f:
    for path in sorted(root.rglob('*')):
        rel = path.relative_to(root)
        if rel.parts[0] == 'DEBIAN' or path.is_symlink() or not path.is_file():
            continue
        f.write(f'{hashlib.md5(path.read_bytes()).hexdigest()}  {rel.as_posix()}\n')
print('SCRIPT ADAPTATION: PASS')
PY
    for s in preinst postinst prerm postrm; do
        sh -n "$root/DEBIAN/$s"
    done
    echo 'SCRIPT SYNTAX: PASS'
    # Compare every original regular ELF file byte-for-byte before repacking.
    dpkg-deb -x "$pkg" "$work/original"
    python3 - "$work/original" "$root" <<'PY'
import pathlib, sys
old, new = map(pathlib.Path, sys.argv[1:])
n=0
for p in old.rglob('*'):
    if p.is_symlink() or not p.is_file():
        continue
    with p.open('rb') as f:
        if f.read(4) != b'\x7fELF':
            continue
    q = new / p.relative_to(old)
    assert p.read_bytes() == q.read_bytes(), str(p)
    n += 1
assert n > 0
print(f'ORIGINAL ELF UNCHANGED: PASS ({n})')
PY
    # gzip is supported by all target dpkg versions.
    dpkg-deb -Zgzip --build "$root" "$work/prototype.deb"
    mv "$work/prototype.deb" "$out"
    dpkg-deb -f "$out" Package Version Architecture Depends
    sha256sum "$out"
    echo 'PROTOTYPE BUILD: PASS'
    rm -rf "$work"
    trap - EXIT
}

snapshot() {
    dpkg-query -W -f='${Package}\t${Architecture}\t${Version}\t${Status}\n' | awk '$1 != "wazuh-agent"' | sort
}

test_prototype() {
    trap 'echo "RESULT: FAIL (line $LINENO)" >&2' ERR
    . /etc/os-release
    test "$ID" = ubuntu
    test "$VERSION_ID" = "$TARGET"
    test "$(dpkg --print-architecture)" = amd64
    for p in wazuh-agent lsb-release libelf1 libelf1t64; do
        if [ "$(dpkg-query -W -f='${Status}' "$p" 2>/dev/null || true)" = 'install ok installed' ]; then
            echo "CLEAN SYSTEM: FAIL ($p installed)"; exit 1
        fi
    done
    for name in wazuh ossec ossecm ossecr; do
        if getent passwd "$name" >/dev/null || getent group "$name" >/dev/null; then
            echo "CLEAN SYSTEM: FAIL (existing account $name)"; exit 1
        fi
    done
    echo 'CLEAN SYSTEM: PASS' 
    snapshot > /tmp/packages-before.txt
    export WAZUH_MANAGER=192.0.2.10 DEBIAN_FRONTEND=noninteractive
    unset LD_LIBRARY_PATH LD_PRELOAD
    dpkg -i "$OUT"
    test "$(dpkg-query -W -f='${Status}' wazuh-agent)" = 'install ok installed'
    test -z "$(dpkg --audit)"
    test "$(dpkg-query -W -f='${Version}' wazuh-agent)" = "$PKG_VERSION"
    echo 'INSTALLATION: PASS'
    snapshot > /tmp/packages-after.txt
    diff -u /tmp/packages-before.txt /tmp/packages-after.txt
    echo 'SYSTEM_PACKAGES_UNCHANGED: PASS'
    getent passwd wazuh
    getent group wazuh
    echo 'ACCOUNT: PASS'
    LD_LIBRARY_PATH=/var/ossec/lib ldd -r /var/ossec/lib/libbpf.so > /tmp/bpf-ldd.txt 2>&1
    cat /tmp/bpf-ldd.txt
    if grep -Ei 'not found|undefined symbol' /tmp/bpf-ldd.txt; then exit 1; fi
    grep -F '/var/ossec/lib/libelf.so.1' /tmp/bpf-ldd.txt
    echo 'PRIVATE LIBELF: PASS'
    echo '===== STANDALONE LOADER (DIAGNOSTIC) ====='
    if env -u LD_LIBRARY_PATH -u LD_PRELOAD ldd -r /var/ossec/lib/libbpf.so > /tmp/standalone.txt 2>&1 &&
        ! grep -Ei 'not found|undefined symbol' /tmp/standalone.txt; then
        echo 'STANDALONE_LIBBPF: PASS'
    else
        cat /tmp/standalone.txt
        echo 'STANDALONE_LIBBPF: FAIL (diagnostic)'
    fi
    env -u LD_LIBRARY_PATH /var/ossec/bin/wazuh-control start
    env -u LD_LIBRARY_PATH /var/ossec/bin/wazuh-control status | tee /tmp/status.txt
    test "$(grep -c 'is running' /tmp/status.txt)" = 5
    echo 'AGENT_START: PASS'
    echo 'AGENT_DAEMONS: PASS'
    env -u LD_LIBRARY_PATH /var/ossec/bin/wazuh-control stop
    if /var/ossec/bin/wazuh-control status > /tmp/stopped.txt 2>&1; then :; fi
    cat /tmp/stopped.txt
    test "$(grep -c 'not running' /tmp/stopped.txt)" = 5
    echo 'AGENT_STOP: PASS' 
    tail -n 40 /var/ossec/logs/ossec.log
    dpkg --purge wazuh-agent
    test -z "$(dpkg --audit)"
    if getent passwd wazuh || getent group wazuh; then exit 1; fi
    test ! -e /var/ossec/lib/libelf.so.1
    snapshot > /tmp/packages-purged.txt
    diff -u /tmp/packages-before.txt /tmp/packages-purged.txt
    echo 'PURGE: PASS'
    echo 'RESULT: PASS'
}
case "${1:-}" in
    build) build ;;
    test) test_prototype ;;
    *) echo "Usage: $0 build|test UBUNTU_VERSION" >&2; exit 2 ;;
esac

