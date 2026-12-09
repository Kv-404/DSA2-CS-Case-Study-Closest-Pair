"""
Test suite. Run from the project folder:
    python3 -m unittest discover -s tests -v

Brute force is the independent ORACLE. Fast algorithms must return the
same minimum squared distance, and the pair they return must really
have that distance (pair check is independent of tie-breaking).
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from closest_pair import brute_force, divide_conquer, grid_hashing, validate  # noqa: E402
import generators as G  # noqa: E402

FAST = [divide_conquer, grid_hashing]


def check(tc, pts, expected_d2=None):
    oracle = brute_force(pts)
    if expected_d2 is not None:
        tc.assertEqual(oracle.dist2, expected_d2, "oracle disagrees with hand answer")
    for alg in FAST:
        r = alg(pts)
        tc.assertEqual(r.dist2, oracle.dist2, "%s distance wrong" % alg.__name__)
        tc.assertLess(r.i, r.j)
        # invariant I3: returned pair really has the reported distance
        a, b = pts[r.i], pts[r.j]
        tc.assertEqual((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2, r.dist2)


class HandWorked(unittest.TestCase):
    def test_textbook_example(self):
        # worked by hand in the design doc, section 4
        pts = [(2, 3), (12, 30), (40, 50), (5, 1), (12, 10), (3, 4)]
        check(self, pts, expected_d2=2)          # (2,3)-(3,4)
        self.assertEqual((brute_force(pts).i, brute_force(pts).j), (0, 5))

    def test_two_points(self):
        check(self, [(0, 0), (3, 4)], expected_d2=25)

    def test_three_points(self):
        check(self, [(0, 0), (10, 0), (0, 1)], expected_d2=1)


class Boundary(unittest.TestCase):
    def test_duplicates_give_zero(self):
        check(self, [(1, 1), (5, 5), (1, 1), (9, 9)], expected_d2=0)

    def test_all_identical(self):
        check(self, [(7, 7)] * 50, expected_d2=0)

    def test_collinear_horizontal(self):
        check(self, [(x * 3, 0) for x in range(100)] + [(298, 0)], expected_d2=1)   # 297 -> 298

    def test_collinear_vertical(self):
        check(self, G.vertical_line(500, 4))

    def test_equal_minimum_distances(self):
        check(self, G.lattice(400), expected_d2=1)

    def test_split_boundary(self):
        for s in range(5):
            check(self, G.split_boundary(257, s))

    def test_negative_and_float(self):
        check(self, [(-1.5, -2.25), (3.0, 4.0), (-1.0, -2.0), (100.0, -100.0)])

    def test_large_coordinates_exact(self):
        big = 10**12
        check(self, [(big, big), (big + 1, big), (0, 0), (-big, big)], expected_d2=1)


class Invalid(unittest.TestCase):
    def test_too_few(self):
        for bad in ([], [(1, 2)]):
            with self.assertRaises(ValueError):
                validate(bad)

    def test_nan_inf(self):
        for bad in ([(0, 0), (math.nan, 1)], [(0, 0), (1, math.inf)]):
            with self.assertRaises(ValueError):
                divide_conquer(bad)

    def test_wrong_shape_or_type(self):
        for bad in ([(0, 0), (1, 2, 3)], [(0, 0), ("a", 1)], [(0, 0), (True, 1)]):
            with self.assertRaises(ValueError):
                grid_hashing(bad)


class Randomised(unittest.TestCase):
    def test_random_vs_oracle(self):
        for seed in range(150):
            n = 2 + seed % 120
            check(self, G.uniform(n, seed, 0, 50 + seed))   # small range => ties & dups

    def test_float_vs_oracle(self):
        for seed in range(50):
            check(self, G.uniform_float(200, seed))

    def test_clustered_vs_oracle(self):
        for seed in range(20):
            check(self, G.clustered(300, seed))

    def test_grid_seed_independent(self):
        pts = G.uniform(1000, 9)
        d = {grid_hashing(pts, seed=s).dist2 for s in range(10)}
        self.assertEqual(len(d), 1)


class OperationCounts(unittest.TestCase):
    def test_brute_counts_all_pairs(self):
        n = 300
        self.assertEqual(brute_force(G.uniform(n, 1)).comparisons, n * (n - 1) // 2)

    def test_dc_is_subquadratic(self):
        n = 4000
        r = divide_conquer(G.uniform(n, 2))
        self.assertLess(r.comparisons, 10 * n)    # far below n^2/2 = 8,000,000


if __name__ == "__main__":
    unittest.main()
