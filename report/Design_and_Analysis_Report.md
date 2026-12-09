# Case Study 143 — Nearest Pair in a Large Coordinate Set

**Course:** Data Structures and Algorithms II · B.Tech CSE 2025-29 · Semester III, Sprint II
**Student:** Karamveer Singh Qaumi (Roll 150096725031)
**Topic:** Divide and conquer, geometry, sorting

> Part A is the **Algorithm Design Document**. Part B is the **Analytical Report** (5–7 pages when exported to PDF).
> All numbers come from `results/summary.csv` and `results/raw_timings.csv`, produced by `bench/benchmark.py`.

---

# PART A — ALGORITHM DESIGN DOCUMENT

## 1. Problem definition

A mapping exercise gives *n* points in the plane. Find the two points with the smallest Euclidean distance.
Checking every pair costs n(n−1)/2 distance checks — 20 billion for n = 200 000. We need something faster.

### 1.1 Input
* A list of *n* points `(x, y)`. Coordinates are `int` or `float`.
* File format for the CLI: first line `n`, then `n` lines `x y`.

### 1.2 Output
`Result(dist2, i, j, comparisons)`
* `dist2` — the minimum **squared** distance.
* `i < j` — the original (0-based) indices of one pair that reaches `dist2`.
* `comparisons` — number of distance evaluations (operation count for analysis).
* `dist` = √dist2 is computed only once, when printed.

### 1.3 Constraints and assumptions

| # | Assumption | Why |
|---|---|---|
| A1 | n ≥ 2 | A pair needs two points. |
| A2 | Coordinates are finite numbers | NaN breaks every comparison (`NaN < x` is always false). |
| A3 | Integer input → exact answer | Squared distances of ints are ints: no rounding at all. |
| A4 | Float input → IEEE-754 rounding | Two pairs whose distances differ by < 1 ulp may tie. |
| A5 | Points fit in memory | n up to ~10⁶ in CPython on a laptop. |
| A6 | Points are static | No inserts/deletes after the query (offline problem). |

### 1.4 Duplicate-point behaviour (required by the case)
Duplicates are **allowed**. Two identical points are a valid pair with `dist2 = 0`.
Because 0 is the smallest possible distance, both fast algorithms **stop early** as soon as they see a duplicate.

### 1.5 Tie-breaking rule
If several pairs share the minimum distance, **any one of them is correct**. We judge correctness by `dist2` only,
plus a check that the returned pair really has that distance. Reason: forcing "smallest index pair" would cost extra
work in D&C and does not matter for the map task. (See §B.6 on why different algorithms return different pairs.)

### 1.6 Validation rules (run before any algorithm)

| Rule | Check | On failure |
|---|---|---|
| V1 | n ≥ 2 | `ValueError` |
| V2 | each point has exactly 2 coordinates | `ValueError` |
| V3 | each coordinate is a finite int/float (not bool, not str, not NaN/inf) | `ValueError` |

### 1.7 Correctness invariants

| Invariant | Statement | Where it is checked |
|---|---|---|
| **I1** | After `_rec(P)` returns, `best` = min squared distance among points of P. | Induction proof §3; tested against brute force. |
| **I2** | `_rec(P)` returns P sorted by y (merge-sort invariant). | Required by the strip scan; tested indirectly. |
| **I3** | The returned pair (i, j) satisfies `d²(p_i, p_j) = dist2` and `i < j`. | Asserted in every test. |
| **I4** | Grid: every inserted point is in the cell `⌊x/δ⌋, ⌊y/δ⌋` for the **current** δ. | Grid is rebuilt every time δ shrinks. |
| **I5** | Fast result `dist2` = brute-force `dist2` on every instance with n ≤ 3200. | 270+ test instances + all benchmark runs. |

### 1.8 Why squared distances
`d² = dx² + dy²` keeps the order of distances (√ is monotonic) so comparisons give the same answer.
It saves *n log n* square roots and — more importantly — keeps integer input exact.
The strip test `(x − mid)² < δ²` and the y-break `(Δy)² < δ²` are also done squared.

---

## 2. Algorithms and data structures

