"""Conservative decision aid for synthetic observations; never calls cloud APIs."""
import argparse
import json

STAGES = ("source", "transport", "processing", "destination", "consumer")
NEXT = {
    "source": "Confirm native event generation with source owner.",
    "transport": "Inspect source delivery, route, collector or queue.",
    "processing": "Inspect agent, connector, DCR schema and authorization.",
    "destination": "Verify workspace, table, timestamps and query access.",
    "consumer": "Inspect analytics, automation and portal permissions.",
}


def triage(observations):
    if not isinstance(observations, dict) or set(observations) != set(STAGES):
        raise ValueError("Provide exactly the five stage observations")
    if any(v not in ("pass", "fail", "unknown") for v in observations.values()):
        raise ValueError("Use pass, fail or unknown")
    for stage in STAGES:
        if observations[stage] != "pass":
            return {"stage": stage, "state": observations[stage], "next": NEXT[stage]}
    return {"stage": "none", "state": "observed-pass",
            "next": "Reconcile event coverage and sustained recovery; do not infer zero loss."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture")
    args = parser.parse_args()
    with open(args.fixture, encoding="utf-8") as f:
        print(json.dumps(triage(json.load(f)), indent=2))
