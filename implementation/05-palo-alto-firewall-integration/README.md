# 05 — Palo Alto Firewall Integration

[← Portfolio](../../README.md) · [Deployment](deployment.md) · [PAN-OS configuration](pan-os-configuration.md) · [CEF DCR](cef-dcr.json) · [Forwarder scripts](scripts/) · [High availability](high-availability.md) · [KQL](verification.kql) · [Troubleshooting](troubleshooting.md) · [Validation](validation.md)

## Objective

Ingest Palo Alto Networks next-generation firewall telemetry into Microsoft Sentinel using Common Event Format (CEF) transported over Syslog. A dedicated Linux forwarder receives firewall messages, hands them to Azure Monitor Agent (AMA), and sends the selected stream to a Sentinel-enabled Log Analytics workspace.

**Reference scenario:** four PAN-OS firewalls, two Linux forwarders and one security workspace. Example addressing and synthetic records do not describe a live customer deployment.

## Logical architecture

```mermaid
flowchart LR
 subgraph Sources[PAN-OS firewalls]
  F1[Firewall 01]
  F2[Firewall 02]
  F3[Firewall 03]
  F4[Firewall 04]
 end
 F1 -->|CEF TCP 514| A[Forwarder A]
 F2 -->|CEF TCP 514| A
 F3 -->|CEF TCP 514| B[Forwarder B]
 F4 -->|CEF TCP 514| B
 subgraph Forwarders[Dedicated Linux collectors]
  A --> RA[rsyslog]
  B --> RB[rsyslog]
  RA -->|Local TCP 28330| MA[AMA A]
  RB -->|Local TCP 28330| MB[AMA B]
 end
 MA -->|HTTPS 443| W[Log Analytics workspace]
 MB -->|HTTPS 443| W
 D[DCR local4 / Microsoft-CommonSecurityLog] -. Association .-> MA
 D -. Association .-> MB
 W --> C[CommonSecurityLog]
 C --> S[Sentinel analytics and hunting]
 S --> P[Defender portal incidents]
```

Primary routing is split across the collectors. Failover is an explicitly tested secondary routing procedure, not an assumption that configuring two Syslog destinations provides automatic failover. Azure VMs use AMA directly; supported non-Azure Linux collectors require Azure Arc first.

## Network matrix

| Path | Protocol / destination port | Control |
|---|---|---|
| PAN-OS → forwarder | TCP 514 | Private trusted path, approved sender IPs only; no internet exposure |
| PAN-OS → forwarder, optional encrypted design | TLS TCP 6514 | Separate certificate-authenticated listener and tested PAN-OS compatibility |
| rsyslog → AMA | TCP 28330 | Local loopback only; recent supported AMA versions |
| AMA → Azure Monitor | HTTPS TCP 443 | Approved service endpoints and identity connectivity |
| Forwarder → DNS / time services | Environment-specific | Approved internal resolution and synchronized clocks |
| Administration | Approved private management path | Bastion or restricted admin access |

The reference scripts use TCP 514 for the lab path and do not implement TLS. TCP alone does not encrypt or authenticate the sender. Use a protected network or a separately engineered TLS transport for sensitive production traffic. UDP 514 may be opened by the Microsoft forwarder installer; block it at network and host boundaries when not required. Never expose TCP 28330 externally.

## Collection design

- Configure PAN-OS custom log formats using the vendor's CEF guide and reserve facility local4 for CEF.
- Install the Common Event Format (CEF) via AMA connector and Palo Alto Networks solution from Content Hub as available.
- Deploy the CEF DCR and associate each forwarder with the approved workspace. The stream is Microsoft-CommonSecurityLog; the destination is CommonSecurityLog.
- Keep facility local4 out of overlapping Microsoft-Syslog DCRs unless duplicate storage is expressly intended. Keep ordinary Linux host logs in separately approved facilities.
- Use Microsoft's connector installer to prepare rsyslog and its local AMA forwarding configuration. Do not replace the generated forwarding pipeline with an independently configured second route.
- Verify source log generation, packet arrival, local listener/AMA handoff, parsing and workspace ingestion independently.

## Operational boundaries

The DCR collects all selected facility severities to avoid losing low-severity events required for investigation. Tune only after reviewing actual source volume and detection coverage. The synthetic CEF sample validates transport and parsing, not PAN-OS field completeness. The high-availability design requires measured recovery and duplicate behavior.

## References

- [CEF and Syslog via AMA](https://learn.microsoft.com/en-us/azure/sentinel/connect-cef-syslog-ama)
- [Connector architecture](https://learn.microsoft.com/en-us/azure/sentinel/cef-syslog-ama-overview)
- [DCR API examples](https://learn.microsoft.com/en-us/azure/sentinel/api-dcr-reference)
- [Supported CEF devices](https://learn.microsoft.com/en-us/azure/sentinel/unified-connector-cef-device)
- [PAN-OS Syslog monitoring](https://docs.paloaltonetworks.com/ngfw/administration/monitoring/use-syslog-for-monitoring/configure-syslog-monitoring/configure-syslog-monitoring-pan-os)
- [PAN-OS CEF guides](https://docs.paloaltonetworks.com/resources/cef)