| Approach | Data structure | Time | Extra space | Role |
|---|---|---|---|---|
| Brute force | plain list | Θ(n²) always | O(1) | Oracle (reference answer) |
| **Divide & conquer** (primary) | array sorted by x; y-sorted lists built by **merge** | **Θ(n log n) worst case** | O(n) per level, O(n log n) total allocated, O(n) live | Main method |
| Grid hashing (alternative) | **hash map** cell → list of points; random order | **O(n) expected**, O(n²) worst case | O(n) | Faster when data is spread out |

### 2.1 Brute force
```
BRUTE(P):
    best ← ∞
    for a in 0..n-1:
        for b in a+1..n-1:
            d ← dx² + dy²
            if d < best: best, pair ← d, (a, b)
    return best, pair
```
Exactly n(n−1)/2 evaluations (test `test_brute_counts_all_pairs` confirms).

### 2.2 Divide and conquer (Shamos–Hoey)
```
CLOSEST(P):
    Px ← sort P by (x, y)                       # O(n log n), once
    if two neighbours in Px are equal: return 0   # duplicate rule
    return REC(Px)

REC(Px):                                     # returns (δ², pair, Py)
    if |Px| ≤ 3: brute force; return with Py = sort by y
    mid ← |Px| / 2 ;  ℓ ← Px[mid].x           # vertical dividing line
    (δL, L, Ly) ← REC(Px[0..mid))
    (δR, R, Ry) ← REC(Px[mid..n))
    δ² ← min(δL, δR)
    Py ← MERGE(Ly, Ry) by y                  # O(n) — no re-sorting
    S  ← [p in Py where (p.x − ℓ)² < δ²]      # the strip, still y-sorted
    for s in 0..|S|-1:
        t ← s+1
        while t < |S| and (S[t].y − S[s].y)² < δ²:     # ≤ 7 iterations
            δ² ← min(δ², d²(S[s], S[t]))
            t ← t+1
    return δ², pair, Py
```

**Why keep points ordered by coordinate?** (asked in the hints)
* **Order by x** lets us split at the median in O(1) and guarantees both halves have ≈ n/2 points → depth log n.
* **Order by y** lets the strip loop *stop early*: once Δy ≥ δ every later point is even further. Without y-order we would
  need to sort the strip at every level → T(n) = 2T(n/2) + O(n log n) = O(n log² n).
  We get y-order for free by **merging** the children's y-lists, exactly like merge sort.

### 2.3 Grid hashing (randomised incremental — Rabin / Khuller–Matias)
```
GRID(P, seed):
    shuffle P with seed
    δ² ← d²(P0, P1);  build grid with side δ from {P0, P1}
    for k = 2..n-1:
        look in the 3×3 cells around Pk; compute d² to each point there
        if a smaller δ was found: rebuild grid with side δ from P0..Pk
        else: insert Pk in its cell
```
* Any point closer than δ must be in the 3×3 block (cell side = δ).
* Each cell holds ≤ 4 points (else two would be closer than δ) → O(1) work per point.
* Random order ⇒ P(rebuild at step k) ≤ 2/k ⇒ expected rebuild cost Σ k·2/k = O(n).

---

## 3. Correctness reasoning (D&C)

**Claim.** `REC(Px)` returns the minimum squared distance of Px. Proof by strong induction on n = |Px|.

* **Base (n ≤ 3):** brute force checks every pair.
* **Step:** the closest pair (p, q) is either (a) both left, (b) both right, or (c) split across the line ℓ.
  (a) and (b) are correct by the induction hypothesis, so δ = min(δL, δR) is correct unless (c) is closer.
  In case (c), d(p, q) < δ ⇒ |p.x − ℓ| < δ and |q.x − ℓ| < δ ⇒ both are in the strip S.
  Also |p.y − q.y| < δ, so in y-order q is reached before the `while` loop breaks.
  Hence the strip scan finds (p, q). ∎

**Why ≤ 7 strip comparisons per point (packing argument).** Look at the δ × 2δ rectangle above p, centred on ℓ.
Split it into eight δ/2 × δ/2 squares. Two points in one square would be < δ apart, but each square lies wholly on one
side, where all points are ≥ δ apart. So ≤ 8 points fit, i.e. ≤ 7 besides p. Our data agree: for uniform data
D&C does **1.4 n** distance evaluations, far below the 7n bound.

