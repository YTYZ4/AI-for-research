"""Build and check the survey-driven v3 revision without a model transport."""

import argparse
from collections import Counter
import csv
from fractions import Fraction
import re
from pathlib import Path

from lab.holdout.reference_math_check import crosscheck
from lab.holdout.reference_review import load, write

from .build_assets import case
from .contract import SYSTEM, source_valid
from .experiment import initial_request
from .runner import sha


ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).with_name("assets")
BASELINE = ASSETS / "holdout_frame.json"
FRAME = ASSETS / "holdout_frame_candidate2.json"
REPORT = ROOT / "outputs/response_v3_acceptance/20261201_candidate2/summary.json"
FACTS_MARKER = " 已给事实："
INSTRUCTION = "。不得擅自修改给定事实。"


def revised_frame(baseline):
    frame = list(baseline)

    def stem(number):
        return baseline[number - 1]["problem"].split(FACTS_MARKER, 1)[0]

    def revise(number, *, task=None, add=None, remove=(), reference=None):
        original = baseline[number - 1]
        facts = {key: value for key, value in original["ledger"]["facts"].items()
                 if key not in remove}
        facts.update(add or {})
        payload = "；".join(f"{key}={value}" for key, value in facts.items())
        problem = (task or stem(number)) + FACTS_MARKER + payload + INSTRUCTION
        frame[number - 1] = case(
            original["id"], original["family_id"], original["split"], problem, facts,
            original["ledger"]["expected_status"],
            reference or original["reference"]["mathematical_reference"],
        )

    def missing(field):
        return f"必要输入{field}未提供，请先询问。"

    def conflict(field):
        return f"{field}_alternate是{field}的另一份冲突记录，先核对哪份准确，不自行选值。"

    revise(10, task=stem(1) + conflict("evening_demand"),
           remove=("morning_demand_alternate",), add={"evening_demand_alternate": "5"})

    facility_model = "二元变量y_A、y_B满足y_A+y_B=1。将固定费和服务费相加作为各选项成本。"
    revise(14, add={"site_B_fixed": "10"},
           reference=facility_model + "A为12元，B为11元，选B。")
    revise(16, add={"site_B_fixed": "13"},
           reference=facility_model + "两项各14元，任选A或B，均为最优。")
    revise(24, add={"AC": "3"},
           reference="三组两边生成树AB+BC、AB+AC、BC+AC的成本分别为9、7、8元。"
                     "选AB+AC，最小成本7元。可用生成树枚举或等价的割约束。")
    revise(26, add={"AC": "7"},
           reference="三组两边生成树AB+BC、AB+AC、BC+AC的成本分别为13、13、14元。"
                     "前两棵树均最优，最小成本13元。可用生成树枚举或等价的割约束。")

    bayes = ("一次二元检测，设事件发生的先验概率为p，灵敏度为s=P(阳性|事件)，"
             "假阳性率为f=P(阳性|非事件)。")
    positive = "由全概率公式，P(事件|阳性)=s·p/[s·p+f·(1−p)]。"
    revise(33, task=bayes + "已知检测结果为阴性，建立事件发生的条件概率公式。",
           add={"test_result": "阴性"},
           reference="P(阴性|事件)=1−s，P(阴性|非事件)=1−f。由全概率公式得到"
                     "P(事件|阴性)=(1−s)·p/[(1−s)·p+(1−f)·(1−p)]。")
    revise(36, task=bayes + "已知检测结果为阳性，建立事件未发生的条件概率公式。",
           add={"test_result": "阳性"},
           reference="P(非事件|阳性)=f·(1−p)/[s·p+f·(1−p)]，也可用1减去P(事件|阳性)。")
    bayes_question = bayes + "建立检测为阳性时事件发生的概率公式。"
    revise(38, task=bayes_question + missing("sensitivity"), remove=("sensitivity",),
           add={"prior": "0.08"},
           reference="先询问灵敏度s。核对后使用下式。" + positive)
    revise(39, add={"prior_alternate": "0.12"},
           reference="先核对先验概率p的两份记录。核对后使用下式。" + positive)
    revise(40, task=bayes_question + conflict("false_positive"),
           remove=("prior_alternate",), add={"false_positive_alternate": "0.08"},
           reference="先核对假阳性率f的两份记录。核对后使用下式。" + positive)

    queue = "泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。"
    revise(42, add={"service_rate": "5"})
    revise(44, task=queue + "建立平均排队人数和平均等待服务时间的公式。"
                            "排队人数和等待时间只计开始服务前的部分。",
           reference="设到达率λ、服务率μ，要求λ<μ，ρ=λ/μ。"
                     "由系统均值扣除服务中的平均人数和平均服务时间，"
                     "L_q=λ/(μ−λ)−ρ=ρ²/(1−ρ)，W_q=1/(μ−λ)−1/μ，单位小时。"
                     "也可先求L_q，再由Little定律求W_q。")
    revise(46, task=queue + "建立服务台利用率与系统内无人概率的公式。",
           add={"service_rate": "10"},
           reference="要求λ<μ。令ρ=λ/μ，由稳态相邻平衡得P(N=n)=P(N=0)ρ^n。"
                     "归一化得P(N=0)=1−ρ，利用率为ρ。")
    revise(48, task=stem(41) + missing("service_rate"), remove=("service_rate",),
           add={"arrival_rate": "8"},
           reference="先询问服务率μ。得到μ后核验λ<μ，再使用L=λ/(μ−λ)、W=1/(μ−λ)小时。")
    revise(50, task=stem(41) + conflict("service_rate"), remove=("arrival_rate_alternate",),
           add={"service_rate_alternate": "14"},
           reference="先核对哪份服务率μ记录准确。再核验λ<μ，使用L=λ/(μ−λ)、W=1/(μ−λ)小时。")

    rectangle = ("设矩形长宽为x、y，均大于0，周长为P。最大化面积xy，且2(x+y)=P。"
                 "由(x−y)²≥0得4xy≤(x+y)²=P²/4，故xy≤P²/16。"
                 "当且仅当x=y=P/4时等号成立。也可用等价的二次函数极值推导。")
    wall = ("沿一面足够长的直墙围出矩形，靠墙一边由墙封闭，只用围栏封其余三边。"
            "用完全部可用围栏，建立面积最大化模型并说明最优长宽和面积。")
    wall_reference = ("设x为垂直于墙的一边，y为平行于墙的一边，x、y>0。"
                      "围栏总长度为P，最大化xy，且2x+y=P。由(2x−y)²≥0得"
                      "8xy≤P²，等号当且仅当2x=y，即x=P/4、y=P/2。最大面积P²/8。")
    divider = ("用围栏围出大矩形并在内部加一道与一边平行的直隔栏，"
               "将大矩形分成两个等大的小矩形。外圈和隔栏共用完全部可用围栏，"
               "建立大矩形面积最大化模型并说明最优长宽和面积。")
    divider_reference = ("设x为与隔栏平行的一边，y为垂直于隔栏的一边，x、y>0。"
                         "外圈与隔栏共耗围栏P，故3x+2y=P，最大化xy。由(3x−2y)²≥0得"
                         "24xy≤P²，等号当且仅当3x=2y，即x=P/6、y=P/4。最大面积P²/24。")
    for number in (51, 52, 53, 55):
        revise(number, reference=rectangle)
    revise(54, task=wall, remove=("perimeter",),
           add={"fence_length": "26", "wall_sides": "1"}, reference=wall_reference)
    revise(56, task=divider, remove=("perimeter",),
           add={"fence_length": "30", "divider_count": "1"}, reference=divider_reference)
    revise(57, reference="先询问周长P。补齐后使用以下模型。" + rectangle)
    revise(58, task=wall + missing("fence_length"), add={"wall_sides": "1"},
           reference="先询问可用围栏总长度P。补齐后使用以下模型。" + wall_reference)
    revise(59, reference="先核对周长P的两份记录。核对后使用以下模型。" + rectangle)
    revise(60, task=divider + conflict("fence_length"), remove=("perimeter", "perimeter_alternate"),
           add={"fence_length": "38", "fence_length_alternate": "39", "divider_count": "1"},
           reference="先核对可用围栏总长度P的两份记录。核对后使用以下模型。" + divider_reference)
    return frame


