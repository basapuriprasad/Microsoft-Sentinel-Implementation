# Customer watchlist inventory

Select the required aliases in monitoring.json and map each to an approved private CSV file. The five Project 12 sample CSVs are reusable schemas only. Copy and replace their example rows privately; this runner does not import any sample automatically.

| Alias | Exact CSV header | Search key |
|---|---|---|
| vip-users | UserPrincipalName,BusinessRole,Owner | UserPrincipalName |
| critical-assets | AssetName,Criticality,Owner | AssetName |
| expected-ama | ResourceId,HostLabel | ResourceId |
| firewall-inventory | DeviceName,Site,Owner | DeviceName |
| monitored-ips | IPAddress,Reason,Owner | IPAddress |
| health-expected-sources | SourceKey,SourceType,Enabled,MaxSilenceMinutes,Owner | SourceKey |

For the first five schemas see [Project 12 sample CSVs](../../12-workbooks-watchlists/watchlists/). The deployment alias deliberately drops the lab- prefix. Review any standalone Project 12 KQL or existing rules that still use the lab aliases; the automation only rewrites the known workbook references. The critical-assets list is available for separately reviewed enrichment queries, not consumed by a health rule in this stage.

The CSV parser requires the exact header order, nonempty trimmed cells, unique case-insensitive search keys, and a local template size limit of 500,000 UTF-8 bytes. This is a conservative application limit, not the Azure service limit. It checks health inventory structure, not whether a source exists or is authorized. For other CSVs independently validate IP addresses, UPNs, asset IDs and owner data. Never use spreadsheet formulas in inventories or export untrusted values to spreadsheets without handling formula injection.

For health-expected-sources:
- AMA: actual machine ARM ID, 10–1440 minutes.
- CEF: actual observed DeviceName, 15–1440 minutes.
- AWS: actual 12-digit RecipientAccountId, 60–1440 minutes.

Enabled must be true or false in lowercase. Set true only after source ownership and expected continuous reporting are verified. Account for quiet periods and maintenance. Use the supplied disabled sample as a schema reference, not as operational inventory. Health rules compare expected sources with observed records; no heartbeat or event does not alone prove the connector is broken.

Review provisioning state and actual watchlist contents after upload. Bulk creation can be asynchronous. The runner does not poll until all rows are visible, and it does not synchronize or overwrite an existing alias. Use a separately approved lifecycle process for updates, maintenance and removal. Protect VIP, asset and source inventories as sensitive operational data.
