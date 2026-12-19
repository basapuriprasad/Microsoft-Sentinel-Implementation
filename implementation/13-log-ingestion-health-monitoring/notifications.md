# Automated notification design

Microsoft recommends Azure Monitor alerts for timely connector-health notification. The connector-notification ARM template creates a disabled stateful LogAlert evaluating the latest data-fetch failure/partial success per connector within two hours every 15 minutes. It references an existing action group; it does not create recipients, send messages during deployment, or configure a Logic App.

1. Create or review an approved action group in Azure Monitor with a monitored operations email distribution list (or approved ITSM/Logic App receiver). Confirm subscriptions and test delivery using the action group test feature. Never embed real recipient addresses in Git.
2. Ensure the alert execution identity/access model can query the intended workspace; review current Azure Monitor alert permissions, network restrictions and whether a managed identity is required. This template uses the default supported execution model rather than provisioning identities or grants.
3. Run the connector-failure query and validate the alert in a pilot. Review the stateful alert resolution and repeat-notification behavior.
4. Use ARM validate and what-if before create. Set ACTION_GROUP_ID to the approved existing ARM ID.

```bash
az deployment group validate -g "$WORKSPACE_RG" --template-file templates/connector-notification.json --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" existingActionGroupId="$ACTION_GROUP_ID"
az deployment group what-if -g "$WORKSPACE_RG" --template-file templates/connector-notification.json --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" existingActionGroupId="$ACTION_GROUP_ID"
# After approval:
az deployment group create -g "$WORKSPACE_RG" --template-file templates/connector-notification.json --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" existingActionGroupId="$ACTION_GROUP_ID"
```

Enable enableNotification=true only after approved receiver, query and scope verification. A stateful workspace-level alert may remain fired while additional connectors fail; use per-connector dimension design or separately scoped alerts if individual notification is required. Expired lookback or missing telemetry can resolve an alert without recovery; verify successful delivery independently.

For all seven Sentinel incident types, optionally create an automation rule scoped to these analytics rule IDs and invoke a reviewed Teams/email notification playbook from the related SOAR repository. Configure the Sentinel automation service execution grant and the playbook's own connector permissions separately. Validate trigger, minimal payload, durable incident deduplication and delivery failure handling before activation. This optional workflow is not deployed here. Avoid duplicate paging from Azure Monitor and Sentinel by defining a single primary notification route per condition.

No automatic remediation, source restart, credential modification, firewall change or incident closure is authorized. Maintain an independent notification path for a Sentinel/workspace outage.