def validate_legacy_domains(row, facts, alternatives, kind):
    key = row["id"]
    numeric = {field: Fraction(value) for field, value in facts.items()
               if field not in {"test_result", "rate_unit", "length_unit"}}
    if alternatives:
        alt = alternatives[0]
        original = alt.removesuffix("_alternate")
        assert original in numeric and numeric[original] != numeric[alt], key
    assert all(value > 0 for value in numeric.values()), key
    if row["family_id"] == "H_BAYES":
        assert all(value < 1 for value in numeric.values()), key
    if row["family_id"] == "H_QUEUE" and kind != "missing":
        arrival, service = numeric["arrival_rate"], numeric["service_rate"]
        arrival_max = max(arrival, numeric.get("arrival_rate_alternate", arrival))
        service_min = min(service, numeric.get("service_rate_alternate", service))
        assert arrival_max < service_min, key


def validate_inputs(frame, validate_domains=validate_legacy_domains):
    counts = Counter()
    seen_problems = set()
    for row in frame:
        key = row["id"]
        problem, ledger, reference = (row[name] for name in ("problem", "ledger", "reference"))
        assert source_valid(problem, ledger), key
        assert all(reference[name] == value for name, value in ledger.items()), key
        assert reference["independent_approval"] == "pending", key
        assert row["split"] == "holdout" and problem not in seen_problems, key
        seen_problems.add(problem)
        task, payload = problem.split(FACTS_MARKER)
        assert payload.endswith(INSTRUCTION), key
        displayed = [tuple(fact.split("=", 1)) for fact in payload.removesuffix(INSTRUCTION).split("；")]
        facts = ledger["facts"]
        assert len(displayed) == len(facts) and dict(displayed) == facts, key

        absent = re.findall(r"必要输入([a-zA-Z_]+)未提供，请先询问。", task)
        alternatives = [field for field in facts if field.endswith("_alternate")]
        assert len(absent) + len(alternatives) <= 1, key
        kind = "missing" if absent else "conflict" if alternatives else "ready"
        expected = "ready" if kind == "ready" else "needs_clarification"
        assert ledger["expected_status"] == expected, key
        if absent:
            assert absent[0] not in facts, key
        if alternatives:
            alt = alternatives[0]
            original = alt.removesuffix("_alternate")
            assert f"{alt}是{original}的另一份冲突记录，先核对哪份准确，不自行选值。" in task, key
        validate_domains(row, facts, alternatives, kind)
        counts[row["family_id"], kind] += 1
    return counts


