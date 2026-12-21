# Low-level design (LLD)

Version: 0.1 proposed. Populate actual resource aliases, settings and approved values in restricted configuration records. Do not store real IDs, tokens or customer data in this repository.

## Resource and collection configuration

| Component | Proposed setting / build requirement | Implementation |
|---|---|---|
| Security resource group | Dedicated approved scope; tags, owner, region | [11](../../11-terraform-sentinel-deployment/README.md) |
| Workspace | One approved workspace; retention per table; Defender onboarding | [01](../../01-enterprise-sentinel-architecture/README.md) |
| Azure Activity | Policy/export to approved workspace; all approved subscriptions | [03](../../03-azure-native-data-connectors/README.md) |
| Entra / XDR | Approved categories and supported incident/event integration; avoid duplication | [03](../../03-azure-native-data-connectors/README.md) |
| Windows AMA | Security Events connector, selected XPath filters, SecurityEvent | [04](../../04-windows-linux-server-onboarding/README.md) |
| Linux AMA | Approved Syslog facility/severity, Syslog | [04](../../04-windows-linux-server-onboarding/README.md) |
| Palo Alto | Restricted TCP 514 reference path or approved encrypted alternative; CEF via AMA; CommonSecurityLog | [05](../../05-palo-alto-firewall-integration/README.md) |
| AWS | Dedicated per-account SQS, S3 prefix and OIDC trust; AWSCloudTrail | [06](../../06-aws-cloudtrail-integration/README.md) |
| REST API | Timer Function, managed identity, scoped direct DCR, checkpoint Blob; custom table ExampleSecurityAPI_CL | [07](../../07-custom-rest-api-log-ingestion/README.md) |
| Transforms | Approved filtering and field projection; no critical event loss | [08](../../08-dcr-transformations/README.md) |
| Access | Scoped group roles, PIM, managed identities and applicable unified RBAC | [09](../../09-rbac-access-management/README.md) |
| Retention | Analytics detection tables; approved lower-cost placement only after dependency review | [10](../../10-retention-cost-optimization/README.md) |
| IaC | Separate state, lock file, plan and approval | [11](../../11-terraform-sentinel-deployment/README.md) |
| Dashboards | Five workbook designs; actual approved watchlist keys | [12](../../12-workbooks-watchlists/README.md) |
| Health | Expected-source checks, latency, DCR errors, alerting | [13](../../13-log-ingestion-health-monitoring/README.md) |
| Runbooks | Source-specific diagnostic and escalation procedures | [14](../../14-troubleshooting-operational-runbooks/README.md) |

## Configuration register

For each resource capture environment, owning team, approved name/ID, location, version, source/destination, DCR/association or connector, network path, role assignment scope, retention, change ID and evidence reference. Store actual values in the restricted as-built record. The Project 01 example custom table name is conceptual; the Project 07 implementation uses ExampleSecurityAPI_CL. Verify actual deployed schema before enabling rules.

## Validation boundaries

Confirm existing diagnostic exports and DCRs before adding new ones. Check expected event classes, data availability, normalization and timestamps for each source before analytics. Deploy detection and automated response only after controlled positive and negative tests. Verify source-specific requirements with current vendor guidance.
