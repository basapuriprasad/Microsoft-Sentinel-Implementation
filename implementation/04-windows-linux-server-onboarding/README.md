# 04 — Windows and Linux Server Onboarding

[← Portfolio](../../README.md) · [Deployment](deployment.md) · [Windows DCR](windows-dcr.json) · [Linux DCR](linux-dcr.json) · [Onboarding script](onboard-ama.sh) · [KQL verification](verification.kql) · [Troubleshooting](troubleshooting.md) · [Validation](validation.md)

## Objective

Collect Windows security auditing and Linux authentication/system events from Azure virtual machines and Azure Arc-enabled servers into Microsoft Sentinel. Standardize collection with Azure Monitor Agent (AMA), separate OS-specific data collection rules (DCRs) and explicit data collection rule associations (DCRAs).

**Platform:** Microsoft Sentinel, Azure Monitor, Azure Arc-enabled servers, Azure Monitor Agent.

## Architecture

```mermaid
flowchart LR
 subgraph Azure
  AW[Azure Windows VM]
  AL[Azure Linux VM]
 end
 subgraph Hybrid
  HW[On-prem / AWS Windows server]
  HL[On-prem / AWS Linux server]
  HW --> ARCW[Arc Connected Machine agent]
  HL --> ARCL[Arc Connected Machine agent]
 end
 AW --> WIN[Windows AMA]
 ARCW --> WIN
 AL --> LIN[Linux AMA]
 ARCL --> LIN
 WIN --> WD[Windows Security Events DCR association]
 LIN --> LD[Linux Syslog DCR association]
 WD --> ST[SecurityEvent]
 LD --> SY[Syslog]
 WIN --> HB[Heartbeat]
 LIN --> HB
 subgraph Workspace[Sentinel-enabled Log Analytics workspace]
  ST
  SY
  HB
 end
 ST --> SE[Analytics and hunting]
 SY --> SE
 HB --> HE[Ingestion health]
 SE --> IN[Defender portal incidents]
```

Azure VMs do not require Azure Arc. Arc registers supported non-Azure servers as Azure resources; AMA separately collects telemetry. A DCR association defines which rule applies to a machine. Heartbeat alone does not confirm that security event collection works.

## Collection design

| OS | Data source | Stream | Destination |
|---|---|---|---|
| Windows | Security event channel, XPath filter | Microsoft-SecurityEvent | SecurityEvent |
| Linux | auth/authpriv at Info and above | Microsoft-Syslog | Syslog |
| Linux | daemon/syslog/kern at Warning and above | Microsoft-Syslog | Syslog |

The Windows DCR selects 26 illustrative security event IDs, split across XPath filters. These cover authentication, account and group changes, process creation, audit policy and log clearing. Actual event availability depends on local audit policy and machine role. Domain controller Kerberos and account management events must be collected from relevant systems. This is a scoped example, not the Sentinel Common or All event set.

The Linux DCR uses explicit facilities and severity lists. Confirm actual distro, rsyslog/syslog-ng configuration and facility mappings. Auditd is not automatically covered by this Syslog design. Network appliance CEF is a separate implementation project.

## Deployment sequence

1. Confirm supported OS, networking, tenant, permissions and source inventory.
2. Install Sentinel Windows Security Events via AMA and Syslog via AMA solutions.
3. Deploy the OS-specific DCRs in the workspace region.
4. Register supported hybrid servers with Arc; verify Connected status.
5. Verify Azure VM managed identity and deploy the appropriate AMA extension.
6. Associate each server with the correct DCR after reviewing existing associations.
7. Validate known test events, heartbeat, collection scope and ingestion volume.
8. Expand in approved batches after source and security owners accept the pilot.

The ARM templates create DCRs only. The CLI script operates on one existing Azure VM or connected Arc resource and defaults to inspection. It does not create machines, change audit policy, register Arc servers or replace existing associations. Use the deployment guide for those prerequisites.

## Security and operational controls

- Use managed identities and approved local administrator/root access. No shared workspace keys or embedded credentials.
- Use HTTPS connectivity to documented service endpoints; configure proxy, private link and DCE as required by the chosen network design.
- Review existing AMA, legacy agent and Defender for Cloud policy associations before rollout. Avoid duplicate events.
- Preserve required audit coverage; tune source filters only with detection and compliance owner approval.
- Record agent extension status, DCR association, source event, destination event and actual latency.
- Roll back only newly owned configuration after review; AMA and Arc may serve other workloads.

## References

- [AMA management](https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-manage)
- [AMA requirements](https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-requirements)
- [Windows Security Events via AMA](https://learn.microsoft.com/en-us/azure/sentinel/data-connectors/windows-security-events-via-ama)
- [Syslog collection](https://learn.microsoft.com/en-us/azure/azure-monitor/agents/data-collection-syslog)
- [DCR associations](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-associations)
