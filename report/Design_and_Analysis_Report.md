# CS 143 — Nearest Pair in a Large Coordinate Set

| | |
|---|---|
| Course | Data Structures and Algorithms II · B.Tech CSE 2025-29 · Semester III, Sprint II |
| Student | Karamveer Singh Qaumi (Roll 150096725031) |
| Topic | Divide and conquer, geometry, sorting |

**Main result:** divide and conquer finds the closest pair among 100,000 points in 0.67 seconds. Brute force would need about 13 minutes for the same input.

Part A explains the design. Part B shows the measurements. All numbers come from `results/summary.csv`, made by `bench/benchmark.py`.

# Part A — Design

## 1. The problem

A mapping app has n points on a flat map. We must find the two points that are closest to each other. Checking every pair takes n(n−1)/2 checks, which is too slow when n is large.

**Input:** a list of n points `(x, y)`. Coordinates are whole numbers or decimals. In a file: first line is n, then one line `x y` per point.

**Output:** `(dist2, i, j, comparisons)`

- `dist2` = the smallest **squared** distance
- `i`, `j` = positions of the two points in the input (i < j)
- `comparisons` = how many distances were calculated

**Rules (validation and special cases):**

| Rule | What happens |
|---|---|
| Fewer than 2 points | Error (`ValueError`) |
| A coordinate is not a finite number (NaN, infinity, text) | Error (`ValueError`) |
| Two points are the same (duplicates) | Allowed. Distance is 0, and the search stops early. |
| Several pairs share the smallest distance (ties) | Any one of them is a correct answer. |

**Correctness checks (invariants) used in the code and tests:**

1. The returned pair really has the returned distance: dist2 = (xᵢ − xⱼ)² + (yᵢ − yⱼ)².
2. Divide and conquer gives the same dist2 as brute force on every test.
3. Each recursive call returns its points sorted by y, which the strip step needs.

**Why squared distances?** The square root does not change which distance is smaller, so we can compare dx² + dy² directly. This skips thousands of square roots and keeps whole-number answers exact. We take one square root at the end, only for printing.

## 2. The two algorithms

| | Brute force | Divide and conquer (main) |
|---|---|---|
| Idea | Check every pair | Split the points in half, solve each half, then check near the middle line |
| Time | O(n²) | O(n log n) |
| Extra memory | O(1) | O(n) |
| Job | The correct answer, used to check D&C | The fast method |

### 2.1 Brute force

Two loops compare every point with every later point and keep the smallest distance. It always does exactly n(n−1)/2 checks.

```
BRUTE(P):
    best = infinity
    for a = 0 to n-1:
        for b = a+1 to n-1:
            d = dist2(P[a], P[b])
            if d < best: best = d, pair = (a, b)
    return best, pair
```

### 2.2 Divide and conquer

1. **Sort** all points by x, once.
2. **Divide:** draw a vertical line at the middle point. Left half and right half have about n/2 points each.
3. **Conquer:** solve each half the same way (recursion). With 3 or fewer points, just use brute force.
4. **Combine:** δ = the smaller of the two answers. A closer pair can only cross the line, so look at the **strip**: points less than δ away from the line.
5. Go through the strip from bottom to top (sorted by y). Compare each point only with the points just above it, and stop when the y gap is δ or more. This is at most 7 checks per point.

```
CLOSEST(P):
    Px = P sorted by x
    if two neighbours in Px are equal: return 0     # duplicate rule
    return SOLVE(Px)

SOLVE(Px):                       # returns best, pair, points sorted by y
    if size <= 3: brute force
    mid = size / 2;  line = Px[mid].x
    left  = SOLVE(Px[0 .. mid-1])
    right = SOLVE(Px[mid .. end])
    best  = smaller of left and right
    Py    = MERGE(left.Py, right.Py) by y            # like merge sort
    strip = points in Py with (x - line)² < best
    for each point s in strip:
        for the next points t above s while (t.y - s.y)² < best:
            best = min(best, dist2(s, t))
    return best, pair, Py
```

**Why keep the points sorted?**

- **Sorted by x** lets us split at the middle in one step, so the halves are equal and the recursion is only log n levels deep.
- **Sorted by y** lets the strip loop stop early. We get y-order for free by **merging** the two halves' lists, like merge sort, so we never sort again inside the recursion.

