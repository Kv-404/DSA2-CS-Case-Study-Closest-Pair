"""Make test points. The same seed always gives the same points."""
import random


def uniform(n, seed, size=10**6):
    """Normal case: random whole-number points in a size x size square."""
    r = random.Random(seed)
    return [(r.randint(0, size), r.randint(0, size)) for _ in range(n)]


def vertical_line(n, seed):
    """Hard case for divide and conquer: every point has x = 0,
    so every point falls inside the strip."""
    r = random.Random(seed)
    return [(0, y) for y in r.sample(range(10**7), n)]


def lattice(n):
    """Many ties: a square grid with step 1, so many pairs have distance 1."""
    side = int(n ** 0.5) + 1
    return [(x, y) for x in range(side) for y in range(side)][:n]
