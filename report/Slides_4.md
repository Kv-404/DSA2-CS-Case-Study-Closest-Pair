# Four slides

---
## Slide 1 — Problem
**Nearest Pair in a Large Coordinate Set** · CS 143 · Karamveer Singh Qaumi (150096725031)
- Find the two closest points on a map.
- Brute force needs about 5 billion checks at n = 100,000 (~13 min in Python). Divide & conquer: 0.67 s.
- Rules: duplicates allowed (distance 0) · any tied pair is correct · fewer than 2 points, NaN or text → error.
- Squared distances, so no square root while searching.

---
## Slide 2 — Design
| | Brute force | **Divide & conquer** |
|---|---|---|
| Idea | Check every pair | Sort by x, split in half, solve each half, check the strip |
| Time | O(n²) | **O(n log n)** |
| Job | Correct answer | Main method |
- Merging the y-sorted halves (like merge sort) avoids sorting again.
- At most 7 checks per point in the strip.

---
## Slide 3 — Evidence (Apple M4, Python 3.9.6, median of 5 runs)
- D&C is 34× faster than brute force at n = 2,000.
- When n doubles: brute force time ×4, D&C time ×2.2.
- All 18 D&C results match brute force (0 failures).
- Brute force wins only for n ≤ 32.
- Graph: `results/fig1_runtime.png`.

---
## Slide 4 — Recommendation
- **Use divide & conquer** (brute force below 32 points): guaranteed O(n log n).
- Hardest input (all points on one vertical line) is only 14% slower.
- Limitation: generated points, Python only.
- Follow-up: real map data (OpenStreetMap).
