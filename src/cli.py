"""
Command-line front end (I/O only - no algorithm logic here).

Input file format (plain text):
    line 1 : n
    next n : x y            (ints or floats, space separated)
Example:
    python3 src/cli.py tests/data/sample6.txt --algo dc
Output:
    algorithm, min distance, squared distance, the pair (0-based indices and coords)
"""
import argparse
import sys

from closest_pair import ALGORITHMS


def read_points(path):
    with open(path) as f:
        tokens = f.read().split()
    if not tokens:
        raise ValueError("empty file")
    n = int(tokens[0])
    nums = tokens[1:]
    if len(nums) != 2 * n:
        raise ValueError("header says %d points but found %d numbers" % (n, len(nums)))

    def num(t):
        return int(t) if t.lstrip("-").isdigit() else float(t)
    return [(num(nums[2 * k]), num(nums[2 * k + 1])) for k in range(n)]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Closest pair of points")
    ap.add_argument("file")
    ap.add_argument("--algo", choices=ALGORITHMS, default="dc")
    a = ap.parse_args(argv)
    try:
        pts = read_points(a.file)
        r = ALGORITHMS[a.algo](pts)
    except ValueError as e:
        print("invalid input:", e, file=sys.stderr)
        return 2
    print("algorithm   :", a.algo)
    print("distance    : %.6f" % r.dist)
    print("distance^2  :", r.dist2)
    print("pair        : #%d %s  <->  #%d %s" % (r.i, pts[r.i], r.j, pts[r.j]))
    print("comparisons :", r.comparisons)
    return 0


if __name__ == "__main__":
    sys.exit(main())
