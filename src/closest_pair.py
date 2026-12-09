"""
Case Study 143 - Nearest Pair in a Large Coordinate Set
DSA-II, B.Tech CSE 2025-29, Sprint II

Three algorithms for the closest pair of points in the plane:

  1. brute_force      O(n^2) time, O(1) extra space    -> correctness oracle
  2. divide_conquer   O(n log n) time, O(n) space      -> primary algorithm
  3. grid_hashing     O(n) expected time, O(n) space   -> alternative (randomised)

SPECIFICATION
-------------
Input : a list of n >= 2 points, each (x, y) with finite int or float coords.
Output: Result(dist2, i, j) where
          dist2 = minimum squared Euclidean distance over all pairs,
          i < j  are ORIGINAL indices of one pair achieving dist2.
Duplicates : allowed. Two identical points give dist2 = 0 and are a valid answer.
Ties       : if several pairs share the minimum, ANY of them is correct.
             Correctness is judged on dist2 only (see report, section 6).
Invalid    : n < 2, non-numeric, NaN or infinite coordinates -> ValueError.

We compare SQUARED distances everywhere. For integer input this is exact
(no floating-point rounding) and avoids n sqrt() calls. sqrt is taken
once, at the end, only if the caller wants the real distance.

All algorithm logic is kept separate from I/O (see cli.py).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import List, Sequence, Tuple

Point = Tuple[float, float]


@dataclass
class Result:
    dist2: float          # squared distance of best pair
    i: int                # original index (i < j)
    j: int
    comparisons: int = 0  # number of distance evaluations (operation count)
    grid_ops: int = 0     # grid only: cell look-ups + (re)insertions

    @property
    def dist(self) -> float:
        return math.sqrt(self.dist2)


@dataclass
class _Counter:
    n: int = 0


# ---------------------------------------------------------------- validation
def validate(points: Sequence[Sequence[float]]) -> List[Point]:
    """Validation rules V1-V3 from the design document."""
    if len(points) < 2:                                   # V1
        raise ValueError("need at least 2 points, got %d" % len(points))
    out: List[Point] = []
    for k, p in enumerate(points):
        if len(p) != 2:                                   # V2
            raise ValueError("point %d does not have 2 coordinates: %r" % (k, p))
        x, y = p
        for c in (x, y):
            if isinstance(c, bool) or not isinstance(c, (int, float)):
                raise ValueError("point %d has non-numeric coordinate: %r" % (k, p))
            if not math.isfinite(c):                      # V3
                raise ValueError("point %d has NaN/inf coordinate: %r" % (k, p))
        out.append((x, y))
    return out


def _d2(a: Point, b: Point) -> float:
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def _ordered(i: int, j: int) -> Tuple[int, int]:
    return (i, j) if i < j else (j, i)


# ---------------------------------------------------------------- 1. brute force
def brute_force(points: Sequence[Point], validate_input: bool = True) -> Result:
    """Check all n(n-1)/2 pairs. Exactly n(n-1)/2 distance evaluations."""
    pts = validate(points) if validate_input else list(points)
    n = len(pts)
    best = math.inf
    bi = bj = -1
    comps = 0
    for a in range(n):
        pa = pts[a]
        for b in range(a + 1, n):
            comps += 1
            d = _d2(pa, pts[b])
            if d < best:
                best, bi, bj = d, a, b
    return Result(best, bi, bj, comps)


# ---------------------------------------------------------------- 2. divide & conquer
# Internal record: (x, y, original_index)
_Rec = Tuple[float, float, int]
BRUTE_CUTOFF = 3  # base case size


def divide_conquer(points: Sequence[Point], validate_input: bool = True) -> Result:
    """
    Classic Shamos-Hoey divide and conquer, O(n log n).

    Pre-processing: sort once by (x, y)            O(n log n)
    Recursion    : split at median x, solve halves, then check the strip.
    The y-order needed by the strip step is produced by MERGING the
    y-sorted halves on the way back up (like merge sort), so we never
    re-sort inside the recursion -> T(n) = 2T(n/2) + O(n) = O(n log n).
    """
    pts = validate(points) if validate_input else list(points)
    px: List[_Rec] = sorted(((p[0], p[1], k) for k, p in enumerate(pts)),
                            key=lambda r: (r[0], r[1]))

    # Early exit: identical neighbours in x-order => distance 0 (duplicates).
    for a in range(len(px) - 1):
        if px[a][0] == px[a + 1][0] and px[a][1] == px[a + 1][1]:
            i, j = _ordered(px[a][2], px[a + 1][2])
            return Result(0, i, j, comparisons=a + 1)

    cnt = _Counter()
    best, a, b, _ = _rec(px, cnt)
    i, j = _ordered(a, b)
    return Result(best, i, j, cnt.n)


def _rec(px: List[_Rec], cnt: _Counter):
    n = len(px)
    if n <= BRUTE_CUTOFF:
        best = math.inf
        bi = bj = -1
        for u in range(n):
            for v in range(u + 1, n):
                cnt.n += 1
                d = _d2(px[u], px[v])
                if d < best:
                    best, bi, bj = d, px[u][2], px[v][2]
        return best, bi, bj, sorted(px, key=lambda r: r[1])

    mid = n // 2
    mid_x = px[mid][0]                       # dividing vertical line
    dl, li, lj, ly = _rec(px[:mid], cnt)
    dr, ri, rj, ry = _rec(px[mid:], cnt)
    if dl <= dr:
        best, bi, bj = dl, li, lj
    else:
        best, bi, bj = dr, ri, rj

    # merge the two y-sorted lists  (O(n))
    py: List[_Rec] = []
    p = q = 0
    while p < len(ly) and q < len(ry):
        if ly[p][1] <= ry[q][1]:
            py.append(ly[p]); p += 1
        else:
            py.append(ry[q]); q += 1
    py.extend(ly[p:]); py.extend(ry[q:])

    # strip: points whose horizontal distance to the line is < delta
    strip = [r for r in py if (r[0] - mid_x) ** 2 < best]
    m = len(strip)
    for s in range(m):
        ys = strip[s][1]
        t = s + 1
        # packing argument: at most 7 points can satisfy this test
        while t < m and (strip[t][1] - ys) ** 2 < best:
            cnt.n += 1
            d = _d2(strip[s], strip[t])
            if d < best:
                best, bi, bj = d, strip[s][2], strip[t][2]
            t += 1
    return best, bi, bj, py


# ---------------------------------------------------------------- 3. grid hashing
def grid_hashing(points: Sequence[Point], seed: int = 0,
                 validate_input: bool = True) -> Result:
    """
    Randomised incremental grid method (Rabin 1976 / Khuller-Matias 1995 idea).

    Shuffle the points. Keep a hash grid (dict: cell -> point list) whose
    cell side = current best distance delta. Any point closer than delta
    to the new point must lie in the 3x3 block of cells around it, and
    each cell holds O(1) points (else two of them would be closer than
    delta). If the new point improves delta, rebuild the grid with the
    smaller cell size.

    A random insertion order makes a rebuild at step i happen with
    probability <= 2/i, so the expected total work is O(n).
    Worst case (unlucky order) is O(n^2); the seed makes runs reproducible.
    """
    pts = validate(points) if validate_input else list(points)
    n = len(pts)
    order = list(range(n))
    random.Random(seed).shuffle(order)

    cnt = 0
    ops = [0]                                  # cell probes + insertions
    a, b = order[0], order[1]
    best = _d2(pts[a], pts[b]); cnt += 1
    bi, bj = a, b
    if best == 0:
        i, j = _ordered(bi, bj)
        return Result(0, i, j, cnt, 0)

    def build(upto: int, side: float):
        g = {}
        for k in range(upto):
            idx = order[k]
            x, y = pts[idx]
            g.setdefault((math.floor(x / side), math.floor(y / side)), []).append(idx)
        ops[0] += upto
        return g

    side = math.sqrt(best)
    grid = build(2, side)
    k = 2
    while k < n:
        idx = order[k]
        x, y = pts[idx]
        cx, cy = math.floor(x / side), math.floor(y / side)
        improved = False
        for gx in (cx - 1, cx, cx + 1):
            for gy in (cy - 1, cy, cy + 1):
                ops[0] += 1
                bucket = grid.get((gx, gy))
                if not bucket:
                    continue
                for other in bucket:
                    cnt += 1
                    d = _d2(pts[idx], pts[other])
                    if d < best:
                        best, bi, bj = d, idx, other
                        improved = True
        if best == 0:
            break
        if improved:
            side = math.sqrt(best)
            grid = build(k + 1, side)          # rebuild with points 0..k
        else:
            ops[0] += 1
            grid.setdefault((cx, cy), []).append(idx)
        k += 1
    i, j = _ordered(bi, bj)
    return Result(best, i, j, cnt, ops[0])


ALGORITHMS = {
    "brute": brute_force,
    "dc": divide_conquer,
    "grid": grid_hashing,
}
