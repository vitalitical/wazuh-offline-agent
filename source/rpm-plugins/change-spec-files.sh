#!/bin/bash

set -euo pipefail

cat

cat <<'FILES'
%dir %attr(0755,root,root) /usr/libexec/wazuh-agent
%dir %attr(0755,root,root) /usr/libexec/wazuh-agent/procps
%dir %attr(0755,root,root) /usr/libexec/wazuh-agent/procps/bin
%dir %attr(0755,root,root) /usr/libexec/wazuh-agent/procps/lib
%dir %attr(0755,root,root) /usr/libexec/wazuh-agent/procps/licenses
%attr(0755,root,root) /usr/libexec/wazuh-agent/procps/bin/ps
%attr(0755,root,root) /usr/libexec/wazuh-agent/procps/bin/ps.real
%attr(0644,root,root) /usr/libexec/wazuh-agent/procps/lib/libprocps.so.*
%attr(0644,root,root) /usr/libexec/wazuh-agent/procps/VERSION
%attr(0644,root,root) /usr/libexec/wazuh-agent/procps/licenses/*
FILES
