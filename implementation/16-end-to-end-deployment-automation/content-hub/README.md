# Content Hub and built-in analytics deployment

This stage complements the foundation and native diagnostics stages. Discover actual packages and template IDs from the target workspace rather than hardcoding solution IDs or assuming every tenant offers the same content.

## Intended sequence

1. Deploy Project 16 foundation, and complete approved Defender portal onboarding.
2. Discover the catalog; review Microsoft Entra ID, Azure Activity, Defender XDR, Azure Firewall, Key Vault, Storage and other relevant solution packages.
3. Select exact solution IDs and versions, review publisher/support and dependencies, then plan and install.
4. Rediscover installed versions and available templates; complete connector configuration and verify actual source events using the native stage and source-specific procedures.
5. Select scheduled rule template IDs and versions only for approved, populated Analytics tables. Review full KQL, lookback, grouping, entity mapping, alert volume, functions and watchlists.
6. Plan and create the reviewed rules, initially disabled unless explicitly approved for activation. Validate incident behavior before wider enablement.

## Customer configuration

Copy content.example.json to a private location. Empty arrays intentionally select nothing. Discovery returns the actual IDs, versions, template kinds, status and declared connector/table dependencies.

Each packages item has id and version from the product catalog. Each templates item has the template UUID, version and enabled (boolean; use false initially). approved_tables lists only verified tables authorized for this deployment. Example of the structure (IDs and versions are illustrative, not actual Microsoft catalog entries):

```json
{
  "packages": [{"id": "replace-with-discovered-solution-id", "version": "1.0.0"}],
  "templates": [{"id": "00000000-0000-0000-0000-000000000000", "version": "1.0.0", "enabled": false}],
  "approved_tables": ["AzureActivity", "SigninLogs", "AuditLogs"]
}
```

Use actual discovered values. Do not publish customer inventories, tokens or deployment plans. The table list is an explicit allowlist, not a proof of connector ownership. The runner requires every declared data type to be approved and have recent records, which is deliberately conservative. Templates with absent or ambiguous dependencies, other kinds (including NRT, Fusion and Microsoft incident creation), unsupported data types or complex dependencies require separate review. The runner does not enable every gallery rule.

## Commands

Use authorized commercial Azure CLI access to the same tenant and subscription as the prepared foundation; verify Sentinel Contributor permissions at resource-group scope, log query rights and any additional package permissions. From this directory:

```bash
python -m unittest -v
python content.py /private/prepared-dev /private/content.json discover
# Add reviewed solution IDs/versions to the private config.
python content.py /private/prepared-dev /private/content.json packages
python content.py /private/prepared-dev /private/content.json packages --apply-digest "$PACKAGES_SHA" --change-reference "$CHANGE_REFERENCE"
python content.py /private/prepared-dev /private/content.json discover
# Complete connector setup and verify data, then select template IDs/versions.
python content.py /private/prepared-dev /private/content.json rules
python content.py /private/prepared-dev /private/content.json rules --apply-digest "$RULES_SHA" --change-reference "$CHANGE_REFERENCE"
```

Discovery and planning are read-only. The apply stage rebuilds the plan and requires its exact digest plus a change reference. Use an exclusive change window; the PUT operations are not atomic create-only locks. No deletion or automatic package upgrade is implemented. A failure can leave partial changes: rediscover before retrying. A change reference is not independent approval authentication.

## Package installation boundary

The runner uses the documented 2025-09-01 Content Package Install REST API with catalog identity, product ID and version. Review package contents and dependencies, publisher, permissions, and any billable resources before approving. Verify both installed-package version and actual expected templates after submission. A package registration response alone is not proof that all content is available. Some solutions require extra parameters, dependent solutions or deployment of the product package ARM mainTemplate; follow the supported Microsoft ARM or portal workflow for those cases. The runner does not execute arbitrary catalog templates, automatically install dependencies or upgrade packages. Installation does not authorize data connectors or enable raw event streaming.

## Scheduled rules

The rules planner reads live alertRuleTemplates and alertRules, preserves selected writable query, schedule, severity, tactics, techniques, entity mappings, event grouping and alert fields, and records the template ID/version. It rejects matching template ID, display name, deterministic rule ID or identical query. Equivalent detections with different queries/names still require human review. Template properties outside the explicit mapping are not automatically preserved. Incident creation is selected with grouping disabled and suppression disabled; review and tune these deliberate defaults. Existing rules are not updated. The enabled field is explicit for each new rule; use false until backtesting and owner approval. For existing rules use an independently approved update.

Before rule planning, verify actual source coverage, table plan, permissions and freshness. The live runner checks nonzero rows in the last 24 hours for each declared data type and runs the template KQL using its queryPeriod as the query timespan. These checks are not a complete semantic validation or alert-engine execution test. Quiet or infrequent sources may legitimately fail the 24-hour gate and need manual approval outside this runner. Ensure queries and referenced functions are approved and do not access unapproved workspaces. Inspect exact planned rule properties, mapping, time windows, duplicates with custom detections, and expected incident volume. After creation inspect actual rule state, evaluate authorized test data and record evidence.

## Source examples

Azure Activity and Entra identity solutions are useful first pilots; Azure Firewall, Key Vault and Storage solutions require actual diagnostic logs, while Defender XDR raw event templates require selected streaming and valid licenses. For Windows/Linux AMA, Palo Alto and AWS, complete source-specific steps in Projects 04–06 first. Do not recreate XDR incidents from imported alerts.

References:
- https://learn.microsoft.com/en-us/azure/sentinel/sentinel-solutions-deploy
- https://learn.microsoft.com/en-us/rest/api/securityinsights/product-packages/list?view=rest-securityinsights-2025-09-01
- https://learn.microsoft.com/en-us/rest/api/securityinsights/content-package/install?view=rest-securityinsights-2025-09-01
- https://learn.microsoft.com/en-us/rest/api/securityinsights/content-packages/list?view=rest-securityinsights-2025-09-01
- https://learn.microsoft.com/en-us/rest/api/securityinsights/alert-rule-templates/list?view=rest-securityinsights-2025-09-01
- https://learn.microsoft.com/en-us/rest/api/securityinsights/alert-rules/create-or-update?view=rest-securityinsights-2025-09-01
