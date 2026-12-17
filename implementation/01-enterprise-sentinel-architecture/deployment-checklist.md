# Deployment and acceptance checklist

## 1. Design and access

- [ ] Approve tenant, subscriptions, region, residency and data ownership.
- [ ] Confirm workspace architecture, cost model and retention matrix.
- [ ] Approve source inventory and event collection requirements.
- [ ] Confirm licenses, platform roles, source roles and service identities.
- [ ] Establish naming, tags, IaC/change ownership and rollback plan.

## 2. Platform foundation

- [ ] Create approved resource group and Log Analytics workspace.
- [ ] Enable Sentinel and onboard workspace to Defender portal.
- [ ] Install required Content Hub solutions and review connector prerequisites.
- [ ] Configure approved RBAC, audit logs and cost alerts.
- [ ] Establish monitoring and escalation owners.

## 3. Pilot onboarding

- [ ] Connect representative Azure subscription and Entra categories.
- [ ] Onboard one authorized Windows and Linux machine using AMA/DCR.
- [ ] Validate Palo Alto CEF through a Linux forwarder; check failover separately.
- [ ] Validate AWS delivery to S3, SQS notifications and connector permissions.
- [ ] Enable selected Defender integration and verify incident routing.
- [ ] Ingest schema-valid custom sample data through approved Logs Ingestion API configuration.

## 4. Acceptance criteria

The targets below are proposed pilot acceptance thresholds; adjust per source and business requirement before sign-off.

| Control | Example target / evidence |
|---|---|
| Coverage | 100% of approved pilot sources show a verified test event |
| Freshness | P95 ingestion delay within source-specific agreed target; example 10 minutes for steady-state agent logs |
| Completeness | Controlled event counts reconcile with source records after accounting for expected filtering |
| Parsing | Required event time, source and detection fields populated for controlled samples |
| Duplicates | No unexpected duplicates in controlled event replay |
| Detection | Authorized test activity produces intended alert/incident and entity mapping |
| Response | Dry-run and authorized approval/rejection paths behave as designed |
| Access | Read, response and administration roles verified against approved access matrix |
| Cost | Pilot measured volume reviewed against forecast and budget |
| Recovery | Source outage and recovery behavior documented with evidence |

A table returning records alone is not proof of full coverage. Validate each expected source against inventory, including sources that have never reported.

## 5. Handover

- [ ] Record configuration versions and sanitized deployment evidence.
- [ ] Complete connector runbooks, ownership, support escalation and change procedure.
- [ ] Document exceptions, risk owners and retention decisions.
- [ ] Obtain source-owner and security-platform acceptance before broad rollout.

This checklist is reusable; boxes represent tasks to complete, not recorded deployment results.
