import unittest
from fractions import Fraction as F
from benchmarks.dlly_initial_union import weights, independent_weights, subset_polynomials, evaluate, PUBLISHED

class InitialUnionTests(unittest.TestCase):
    def test_small_hand_check(self):
        # For primes 2,3 and K=4, exclude 2 and 3 but not 6.
        w = weights((2, 3), 4)
        self.assertEqual(w, [0,F(1,2),F(1,6),F(1,2)])
        self.assertEqual(w, independent_weights((2,3),4))
        self.assertEqual(subset_polynomials(w), [1,F(1,2),F(5,6),F(-1,12)])
    def test_actual_baseline(self):
        r = evaluate()
        self.assertEqual(F(r["I0"]), PUBLISHED)
        self.assertEqual(r["positive_Q_count"], 512)
        self.assertGreater(F(r["min_Q"]), 0)
        self.assertGreaterEqual(F(r["union_bound"]), F(r["I0"]))
