# Deployment journal and customer handover

## Status model

| Status | Meaning |
|---|---|
| pending | Selected but not started |
| planned | Plan command completed and digest captured |
| plan-running / apply-running / check-running | Command in progress or interrupted before final state persisted |
| submitted | Apply command exited successfully; verify actual resource state |
| check-passed | Read-only command exited successfully; inspect real results, including zero counts |
| confirmed | Operator supplied an evidence reference after review |
| plan-failed / check-failed | Read logs and correct the external prerequisite; retry the same stage only when safe |
| apply-failed | Possibly partial or uncertain cloud changes; stop and reconcile |

Every later stage is blocked by an unfinished predecessor. An apply failure or interrupted running state cannot be retried automatically. Preserve the original journal, private logs and actual Azure resource inventory. Determine whether changes occurred, verify Terraform state and backend ownership, and obtain approval for a separate recovery run. Do not edit status fields to bypass the gate or blindly repeat a partially successful create-only deployment. If initialization fails, retain or remove the incomplete private directory according to policy and use a new directory after fixing the input.

When configuration or code needs a change, preserve the frozen run and create a separately approved follow-on run. Reuse the correct customer state key and omit or reconcile already deployed optional resources. The local lock does not replace Azure state locking, exclusive change windows, independent approval or source-owner coordination.

## Acceptance evidence checklist

Before confirming sources-ready, reconcile the source inventory, licenses, consent, expected log types, known events, latency and actual table results. A successful verification command or nonzero count is insufficient. Confirm that native data connectors and Defender streaming are configured and required packages really materialized.

Before confirming watchlists-ready, verify uploaded rows, correct SearchKey, queryability and customer data ownership. Before confirming soar-ready, verify actual managed identities, RBAC, API connections, parent trigger, scoped dry-run behavior and response-owner approval. The workers and rules remain disabled until a separate authorized activation change.

Before confirming handover, review actual deployed resources and test outcomes against Project 15 acceptance criteria. Record the approved change references, source and detection coverage, pending exceptions, UAT results, notification routing, cost reconciliation, operational ownership, rollback procedures and outstanding actions in restricted customer records. The controller does not generate customer sign-off or claim any UAT outcome without evidence.

Use the generated HTML as a stage-level deployment summary and attach the actual evidence and unresolved handoff register in the approved customer delivery process. The journal is not a full CMDB, immutable audit store, cost invoice or incident report. Store all customer records in approved restricted storage; never commit run directories, logs, state, plans or customer CSVs to the public portfolio.
