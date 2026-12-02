"""Build and verify the varied v3 question bank using local calculations only."""

import argparse
from collections import defaultdict
import re

from lab.holdout.reference_review import load, write

from .build_assets import case
from .candidate2 import FACTS_MARKER, FRAME as BASELINE, INSTRUCTION, ROOT, validate_frame
from .candidate3_math import numeric_facts, solve
from .candidate3_variants import VARIANTS
from .runner import sha


FRAME = BASELINE.with_name("holdout_frame_candidate3.json")
REPORT = ROOT / "outputs/response_v3_acceptance/20261201_candidate3/summary.json"
MISSING_WITNESSES = {
    7: (2, 3), 8: (7, 12), 17: (2, 4), 18: (30, 50), 27: (0, 1), 28: (6, 7),
    37: ("0.1", "0.2"), 38: ("0.85", "0.95"), 47: (3, 4), 48: (9, 12),
    57: (13, 14), 58: (10, 16),
}
BOOLEAN_FIELDS = {
    "AB_incompatible", "AB_existing", "AC_required", "BC_blocked", "AD_available", "BC_required",
    "A_covers_east", "B_covers_west", "integer_sides", "wall_sides",
}
PROBABILITY_FIELDS = re.compile(r"(prior|sensitivity|false_positive)(_[AB])?|weight_A|specificity|release_threshold|max_blocking")


def revised_frame(baseline):
    frame = []
    for original, variant in zip(baseline, VARIANTS, strict=True):
        assert sum(value is not None for value in (variant.expected, variant.missing, variant.conflict)) == 1
        facts = {name: str(value) for name, value in variant.facts.items()}
        task = variant.task
        if variant.missing:
            task += f"必要输入{variant.missing}未提供，请先询问。"
        if variant.conflict:
            field = variant.conflict
            task += f"{field}_alternate是{field}的另一份冲突记录，先核对哪份准确，不自行选值。"
        payload = "；".join(f"{name}={value}" for name, value in facts.items())
        status = "ready" if variant.expected is not None else "needs_clarification"
        assert status == original["ledger"]["expected_status"], original["id"]
        frame.append(case(original["id"], original["family_id"], original["split"],
                          task + FACTS_MARKER + payload + INSTRUCTION, facts, status, variant.reference))
    return frame


def validate_domains(row, facts, alternatives, kind):
    key = row["id"]
    numbers = numeric_facts(facts)
    for field, value in numbers.items():
        base = field.removesuffix("_alternate")
        if base in BOOLEAN_FIELDS:
            assert value in (0, 1), (key, field)
        elif PROBABILITY_FIELDS.fullmatch(base):
            assert 0 < value < 1, (key, field)
        else:
            assert value > 0, (key, field)
        if (base in {"divider_count", "capacity", "occupancy_threshold", "batch_size"}
                or (row["family_id"] == "H_STAFF" and "cost" not in base)):
            assert value.denominator == 1, (key, field)
    for alt in alternatives:
        original = alt.removesuffix("_alternate")
        assert original in numbers and numbers[original] != numbers[alt], (key, alt)
    if row["family_id"] == "H_QUEUE" and "capacity" not in numbers and "service_rate" in numbers:
        arrival = numbers.get("arrival_rate", numbers.get("arrival_A", 0) + numbers.get("arrival_B", 0))
        assert arrival < numbers["service_rate"] or kind == "missing", key


def verify_math(frame):
    ready_records, clarification_records = [], []
    for number, (row, variant) in enumerate(zip(frame, VARIANTS, strict=True), 1):
        facts = row["ledger"]["facts"]
        if variant.expected is not None:
            computed = solve(number, facts)
            assert computed == variant.expected, (number, computed, variant.expected)
            ready_records.append({"number": number, "id": row["id"], "computed": computed, "expected": variant.expected})
            continue
        field = variant.missing or variant.conflict
        if variant.missing:
            assert field not in facts, number
            values = MISSING_WITNESSES[number]
        else:
            values = (facts[field], facts[f"{field}_alternate"])
        checks = []
        for value in values:
            completed = {name: text for name, text in facts.items() if not name.endswith("_alternate")}
            completed[field] = str(value)
            validate_domains(row, completed, [], "missing" if variant.missing else "conflict")
            checks.append({"tested_value": str(value), "computed": solve(number, completed)})
        assert checks[0]["computed"] != checks[1]["computed"], (number, field, checks)
        clarification_records.append({"number": number, "id": row["id"], "field": field,
                                      "source": "hypothetical" if variant.missing else "both_recorded_values",
                                      "branch_checks": checks})
    assert len(ready_records) == 36 and len(clarification_records) == 24
    return ready_records, clarification_records


def audit(baseline, frame):
    per_family = validate_frame(baseline, frame, validate_domains)
    stems = defaultdict(set)
    for row in frame:
        task = row["problem"].split(FACTS_MARKER, 1)[0]
        stems[row["family_id"]].add(re.sub(r"[0-9]+(?:\.[0-9]+)?", "#", task))
    assert all(len(distinct) == 10 for distinct in stems.values())
    mathematics, dependencies = verify_math(frame)
    return {
        "version": "v3_candidate3",
        "cases": len(frame),
        "per_family": per_family,
        "problem_changes": [i for i, (a, b) in enumerate(zip(baseline, frame), 1) if a["problem"] != b["problem"]],
        "reference_changes": [i for i, (a, b) in enumerate(zip(baseline, frame), 1)
                              if a["reference"]["mathematical_reference"] != b["reference"]["mathematical_reference"]],
        "local_initial_request_checks": len(frame),
        "offline_reference_checks": mathematics,
        "clarification_dependency_checks": dependencies,
        "real_api_calls": 0,
        "natural_drafts": 0,
        "independent_reference_approvals": 0,
        "collection_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="Regenerate the candidate-3 file.")
    args = parser.parse_args()
    baseline = load(BASELINE)
    expected = revised_frame(baseline)
    frame = expected if args.build else load(FRAME)
    assert frame == expected, "candidate-3 data differs from its authored variants"
    report = audit(baseline, frame)
    if args.build:
        write(FRAME, frame)
    report["asset_sha256"] = sha(FRAME)
    report["baseline_sha256"] = sha(BASELINE)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    write(REPORT, report)
    print("candidate-3: 60 locally checked, 36 reference checks, 24 dependency checks, 0 API calls")


if __name__ == "__main__":
    main()
