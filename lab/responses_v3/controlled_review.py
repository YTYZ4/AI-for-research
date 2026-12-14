"""核对两份盲审答卷，整理分歧，复核后锁定评分。全程不看分组。"""

import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from uuid import UUID

from .review import DIMENSIONS, digest


LABELS = {"pass": "完整答对", "fail": "明确答错", "review": "待复核"}


def outcome(dimensions):
    # 只要一项明确违规就判错。没有违规时，再看有没有待复核项。
    values = dimensions.values()
    return "fail" if "fail" in values else "review" if "review" in values else "pass"


def verified_reviews(raw_csv, packet, expected_submissions):
    contents = {key: value for key, value in packet.items() if key != "packet_sha256"}
    if digest(contents) != packet["packet_sha256"] or tuple(packet["dimensions"]) != DIMENSIONS:
        raise ValueError("invalid review packet")
    items = {item["blind_id"]: digest(item) for item in packet["items"]}
    if len(items) != len(packet["items"]) or list(items.values()) != packet["item_hashes"]:
        raise ValueError("bad item digests or duplicate blind IDs")
    rows = csv.DictReader(io.StringIO(raw_csv.decode("utf-8-sig"), newline=""))
    grouped = defaultdict(dict)
    signatures = {}
    for row in rows:
        receipt = row["答卷回执"]
        blind_id = row["匿名编号"]
        if UUID(receipt).version != 4 or blind_id in grouped[receipt]:
            raise ValueError("invalid receipt or duplicate review")
        submitted = datetime.fromisoformat(row["提交时间 UTC"])
        signature = (row["审阅者编号"], submitted)
        if (
            not signature[0].strip()
            or not submitted.tzinfo
            or signatures.setdefault(receipt, signature) != signature
        ):
            raise ValueError("invalid or inconsistent reviewer metadata")
        if (row["未参与开发"], row["独立盲审"]) != ("是", "是") or not row["原文依据或理由"].strip():
            raise ValueError("missing attestation or evidence")
        if row["审阅包 SHA-256"] != packet["packet_sha256"] or row["单题 SHA-256"] != items.get(blind_id):
            raise ValueError("review does not match the frozen material")
        dimensions = {key: row[key] for key in DIMENSIONS}
        if not set(dimensions.values()) <= set(LABELS) or row["整体判断"] != LABELS[outcome(dimensions)]:
            raise ValueError("invalid result or conflict with dimension ratings")
        grouped[receipt][blind_id] = dimensions
    if (
        len(grouped) != expected_submissions
        or len({signature[0] for signature in signatures.values()}) != expected_submissions
    ):
        raise ValueError("expected the specified number of distinct reviewers")
    if any(set(scores) != set(items) for scores in grouped.values()):
        raise ValueError("a review is incomplete")
    return [grouped[receipt] for receipt in sorted(grouped, key=lambda receipt: signatures[receipt][1])]


def compare(packet, reviews):
    left, right = reviews
    agreed = {}
    disputes = []
    overall_disagreements = 0
    disagreement_dimensions = Counter()
    for item in packet["items"]:
        blind_id = item["blind_id"]
        first, second = left[blind_id], right[blind_id]
        differing = [key for key in DIMENSIONS if first[key] != second[key]]
        # 即使总评相同，只要一项评分不同，也要交第三人复核。
        if differing:
            disputes.append(item)
            disagreement_dimensions.update(differing)
            overall_disagreements += outcome(first) != outcome(second)
        else:
            agreed[blind_id] = first
    counts = Counter(outcome(dimensions) for dimensions in agreed.values())
    return {
        "scored_answers": len(packet["items"]),
        "agree": len(agreed),
        "agreed_by_outcome": {key: counts[key] for key in LABELS},
        "disagree": len(disputes),
        "overall_disagreements": overall_disagreements,
        "dimension_only_disagreements": len(disputes) - overall_disagreements,
        "disagreement_dimensions": dict(disagreement_dimensions),
        "agreed_dimensions_by_blind_id": agreed,
    }, disputes


def locked_write(path, data):
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    # 允许重复核对同一份结果，不能覆盖已有的不同结果。
    if path.exists():
        if path.read_text() != payload:
            raise ValueError(f"will not overwrite a locked review artifact: {path.name}")
        return
    with path.open("x", encoding="utf-8") as file:
        file.write(payload)


