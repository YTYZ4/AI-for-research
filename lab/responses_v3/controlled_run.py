"""Freeze, execute, and blind the 18-case controlled repair study."""

import argparse
import http.client
import json
import random
import secrets
import ssl
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import truststore

from assistant.config import PROVIDERS, credentials

from .checks.controlled import check_references
from .contract import CAPABILITIES
from .controlled_cases import validated_cases
from .experiment import ARMS, request
from .judge import grade
from .review import DIMENSIONS, digest
from .runner import save, sha


MODEL = "deepseek-flash"
DIMENSION_LABELS = dict(zip(DIMENSIONS, (
    "回答格式", "原题数据", "该直接答还是先澄清", "遵守题目要求", "模型与计算", "解释是否完整清楚",
), strict=True))
ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "protocols/response_controlled_repair_v1.md"


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def reject_nonfinite(value):
    raise ValueError(f"non-finite JSON constant: {value}")


def source_hashes():
    files = [
        PROTOCOL, Path(__file__).resolve(),
        *(Path(__file__).resolve().parent / name for name in
          ("controlled_cases.py", "checks/controlled.py", "experiment.py", "contract.py",
           "diagnostic.py", "judge.py", "review.py", "runner.py")),
    ]
    return {str(path.relative_to(ROOT)): sha(path) for path in files}


def prepare(directory):
    cases = validated_cases()
    check_references(cases)
    assert Counter(item["error_type"] for item in cases.values()) == {None: 9, "fact": 3, "status": 3, "mathematics": 3}
    jobs = [{"id": key, "arm": arm, "body": request(item["problem"], item["answer"], item["ledger"], arm, MODEL)}
            for key, item in cases.items() for arm in ARMS]
    random.Random(20261206).shuffle(jobs)
    for job in jobs:
        item = cases[job["id"]]
        payload = json.loads(job["body"]["messages"][1]["content"])
        assert payload["current_response"] == item["answer"]
        fields = {"problem", "current_response", "public_capabilities"}
        if job["arm"] != "self_check":
            fields.add("source_conditions")
            assert payload["source_conditions"] == item["ledger"]
        if job["arm"] == "diagnostic":
            fields.add("diagnostic")
        assert set(payload) == fields
    assert len(jobs) == 54
    input_bound = sum(len(json.dumps(job["body"]["messages"], ensure_ascii=False).encode()) + 512 for job in jobs)
    output_bound = sum(job["body"]["max_tokens"] for job in jobs)
    peak_estimate = (input_bound * 0.30 + output_bound * 1.20) / 1_000_000
    if peak_estimate > 0.35:
        raise ValueError("conservative USD estimate exceeds budget")
    directory.mkdir(parents=True, exist_ok=False)
    save(directory / "cases.json", cases)
    save(directory / "requests.json", jobs)
    save(directory / "manifest.json", {
        "created_at_utc": utc_now(), "study": "controlled_repair_v1", "model": MODEL,
        "case_count": len(cases), "call_limit": len(jobs), "first_attempt_only": True,
        "estimated_peak_ceiling_usd": round(peak_estimate, 6), "budget_usd": 0.35,
        "prices": "https://api-docs.deepseek.com/quick_start/pricing/",
        "cases_sha256": sha(directory / "cases.json"), "requests_sha256": sha(directory / "requests.json"),
        "source_sha256": source_hashes(),
    })
    return {"cases": len(cases), "calls": len(jobs), "estimated_peak_ceiling_usd": round(peak_estimate, 4)}


def load_frozen(directory):
    manifest = json.loads((directory / "manifest.json").read_text())
    if (manifest["source_sha256"] != source_hashes()
        or manifest["cases_sha256"] != sha(directory / "cases.json")
        or manifest["requests_sha256"] != sha(directory / "requests.json")):
        raise ValueError("frozen inputs or source were changed")
    return (json.loads((directory / "cases.json").read_text()),
            json.loads((directory / "requests.json").read_text()))


def transport(body, key, context):
    req = urllib.request.Request(
        PROVIDERS["deepseek"]["endpoint"], method="POST", data=json.dumps(body, ensure_ascii=False).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60, context=context) as stream:
            return stream.status, stream.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def capture(directory, job, send):
    save(directory / "request.json", job["body"])
    started_at = utc_now()
    save(directory / "started.json", {"id": job["id"], "arm": job["arm"], "started_at_utc": started_at})
    http_status, response, answer, error = None, None, None, None
    try:
        http_status, raw = send(job["body"])
        (directory / "response.raw").write_bytes(raw)
        if http_status != 200:
            error = f"http_{http_status}"
        else:
            response = json.loads(raw, parse_constant=reject_nonfinite)
            choice = response["choices"][0]
            if choice["finish_reason"] != "stop":
                error = "nonstop_" + str(choice["finish_reason"])
            else:
                candidate = json.loads(choice["message"]["content"], parse_constant=reject_nonfinite)
                if isinstance(candidate, dict):
                    answer = candidate
                else:
                    error = "non_object_output"
    except (urllib.error.URLError, TimeoutError, ssl.SSLError, ConnectionError, http.client.HTTPException):
        error = "transport_error"
    except (UnicodeError, ValueError, TypeError, IndexError, KeyError):
        error = "invalid_response_or_json"
    record = {
        "id": job["id"], "arm": job["arm"], "started_at_utc": started_at, "returned_at_utc": utc_now(),
        "http_status": http_status, "model": response.get("model") if isinstance(response, dict) else None,
        "response_id": response.get("id") if isinstance(response, dict) else None,
        "usage": response.get("usage") if isinstance(response, dict) else None,
        "error": error, "answer": answer,
    }
    save(directory / "record.json", record)
    return record


