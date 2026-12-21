# Production readiness and go/no-go checklist

All items below are open by default. Capture evidence IDs and responsible reviewers in the controlled change record.

| Gate | Required evidence | Owner | Status |
|---|---|---|---|
| Scope and design | Signed requirements, HLD, LLD, accepted exclusions | Sponsor / SIEM lead | Open |
| Security access | Approved groups and workload scopes; tested negative access | IAM | Open |
| Source inventory | All in-scope sources reconciled or accepted exceptions | Source owners | Open |
| Data quality | Known events, source fields, timestamps, freshness and duplicates | SIEM lead | Open |
| Detection | Rule results, incident settings, noise and relevant lookbacks | SOC lead | Open |
| Response | Approval gates and approved notification route; no unauthorized writes | SOC lead | Open |
| Retention and privacy | Approved classification, storage region and retention | Compliance | Open |
| Cost | Baseline, applicable meter estimates and budget alerts | FinOps | Open |
| Health monitoring | Source, platform and independent outage alerts tested | Platform owner | Open |
| Change and recovery | Approved cutover, rollback, state backup and source replay assessment | Change manager | Open |
| UAT | Mandatory cases pass; accepted residual risks recorded | QA | Open |
| Operations | Runbooks, on-call, escalation and training readiness | SOC lead | Open |

## Go/no-go decision

The change manager convenes the SIEM lead, SOC lead, QA, source owners and required governance stakeholders. Review actual evidence, outage risk and recovery options. No-go if a critical detection path is unverified, unauthorized access/response is possible, required retention is at risk, or mandatory UAT remains blocked. Resolve issues and repeat the gate; do not mark a checklist complete merely because code is present.

Record decision, date/time, participants, change reference, scope, conditions and next review. Use signoff/production-release.md. Release authority and applicable risk acceptance follow organizational policy.