## 3. Why divide and conquer is correct

The closest pair is in one of three places:

1. **Both points on the left:** the left recursive call finds it.
2. **Both points on the right:** the right recursive call finds it.
3. **One on each side of the line:** both points are less than δ from the line, so both are in the strip. Their y gap is also less than δ, so the strip loop reaches the second point before it stops. So the strip check finds it.

The smallest of the three answers is the real answer. With 3 or fewer points, brute force checks every pair, so the base case is correct too.

**Why at most 7 checks per point in the strip?** Look at a δ × 2δ box above a point, centred on the line. Cut it into 8 small squares of size δ/2. Two points in the same small square would be closer than δ, which is impossible on one side. So at most 8 points fit in the box: the point itself plus 7 others.

### Worked example (by hand)

Points: P0(2,3), P1(12,30), P2(40,50), P3(5,1), P4(12,10), P5(3,4)

1. Sort by x: (2,3) (3,4) (5,1) | (12,10) (12,30) (40,50). The middle line is x = 12.
2. Left half: d²(P0,P5) = 1 + 1 = **2**, d²(P0,P3) = 13, d²(P5,P3) = 13. Best = 2.
3. Right half: d²(P4,P1) = 400, d²(P4,P2) = 2384, d²(P1,P2) = 1184. Best = 400.
4. δ² = 2. The strip holds (12,10) and (12,30). Their y gap² = 400 is not less than 2, so no check is needed.
5. **Answer: P0(2,3) and P5(3,4), d² = 2, distance = 1.414.** The program prints the same answer for `tests/data/sample6.txt`.

## 4. Time and space

| | Brute force | Divide and conquer |
|---|---|---|
| Preparation | none | Sort by x once: O(n log n) |
| Main work | n(n−1)/2 checks: O(n²) | T(n) = 2T(n/2) + O(n) = O(n log n) |
| Worst case | O(n²) | O(n log n) for every input |
| Extra memory | O(1) | O(n) for the sorted and merged lists |
| Getting the answer pair | O(1): the loop keeps the indexes | O(1): each point carries its original index |

The recurrence T(n) = 2T(n/2) + O(n) is the same as merge sort: two half-size problems plus linear work for the merge and the strip.

# Part B — Results

## 5. How I tested and measured

**Correctness tests** (`tests/test_closest_pair.py`, 12 tests, all pass):

| Type | Cases |
|---|---|
| Normal | Hand-worked example, 2 points, 100 random point sets, negative and decimal numbers |
| Boundary | Duplicate points, points in a straight line, many equal distances (grid of points), closest pair crossing the middle line, ties |
| Invalid | Empty list, 1 point, NaN, infinity, 3 coordinates, text instead of a number |
| Operation counts | Brute force does exactly n(n−1)/2 checks; D&C does far fewer |

Small input files with expected answers are in `tests/data/` (`expected_outputs.md` is the answer key).

**Speed tests** (`bench/benchmark.py`):

| Setting | Value |
|---|---|
| Computer | Apple M4, macOS, Python 3.9.6 |
| Sizes | n = 8 to 100,000 (13 sizes) |
| Data sets | `uniform` (random points) and `vertical_line` (all x = 0, the hardest case for D&C) |
| Repeats | 5 runs each; the **median** is reported, min and max are kept |
| Timer | `time.perf_counter` |
| Memory | Peak memory with `tracemalloc` |
| Check | Every D&C answer compared with brute force for n ≤ 2,000 |
| Same input | Fixed seed 42, so anyone can repeat the test and get the same points |

That is 44 configurations and 220 timed runs. All 18 D&C results that could be checked against brute force matched (0 failures).

## 6. Results table

At 2,000 points, divide and conquer is about 34 times faster than brute force. Times are the median of 5 runs, in milliseconds.

