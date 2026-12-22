# Customer intake

| Field | Required value |
|---|---|
| Tenant and subscription | Approved IDs, one target subscription per deployment |
| Environment and name prefix | dev/prod and unique customer-specific lowercase prefix |
| Location | Approved Azure region and residency |
| Retention | Approved workspace Analytics retention (30–730 days in this template) |
| State backend | Existing private storage account, container, unique state key; independently authorized access |
| Activity export | Only after checking existing policy and diagnostic settings |
| Linux collection | Existing supported Linux AMA machine IDs with verified OS/identity/association ownership |
| Reader groups | Approved Entra security group object IDs |
| Analytics | Separate creation and enablement decisions after Activity data and KQL verification |
| Handoffs | Required connector/content groups and responsible owners |

Outside the template collect source inventory, licensing, expected volumes and cost, network/proxy design, jurisdiction, security requirements, incident routing and change approvals. Record existing workspaces, diagnostic settings, DCRs, rules, connector authorizations and state ownership before deployment. This template creates a new workspace; it is not an automatic import/migration tool. Additional subscriptions and tenants need separate scope design and permissions.

Do not supply client secrets, access tokens, passwords, shared keys, firewall credentials or private certificates in configuration or Git. Authorize the deployment identity through approved Azure access and maintain customer records in restricted storage.
