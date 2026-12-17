#!/usr/bin/env bash
# One synthetic record only. No actual threat or production user data.
set -euo pipefail
: "${COLLECTOR_HOST:?Set approved private collector IP or hostname}"
MODE="${MODE:-inspect}"
[[ "$COLLECTOR_HOST" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*$ ]] || { echo "Invalid collector name"; exit 1; }
marker="SENTINEL-CEF-LAB-$(date -u +%Y%m%dT%H%M%SZ)-$$"
message="CEF:0|Palo Alto Networks|PAN-OS-Lab|0|LAB-CEF-001|Synthetic transport verification|1|src=192.0.2.10 dst=198.51.100.20 act=allow msg=$marker"
printf 'Target: %s TCP/514, facility local4.notice\n%s\n' "$COLLECTOR_HOST" "$message"
if [[ "$MODE" == inspect ]]; then exit 0; fi
[[ "$MODE" == send && "${SEND_APPROVED:-}" == yes ]] || { echo "Explicit send approval required"; exit 1; }
# util-linux logger on an authorized Linux test sender; no external scanning.
logger --tcp --server "$COLLECTOR_HOST" --port 514 --priority local4.notice --tag sentinel-cef-lab -- "$message"
echo "Submitted marker: $marker. Verify in CommonSecurityLog; send completion is not ingestion confirmation."
