# Deployment

## Prerequisites

Existing Sentinel-enabled workspace with the appropriate Defender portal onboarding, Azure CLI, approved resource group and region, relevant source connectors, and permission to create workbooks and watchlists. Workbook Reader/Contributor and workspace log query permissions are separate; use approved roles at the proper scope. Sentinel Contributor or equivalent authorized watchlist write access is needed to manage watchlists. Confirm current Defender unified RBAC and Azure resource-plane requirements. Never grant broad Owner for workbook access.

## ARM workflow

Run from this project directory. Set WORKSPACE_RG, WORKSPACE_NAME and WORKSPACE_REGION to the approved existing target. Use a dedicated lab workspace first. Review existing watchlist aliases and workbook deployment label; redeploying an existing name can update it. Do not overwrite independently owned content.

```bash
az deployment group validate -g "$WORKSPACE_RG" --template-file templates/watchlists.json --parameters workspaceName="$WORKSPACE_NAME" enableSyntheticWatchlists=true
az deployment group what-if -g "$WORKSPACE_RG" --template-file templates/watchlists.json --parameters workspaceName="$WORKSPACE_NAME" enableSyntheticWatchlists=true
# After approval and confirming all aliases are unused:
az deployment group create -g "$WORKSPACE_RG" --template-file templates/watchlists.json --parameters workspaceName="$WORKSPACE_NAME" enableSyntheticWatchlists=true
```

The watchlist template defaults to disabled. Enabling it creates synthetic items only. Do not treat placeholder resources as real missing hosts. Allow import processing to finish and verify each alias. Disabling the flag in incremental mode does not delete previously created watchlists.

```bash
az deployment group validate -g "$WORKSPACE_RG" --template-file templates/workbooks.json --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION"
az deployment group what-if -g "$WORKSPACE_RG" --template-file templates/workbooks.json --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION"
# After change approval:
az deployment group create -g "$WORKSPACE_RG" --template-file templates/workbooks.json --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION"
```

The workbook template embeds the Notebook JSON and substitutes the exact workspace ARM ID in query resource references and fallback scope. It creates five shared workbook resources using stable GUIDs derived from workspace and deployment label. Review actual resource association and rendering in Defender. For repeat deployments use the same label only when the workbook is intentionally managed by this template.

## Manual import alternative

In the Defender portal, open the Sentinel Workbooks experience (current navigation may be Dashboards & reports > Workbooks). Create a workbook, open advanced editor and paste the corresponding JSON. Replace the fictional workspace ARM ID in every crossComponentResources/fallbackResourceIds entry with the approved workspace ID before saving. Save as a new shared workbook in the approved resource group. Do not import both methods unless duplication is intended.

Create watchlists under the current Sentinel configuration/data management Watchlist experience using the CSV files, exact aliases and search keys listed in watchlist-governance.md. Verify item import before running dependent panels.

## Verification and rollback

Run the query files section by section in the workspace, then open each workbook and compare displayed counts with Logs using the same time range. Investigate missing tables, unsupported plans, role restrictions and stale inventory. Confirm executive viewers see only authorized data; workbook visibility does not grant underlying query rights. Export approved existing content before any update. Remove only newly owned workbook/watchlist resources after approval, reviewing dependencies on aliases first. Never delete telemetry or suppress rules as part of dashboard rollback.
