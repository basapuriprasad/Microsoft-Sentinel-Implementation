# Validation and operational handover

The reference design, parameters and queries require environment-specific validation. No live tenant was onboarded or queried for this repository.

| Scenario | Acceptance evidence |
|---|---|
| Lighthouse onboarding | Correct registration scope and managing tenant |
| Reader access | Approved user can read intended workspace; cannot change rules |
| Restricted workspace | General SOC reader denied; separately approved user succeeds |
| Responder | Can perform approved incident update without deployment privileges |
| Defender B2B | Approved managed tenants visible with correct incident scope |
| Primary/secondary | Correct connector placement and workspace filters |
| Cross-workspace KQL | Known sample from each expected workspace; source labels preserved |
| Inaccessible workspace | Failure or partial warning surfaced; no false clean verdict |
| Cross-tenant correlation | Explicit authorization; known synthetic event matches expected scopes |
| Rule execution | Home workspace incident created; rule health checked after access change |
| Cost and residency | Local storage and billing validated; no unapproved data copy |
| Response | Tenant-local approval and service identity verified |
| Offboarding | Delegation and B2B/Defender access removed; historical logs retained |

Run each KQL section separately with approved literal resource IDs. All referenced tables must be available in the relevant workspaces; adapt scope per use case and log the expected coverage. Check query warnings and actual access. Do not use isfuzzy=true or best_effort to silently mask missing sources in acceptance tests.

Record date, tenant/workspace alias, access role, expected and observed result, reviewer and sanitized evidence. Review access, rule health, and connector scope regularly. Cross-tenant user or device identities must not be joined solely on display names or UPN; use tenant-qualified stable identifiers where available.