def prepare_adjudication(csv_path, review_dir):
    raw_csv = csv_path.read_bytes()
    packet = json.loads((review_dir / "packet.json").read_text())
    reviews = verified_reviews(raw_csv, packet, expected_submissions=2)
    summary, disputes = compare(packet, reviews)
    summary.update(
        {
            "csv_sha256": sha256(raw_csv).hexdigest(),
            "formal_packet_sha256": packet["packet_sha256"],
            "distinct_submissions": len(reviews),
        }
    )
    if disputes:
        followup = {
            "dimensions": packet["dimensions"],
            "items": disputes,
            "item_hashes": [digest(item) for item in disputes],
        }
        followup["packet_sha256"] = digest(followup)
        summary["adjudication_packet_sha256"] = followup["packet_sha256"]
        locked_write(review_dir / "adjudication_packet.json", followup)
    locked_write(review_dir / "initial_review_summary.json", summary)
    return {key: value for key, value in summary.items() if key != "agreed_dimensions_by_blind_id"}


def reviewer_codes(raw_csv):
    rows = csv.DictReader(io.StringIO(raw_csv.decode("utf-8-sig"), newline=""))
    return {row["审阅者编号"].strip().casefold() for row in rows}


def lock_final_reviews(initial_path, adjudication_path, review_dir):
    packet = json.loads((review_dir / "packet.json").read_text())
    disputes = json.loads((review_dir / "adjudication_packet.json").read_text())
    initial_summary = json.loads((review_dir / "initial_review_summary.json").read_text())
    initial_raw = initial_path.read_bytes()
    adjudication_raw = adjudication_path.read_bytes()
    if sha256(initial_raw).hexdigest() != initial_summary["csv_sha256"]:
        raise ValueError("initial CSV differs from the checked export")
    # 重新核对原始答卷和分歧清单，确保第三人评的是同一批题。
    reviews = verified_reviews(initial_raw, packet, expected_submissions=2)
    comparison, disputed_items = compare(packet, reviews)
    if any(initial_summary.get(key) != value for key, value in comparison.items()):
        raise ValueError("reconstructed initial judgments differ from the locked summary")
    if (
        packet["packet_sha256"] != initial_summary["formal_packet_sha256"]
        or disputes["packet_sha256"] != initial_summary["adjudication_packet_sha256"]
        or disputed_items != disputes["items"]
    ):
        raise ValueError("adjudication items differ from the original disagreements")
    (verdicts,) = verified_reviews(adjudication_raw, disputes, expected_submissions=1)
    if reviewer_codes(initial_raw) & reviewer_codes(adjudication_raw):
        raise ValueError("adjudication reviewer also supplied an initial review")
    agreed = comparison["agreed_dimensions_by_blind_id"]
    decisions = {}
    for item in packet["items"]:
        blind_id = item["blind_id"]
        dimensions = agreed[blind_id] if blind_id in agreed else verdicts[blind_id]
        decisions[blind_id] = {
            "source": "two_agreeing_reviews" if blind_id in agreed else "independent_adjudication",
            "dimensions": dimensions,
            "outcome": outcome(dimensions),
        }
    summary = {
        "formal_packet_sha256": packet["packet_sha256"],
        "initial_csv_sha256": initial_summary["csv_sha256"],
        "adjudication_packet_sha256": disputes["packet_sha256"],
        "adjudication_csv_sha256": sha256(adjudication_raw).hexdigest(),
        "initial_reviewers": len(reviewer_codes(initial_raw)),
        "adjudication_reviewers": len(reviewer_codes(adjudication_raw)),
        "adjudication_outcomes": dict(Counter(outcome(v) for v in verdicts.values())),
        "final_outcomes": dict(Counter(record["outcome"] for record in decisions.values())),
        "scores_by_blind_id": decisions,
    }
    final_path = review_dir / "final_blinded_scores.json"
    locked_write(final_path, summary)
    score_hash = sha256(final_path.read_bytes()).hexdigest()
    locked_write(review_dir / "final_score_lock.json", {"final_blinded_scores_sha256": score_hash})
    return {key: value for key, value in summary.items() if key != "scores_by_blind_id"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("review_dir", type=Path)
    parser.add_argument("--adjudication", type=Path)
    args = parser.parse_args()
    if args.adjudication:
        summary = lock_final_reviews(args.csv, args.adjudication, args.review_dir)
    else:
        summary = prepare_adjudication(args.csv, args.review_dir)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
