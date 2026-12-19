# Validation and acceptance

Runbooks, scripts, KQL and fictional RCA examples are authored reference material. The scripts have not been run against Azure, AWS or a Linux collector. KQL has not been executed in a live workspace. Python unit-test cases are provided; no execution is claimed.

## Offline tests

From this project directory:
```bash
python scripts/triage-offline.py tests/forwarder-scenario.json
python -m unittest discover -s tests -v
for script in scripts/*.sh; do bash -n "$script"; done
```

Expected fixture result: stage transport, state fail; inspect source delivery, route, collector or queue. These checks do not prove infrastructure health.

## Acceptance matrix

| Check | Evidence required |
|---|---|
| Scope guard | Approved tenant/account/resource confirmed; wrong scope rejected |
| Read-only behavior | No deployment, service restart, queue consumption or permission changes |
| Native connector | Known source event matched to workspace |
| AMA and DCR | Actual association, stream and event delivery verified |
| Palo Alto | Per-device CEF evidence and healthy peer preserved |
| AWS | Trail delivery, queue metrics and correct account event |
| REST | Source/API error stage and checkpoint behavior verified |
| RBAC | Actual effective access and scoped authorized operation |
| KQL | All applicable queries run separately; schema/permissions checked |
| Escalation | Incident handoff and priority reviewed |
| RCA | Causal evidence, corrective action and residual risk recorded |

Validate in an approved isolated environment. Record commands, timestamps, observed results and reviewer. Never intentionally interrupt production logging to validate a runbook.
