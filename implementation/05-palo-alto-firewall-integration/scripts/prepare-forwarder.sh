#!/usr/bin/env bash
# Dedicated rsyslog collector; inspect by default. Never downloads or executes remote code automatically.
set -euo pipefail
MODE="${MODE:-inspect}"
command -v rsyslogd >/dev/null
command -v python3 >/dev/null
command -v ss >/dev/null
systemctl is-active rsyslog
systemctl is-active azuremonitoragent
sudo rsyslogd -N1
sudo ss -lntup | grep -E ':(514|28330|6514)([[:space:]]|$)' || true
echo "Review existing AMA configuration, listener ownership, sender ACLs and DCR facility selection."
if [[ "$MODE" == inspect ]]; then exit 0; fi
[[ "$MODE" == apply && "${CHANGE_APPROVED:-}" == yes && "${NETWORK_ACLS_REVIEWED:-}" == yes && "${BACKUP_REVIEWED:-}" == yes ]] || { echo "Explicit approval, network ACL and backup review required"; exit 1; }
: "${INSTALLER_PATH:?Provide locally reviewed official Microsoft Forwarder_AMA_installer.py}"
: "${INSTALLER_SHA256:?Provide SHA256 of reviewed installer}"
[[ -f "$INSTALLER_PATH" && "$INSTALLER_SHA256" =~ ^[0-9a-fA-F]{64}$ ]]
actual="$(sha256sum -- "$INSTALLER_PATH" | awk '{print $1}')"
[[ "$actual" == "${INSTALLER_SHA256,,}" ]] || { echo "Installer checksum mismatch"; exit 1; }
# Review the official connector's current command and script before using this wrapper.
sudo python3 "$INSTALLER_PATH"
sudo rsyslogd -N1
sudo ss -lntup | grep -E ':(514|28330|6514)([[:space:]]|$)' || true
echo "Inspect both TCP and UDP exposure and host ACLs after installer changes. Verify actual ingestion."
