"""Reproducible test-set generators (every function takes a seed)."""
from __future__ import annotations

import random
from typing import List, Tuple

Point = Tuple[float, float]


def uniform(n: int, seed: int, lo: int = 0, hi: int = 10**6) -> List[Point]:
    """Normal case: integer points uniform in a square."""
    r = random.Random(seed)
    return [(r.randint(lo, hi), r.randint(lo, hi)) for _ in range(n)]


def uniform_float(n: int, seed: int) -> List[Point]:
    r = random.Random(seed)
    return [(r.random(), r.random()) for _ in range(n)]


def clustered(n: int, seed: int, clusters: int = 10) -> List[Point]:
    """Realistic map data: points bunched around a few 'towns'."""
    r = random.Random(seed)
    centres = [(r.uniform(0, 1e6), r.uniform(0, 1e6)) for _ in range(clusters)]
    out = []
    for _ in range(n):
        cx, cy = r.choice(centres)
        out.append((r.gauss(cx, 2000), r.gauss(cy, 2000)))
    return out


def vertical_line(n: int, seed: int) -> List[Point]:
    """Adversarial for D&C: every point has the SAME x -> every point is
    inside every strip, so the strip step does the most work."""
    r = random.Random(seed)
    ys = r.sample(range(10**7), n)
    return [(0, y) for y in ys]


def lattice(n: int, seed: int = 0) -> List[Point]:
    """Many equal minimum distances (ties) - a square grid, step 1."""
    side = int(n ** 0.5) + 1
    pts = [(x, y) for x in range(side) for y in range(side)][:n]
    random.Random(seed).shuffle(pts)
    return pts


def with_duplicates(n: int, seed: int) -> List[Point]:
    pts = uniform(n, seed)
    r = random.Random(seed + 1)
    pts[r.randrange(n)] = pts[r.randrange(n)]
    return pts


def split_boundary(n: int, seed: int) -> List[Point]:
    """Closest pair straddles the median x line (forces the strip to find it)."""
    pts = uniform(n, seed, 0, 10**6)
    pts.sort()
    mid_x = pts[n // 2][0]
    # spread the rest apart then plant a very close pair across the line
    pts = [(x * 10, y * 10) for x, y in pts]
    pts[0] = (mid_x * 10 - 1, 5_000_000)
    pts[1] = (mid_x * 10 + 1, 5_000_000)
    return pts


GENERATORS = {
    "uniform": uniform,
    "clustered": clustered,
    "vertical_line": vertical_line,
    "lattice": lattice,
}
