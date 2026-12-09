"""
Read points from a file and print the closest pair.
Only input/output here - the algorithms are in closest_pair.py.

File format:  first line n, then n lines "x y"
Run:          python3 src/cli.py tests/data/sample6.txt --algo dc
"""
import argparse
import math
import sys

from closest_pair import brute_force, divide_conquer

ALGORITHMS = {"brute": brute_force, "dc": divide_conquer}


def to_number(text):
    try:
        return int(text)
    except ValueError:
        return float(text)      # "1.5", "nan", "inf" -> float (validate rejects nan/inf)


def read_points(path):
    with open(path) as f:
        numbers = f.read().split()
    n = int(numbers[0])
    values = [to_number(v) for v in numbers[1:]]
    if len(values) != 2 * n:
        raise ValueError("file says %d points but has %d numbers" % (n, len(values)))
    return [(values[2 * k], values[2 * k + 1]) for k in range(n)]


def main():
    parser = argparse.ArgumentParser(description="Closest pair of points")
    parser.add_argument("file")
    parser.add_argument("--algo", choices=ALGORITHMS, default="dc")
    args = parser.parse_args()
    try:
        points = read_points(args.file)
        d2, i, j, comparisons = ALGORITHMS[args.algo](points)
    except ValueError as e:
        print("invalid input:", e, file=sys.stderr)
        return 2
    print("algorithm   :", args.algo)
    print("distance    : %.6f" % math.sqrt(d2))
    print("distance^2  :", d2)
    print("pair        : #%d %s  and  #%d %s" % (i, points[i], j, points[j]))
    print("comparisons :", comparisons)
    return 0


if __name__ == "__main__":
    sys.exit(main())
