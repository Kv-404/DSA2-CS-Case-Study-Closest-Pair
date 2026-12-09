"""
Case Study 143 - Nearest Pair in a Large Coordinate Set (DSA-II)

Two algorithms for the closest pair of points:
  1. brute_force     - checks every pair, O(n^2). Used as the correct answer (oracle).
  2. divide_conquer  - splits the points in half, O(n log n). The main algorithm.

Input : a list of n >= 2 points (x, y), numbers only.
Output: (dist2, i, j, comparisons)
        dist2       = smallest SQUARED distance
        i, j        = indexes of the two points (i < j)
        comparisons = how many distances were calculated

Rules:
  - Duplicate points are allowed. Two equal points give distance 0.
  - If several pairs tie, any one of them is a correct answer.
  - Fewer than 2 points, or a coordinate that is not a finite number -> ValueError.

We compare squared distances (dx*dx + dy*dy) so we never need a square root
while searching. The real distance is sqrt(dist2), taken once at the end.
"""
import math


def validate(points):
    """Check the input. Raise ValueError if it is not valid."""
    if len(points) < 2:
        raise ValueError("need at least 2 points")
    for p in points:
        if len(p) != 2:
            raise ValueError("each point needs exactly 2 coordinates: %r" % (p,))
        for c in p:
            if isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c):
                raise ValueError("bad coordinate in point %r" % (p,))


def dist2(a, b):
    """Squared distance between points a and b."""
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


# ------------------------------------------------------------------ 1. brute force
def brute_force(points):
    """Check every pair of points. n(n-1)/2 comparisons."""
    validate(points)
    n = len(points)
    best, bi, bj = math.inf, -1, -1
    comparisons = 0
    for a in range(n):
        for b in range(a + 1, n):
            comparisons += 1
            d = dist2(points[a], points[b])
            if d < best:
                best, bi, bj = d, a, b
    return best, bi, bj, comparisons


# ------------------------------------------------------------------ 2. divide and conquer
def divide_conquer(points):
    """
    1. Sort the points by x once.
    2. Split them in half at the middle x (a vertical line).
    3. Solve the left half and the right half (recursion).
    4. delta = the better of the two answers.
    5. Check the 'strip': points closer than delta to the line,
       sorted by y. Each point only needs to be compared with the
       next few points above it (at most 7).
    """
    validate(points)
    # keep the original index with each point: (x, y, index)
    px = sorted((p[0], p[1], k) for k, p in enumerate(points))

    # duplicate rule: equal points end up next to each other after sorting
    for a in range(len(px) - 1):
        if px[a][:2] == px[a + 1][:2]:
            i, j = sorted((px[a][2], px[a + 1][2]))
            return 0, i, j, a + 1

    counter = [0]   # a list so the recursive function can change it
    best, i, j, _ = _solve(px, counter)
    i, j = sorted((i, j))
    return best, i, j, counter[0]


def _solve(px, counter):
    """px is sorted by x. Returns (best, i, j, points sorted by y)."""
    n = len(px)

    # small case: just use brute force
    if n <= 3:
        best, bi, bj = math.inf, -1, -1
        for a in range(n):
            for b in range(a + 1, n):
                counter[0] += 1
                d = dist2(px[a], px[b])
                if d < best:
                    best, bi, bj = d, px[a][2], px[b][2]
        return best, bi, bj, sorted(px, key=lambda p: p[1])

    # divide
    mid = n // 2
    mid_x = px[mid][0]
    best, bi, bj, left_y = _solve(px[:mid], counter)
    r_best, r_i, r_j, right_y = _solve(px[mid:], counter)
    if r_best < best:
        best, bi, bj = r_best, r_i, r_j

    # merge the two y-sorted lists (like merge sort), so we never re-sort
    py = []
    a = b = 0
    while a < len(left_y) and b < len(right_y):
        if left_y[a][1] <= right_y[b][1]:
            py.append(left_y[a])
            a += 1
        else:
            py.append(right_y[b])
            b += 1
    py += left_y[a:] + right_y[b:]

    # strip: points whose distance to the middle line is less than delta
    strip = [p for p in py if (p[0] - mid_x) ** 2 < best]
    for s in range(len(strip)):
        t = s + 1
        # stop as soon as the y gap is already too big
        while t < len(strip) and (strip[t][1] - strip[s][1]) ** 2 < best:
            counter[0] += 1
            d = dist2(strip[s], strip[t])
            if d < best:
                best, bi, bj = d, strip[s][2], strip[t][2]
            t += 1

    return best, bi, bj, py
