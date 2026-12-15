#!/bin/bash

set -euo pipefail

cat

case "${TARGET_EL:?}" in
    8) GLIBC=2.28 ;;
    9) GLIBC=2.34 ;;
    *) exit 1 ;;
esac

cat <<REQUIRES
Requires: glibc >= $GLIBC
Requires: systemd-libs
Requires: elfutils-libelf
Requires: zlib
Requires: /usr/bin/env
REQUIRES
