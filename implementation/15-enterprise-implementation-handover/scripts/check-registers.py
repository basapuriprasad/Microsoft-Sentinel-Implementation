"""Validate offline requirement/UAT mapping and milestone dependency identifiers."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError(f"Malformed CSV: {name}")
    return rows


def index(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        if not key or key in result:
            raise ValueError(f"Blank or duplicate {field}: {key}")
        result[key] = row
    return result


def main():
    requirements = index(read_csv("requirements-traceability.csv"), "requirement_id")
    tests = index(read_csv("uat/test-cases.csv"), "test_id")
    for key, req in requirements.items():
        test = tests.get(req["uat_id"])
        if not test or test["requirement_id"] != key:
            raise ValueError(f"Invalid requirement mapping: {key}")
    for key, test in tests.items():
        req = requirements.get(test["requirement_id"])
        if not req or req["uat_id"] != key:
            raise ValueError(f"Orphan or mismatched test: {key}")
        if test["status"] == "Pass" and not (test["actual_result"].strip() and test["evidence_reference"].strip()):
            raise ValueError(f"Pass without recorded evidence: {key}")
    milestones = index(read_csv("implementation-plan.csv"), "milestone")
    visited = set()
    for key, row in milestones.items():
        deps = set(row["dependencies"].split()) - {"None"}
        if not deps <= visited:
            raise ValueError(f"Unknown, cyclic or out-of-order dependency: {key}")
        visited.add(key)
    for row in read_csv("raci.csv"):
        roles = [v for k, v in row.items() if k != "activity"]
        if sum("A" in v.split("/") for v in roles) != 1 or not any("R" in v.split("/") for v in roles):
            raise ValueError(f"Invalid RACI: {row['activity']}")
    print(f"Traceability: {len(requirements)} requirements, {len(tests)} tests; {len(milestones)} ordered milestones.")
    print("Register structure only; not deployment approval or UAT execution.")


if __name__ == "__main__":
    main()
