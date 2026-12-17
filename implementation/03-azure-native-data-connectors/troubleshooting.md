# Connector troubleshooting

| Symptom | Checks |
|---|---|
| Connector installed but no records | Connector configuration, workspace selection, entitlement, actual activity, category, time range and ingestion delay |
| One subscription missing | Policy assignment, remediation, diagnostic destination, subscription RBAC and expected event |
| Entra audit present but no sign-ins | License, sign-in categories, correct tenant and separate sign-in tables |
| Defender incident visible but raw events absent | Selected event streaming, licensing, primary workspace and query engine |
| Defender for Cloud connector not displayed | Check integrated Defender XDR path and current portal support before configuring another path |
| Firewall network logs present but no NAT | Check actual DNAT matches and category selection |
| Key Vault logs absent in AZKVAuditLogs | Check legacy AzureDiagnostics versus resource-specific mode |
| Storage account logs but no blob access events | Configure blobServices/default rather than only parent account diagnostics |
| Unexpected duplicate alerts or volume | Overlapping exports, old connector paths, incident creation rules and policy/manual configuration conflicts |
| Authorization error | Source scope, destination rights, tenant context, service role and API-specific access |
| Unexpected cost | Per-table billable volume, category scope, raw event streaming and retention |

## Investigation order

1. Verify the approved inventory and compare it to actual connector configuration.
2. Confirm correct tenant, resource, workspace, category, table plan and query scope.
3. Generate a harmless authorized source event with a recorded UTC time.
4. Query the corresponding table; check event time, ingestion time, resource and operation. New diagnostic settings may take time to begin delivering data.
5. Review Azure Activity for configuration changes and connector-specific health information where supported.
6. Record the root cause, approved fix and post-change evidence. Do not repeatedly recreate settings, disable monitoring or enable costly plans without review.

When migrating legacy AzureDiagnostics to resource-specific mode, review dependent rules, workbooks and retention; change in a controlled window and reconcile historical queries. Never assume old records are migrated automatically.
