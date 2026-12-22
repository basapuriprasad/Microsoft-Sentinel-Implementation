# Source and content handoffs

Selected handoff names are emitted to handoffs.json as pending. They do not deploy connectors automatically. Resolve each with the linked project and approved customer-specific values.

| Handoff | Existing implementation | Customer decision / evidence |
|---|---|---|
| entra_id, defender_xdr | [03](../03-azure-native-data-connectors/README.md) | Tenant roles, license, consent, solution and connector configuration |
| windows_ama, linux_ama | [04](../04-windows-linux-server-onboarding/README.md) | Source inventory, Arc/identity, AMA, OS-specific DCRs and event verification |
| palo_alto_cef | [05](../05-palo-alto-firewall-integration/README.md) | Approved collectors, source addresses, routing, PAN-OS CEF format, actual data |
| aws_cloudtrail | [06](../06-aws-cloudtrail-integration/README.md) | Account, trail ownership, S3/SQS, OIDC trust and connector setup |
| custom_api | [07](../07-custom-rest-api-log-ingestion/README.md) | Endpoint, consent/identity, schema, checkpoint, API limits |
| workbooks, watchlists | [12](../12-workbooks-watchlists/README.md) | Approved dashboard scope and private reference data |
| soar | [SOAR repository](https://github.com/basapuriprasad/Microsoft-Sentinel-SOAR-Automation) | Workflow identity, API connections, permissions, approval and disabled/dry-run defaults |

Install required Content Hub solutions and review actual connector availability. Avoid duplicate ingestion across sources and independent automation. Verify source-side activity and actual tables, then complete [health monitoring](../13-log-ingestion-health-monitoring/README.md), [troubleshooting](../14-troubleshooting-operational-runbooks/README.md) and [UAT/handover](../15-enterprise-implementation-handover/README.md). Record owners and approvals outside Git.