**Equal x on both sides.** Points with x = ℓ can land in either half (we split by index, not by value).
That is still correct: the proof only needs every left point to have x ≤ ℓ and every right point x ≥ ℓ.
The `vertical_line` data set (all x = 0) tests exactly this.

## 4. Hand-worked example
Points: P0(2,3) P1(12,30) P2(40,50) P3(5,1) P4(12,10) P5(3,4)

1. Sort by x: (2,3)₀ (3,4)₅ (5,1)₃ | (12,10)₄ (12,30)₁ (40,50)₂ ; ℓ = 12.
2. Left (3 points, brute): d²(0,5)=1+1=**2**, d²(0,3)=9+4=13, d²(5,3)=4+9=13 → δL² = 2.
3. Right (3 points, brute): d²(4,1)=400, d²(4,2)=784+1600=2384, d²(1,2)=784+400=1184 → δR² = 400.
4. δ² = 2. Strip: points with (x−12)² < 2 → (12,10), (12,30). Their Δy² = 400 ≥ 2 → no check.
5. Answer: **d² = 2, d = 1.414, pair #0 (2,3) – #5 (3,4).** CLI output matches (see `tests/data/expected_outputs.md`).

## 5. Complexity

| | Brute | D&C | Grid |
|---|---|---|---|
| Pre-processing | – | sort by x: O(n log n) | shuffle: O(n) |
| Main work | n(n−1)/2 = Θ(n²) | T(n)=2T(n/2)+O(n) ⇒ O(n log n) | O(n) expected |
| Worst case | Θ(n²) | **Θ(n log n)** (guaranteed) | O(n²) (very unlucky shuffle) |
| Extra memory | O(1) | O(n) live (+ slices) | O(n) dict + lists |
| Output reconstruction | O(1): indices tracked | O(1): original index carried in each record | O(1) |

---

# PART B — ANALYTICAL REPORT

## B.1 Experimental setup (reproducible)

| Item | Value |
|---|---|
| Hardware | Apple M4, macOS 27.2.1 (arm64) |
| Software | CPython 3.9.6, no third-party libs in the algorithms |
| Timer | `time.perf_counter`, garbage collector off while timing |
| Repeats | 5 per (data set, n, algorithm); **median** reported, min/max kept in CSV |
| Memory | Peak Python allocation by `tracemalloc`, separate run (n ≤ 50 000) |
| Inputs | Generated with fixed seed 42 by `src/generators.py` |
| Correctness | Every fast result compared to brute force (n ≤ 3200) or to the other fast method (n > 3200) |
| Re-run | `python3 bench/benchmark.py && python3 bench/plot.py` (≈ 2 min) |

**Data sets**

| Name | Class | What it stresses |
|---|---|---|
| `uniform` | normal | Integer points uniform in [0, 10⁶]² |
| `clustered` | realistic | 10 Gaussian "towns" (σ = 2000) — real map data is clumpy |
| `vertical_line` | adversarial for D&C | All x equal → every point is in every strip |
| `lattice` | adversarial for ties | Square grid: thousands of pairs tie at d = 1 |
| test-only | boundary / invalid | duplicates, all-identical, collinear, split-line pair, 10¹² coords, NaN, n < 2, wrong types |

## B.2 Results table (median of 5 runs, seconds)

| Data set | n | Brute | D&C | Grid | D&C dist. evals | Grid cell ops | Peak mem D&C / Grid (KB) | Correct |
|---|---|---|---|---|---|---|---|---|
| uniform | 32 | 0.000078 | 0.000081 | 0.000076 | 28 | 377 | 2 / 5 | ✅ |
| uniform | 64 | 0.000305 | 0.000195 | 0.000117 | 67 | 727 | 3 / 6 | ✅ |
| uniform | 1 000 | 0.0840 | 0.00396 | 0.00166 | 1 128 | 11 274 | 54 / 205 | ✅ |
| uniform | 3 200 | 0.780 | 0.0138 | 0.00604 | 4 392 | 39 617 | 321 / 1 443 | ✅ |
| uniform | 10 000 | – | 0.0502 | 0.0156 | 12 942 | 107 362 | 1 519 / 2 587 | ✅ |
| uniform | 50 000 | – | 0.289 | 0.0826 | 70 975 | 534 452 | 8 589 / 14 482 | ✅ |
| uniform | 200 000 | – | 1.444 | 0.520 | 284 208 | 2 413 768 | – | ✅ |
| clustered | 200 000 | – | 0.969 | 0.848 | 282 723 | 3 181 462 | – | ✅ |
| vertical_line | 3 200 | 0.765 | 0.0155 | 0.00503 | 3 111 | 35 500 | 322 / 703 | ✅ |
| vertical_line | 200 000 | – | 1.605 | 0.347 | 202 163 | 2 007 254 | – | ✅ |
| lattice | 3 200 | 0.762 | 0.0136 | 0.00661 | 2 944 | 32 049 | 321 / 617 | ✅ |
| lattice | 200 000 | – | 1.264 | 0.727 | 193 216 | 2 000 385 | – | ✅ |

