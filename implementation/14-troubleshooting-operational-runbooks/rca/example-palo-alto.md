# Worked example: two of four Palo Alto sources silent

**Fictional scenario for training, not a customer incident or measured test.**

## Summary

Four continuously active firewalls forward CEF to a dedicated Linux collector. An approved network change introduces new translated source addresses for FW03 and FW04. FW01 and FW02 continue reporting. Proposed severity P2 because two expected sources lose visibility.

| UTC (illustrative) | Observation |
|---|---|
| 09:00 | Network change applied |
| 09:30 | Expected-source monitoring flags FW03/FW04 |
| 09:40 | Source owner confirms local logs and configured forwarding |
| 09:50 | Collector listener and AMA healthy; other firewalls continue reporting |
| 10:00 | Network owner correlates deny counters with new translated source IPs |
| 10:15 | Approved narrowly scoped ACL correction |
| 10:25 | Known events from both sources appear in CommonSecurityLog |

## Example causal analysis

The hypothetical direct cause is an outdated collector-side source ACL after the network translation change. Healthy peer delivery and source-side evidence distinguish this from a general AMA/DCR outage. The confirming evidence would be actual denied flows and restored delivery after the specific approved correction. A contributing factor is the absence of a SIEM telemetry validation step in the network change checklist.

## Example corrective actions

| Action | Owner | Acceptance |
|---|---|---|
| Update approved source-specific ACL | Network owner | Only authorized translated senders can reach configured listener |
| Test each source | SIEM engineer | Known events and sustained freshness for all four |
| Add source inventory checks to network changes | Change manager | Reviewed checklist and pilot |
| Assess missed records | Firewall owner | Source retention and replay feasibility documented |

The illustrative gap is not a measured count of lost events. Do not claim buffered delivery without validating actual source/collector behavior.
