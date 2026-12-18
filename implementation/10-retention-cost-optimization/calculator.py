"""Offline daily Analytics ingestion model; user supplies effective rates."""
import argparse
import csv
from decimal import Decimal, InvalidOperation


def number(value):
    try:
        v = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Invalid numeric input") from exc
    if not v.is_finite() or v < 0:
        raise ValueError("Expected finite nonnegative input")
    return v


def compare(daily_gb, payg_rate, commitment_gb, commitment_rate):
    days = [number(v) for v in daily_gb]
    if not days:
        raise ValueError("Provide complete daily observations")
    payg, tier, rate = map(number, (payg_rate, commitment_gb, commitment_rate))
    if tier == 0:
        raise ValueError("Commitment volume must be positive")
    baseline = sum(days) * payg
    committed = sum(max(v, tier) * rate for v in days)
    return {"days": len(days), "total_gb": sum(days), "payg": baseline,
            "commitment": committed, "difference": baseline - committed}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", help="CSV with date,chargeable_gb; one row per complete UTC day")
    p.add_argument("--payg", required=True)
    p.add_argument("--commitment-gb", required=True)
    p.add_argument("--commitment-rate", required=True, help="Effective rate per GB, not the daily tier price")
    a = p.parse_args()
    from datetime import date, timedelta
    with open(a.csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    dates = [date.fromisoformat(row["date"]) for row in rows]
    if dates != sorted(set(dates)) or any(b-a != timedelta(days=1) for a,b in zip(dates,dates[1:])):
        p.error("Use consecutive, unique, sorted daily dates")
    result = compare([row["chargeable_gb"] for row in rows], a.payg, a.commitment_gb, a.commitment_rate)
    for key, value in result.items():
        print(f"{key}: {value}")
    print("Ingestion only; excludes taxes, other meters, discounts not in input and retention.")


if __name__ == "__main__":
    main()
