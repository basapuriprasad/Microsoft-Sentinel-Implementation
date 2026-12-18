# Ingestion cost and data minimization

## Illustrative volume model

| Stage | GB/day | Explanation |
|---|---:|---|
| Input | 100 | Assumed billable-equivalent input for modelling |
| Approved routine rows removed | 20 | 20% of input bytes, not event count |
| Retained bytes before projection | 80 | After row filtering |
| Unneeded fields omitted | 16 | 20% of remaining bytes |
| Estimated output | 64 | 36% illustrative reduction |

At 30 days, output is 1,920 GB instead of 3,000 GB, a difference of 1,080 GB. These are assumptions, not measured volume or a savings guarantee. Actual billed size varies with schema, tier, eligibility, commitment level, processing and retention. Multiply the measured change by the applicable incremental rate, not by an invented universal price.

Microsoft documents that transformation processing can incur charges for certain table plans and filtering ratios. In Sentinel-enabled workspaces, transformation processing to Analytics tables is exempt under the documented pricing rule, regardless of filtering percentage. This does not remove ordinary ingestion, retention or other service charges. Verify the current regional pricing and table plan before deployment. Standard ingestion-time transforms occur after data arrives at Azure Monitor; they do not automatically reduce source network traffic.

## Measurement and guardrails

- Capture comparable source event/byte counts and output _BilledSize before and after a pilot. The supplied samples are not billing measurements.
- Check retained event types, critical fields, detection dependencies, alert coverage and processing errors.
- Use Azure Monitor metrics for DCR rows received/dropped, transformation duration and errors where supported. Compare cost reports over a representative interval.
- Review the effect of reduced volume against an existing commitment tier; lower usage may not lower the current bill.
- Exclude only approved benign operational noise. Retain security-critical telemetry and unknown outcomes. Prefer source-side secret removal before transmission.
- Document the owner, rationale, exact filter, retention/replay plan, approval and rollback criteria.

References:
- https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-transformations
- https://azure.microsoft.com/en-us/pricing/details/microsoft-sentinel/
