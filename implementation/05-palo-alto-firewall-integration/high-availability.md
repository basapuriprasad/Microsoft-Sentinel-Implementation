# Forwarder resilience and capacity

## Reference design

Use two independently managed Linux collectors, in separate availability zones or failure domains where practical. Each has AMA, the approved CEF DCR association and a restricted listener. Split four source firewalls between collectors for normal operation. Keep alternate routes documented and approved.

```mermaid
flowchart LR
 A[FW01 / FW02] -->|Normal| C[Collector A]
 B[FW03 / FW04] -->|Normal| D[Collector B]
 A -. Approved failover .-> D
 B -. Approved failover .-> C
 C --> W[Sentinel workspace]
 D --> W
```

The base design uses controlled source rerouting on collector failure. It does not claim automatic PAN-OS failover. If the deployed version or a supported load-balancing architecture supplies automatic failover, verify behavior, TCP connection recovery, source identity and destination health before adopting it. Multiple configured Syslog servers may receive the same events; verify rather than assuming standby behavior.

## Capacity example

Four firewalls × illustrative 500 events/second each = 2,000 EPS. At an illustrative 600 bytes/event this is 103.68 decimal GB/day of raw payload, excluding transport overhead. This is not Azure billable volume. With 25% headroom and one collector failed, size each remaining collector for a proposed 2,500 EPS sustained workload and measure burst tolerance. Measure actual average size, CPU, memory, agent throughput, disk, network and ingestion delay.

A hypothetical 10-minute buffer at 2,500 EPS × 600 bytes requires 900 MB raw payload, excluding overhead. This calculation is not an assertion that PAN-OS or AMA guarantees such buffering. Validate supported buffering and recovery at each hop. Do not add unbounded disk queues or duplicate AMA forwarding actions. Review vendor configuration, storage limits and disk alarms.

## Failover acceptance

1. Record known normal traffic counts, both collector heartbeats and source identities.
2. During an approved test window, interrupt one collector without affecting unrelated monitoring.
3. Switch only designated sources to the alternate path or observe the supported failover mechanism.
4. Measure outage duration, gaps, duplicates, backlog and recovery. Verify surviving collector load.
5. Restore the approved source routing and check for unintended dual forwarding.
6. Record actual recovery point and time; document limitations.

Use source-generated event identifiers or sequence numbers when present and confirmed stable. Deduplicate only with a validated composite identity. Similar timestamps and IPs alone do not prove duplicate delivery. Do not promise zero loss; TCP delivery, application buffering and Azure ingestion are separate layers.
