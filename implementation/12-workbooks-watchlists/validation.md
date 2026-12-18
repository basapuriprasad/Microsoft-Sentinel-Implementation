# Validation and acceptance

The project includes authored workbook definitions, ARM templates, synthetic CSV fixtures and KQL. Static JSON parsing, panel/ARM consistency and CSV key checks are not proof of live rendering. No Azure deployment, watchlist import, workbook rendering or KQL execution has been performed.

| Check | Expected evidence |
|---|---|
| Workbook ARM | Validated deployment; five intended resources only |
| Workspace binding | All query contexts and source IDs point to approved workspace |
| Workbook panels | Twenty panels render and match independent KQL results |
| Watchlist ARM | Disabled by default; explicitly approved lab creation |
| Watchlist keys | Five aliases; expected unique nonempty keys and item counts |
| SOC KPI | Latest incident records deduplicated; compare authoritative incident inventory |
| Executive | Closure definition and data coverage explained |
| Ingestion | Positive heartbeat test and expected missing source identified |
| Identity | Known authorized sign-in and VIP match |
| Firewall | Known CEF record and Azure Firewall event, expected device coverage |
| Permissions | Authorized reader and contributor access; no unauthorized query visibility |
| Rollback | Remove only owned content after checking dependencies |

Record test timestamp, source alias, query window, expected and observed result, reviewer and sanitized evidence. Missing sources or query errors must be shown as limitations, not zero risk.
