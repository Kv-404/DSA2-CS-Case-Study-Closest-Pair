"""
Tests. Run from the project folder:
    python3 -m unittest discover -s tests -v

Brute force is the correct answer (oracle). Divide and conquer must give
the same smallest distance, and the pair it returns must really have
that distance.
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from closest_pair import brute_force, divide_conquer, dist2  # noqa: E402
import generators as G  # noqa: E402


def check(test, points, expected=None):
    """D&C must match brute force (and the hand answer, if given)."""
    b_d2, _, _, _ = brute_force(points)
    d2, i, j, _ = divide_conquer(points)
    if expected is not None:
        test.assertEqual(b_d2, expected)
    test.assertEqual(d2, b_d2)
    test.assertLess(i, j)
    test.assertEqual(dist2(points[i], points[j]), d2)   # the pair really has that distance


class Normal(unittest.TestCase):
    def test_hand_worked_example(self):
        # worked by hand in the report: answer is (2,3)-(3,4), d^2 = 2
        pts = [(2, 3), (12, 30), (40, 50), (5, 1), (12, 10), (3, 4)]
        check(self, pts, expected=2)
        self.assertEqual(divide_conquer(pts)[1:3], (0, 5))

    def test_two_points(self):
        check(self, [(0, 0), (3, 4)], expected=25)

    def test_random_points(self):
        for seed in range(100):
            check(self, G.uniform(2 + seed, seed, size=50 + seed))

    def test_negative_and_float(self):
        check(self, [(-1.5, -2.25), (3.0, 4.0), (-1.0, -2.0), (100.0, -100.0)])


class Boundary(unittest.TestCase):
    def test_duplicates_give_zero(self):
        check(self, [(1, 1), (5, 5), (1, 1), (9, 9)], expected=0)

    def test_collinear_points(self):
        check(self, [(x * 3, 0) for x in range(100)] + [(298, 0)], expected=1)
        check(self, G.vertical_line(500, 4))

    def test_equal_minimum_distances(self):
        check(self, G.lattice(400), expected=1)

    def test_pair_across_the_split_line(self):
        # closest pair sits on both sides of the middle line
        pts = [(x * 100, x * 100) for x in range(20)] + [(999, 5000), (1001, 5000)]
        check(self, pts, expected=4)

    def test_ties_may_return_different_pairs(self):
        # 4 corners of a square: 4 pairs tie at d^2 = 1. Any of them is correct.
        pts = [(0, 0), (1, 0), (0, 1), (1, 1)]
        self.assertEqual(brute_force(pts)[0], divide_conquer(pts)[0])


class Invalid(unittest.TestCase):
    def test_bad_input_raises_error(self):
        bad_inputs = [[], [(1, 2)], [(0, 0), (math.nan, 1)], [(0, 0), (1, math.inf)],
                      [(0, 0), (1, 2, 3)], [(0, 0), ("a", 1)]]
        for bad in bad_inputs:
            with self.assertRaises(ValueError):
                divide_conquer(bad)


class Counts(unittest.TestCase):
    def test_brute_checks_every_pair(self):
        n = 300
        self.assertEqual(brute_force(G.uniform(n, 1))[3], n * (n - 1) // 2)

    def test_dc_does_far_fewer_checks(self):
        n = 4000
        self.assertLess(divide_conquer(G.uniform(n, 2))[3], 10 * n)   # brute would do 7,998,000


if __name__ == "__main__":
    unittest.main()
