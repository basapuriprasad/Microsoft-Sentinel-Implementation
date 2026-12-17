# 03 — Azure Native Data Connectors

[← Portfolio](../../README.md) · [Configuration](configuration.md) · [Permissions](permissions.md) · [Source matrix](source-matrix.csv) · [CLI examples](diagnostic-settings.sh) · [KQL](verification.kql) · [Troubleshooting](troubleshooting.md) · [Validation](validation.md)

## Objective

Onboard Azure control-plane activity, identity telemetry, Microsoft security alerts and resource-level audit logs into a Sentinel-enabled Log Analytics workspace. Use supported native connectors and Azure Monitor diagnostic settings rather than custom collectors where a first-party integration exists.

**Platform:** Microsoft Sentinel in the Microsoft Defender portal, Azure Monitor, Microsoft Entra ID, Defender XDR and Defender for Cloud.

## Architecture

```mermaid
flowchart LR
 subgraph Sources
  A[Azure subscription activity]
  E[Entra ID]
  D[Defender XDR]
  C[Defender for Cloud]
  F[Azure Firewall]
  K[Key Vault]
  S[Storage services]
 end
 A --> B[Subscription diagnostic export]
 E --> I[Entra connector and diagnostic settings]
 C -->|Supported integrated alerts| D
 D --> P[Unified Defender incidents]
 D -->|Selected streamed events| W[Sentinel-enabled workspace]
 D -->|Synced alerts and incidents| W
 B --> W
 I --> W
 F --> R[Resource diagnostic settings]
 K --> R
 S --> R
 R --> W
 W --> H[KQL and analytics]
 H --> P
 W --> Q[Ingestion health and workbooks]
 P --> Z[Approved SOAR response]
```

The diagram uses the integrated Defender XDR path for Defender for Cloud alerts. Where XDR integration is unavailable, evaluate the supported standalone Defender for Cloud connector. Do not enable duplicate paths without a documented requirement.

## Source coverage

| Source | Collection method | Example destination |
|---|---|---|
| Azure Activity | Subscription diagnostic export / Azure Policy | AzureActivity |
| Entra ID | Native connector and tenant diagnostics | SigninLogs, AuditLogs, AADNonInteractiveUserSignInLogs |
| Defender XDR | Incident integration and selected event streaming | SecurityIncident, SecurityAlert, configured DeviceEvents / EmailEvents |
| Defender for Cloud | Integrated XDR alerts or supported standalone connector | SecurityAlert and integrated incident experience |
| Azure Firewall | Resource-specific diagnostic settings | AZFWNetworkRule, AZFWApplicationRule, AZFWNatRule |
| Key Vault | AuditEvent diagnostic category | AZKVAuditLogs in resource-specific mode |
| Storage | Per-service diagnostic settings | StorageBlobLogs, StorageFileLogs, StorageQueueLogs, StorageTableLogs |

Management-plane events and data-plane events are different. AzureActivity cannot replace Key Vault secret-access logs or Storage object-access logs. Defender for Cloud security alerts are not a complete inventory of posture recommendations; continuous export is a separate configuration.

## Implementation sequence

1. Confirm licenses, workspace region, connector scope, table requirements and expected volumes.
2. Install the relevant Content Hub solutions and review actual connector prerequisites.
3. Capture existing diagnostic settings and destination IDs. Avoid overlapping exports and preserve unrelated destinations.
4. Enable a pilot source for each category using the documented path.
5. Verify a known event in the expected table, checking the source resource, event time and ingestion time.
6. Review connector health, permissions, volume and duplicates before extending scope.
7. Enable only analytics rules whose source fields and data availability are confirmed.

The CLI examples are limited to subscription and resource diagnostics. Identity and Defender integration steps are documented in the configuration guide. All changes require approved scope; examples are not a bulk deployment.

## References

- [Microsoft Sentinel data connectors](https://learn.microsoft.com/en-us/azure/sentinel/data-connectors-reference)
- [Azure Monitor diagnostic settings](https://learn.microsoft.com/en-us/azure/azure-monitor/platform/diagnostic-settings)
- [Entra ID connector](https://learn.microsoft.com/en-us/azure/sentinel/connect-azure-active-directory)
- [Defender XDR integration](https://learn.microsoft.com/en-us/azure/sentinel/microsoft-365-defender-sentinel-integration)
- [Defender for Cloud connector](https://learn.microsoft.com/en-us/azure/sentinel/connect-defender-for-cloud)