Full table: `results/summary.csv` (192 rows). Raw runs: `results/raw_timings.csv` (960 rows). **0 FAIL rows.**
Run-to-run spread (max−min)/median was under 6 % for n ≥ 1000, except one grid point (11.7 % at n = 100 000).

## B.3 Graphs and what they show

**Figure 1 – `results/fig1_runtime_loglog.png` (runtime vs n, log-log).**
On a log-log plot a power law is a straight line whose slope is the exponent.
Brute force rises with slope ≈ 2 (n ×3.2 → time ×9.3 from 1000 to 3200; 3.2² = 10.2). D&C and grid rise with slope ≈ 1.
At n = 3200 brute force is **56× slower than D&C** and **129× slower than grid**. Extrapolating, brute force at
n = 200 000 would take ≈ 0.78 s × (200 000/3200)² ≈ **50 minutes**; D&C takes 1.4 s.

**Figure 2 – `results/fig2_normalised.png` (does the theory hold?).**
We divide D&C time by n log₂ n. If the bound is right, the line should be flat. It is: **370–410 ns** from n = 1000 to
200 000 (±5 %). So D&C really behaves as Θ(n log n) on this machine.
Grid time ÷ n is *not* perfectly flat: 1.6 µs → 2.6 µs (see B.5 "unexpected result").

**Figure 3 – `results/fig3_dc_datasets.png` (D&C on four input shapes).**
All four lines are parallel — the n log n guarantee holds for every shape. `vertical_line` is ~11 % slower than uniform
(every point enters every strip, so the strip filter keeps all n points), but the y-break still limits the work.
`clustered` is ~33 % *faster*: inside a dense town δ becomes tiny early, so strips are almost empty.

**Figure 4 – `results/fig4_small_n_crossover.png` (small inputs).**
For n ≤ 32 all three take ~80 µs or less and brute force is the **fastest or equal** (n = 8: 6 µs vs 17 µs D&C).
Recursion, slicing and dictionary set-up cost more than the n²/2 = 28 subtractions they save.
D&C overtakes brute force at **n ≈ 32–64**. This is why D&C uses brute force for its base case.

## B.4 Which operation dominates? (Further investigation)

| Algorithm | Dominant work (measured) | Consequence |
|---|---|---|
| Brute | Distance evaluations: exactly n(n−1)/2 | Time ∝ evaluations. Nothing else matters. |
| D&C | **Not** distance evaluations — only ~1.4 n of them. The cost is the initial sort plus **slicing and merging lists at every level** (≈ n log n element moves). | To speed it up, reduce data movement (index arrays, in-place merge, or NumPy), not distance checks. |
| Grid | Hash look-ups: ~10–12 per point (9 probes + insert + rebuilds). Distance evaluations are tiny (79 for 200 000 uniform points!). | Speed depends on dict performance and memory locality, not on geometry. |

So the "main operation" changes with the design. For one-off queries over large point sets, the cheapest operation
per point wins — grid hashing. If the same set is queried many times, or the data are adversarial, the guaranteed bound wins.

## B.5 Unexpected result and its explanation

**Grid time per point grew from 1.6 µs to 2.6 µs** although the algorithm is O(n) expected.
The number of grid operations per point stayed constant (~10.7–12 / point), so the algorithm did no more *work*.
The likely cause is the **memory hierarchy**: at 200 000 points the dict (~15 MB+) no longer fits in fast cache, so each
random look-up is a cache miss. Python dicts also resize (copy everything) at powers of two.
Big-O counts operations, not their cost; at large n the constant changes.