| Data set | n | Brute force (ms) | D&C (ms) | D&C distance checks | D&C peak memory (KB) | Correct? |
|---|---|---|---|---|---|---|
| uniform | 8 | 0.008 | 0.018 | 7 | 0 | Pass |
| uniform | 32 | 0.085 | 0.079 | 28 | 1 | Pass |
| uniform | 64 | 0.311 | 0.184 | 67 | 2 | Pass |
| uniform | 500 | 19.5 | 1.90 | 548 | 20 | Pass |
| uniform | 1,000 | 77.2 | 4.23 | 1,128 | 46 | Pass |
| uniform | 2,000 | 315.3 | 9.37 | 2,292 | 97 | Pass |
| uniform | 10,000 | – | 53.2 | 12,942 | 1,023 | not checked |
| uniform | 100,000 | – | 669.7 | 142,339 | 11,321 | not checked |
| vertical_line | 2,000 | 297.3 | 10.3 | 1,283 | 110 | Pass |
| vertical_line | 100,000 | – | 760.3 | 101,246 | 11,979 | not checked |

A dash means brute force was skipped because it is too slow. Brute force uses almost no extra memory. The full table is `results/summary.csv` (44 rows) and every single run is in `results/raw_timings.csv` (220 rows). For n ≥ 1,000 the 5 runs differed by less than 5%.

## 7. Graphs

### Graph 1 — Brute force vs divide and conquer

![Graph 1](../results/fig1_runtime.png)

Both axes use a log scale, so the steeper line grows faster. Brute force is steep: when n doubles from 1,000 to 2,000, its time grows 4 times (77 → 315 ms), exactly what n² predicts. Divide and conquer grows only 2.2 times (4.2 → 9.4 ms), which matches n log n. Below about 32 points the lines cross, and brute force is faster.

### Graph 2 — Divide and conquer on its hardest input

![Graph 2](../results/fig2_dc_hard_input.png)

The two lines are parallel, so D&C stays O(n log n) even when all points are on one vertical line. That input is about 14% slower at 100,000 points (760 ms against 670 ms).

As a check of the theory, D&C time divided by n log₂ n stays almost constant, between 395 and 427 nanoseconds for n = 1,000 to 100,000. A constant value means the growth really is n log n.

## 8. What I found

**Main operation.** For brute force the main work is distance checks: n(n−1)/2 of them. For divide and conquer it is not: it does only about 1.4n distance checks (142,339 for 100,000 points). Most of its time goes into sorting and copying lists (splitting, merging and building the strip). So to make D&C faster, we should move less data, not do fewer distance checks.

**Unexpected result.** The vertical line needs *fewer* distance checks than random points (about 1.0n against 1.4n), but it is 14% *slower*. The reason: every point is on the middle line, so every point passes the strip filter at every level. The strip lists are as big as possible, and list building is the expensive part. This matches the point above.

**Input that stresses D&C:** all points on one vertical line (`vertical_line`).

**Input that favours the brute-force baseline:** very small inputs. At 8 points brute force takes 0.008 ms and D&C 0.018 ms, because recursion and list copying cost more than the 28 checks they save.

**Different answers on ties.** For the 4 corners of a square, `[(0,0), (1,0), (0,1), (1,1)]`, four pairs tie at d² = 1. Brute force returns points (0, 1) and D&C returns points (0, 2). Both distances are 1, so both answers are correct. The cause is a different tie-breaking order (brute force goes by index, D&C goes by sorted x), not a bug. The rules in section 1 say any tied pair is correct.

## 9. Guarantees and recommendation

**What D&C guarantees:** the exact smallest distance, in O(n log n) time, for every input of finite numbers. For whole numbers the answer is exact.

**What it does not guarantee:**

- Which pair is returned when there is a tie.
- Correct results for points on a globe (latitude and longitude need a different distance formula).
- Fast updates when points are added or removed later.
- The same speed on another computer or language. My times are for this Mac and Python only.

**Theory vs what I measured:**

| | Theory | Measured |
|---|---|---|
| Brute force | n² | n ×2 → time ×4.1 |
| Divide and conquer | n log n | n ×2 → time ×2.2; time ÷ (n log n) almost constant |
| Strip checks | at most 7n | about 1.0n to 1.4n |

**Recommendation:** use **divide and conquer** for the mapping task. It handled 100,000 points in 0.67 seconds, where brute force would need about 13 minutes (315 ms × (100,000 / 2,000)²). Its speed is guaranteed for every input. For very small inputs (under about 32 points), brute force is enough.

**Limitation:** all tests used generated points and Python only. Real map data in latitude and longitude would need to be converted to flat coordinates first.

**Follow-up experiment:** run both methods on real map points (for example, OpenStreetMap locations in one city) to see whether the results hold on real data.
