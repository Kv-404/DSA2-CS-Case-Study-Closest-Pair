"""
Make random points and run BOTH algorithms on them, side by side.

Run:   python3 src/compare.py          (1000 points)
       python3 src/compare.py 5000     (any number of points)

Every run uses new random points, so the answer changes each time.
Both algorithms must always find the same smallest distance.
"""
import math
import random
import sys
import time

from closest_pair import brute_force, divide_conquer


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    if n < 2:
        print("need at least 2 points")
        return 2
    points = [(random.randint(0, 10000), random.randint(0, 10000)) for _ in range(n)]
    print("%d random points\n" % n)

    results = {}
    for name, algorithm in [("brute force", brute_force), ("divide & conquer", divide_conquer)]:
        start = time.perf_counter()
        d2, i, j, checks = algorithm(points)
        ms = (time.perf_counter() - start) * 1000
        results[name] = d2
        print("%-17s pair #%d %s and #%d %s" % (name, i, points[i], j, points[j]))
        print("%-17s distance %.3f | checks %d | %.2f ms\n" % ("", math.sqrt(d2), checks, ms))

    same = results["brute force"] == results["divide & conquer"]
    print("same distance?    ", "YES" if same else "NO - something is wrong")
    return 0


if __name__ == "__main__":
    sys.exit(main())