def dispatch(directory):
    cases, jobs = load_frozen(directory)
    key, _ = credentials(MODEL, backend="deepseek")
    if not key:
        raise ValueError("the local DeepSeek API configuration is unavailable")
    context = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    calls = directory / "calls"
    calls.mkdir(exist_ok=False)
    records = []
    for index, job in enumerate(jobs, start=1):
        call = calls / f"{index:03d}"
        call.mkdir()
        record = capture(call, job, lambda body: transport(body, key, context))
        records.append(record)
        if index % 9 == 0:
            print(f"{index}/{len(jobs)} requests recorded", flush=True)
        if record["http_status"] in {401, 402, 403, 429}:
            break
    results = summarize(records, cases, len(jobs))
    save(directory / "generation_summary.json", results)
    return results


def summarize(records, cases, expected_calls):
    summary = {
        "planned_requests": expected_calls, "dispatched_requests": len(records),
        "parseable_answers": sum(record["answer"] is not None for record in records),
        "failures": dict(Counter(r["error"] for r in records if r["error"])),
        "models_returned": dict(Counter(r["model"] for r in records if r["model"])),
        "unique_response_ids": len({r["response_id"] for r in records if r["response_id"]}),
        "by_arm": {},
    }
    tokens = Counter()
    for record in records:
        for field, value in (record["usage"] or {}).items():
            if field.endswith("_tokens") and isinstance(value, int):
                tokens[field] += value
    summary["usage_tokens"] = dict(tokens)
    summary["missing_usage_records"] = sum(not r["usage"] for r in records)
    for arm in ARMS:
        arm_records = [r for r in records if r["arm"] == arm]
        summary["by_arm"][arm] = {
            "attempts": len(arm_records),
            "parseable": sum(r["answer"] is not None for r in arm_records),
            "automatic_confirmed_violations": sum(
                grade(cases[r["id"]]["problem"], cases[r["id"]]["ledger"], r["answer"])["outcome"] == "fail"
                for r in arm_records if r["answer"] is not None
            ),
        }
    return summary


def build_packet(directory):
    cases, jobs = load_frozen(directory)
    summary = json.loads((directory / "generation_summary.json").read_text())
    if summary["dispatched_requests"] != len(jobs):
        raise ValueError("all scheduled calls must be accounted for before packet creation")
    items = []
    mapping = {}
    for index, job in enumerate(jobs, start=1):
        record = json.loads((directory / "calls" / f"{index:03d}" / "record.json").read_text())
        if (record["id"], record["arm"]) != (job["id"], job["arm"]):
            raise ValueError("request and response order do not match")
        if record["answer"] is None:
            continue
        case = cases[record["id"]]
        blind_id = secrets.token_hex(12)
        items.append({
            "blind_id": blind_id, "problem": case["problem"], "reference": case["reference"],
            "capabilities": CAPABILITIES, "answer": record["answer"], "dimensions": list(DIMENSIONS),
        })
        mapping[blind_id] = {"id": record["id"], "arm": record["arm"], "call_number": index}
    if len(items) != summary["parseable_answers"]:
        raise ValueError("blind count does not match summary")
    if not items:
        raise ValueError("no parseable answers")
    items.sort(key=lambda item: item["blind_id"])
    packet = {"dimensions": DIMENSION_LABELS, "items": items, "item_hashes": [digest(item) for item in items]}
    packet["packet_sha256"] = digest(packet)
    review = directory / "blind_review"
    review.mkdir(exist_ok=False)
    save(review / "packet.json", packet)
    private_path = review / "private_mapping.json"
    private_path.touch(mode=0o600, exist_ok=False)
    save(private_path, {"packet_sha256": packet["packet_sha256"], "mapping": mapping})
    return {"blind_items": len(items), "packet_sha256": packet["packet_sha256"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "dispatch", "packet"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    action = {"prepare": prepare, "dispatch": dispatch, "packet": build_packet}[args.action]
    print(json.dumps(action(args.directory), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
