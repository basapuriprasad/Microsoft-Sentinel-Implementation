# Deployment and prerequisites

## Foundation

Use supported dedicated Linux VMs, preferably on separate failure domains. Confirm AMA-supported OS, rsyslog compatibility, CPU, memory, disk sizing, Azure service connectivity and a Sentinel-enabled workspace. Non-Azure collectors require Azure Arc and Connected status. Native Azure VMs use their managed identity. Review Defender portal workspace onboarding.

| Operation | Access |
|---|---|
| Content Hub solution / connector | Approved Sentinel Contributor and solution deployment permissions |
| DCR and DCRA deployment | Monitoring Contributor or narrower approved permissions, DCR read and association write at machine scope |
| Azure VM AMA extension | Scoped VM extension write and VM read |
| Arc machine AMA | Scoped Arc resource/extension permissions |
| Forwarder configuration | Authorized Linux administrator |
| PAN-OS profile and commit | Authorized firewall administrator with approved change |
| Workspace validation | Approved Log Analytics query access |

## Deployment order

1. Prepare private collector addresses, source route and approved network/host firewall rules. Permit only approved PAN-OS sender addresses to TCP 514. Deny external access to 28330 and unnecessary UDP. Confirm host firewall rules before opening the listener.
2. Deploy Linux AMA using the supported connector workflow or the appropriate extension for Azure VM/Arc. Review existing agents and DCR associations. For non-Azure collectors, use the official Arc onboarding script first.
3. Install the CEF via AMA solution and deploy the dedicated DCR using the connector or this ARM template, not both for the same scope.

```bash
az deployment group validate -g "$DCR_RG" --template-file cef-dcr.json \
  --parameters location="$WORKSPACE_REGION" workspaceResourceId="$WORKSPACE_ID" dcrName="$CEF_DCR_NAME"
az deployment group what-if -g "$DCR_RG" --template-file cef-dcr.json \
  --parameters location="$WORKSPACE_REGION" workspaceResourceId="$WORKSPACE_ID" dcrName="$CEF_DCR_NAME"
# After change approval and confirmation of a new, unused DCR name:
az deployment group create -g "$DCR_RG" --template-file cef-dcr.json \
  --parameters location="$WORKSPACE_REGION" workspaceResourceId="$WORKSPACE_ID" dcrName="$CEF_DCR_NAME"
```

4. Inspect current associations on each forwarder. After confirming no overlapping local4 collection and correct DCR destination, create a new association with a unique name in an exclusive approved change window.

```bash
az monitor data-collection rule association list-by-resource --resource "$FORWARDER_ID" -o json
# Only after review:
az monitor data-collection rule association create --name "$ASSOCIATION_NAME" \
  --rule-id "$CEF_DCR_ID" --resource "$FORWARDER_ID"
```

5. On each collector use Microsoft's installation command from the connector page. The included prepare-forwarder.sh checks prerequisites and syntax, and can run a locally reviewed, hash-pinned copy of Microsoft's official Forwarder_AMA_installer.py only after explicit approval. The installer may modify listener/firewall settings; inspect them before and after. It is not a substitute for installing AMA or configuring the DCR.
6. Configure PAN-OS using the separate guide. Pilot one firewall, generate normal approved traffic, verify parsing and only then expand.
7. Use send-cef-test.sh for a single harmless synthetic marker. It defaults to inspection and requires explicit send approval. Use the test from an authorized source on the approved collector network.
8. Verify the expected CommonSecurityLog fields, log classes, source identity, ingestion delays and volume. Perform an approved failover test before accepting the design.

## Rollback

Preserve existing configuration ownership. If the pilot fails, revert only the new PAN-OS forwarding profile references through approved change control, remove only the new DCR association and restore affected forwarder settings from the approved pre-change backup. Do not uninstall shared AMA or delete historical records. Review firewall ACLs and listener ownership. Microsoft installer changes are not automatically rolled back by the wrapper.

References:
- https://learn.microsoft.com/en-us/azure/sentinel/connect-cef-syslog-ama
- https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-manage
- https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-associations
