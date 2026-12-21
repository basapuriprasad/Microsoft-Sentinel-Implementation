# Package validation

This is a reference delivery package. No live Azure or AWS deployment, UAT execution, production release, customer sign-off or operational handover is represented. All test and approval statuses remain open.

Static checks: requirements and UAT IDs are one-to-one; milestone dependencies are ordered; RACI activities have a single accountable role and at least one responsible role. The included offline Python register checker can be run with:

```bash
python scripts/check-registers.py
```

The checker is supplied for reproducibility; it does not verify actual evidence, permissions or readiness. Execute the UAT suite and earlier project acceptance procedures in an approved environment and record real results. Review source counts, actual licenses, current portal configuration, jurisdiction, retention and costs before using the package. Proposed example timings and thresholds require owner approval.
