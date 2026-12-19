#!/usr/bin/env bash
# Local read-only checks; no sudo, service restart, packet capture or payload collection.
set -euo pipefail
for tool in systemctl ss df; do command -v "$tool" >/dev/null; done
for service in rsyslog syslog-ng azuremonitoragent; do
  printf '%s: ' "$service"
  systemctl is-active "$service" || true
done
echo "Listeners on reference Syslog/CEF and AMA ports (review actual configured ports):"
ss -lntu | awk 'NR==1 || $5 ~ /:(514|6514|28330)$/'
echo "Disk usage:"
df -h / /var
echo "Check actual local listener, ACLs, agent diagnostics and DCR via approved access. No changes made."
