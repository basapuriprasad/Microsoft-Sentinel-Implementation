# PAN-OS forwarding configuration

## Syslog server profile

1. In the authorized firewall or Panorama configuration scope, navigate to Device > Server Profiles > Syslog.
2. Create a dedicated SOC profile and add the approved private collector IP or FQDN.
3. For this protected lab network choose TCP and port 514. Select the appropriate Syslog framing supported by the collector. Reserve facility LOG_LOCAL4 (local4).
4. In Custom Log Format, configure the required log types using the official Palo Alto CEF Configuration Guide for the deployed PAN-OS version. Default PAN-OS comma-separated Syslog is not equivalent to CEF. Do not apply an invented universal field template across releases.
5. For production TLS, configure certificate trust, server identity and a compatible authenticated TLS listener, normally TCP 6514. The supplied scripts do not configure that listener.

## Forwarding profiles

- In Objects > Log Forwarding, create a profile with filters for required Traffic, Threat, URL Filtering and other supported log types. Select the dedicated Syslog server profile.
- Associate the log forwarding profile with approved security rules. Review session start/end logging: log at session end for expected completed traffic, and enable start logging only where justified. Preserve existing monitoring destinations.
- Under Device > Log Settings, configure required System and Configuration log forwarding separately. Other log types depend on PAN-OS features and policy.
- For Panorama-managed devices, review device group/template scope and whether the sender is the firewall or a Log Collector. Preserve actual firewall identity and confirm the observed source addresses.
- Validate the service route, routing and collector ACLs. Confirm the management or configured log interface can reach the private collector.
- Review configuration diff, commit through authorized change control, and verify successful commit on intended devices. Use the appropriate Panorama push workflow where applicable.

## Acceptance

Confirm source-side logs exist, source forwarding is active and the collector receives a syntactically valid CEF record. Check DeviceVendor, DeviceProduct, DeviceName, DeviceEventClassID, DeviceAction, source/destination fields and timestamps in CommonSecurityLog against the original event. Field names and classifications depend on the official format used. Avoid assuming that every traffic record contains a user, URL or threat signature.

Reference:
- https://docs.paloaltonetworks.com/ngfw/administration/monitoring/use-syslog-for-monitoring/configure-syslog-monitoring/configure-syslog-monitoring-pan-os
- https://docs.paloaltonetworks.com/ngfw/administration/monitoring/configure-log-forwarding/configure-log-forwarding-pan-os
- https://docs.paloaltonetworks.com/resources/cef
