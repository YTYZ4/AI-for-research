import unittest

from lab.holdout.reference_review import load
from lab.responses_v3.candidate3 import BASELINE, FRAME, audit, revised_frame, validate_domains
from lab.responses_v3.candidate3_math import solve


class Candidate3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = load(BASELINE)
        cls.frame = load(FRAME)

    def test_corpus_has_bound_requests_and_checked_references(self):
        self.assertEqual(self.frame, revised_frame(self.baseline))
        report = audit(self.baseline, self.frame)
        self.assertEqual(report["problem_changes"], list(range(1, 61)))
        self.assertEqual(len(report["offline_reference_checks"]), 36)
        self.assertEqual(len(report["clarification_dependency_checks"]), 24)
        self.assertEqual(report["local_initial_request_checks"], 60)
        self.assertEqual(report["real_api_calls"], 0)
        self.assertFalse(report["collection_authorized"])

    def test_staffing_reference_cases(self):
        answers = {
            1: ("2", "3", "5"),
            2: ("1",),
            3: ("infeasible", "3"),
            4: ("1", "2", "2", "23"),
            5: ("2", "2,3", "3,2"),
            6: ("2", "3", "2", "12"),
        }
        for number, answer in answers.items():
            with self.subTest(number=number):
                self.assertEqual(solve(number, self.frame[number - 1]["ledger"]["facts"]), answer)

    def test_finite_capacity_can_operate_at_equal_rates(self):
        row = self.frame[41]
        facts = row["ledger"]["facts"]
        validate_domains(row, facts, [], "ready")
        self.assertEqual(solve(42, facts), ("1/4", "3"))
        unbounded_facts = {key: value for key, value in facts.items() if key != "capacity"}
        with self.assertRaises(AssertionError):
            validate_domains(row, unbounded_facts, [], "ready")
