# UAT execution and acceptance

QA owns the test register; the source and SOC owners execute or witness scoped tests. Run positive and negative cases in an approved pilot; use non-destructive tests and synthetic data where feasible. For full-wave coverage, reconcile every approved inventory entry against source-specific evidence, not a sample count alone. Obtain explicit acceptance for any unavailable source and document residual risk.

Record UTC test time, actual scope, approved change, expected and observed result, evidence reference and reviewer. Set status Pass, Fail, Blocked or Not Applicable only after review. Not Applicable requires justification and owner approval. Not Run does not count as a pass. Store logs and screenshots in a restricted evidence system.

Proposed release criterion: all mandatory applicable tests Pass, no unresolved critical/high defects or unaccepted evidence loss; remaining lower-risk defects require owner, deadline, workaround and documented risk acceptance. Sponsor and change authority may tighten this policy. A waiver cannot replace statutory or contractual obligations.

The 20 tests trace to the requirements register. Use the earlier projects' detailed validation guides for individual technical scenarios. Run the offline register check in scripts/check-registers.py to verify identifiers and mapping; it does not assess actual deployment readiness.
