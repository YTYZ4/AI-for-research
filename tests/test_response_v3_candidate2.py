import unittest

from lab.holdout.reference_review import load
from lab.responses_v3.build_assets import case
from lab.responses_v3.candidate2 import BASELINE, FRAME, audit, revised_frame, validate_inputs


class Candidate2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = load(BASELINE)
        cls.frame = load(FRAME)

    def test_revised_asset_and_numeric_variants(self):
        self.assertEqual(self.frame, revised_frame(self.baseline))
        report = audit(self.baseline, self.frame)
        values = {row["id"]: row["values"] for row in report["math_crosscheck"]["records"]
                  if row["checked"]}
        self.assertEqual(values["H_FACILITY_04"]["best"], "B")
        self.assertEqual(values["H_FACILITY_06"]["best"], ["A", "B"])
        self.assertEqual(values["H_TREE_04"], {"AB+BC": 9, "AB+AC": 7, "BC+AC": 8})
        self.assertEqual(values["H_TREE_06"], {"AB+BC": 13, "AB+AC": 13, "BC+AC": 14})
        self.assertEqual(values["H_BAYES_03"]["posterior_exact"], "6/1849")
        self.assertEqual(values["H_BAYES_06"]["non_event_posterior_exact"], "47/101")
        self.assertEqual(values["H_QUEUE_04"]["Lq"], "4/3")
        self.assertEqual(values["H_QUEUE_04"]["Wq_hours"], "1/3")
        self.assertEqual(values["H_QUEUE_06"]["empty_probability"], "2/5")
        self.assertEqual(values["H_GEOMETRY_04"]["area_m2"], "169/2")
        self.assertEqual(values["H_GEOMETRY_06"]["area_m2"], "75/2")
        self.assertFalse(report["collection_authorized"])

    def test_repeated_problem_is_rejected_even_with_new_id(self):
        frame = list(self.frame)
        frame[37] = dict(frame[36], id="H_BAYES_08")
        with self.assertRaisesRegex(AssertionError, "H_BAYES_08"):
            validate_inputs(frame)

    def test_out_of_range_alternate_is_rejected_even_with_valid_binding(self):
        frame = list(self.frame)
        row = frame[38]
        frame[38] = case(
            row["id"], row["family_id"], row["split"],
            row["problem"].replace("prior_alternate=0.12", "prior_alternate=1.12"),
            dict(row["ledger"]["facts"], prior_alternate="1.12"),
            row["ledger"]["expected_status"], row["reference"]["mathematical_reference"],
        )
        with self.assertRaisesRegex(AssertionError, "H_BAYES_09"):
            validate_inputs(frame)
