# Requirements gathering and scope baseline

## Discovery workshop

Record sponsor, business owner, technical owner, SOC operating hours, geographic boundaries, legal entities, audit obligations, current SIEM, source retention, incident response authority, expected volume and budget. Confirm the actual Defender portal experience, license entitlements and supported region before committing design.

| Workstream | Questions and evidence requested |
|---|---|
| Business | What threats, compliance evidence and operational outcomes must the SIEM support? |
| Cloud | Which tenant/subscriptions/accounts are in scope? Who owns source export? |
| Hybrid | Which hosts, operating systems, agents and connectivity are supported? |
| Network | Which firewall device IDs, traffic paths, facilities and log classes are required? |
| Identity and XDR | Which tenant categories, licenses and incident integrations are approved? |
| Applications | What API contract, credentials, quota, retention and replay semantics exist? |
| SOC | Which detection rules, lookbacks, notification channels and response actions are authorized? |
| Data governance | Required retention, jurisdiction, personal data, evidence preservation and access? |
| FinOps | Current rates, daily chargeable GB, peak behavior, commitment constraints and budget? |
| Operations | On-call, escalation, service targets, ownership, maintenance and acceptance? |

## Scope baseline

One tenant, 15 Azure subscriptions, two AWS accounts, 500 hybrid servers and four Palo Alto firewalls are illustrative counts. Establish the actual host split and approved source list during discovery; no Windows/Linux breakdown is assumed. Native Azure, Entra and Defender sources, CEF, AWS CloudTrail and one representative custom API are included only where licensed and approved. Automated containment is separately authorized, not part of baseline ingestion acceptance.

Excluded unless separately approved: multi-tenant rollout, data lake tier migration, replacement of existing SIEM, unrestricted automated response, historical backfill, broad network changes and new regulatory certification.

Requirements IDs in requirements-traceability.csv link to the UAT suite. Add specific measurable thresholds, evidence and change IDs before baselining. Scope changes require sponsor, technical owner and relevant source/data owner approval; update HLD/LLD, UAT and cost forecast together.
