"""核对已锁定的盲审评分，再按题目比较三种改错方法。"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from .controlled_review import locked_write, outcome
from .controlled_run import load_frozen
from .experiment import ARMS
from .review import DIMENSIONS, digest
from .runner import sha


DISPOSITIONS = ("pass", "fail", "review", "generation_failure")
B, C = "conditions", "diagnostic"


def count_outcomes(rows):
    counts = Counter(rows)
    return {key: counts[key] for key in DISPOSITIONS}


def load_mapping(directory, jobs, packet_hash):
    review = directory / "blind_review"
    original = review / "private_mapping.json"
    if original.exists():
        return json.loads(original.read_text())

    # 公开版不带私有对照表。用逐题记录还原编号和分组，再核对原校验值。
    # 评分只从已锁定的盲审文件读取。
    rows = json.loads((directory / "analysis.json").read_text())["by_case"]
    mapping = {}
    for number, job in enumerate(jobs, start=1):
        key, arm = job["id"], job["arm"]
        row = rows[key]["outcomes"][arm]
        if "blind_id" in row:
            mapping[row["blind_id"]] = {"id": key, "arm": arm, "call_number": number}
    data = {"packet_sha256": packet_hash, "mapping": mapping}
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if hashlib.sha256(payload.encode()).hexdigest() != (review / "mapping.sha256").read_text().strip():
        raise ValueError("published answer assignments differ from the original")
    return data


def bind_to_requests(directory):
    cases, jobs = load_frozen(directory)
    review = directory / "blind_review"
    score_file = review / "final_blinded_scores.json"
    lock = json.loads((review / "final_score_lock.json").read_text())
    if sha(score_file) != lock["final_blinded_scores_sha256"]:
        raise ValueError("final blind scores changed after the lock")
    scores = json.loads(score_file.read_text())
    packet = json.loads((review / "packet.json").read_text())
    if (
        scores["formal_packet_sha256"] != packet.pop("packet_sha256")
        or digest(packet) != scores["formal_packet_sha256"]
    ):
        raise ValueError("the blinded review packet does not match the locked scores")
    scores = scores["scores_by_blind_id"]
    items = {item["blind_id"]: item for item in packet["items"]}
    if set(items) != set(scores) or len(items) != len(packet["items"]):
        raise ValueError("the locked ratings do not cover the blinded packet")
    if any(
        set(score["dimensions"]) != set(DIMENSIONS) or score["outcome"] != outcome(score["dimensions"])
        for score in scores.values()
    ):
        raise ValueError("inconsistent locked scores")

    # 先核对匿名评分，再把每份回答对应到原请求。
    private = load_mapping(directory, jobs, digest(packet))
    mapping = private["mapping"]
    if private["packet_sha256"] != digest(packet) or set(mapping) != set(items):
        raise ValueError("private mapping does not match the blinded packet")
    by_call = {row["call_number"]: (blind_id, row) for blind_id, row in mapping.items()}
    if len(by_call) != len(mapping) or any(not 1 <= number <= len(jobs) for number in by_call):
        raise ValueError("duplicate or unexpected mappings to model calls")

    results = {key: {} for key in cases}
    for number, job in enumerate(jobs, start=1):
        record = json.loads((directory / "calls" / f"{number:03d}" / "record.json").read_text())
        key, arm = job["id"], job["arm"]
        if (record["id"], record["arm"]) != (key, arm) or arm in results[key]:
            raise ValueError("duplicate or incorrectly bound recorded answer")
        if record["answer"] is None:
            if number in by_call:
                raise ValueError("failed call has a blind review mapping")
            results[key][arm] = {"outcome": "generation_failure", "error": record["error"]}
            continue
        blind_id, mapped = by_call[number]
        item = items[blind_id]
        if (
            (mapped["id"], mapped["arm"]) != (key, arm)
            or item["answer"] != record["answer"]
            or item["problem"] != cases[key]["problem"]
            or item["reference"] != cases[key]["reference"]
        ):
            raise ValueError("mapped output, question, or reference differs from the frozen material")
        results[key][arm] = {"outcome": scores[blind_id]["outcome"], "blind_id": blind_id}
    if any(set(row) != set(ARMS) for row in results.values()):
        raise ValueError("missing arm in request schedule")
    return cases, results


def paired_outcomes(keys, results):
    table = {b: dict.fromkeys(DISPOSITIONS, 0) for b in DISPOSITIONS}
    by_case = {}
    for key in keys:
        b, c = (results[key][arm]["outcome"] for arm in (B, C))
        table[b][c] += 1
        by_case[key] = {B: b, C: c}
    b_counts = count_outcomes(row[B] for row in by_case.values())
    c_counts = count_outcomes(row[C] for row in by_case.values())
    # 差值按 C 减 B 算。下限把 B 组待复核的都算对，上限则把 C 组的都算对。
    observed = c_counts["pass"] - b_counts["pass"]
    return {
        "b_rows_c_columns": table,
        "by_case": by_case,
        "both_parseable": sum("generation_failure" not in row.values() for row in by_case.values()),
        "both_resolved": sum(set(row.values()) <= {"pass", "fail"} for row in by_case.values()),
        "c_pass_b_fail": table["fail"]["pass"],
        "b_pass_c_fail": table["pass"]["fail"],
        "confirmed_pass_difference_c_minus_b": observed,
        "pass_difference_range_from_unresolved": [
            observed - b_counts["review"],
            observed + c_counts["review"],
        ],
    }


def aggregate(directory):
    cases, results = bind_to_requests(directory)
    incorrect = [key for key, item in cases.items() if item["starting_result"] == "fail"]
    correct = [key for key, item in cases.items() if item["starting_result"] == "pass"]
    # 错稿看改对了几份，正确稿看改坏了几份，分别计算。
    groups = {}
    for arm in ARMS:
        initial_wrong = count_outcomes(results[key][arm]["outcome"] for key in incorrect)
        initial_correct = count_outcomes(results[key][arm]["outcome"] for key in correct)
        groups[arm] = {
            "starting_wrong": initial_wrong,
            "starting_correct": initial_correct,
            "repair_count_range_from_unresolved": [
                initial_wrong["pass"],
                initial_wrong["pass"] + initial_wrong["review"],
            ],
            "damage_count_range_from_unresolved": [
                initial_correct["fail"],
                initial_correct["fail"] + initial_correct["review"],
            ],
            "starting_error_types": {
                kind: count_outcomes(
                    results[key][arm]["outcome"] for key in incorrect if cases[key]["error_type"] == kind
                )
                for kind in ("status", "fact", "mathematics")
            },
        }
    return {
        "questions": len(cases),
        "starting_errors": len(incorrect),
        "starting_correct": len(correct),
        "groups": groups,
        "paired_starting_wrong": paired_outcomes(incorrect, results),
        "paired_starting_correct": paired_outcomes(correct, results),
        "by_case": {
            key: {
                "family": cases[key]["family"],
                "starting_result": cases[key]["starting_result"],
                "error_type": cases[key]["error_type"],
                "outcomes": results[key],
            }
            for key in cases
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    analysis = aggregate(args.directory)
    locked_write(args.directory / "analysis.json", analysis)
    print(
        json.dumps(
            {key: value for key, value in analysis.items() if key != "by_case"}, ensure_ascii=False, indent=2
        )
    )


if __name__ == "__main__":
    main()
