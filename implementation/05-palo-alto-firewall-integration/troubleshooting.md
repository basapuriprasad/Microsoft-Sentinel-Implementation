# Troubleshooting

## Trace the ingestion path

| Layer | Read-only check | Interpretation |
|---|---|---|
| PAN-OS source | Monitor local logs, profile association, commit status and forwarding/service route | Confirm events exist and are intended for export |
| Network | Approved source/destination route, TCP 514 ACL and short metadata-only capture | Determine whether packets arrive |
| Listener | sudo ss -lntup; sudo rsyslogd -N1 | Confirm correct listener and syntax |
| AMA handoff | Local 28330 listener on supported recent AMA; inspect generated configuration | Confirm local agent path; do not expose externally |
| Agent | systemctl status azuremonitoragent; extension status; Arc status if applicable | Verify runtime, identity and connectivity |
| DCR | Association, region, local4, severity and Microsoft-CommonSecurityLog stream | Confirm collection scope and workspace |
| Workspace | CommonSecurityLog query with actual vendor/product, marker and sufficient lookback | Verify parsing and ingestion |

For an approved short packet metadata capture on the collector, use sudo tcpdump -ni any -c 30 'tcp port 514' without payload printing. Protect diagnostic output and avoid broad captures. For the local handoff use an equally bounded loopback capture on TCP 28330 when applicable. Check installed agent version and actual listener; older agents may use a different local transport.

## Common issues

- **Two of four firewalls ingest:** compare each firewall's forwarding profile, security rule logging, commit, route, actual observed sender IP and collector ACL. Verify the same test window per source; do not change healthy sources first.
- **TCP connects but no CEF records:** check the configured PAN-OS custom format, framing, facility, local forwarding and DCR stream. Default CSV Syslog is not CEF.
- **CEF lands in Syslog:** inspect overlapping facilities and Microsoft-Syslog versus Microsoft-CommonSecurityLog selection. Change only after evaluating dependent rules.
- **Heartbeat exists but no firewall logs:** heartbeat confirms agent activity, not packet arrival or CEF parsing.
- **Only Traffic logs visible:** inspect Threat/URL filtering and system/config forwarding profiles; some categories require corresponding events and licenses.
- **Duplicates:** check dual sending, repeated source events, duplicate DCRs, parallel legacy agents and additional local forwarding actions.
- **Delayed ingestion:** inspect collector disk/CPU, source volume, agent diagnostics, outbound network and timestamps.
- **TLS connection fails:** verify server certificate trust/name, protocol compatibility and listener design; never downgrade production to plaintext merely to resolve certificate errors.

Review official AMA logs under /var/opt/microsoft/azuremonitoragent/log/ and configuration cache under /etc/opt/microsoft/azuremonitoragent/config-cache/ where present. Do not directly edit generated agent files. Record cause, approved fix and post-change evidence.

Reference: https://learn.microsoft.com/en-us/azure/sentinel/cef-syslog-ama-troubleshooting
