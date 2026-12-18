# Acceptance and validation

Reference design, templates, synthetic daily data and calculator authored. JSON parsing and offline consistency checks are not live ARM validation. The Python tests are supplied for reproducibility; live Azure deployment, actual billing measurement, KQL execution and tier changes have not been performed.

Run from this project directory:
```bash
python -m unittest -v
python calculator.py samples/daily-volume.csv --payg 2.5 --commitment-gb 100 --commitment-rate 2
```

Expected sample results: 30 days, 3000 GB, PAYG 7500 CU, commitment 7800 CU, difference -300 CU.

| Scenario | Required evidence |
|---|---|
| Table inventory | Current actual plans and retention captured |
| ARM validation | New lab tables only; reviewed what-if |
| Table eligibility | Supported plan and feature dependencies confirmed |
| Retention approval | Evidence obligations and deletion risk reviewed |
| Cost calculation | Actual daily Analytics volume and current rate source verified |
| Commitment | Daily floor, overage and downgrade restrictions reviewed |
| Data lake | Actual supported tier, mirror behavior, query and storage meters confirmed |
| Detection continuity | Approved test rules and queries still operate |
| Audit and search | Approved historical evidence retrievable |
| Cost reconciliation | Cost Management actuals vs forecast, including other meters |
| Recovery | Restore approved settings where supported; document irrecoverable discards |

Record baseline window, rate source/date/currency, owner, change ID, expected and observed results, reviewer and sanitized evidence. Do not publish customer invoices, internal log data or resource IDs.
