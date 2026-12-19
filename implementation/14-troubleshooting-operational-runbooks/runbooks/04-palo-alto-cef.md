# Palo Alto CEF and Syslog

## Scenario

Four firewalls are configured; two are reporting and two are silent. Treat each source independently. The Linux forwarder can be healthy while some source routes or forwarding profiles fail.

| Hop | Check |
|---|---|
| PAN-OS | Local traffic/threat logs exist; correct Syslog profile, log forwarding profile, policy association, commit and service route |
| Network | Actual source IP after NAT, private route, approved listener ACL, TCP/UDP selection and destination port |
| Linux | Listener on configured port (usually TCP 514 in this design), rsyslog syntax, disk and service state |
| AMA | Local handoff on supported recent AMA versions (loopback TCP 28330), agent and DCR association |
| DCR | Facility and severity, Microsoft-CommonSecurityLog stream, correct workspace |
| Workspace | CommonSecurityLog vendor/product/device identity and actual timestamps |

## Procedure

1. Compare a working and failed firewall's approved configuration with the source owner. Confirm an event is generated in PAN-OS and forwarded by the configured path. Do not assume two configured destinations implement failover.
2. Run scripts/inspect-linux-forwarder.sh on the approved forwarder. Check both transport and local handoff separately. For an authorized short packet metadata capture use a bounded command such as sudo timeout 20 tcpdump -n -i any -c 30 'tcp port 514'. Do not print payloads or save packet captures unless separately approved. Confirm actual source/destination with the network owner.
3. If packets arrive but no CEF data appears, check CEF custom log format for the deployed PAN-OS version, Syslog facility, framing and DCR stream. Default PAN-OS CSV Syslog is not CEF. Look for unintended storage in Syslog.
4. Verify local AMA listener and agent connectivity to Azure Monitor HTTPS. Never expose loopback 28330 externally. Check actual supported agent version; older transports may differ.
5. Compare per-device CEF freshness and event classes. Use DeviceName or a verified stable source identifier, not the forwarder's Computer field alone.
6. Send one approved synthetic CEF marker using Project 05's script if needed. A marker validates the transport path, not all PAN-OS log formats.

## Correct and recover

Apply only the confirmed source-side forwarding, routing, ACL or DCR correction with the respective owner. Never open Syslog to the internet, relax all ACLs or disable TLS to bypass a certificate problem. Check healthy devices remain unaffected. Verify each failed device's known event, then sustained coverage and duplicate behavior. Reconcile any buffered records if supported; do not assume zero loss.

Reference: https://learn.microsoft.com/en-us/azure/sentinel/cef-syslog-ama-troubleshooting
