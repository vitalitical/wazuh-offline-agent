#!/bin/bash

set -euo pipefail

ROOT="${RPM_BUILD_ROOT:?Missing buildroot}"

test "$ROOT" != "/"

BASE="$ROOT/usr/libexec/wazuh-agent/procps"
CTL="$ROOT/var/ossec/bin/wazuh-control"

test -f "$CTL"
test ! -e "$BASE"

install -d -m 755 \
    "$BASE/bin" \
    "$BASE/lib" \
    "$BASE/licenses"

install -m 755 /runtime/bin/ps.real \
    "$BASE/bin/ps.real"

install -m 644 /runtime/lib/libprocps.so.* \
    "$BASE/lib/"

install -m 644 /runtime/VERSION "$BASE/VERSION"

install -m 644 /runtime/licenses/* "$BASE/licenses/"

cat > "$BASE/bin/ps" <<'SCRIPT'
#!/bin/sh
exec /usr/bin/env LD_LIBRARY_PATH=/usr/libexec/wazuh-agent/procps/lib /usr/libexec/wazuh-agent/procps/bin/ps.real "$@"
SCRIPT

chmod 755 "$BASE/bin/ps"

chown -R root:root "$BASE"

sed -i \
    -e 's|ps -p \$j |/usr/libexec/wazuh-agent/procps/bin/ps -p $j |' \
    -e 's|ps -p \${pid} |/usr/libexec/wazuh-agent/procps/bin/ps -p ${pid} |' \
    "$CTL"

test "$(grep -cF '/usr/libexec/wazuh-agent/procps/bin/ps -p' "$CTL")" -eq 2

bash -n "$CTL"

echo "RUNTIME INTEGRATION: PASS" >&2
