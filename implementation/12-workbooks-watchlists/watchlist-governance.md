# Watchlist governance and enrichment

| Alias | Search key | Use |
|---|---|---|
| lab-vip-users | UserPrincipalName | Synthetic VIP identities for enrichment only |
| lab-critical-assets | AssetName | Synthetic critical asset names |
| lab-expected-ama | ResourceId | Synthetic expected machine resource IDs |
| lab-firewall-inventory | DeviceName | Synthetic expected Palo Alto CEF names |
| lab-monitored-ips | IPAddress | Documentation-only IPs for matching tests; not threat intelligence |

Watchlists are small reference datasets, not a replacement for inventory databases, telemetry or threat intelligence platforms. Use _GetWatchlist('alias') and the SearchKey column in KQL. Normalize case for case-insensitive identity/resource matching; use exact normalized IP values for IP matching. Do not use this example to match CIDR ranges.

## Lifecycle

1. Obtain data owner approval, classify sensitivity and define a unique nonempty search key.
2. Review UTF-8 CSV headers, duplicates, stale entries and allowed values. Maintain an authoritative source and approved refresh cadence.
3. Create the watchlist with the documented alias and key. Confirm import completion and actual item count before use.
4. Test positive and negative matches, expected inventory gaps and ambiguous duplicates. The included queries collapse duplicate keys to prevent join fan-out, but conflicting metadata must be corrected upstream.
5. Review regularly and remove obsolete items through approved change control. Preserve reference history externally if required for reproducible historical investigations.

Do not store secrets, tokens or actual customer identities in Git. The sample monitored IPs are documentation-only addresses; no automatic allow/block actions are associated with them. Do not use a watchlist as a blanket trusted-user or trusted-IP exclusion. Watchlist timestamp refresh behavior is not a substitute for business validity dates.

Reference: https://learn.microsoft.com/en-us/azure/sentinel/watchlists