**Second surprise — clustered data shrinks the grid's advantage** (2.8× on uniform, only 1.14× on clustered at
n = 200 000). Clustered points improve δ often in the early random prefix → **more rebuilds** (3.18 M vs 2.41 M grid ops).

## B.6 Input that stresses each method / favours the baseline

| Input | Who suffers | Evidence |
|---|---|---|
| `vertical_line` | D&C: maximal strips. | Slowest D&C data set (1.61 s at 200 k). |
| Clustered / heavy-tailed data | Grid: many rebuilds; also memory. | Grid only 1.14× faster than D&C. |
| Adversarial insertion order (sorted by decreasing distance so δ shrinks every step) | Grid: O(n²) rebuilds. Prevented by the random shuffle; a fixed seed keeps runs reproducible. | Theory (we shuffle, so not reachable without knowing the seed). |
| n ≤ 32 | Favors **baseline**. | Fig. 4: brute force 6 µs vs D&C 17 µs at n = 8. |
| `lattice` (many ties) | Neither in time — but the *returned pair* differs. | All three report d² = 1; pairs differ (below). |

**Discrepancy investigation (tie-breaking).** On the 400-point lattice all three report d² = 1 but return different
pairs: brute force #0–#26 (7,3)–(6,3); D&C #114–#348 (0,1)–(0,0) (the leftmost column, found first in recursion);
grid #29–#98 (10,13)–(10,14) (depends on the shuffle). We reduced this to a 4-point test
`[(0,0),(1,0),(0,1),(1,1)]`: four pairs tie at d² = 1; brute force returns (0,1), D&C and grid return (0,2). Cause: **different tie-breaking rule**, not a bug,
because I3 (pair really has that distance) holds. Resolution: the spec (§1.5) says any minimum pair is valid.

## B.7 What the algorithms guarantee — and what they don't

* **D&C guarantees** the exact minimum in Θ(n log n) for *every* input, assuming finite coordinates and exact
  arithmetic (true for integers; floats can mis-order distances that differ in the last bit).
* **Grid guarantees** the exact minimum always; its O(n) time is only *expected*, over its own random choices,
  not over the input. Worst case is O(n²).
* **Neither** guarantees which pair is returned on ties, handles points on a sphere (map latitude/longitude needs
  great-circle distance — Euclidean on raw lat/long is wrong near the poles), or supports updates (insert/delete).
* **The benchmark** proves behaviour on *this* machine and *these* generators. It does not prove the speed ratio on
  other hardware, in other languages (C++ would shift all constants), or on real map data.

## B.8 Theory vs observation

| | Theory | Observed |
|---|---|---|
| Brute force growth | n² | ×9.3 time for ×3.2 n (expected ×10.2) ✅ |
| D&C growth | n log n | t/(n log n) flat at 370–410 ns ✅ |
| D&C strip work | ≤ 7n evaluations | 1.0n – 1.4n ✅ (bound is loose in practice) |
| Grid growth | n (expected) | Work ∝ n ✅; time/n rises 60 % (cache effects) ⚠️ |
| Pre-processing share | sort = Θ(n log n) | Sorting is part of D&C time; grid's shuffle is O(n) |

## B.9 Recommendation

**For the mapping exercise, use divide and conquer as the default, with brute force for n < 32.**
* It has a *guaranteed* n log n bound — no bad luck, no adversarial input — and needs ~40 % less memory than the grid.
* It handled 200 000 points in ~1.4 s in pure Python (≈ 50 min for brute force).
* If inputs are known to be spread out and speed matters more than a worst-case guarantee, grid hashing is
  1.1–4.6× faster in our tests (least on clustered data) and is a good *optional* fast path.

**Limitation:** all tests use synthetic data and CPython; real GPS data uses latitude/longitude and would need
projection first, and absolute times would be very different in a compiled language.

**Follow-up experiment:** run both methods on a real open dataset (e.g. OpenStreetMap points of interest for one city,
projected to metres), and repeat in C++ or with NumPy to see whether D&C's data-movement cost or the grid's cache
misses dominate when interpreter overhead is removed.
