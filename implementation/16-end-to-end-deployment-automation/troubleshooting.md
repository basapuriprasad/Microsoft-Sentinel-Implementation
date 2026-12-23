# Deployment troubleshooting

## Subscription diagnostic setting limit

During Terraform apply, the diagnostic-setting resource returned HTTP 409 Conflict. The observed service error, with identifiers omitted, was:

```text
The limit of 5 diagnostic settings was reached. To create new setting [redacted], delete an existing one.
```

The portal screenshots confirm that the workspace and SecurityInsights solution were present after the failed apply. Existing diagnostic settings were not to be deleted without authorization. The proposed recovery configuration disables the optional Activity export while retaining the same remote state and preserving existing infrastructure; the final recovery result has not been independently verified.

## Entra diagnostic settings permission

The tenant-level diagnostic-settings read returned HTTP 403 AuthorizationFailed for `Microsoft.AADIAM/diagnosticSettings/read`. Entra integration was skipped rather than bypassing the authorization boundary.

## Follow-up

Review existing diagnostic destinations and the Terraform state before retrying. Use approved synthetic telemetry for further isolated detection testing. Do not represent the observed partial deployment as a successful full implementation.
