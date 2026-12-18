# Validation and acceptance

The supplied test cases specify expected results, not recorded Azure execution. JSON parsing and consistency checks are separate from Azure ARM validation or KQL execution.

| Scenario | Expected result |
|---|---|
| Informational successful healthcheck | LAB-T001 excluded |
| Failed healthcheck | LAB-T002 retained |
| Successful login | LAB-T003 retained |
| Failed login | LAB-T004 retained |
| Unknown/empty severity and result | LAB-T005 retained |
| Schema normalization | Lowercase event type, severity and result; UTC source timestamp preserved |
| Sensitive input columns | RawPayload and AuthorizationHeader absent in destination schema |
| Exact Syslog marker | Only local5 info success marker excluded |
| Warning / failure marker | Retained |
| DCR association | Approved Linux pilot only; existing associations preserved |
| Access | Authorized identity succeeds; unapproved principal denied |
| Data quality | Expected output, actual source and KQL counts reconciled |
| Cost | Measured billable output and current rates reviewed |
| Rollback | Owned association removed or approved prior rule restored |

Run the test harness independently in a test workspace and use the transformation editor for the exact deployed expressions. Record template version, change ID, test timestamp, observed output, evidence and reviewer. No real secrets, production audit logs or customer identifiers should be included.