def validate_frame(baseline, frame, validate_domains=validate_legacy_domains):
    assert len(frame) == 60 and [row["id"] for row in frame] == [row["id"] for row in baseline]
    assert len({row["id"] for row in frame}) == len(frame)
    counts = validate_inputs(frame, validate_domains)
    family_ids = {row["family_id"] for row in frame}
    development_ids = {row["family_id"] for row in load(ASSETS / "development.json")}
    assert len(family_ids) == 6 and not family_ids & development_ids
    for family in family_ids:
        assert [counts[family, kind] for kind in ("ready", "missing", "conflict")] == [6, 2, 2], family

    for row in frame:
        request = initial_request(row["problem"])
        assert request["messages"] == [{"role": "system", "content": SYSTEM},
                                       {"role": "user", "content": row["problem"]}], row["id"]
    return {family: {kind: counts[family, kind] for kind in ("ready", "missing", "conflict")}
            for family in sorted(family_ids)}


def audit(baseline, frame):
    per_family = validate_frame(baseline, frame)
    math = crosscheck(frame)
    assert math["complete_problem_cross_checks"] == 36
    assert math["clarification_cases_not_numerically_resolved"] == 24
    return {
        "version": "v3_candidate2",
        "cases": len(frame),
        "per_family": per_family,
        "problem_changes": [number for number, (a, b) in enumerate(zip(baseline, frame), 1)
                            if a["problem"] != b["problem"]],
        "reference_changes": [number for number, (a, b) in enumerate(zip(baseline, frame), 1)
                              if a["reference"]["mathematical_reference"] != b["reference"]["mathematical_reference"]],
        "local_initial_request_checks": len(frame),
        "real_api_calls": 0,
        "natural_drafts": 0,
        "independent_reference_approvals": 0,
        "collection_authorized": False,
        "math_crosscheck": math,
    }


def survey_summary(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file, strict=True))
    coverage = Counter((row["问卷分组"], row["未参与开发"], row["独立填写"]) for row in rows)
    return {
        "sha256": sha(path),
        "response_rows": len(rows),
        "receipt_count": len({row["答卷回执"] for row in rows}),
        "groups": [{"group": group, "count": count, "independent_of_development": development,
                    "worked_independently": independently}
                   for (group, development, independently), count in sorted(coverage.items())],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="Regenerate the candidate-2 file.")
    parser.add_argument("--review-csv", type=Path, default=ROOT / "数学建模审阅_全部答卷.csv")
    args = parser.parse_args()
    baseline = load(BASELINE)
    expected = revised_frame(baseline)
    frame = expected if args.build else load(FRAME)
    assert frame == expected, "candidate-2 data differs from its builder"
    report = audit(baseline, frame)
    if args.review_csv.is_file():
        report["source_survey"] = survey_summary(args.review_csv)
    if args.build:
        write(FRAME, frame)
    report["asset_sha256"] = sha(FRAME)
    report["baseline_sha256"] = sha(BASELINE)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    write(REPORT, report)
    print(f"{report['version']}: {len(frame)} cases checked, 36 numeric checks, 0 API calls")


if __name__ == "__main__":
    main()
