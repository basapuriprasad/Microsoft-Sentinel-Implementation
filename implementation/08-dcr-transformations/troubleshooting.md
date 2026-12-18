# Troubleshooting

| Symptom | Check |
|---|---|
| Transformation fails validation | Supported single-row KQL, input column names and output schema/types |
| Direct endpoint missing | DCR kind Direct, supported API version, actual endpoint property; use DCE if required |
| HTTP 403 | Client identity, token audience, scoped Monitoring Metrics Publisher and propagation |
| No expected rows | Correct stream name, timestamp, DCR destination, API status and DCR error metrics |
| Routine marker survives | Exact parsed facility/process/severity/message; whitespace and overlapping DCRs |
| Other records unexpectedly disappear | Stop rollout, compare source with output, inspect filters and schema |
| Unexpected sensitive data | Inspect retained columns and source payload handling; remove secrets upstream |
| No cost decrease | Actual billed bytes, processing costs, table tier, commitment and other ingestion paths |
| Duplicate records | Overlapping associations, source replay or multiple clients |
| Workspace transform not applied | Table supports workspace transformation; incoming data may already use another DCR |

Use a controlled synthetic event and inspect the entire collection path. Check DCR resource metrics, diagnostic settings and DCRLogErrors where available. Do not log real source secrets in diagnostic evidence. Restore approved configuration and investigate missing security evidence before re-enabling production collection.
