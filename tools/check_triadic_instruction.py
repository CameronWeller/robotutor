"""Check the authored decision sequences against the v1 teaching doctrine."""
import json
import sys
from pathlib import Path

SCENARIOS = Path(__file__).resolve().parents[1] / "docs/foundation/triadic-instruction-scenarios.json"
RISKS = {"return_due", "deadline_risk", "prerequisite_risk"}


def decide(step, previous_credit):
    alignment = step["alignment"]
    evidence = step["evidence"]
    choice = step["choice"]
    if alignment not in RISKS | {"within", "conflict"}:
        raise ValueError(f"Unknown alignment: {alignment}")
    if evidence not in {"unchanged", "insufficient", "independent", "invalidated"}:
        raise ValueError(f"Unknown evidence: {evidence}")
    if choice not in {"explore", "return", "pause", "request_judgment", "claim"}:
        raise ValueError(f"Unknown learner decision: {choice}")

    credit = previous_credit
    if evidence == "independent":
        credit = "demonstrated"
    elif evidence == "invalidated":
        credit = "open"

    if choice == "pause":
        return ["silent", "suspend", credit]
    if alignment == "conflict":
        return ["Umbridge", "refer_disputed_requirement", credit]
    if alignment in RISKS:
        move = "record_open_obligation" if choice == "explore" else "offer_return"
        return ["Umbridge", move, credit]
    if choice in {"claim", "request_judgment"}:
        move = "acknowledge_demonstration" if credit == "demonstrated" else "offer_independent_test"
        return ["Umbridge", move, credit]
    return ["Digit", "continue_inquiry" if choice == "explore" else "resume_objective", credit]


def main(path):
    cases = json.loads(path.read_text())
    count = 0
    if not cases:
        raise ValueError("No decision scenarios")
    for case in cases:
        if not case["steps"] or not all(case["commitment"].get(key) for key in
                ("objective", "issuer", "revision_authority", "criterion")):
            raise ValueError(f"Incomplete scenario: {case['name']}")
        credit = "open"
        for step in case["steps"]:
            result = decide(step, credit)
            if result != step["expected"]:
                raise SystemExit(f"{case['name']} / {step['observation']}: expected {step['expected']}, got {result}")
            credit = result[2]
            count += 1
    print(f"{len(cases)} scenarios, {count} decisions passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) == 2 else SCENARIOS)
