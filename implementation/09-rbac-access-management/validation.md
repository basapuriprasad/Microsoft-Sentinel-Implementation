# Access validation

Reference design and templates authored; no live tenant role definitions, role assignments, PIM or Defender RBAC changes were made. JSON parsing and static consistency checks do not validate Azure deployment or effective permission.

| Scenario | Expected evidence |
|---|---|
| Template deployment | ARM validation/what-if and reviewed custom role definitions |
| Custom role scope | Assignable only under approved RG; no assignments created by definition template |
| Telemetry Reader | Heartbeat/AzureActivity readable; unrelated tables denied in approved query context |
| DCR Inspector | Configuration readable; no DCR writes or log query granted |
| Inherited permissions | No broader grants that defeat intended limitation |
| PIM eligible role | Activation requires intended authentication/approval; expiry verified |
| Defender unified RBAC | Correct persona/data-source access in actual activated experience |
| DCR identity grant | Disabled by default; explicitly approved object ID and DCR scope |
| Ingestion identity | Approved ingestion succeeds; unrelated DCR denied; no broad workspace read grant |
| Playbook execution | Sentinel service execution grant and Logic App action identity verified separately |
| Audit | Known approved test change visible in appropriate logs |
| Offboarding | Owned grant revoked; eligible assignments and group membership reviewed |
| Recovery | Independent emergency access and rollback process tested |

Document identity alias, tenant and scope alias, role definition version, approval, time, expected and observed result, reviewer and sanitized evidence. Avoid publishing actual identity IDs, permissions exports, queries containing sensitive values or customer role assignments. Do not rely solely on KQL for effective access.
