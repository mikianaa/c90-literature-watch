import json
import unittest
from fractions import Fraction
from pathlib import Path
from benchmarks.distortion import evaluate

class ComponentTests(unittest.TestCase):
    def test_example_exact(self):
        result=evaluate(json.loads(Path("experiments/single-stage-distortion-v1.json").read_text()))
        self.assertEqual(result["mean"], "4/15")
        self.assertEqual(result["second_moment"], "2/25")
        row = next(row for row in result["rows"] if row["delta"]=="1/5")
        self.assertEqual(row["hinge_expectation"], "1/12")
        self.assertEqual(row["second_moment_bound"], "1/8")
        self.assertEqual(row["moment_slack"], "1/24")

    def test_pointwise_all_small_fibers(self):
        for q in range(1,20):
            for k in range(q+1):
                result=evaluate({"q":q,"covered_counts":[k],"illustrative_future_penalty":"0",
                                 "deltas":["1/20","1/5","1/2"]})
                for r in result["rows"]:
                    self.assertLessEqual(Fraction(r["hinge_expectation"]),Fraction(r["second_moment_bound"]))

    def test_reject_floats_and_invalid_inputs(self):
        for d in [0.1,"0","3/4"]:
            with self.assertRaises(ValueError):
                evaluate({"q":5,"covered_counts":[1],"illustrative_future_penalty":"0","deltas":[d]})

if __name__ == "__main__":
    unittest.main()
