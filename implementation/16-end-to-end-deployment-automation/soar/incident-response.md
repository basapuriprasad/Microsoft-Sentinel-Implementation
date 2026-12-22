# Incident response and release gates

## Pilot

1. Verify source telemetry and selected analytics rules. Create an authorized synthetic pilot incident from the matching rule; check the intended severity and rule association.
2. Deploy the two workers disabled and dry-run. In a separate approved change, authorize the connections and configure the read-only enrichment allowlists for isolated test entities. Never add privileged users or production device inventories merely for testing.
3. Configure a native incident-triggered parent using the Azure Logic Apps designer, system-assigned identity and Sentinel connector. Validate workspace/incident and affected entity identities; deduplicate durably using a workspace/incident/action correlation key. Restrict the worker invocation channel and do not let incident text determine URLs, recipients, identity IDs or permission scope.
4. Connect only the reviewed notification/enrichment workers. Verify dry-run results, failure behavior, no disclosure of secrets, correct run status and no duplicate messages. Enable the parent only in the approved pilot after review.
5. Create a disabled automation rule scoped to the approved analytics IDs and severity. Verify the action order (analyst task first, optional parent second), permissions and rule conditions. Enable through a separate authorized portal change after the pilot acceptance gates.
6. Verify actual incident task, worker invocation, source availability, notification delivery/acknowledgement and failures independently. A successful Logic App invocation does not establish that all downstream actions succeeded. Do not automatically close the incident.

## Response decisions

| Incident | Automated preparation | Separate authorized action |
|---|---|---|
| High-severity detection | Analyst task, minimal SOC notification | Investigate and decide response |
| Suspicious sign-in | Read-only identity/device context with independently verified entity binding | Account disablement or session revocation only with scoped approval |
| Endpoint incident | Read-only endpoint context | MDE containment only with asset checks and individual approval |
| Phishing | Analyst review and approved investigation | Email remediation only after evidence and scope review |

The existing SOAR repository contains additional response-specific workflows and approval controls. They are not deployed by this stage. Do not automatically attach destructive workers, reuse broad Graph/MDE roles or grant write privileges merely because a connector is present. For high-impact actions independently confirm target ownership, approval freshness, least privilege, current state, recovery access and post-action evidence. The deployment approval digest is not an incident containment approval.

## Failure and rollback

Review exact rule and playbook runs, including partial success and timeouts. Disable the automation rule first if unexpected actions occur, then stop affected workers as approved. Preserve run history, reconcile external actions and assess other dependencies before revoking scoped roles. Do not delete an incident or remove shared API connections. Never retry containment blindly. Retain change and recovery evidence privately.

Use the source repository's per-playbook validation and recovery guides. Release acceptance remains open until actual authorization, trigger compatibility, dry-run behavior, allowed/denied cases, idempotency, connector health and actual outcomes have been verified.
