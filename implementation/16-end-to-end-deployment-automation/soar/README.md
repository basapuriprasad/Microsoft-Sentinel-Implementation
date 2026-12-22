# SOAR deployment automation

Deploy approved Logic Apps workers and incident-created automation rules after the Sentinel foundation and analytics are available. Reuse the existing [SOAR repository](https://github.com/basapuriprasad/Microsoft-Sentinel-SOAR-Automation) rather than maintaining a second copy of the response logic.

The runner uses two pinned Consumption Logic App templates: Teams/email notifications and read-only incident enrichment. Both are HTTP workers, not native Sentinel incident playbooks. They are deployed disabled, with dryRun forced true and empty enrichment entity allowlists. The optional automation-rule RunPlaybook action must refer to an existing, reviewed native Sentinel incident parent. Creating that parent and wiring it to the workers is a separate integration step, not automated here.

```mermaid
flowchart TD
 A[Reviewed scheduled analytics] --> B[New Sentinel incident]
 B --> C[Scoped incident automation rule]
 C --> D[Analyst review task]
 C --> E[Optional approved native incident parent]
 E --> F[Notification worker]
 E --> G[Read-only enrichment worker]
 F --> H[Review outcome]
 G --> H
 H --> I[Separate human decision on containment]
```

## Required inputs

Use the existing prepared customer directory, an approved separate playbook resource group in the same subscription, and a private copy of soar.example.json. Empty selections create nothing. Use actual existing analytics rule UUIDs, not template IDs. For example, the configuration below illustrates the schema; replace all fictional values privately:

```json
{
  "playbook_resource_group": "rg-example-dev-playbooks",
  "workers": [
    {
      "kind": "notifications",
      "name": "soar-soc-notifications",
      "settings": {
        "teamsConnectionName": "approved-teams",
        "office365ConnectionName": "approved-outlook",
        "teamId": "11111111-1111-4111-8111-111111111111",
        "channelId": "19:example@thread.tacv2",
        "socEmail": "soc@example.invalid",
        "workspaceLabel": "Pilot workspace"
      }
    },
    {
      "kind": "enrichment",
      "name": "soar-incident-enrichment",
      "settings": {}
    }
  ],
  "rules": [
    {
      "key": "high-severity-triage",
      "order": 100,
      "severity": "High",
      "analytics_rule_ids": ["22222222-2222-4222-8222-222222222222"],
      "parent_name": ""
    }
  ]
}
```

A blank parent_name creates only an analyst triage task. After the native parent is independently configured and reviewed, supply its name for a new rule (existing rule changes use a separate approved process). Review rule order and overlapping conditions. The runner requires a specific severity and at least one existing analytics rule, so it will not create an unrestricted incident trigger.

## Deploy in stages

Use an authorized Azure CLI session in commercial Azure. Bootstrap the dedicated playbook resource group, register Microsoft.Logic and Microsoft.Web as needed, authorize API connections, and review scope and roles as described in [permissions.md](permissions.md).

```bash
git clone https://github.com/basapuriprasad/Microsoft-Sentinel-SOAR-Automation.git /private/soar-source
git -C /private/soar-source checkout --detach 653dd61ac487e6a2a8919418d493e10f0340a528
python -m unittest -v
python soar.py /private/prepared-dev /private/soar.json workers --source /private/soar-source
# Review the full plan, ARM what-if and approval.
python soar.py /private/prepared-dev /private/soar.json workers --source /private/soar-source --apply-digest "$WORKER_SHA" --change-reference "$CHANGE_REFERENCE"
# Complete connection authorization, scoped permissions, native parent and dry-run tests.
python soar.py /private/prepared-dev /private/soar.json rules
python soar.py /private/prepared-dev /private/soar.json rules --apply-digest "$RULE_SHA" --change-reference "$CHANGE_REFERENCE"
```

The worker planner validates exact upstream Git blob bytes, the single disabled workflow resource, fixed parameter shape, existing connection types/region and name collisions. ARM what-if is shown for human review; the runner does not parse or enforce its change classifications. Apply rebuilds the plan and checks its exact digest and a change reference. The digest binds the template and parameters, not all remote what-if state. Use an exclusive change window; no atomic create-only guarantee is supplied. Inspect actual deployment results before retrying partial failures. Preserve private plans and evidence outside Git.

The automation rule stage checks the workspace, existing analytics UUIDs, rule IDs/names/orders and native parent trigger pattern, connector binding and system-assigned identity. It fingerprints the parent definition, parameters and identity in the plan. It does not prove the parent is safe, authorized or healthy. Review its complete logic independently before selecting it. Nonstandard connector aliases require separate review. The rule is created disabled. There is no automatic activation or grant of write permissions.

Follow [incident-response.md](incident-response.md) for pilot and activation gates. This stage does not deploy account disablement, device isolation, firewall blocking or other containment workers. Those remain individually approved response procedures.

## References

- https://learn.microsoft.com/en-us/azure/sentinel/automation/run-playbooks
- https://learn.microsoft.com/en-us/azure/sentinel/automation/authenticate-playbooks-to-sentinel
- https://learn.microsoft.com/en-us/rest/api/securityinsights/automation-rules/create-or-update?view=rest-securityinsights-2025-09-01
- https://github.com/Azure/Azure-Sentinel/blob/master/Playbooks/Get-MDEInvestigationPackage/incident-trigger/azuredeploy.json
