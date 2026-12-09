# Four-slide presentation (copy into PowerPoint / Google Slides)

---
## Slide 1 — Problem & spec
**Nearest Pair in a Large Coordinate Set** · CS 143 · Karamveer Singh Qaumi (150096725031)
- Input: n ≥ 2 planar points (int/float). Output: min squared distance + one pair (i < j).
- Brute force = n²/2 checks → 20 billion at n = 200 000 (~50 min in Python).
- Rules: duplicates allowed (answer 0, early exit) · ties: any min pair is valid · NaN / n < 2 rejected.
- Squared distances everywhere → exact for integers, no √ until output.
*Visual: scatter of points with the closest pair circled.*

---
## Slide 2 — Design
| | Brute | **Divide & Conquer** | Grid hashing |
|---|---|---|---|
| Idea | all pairs | split at median x, merge y-lists, scan strip | random order, hash cells of side δ |
| Time | Θ(n²) | **Θ(n log n) guaranteed** | O(n) expected |
| Role | oracle | primary | alternative |
- Key trick: y-order comes free from **merging** (no re-sort) → strip scan stops after ≤ 7 points.
*Visual: dividing line + δ-strip diagram.*

---
## Slide 3 — Evidence (Apple M4, CPython 3.9, median of 5)
- n = 3200: brute 0.78 s · D&C 0.014 s (56×) · grid 0.006 s (129×).
- n = 200 000: D&C 1.44 s · grid 0.52 s. All 192 configs correct vs oracle (0 FAIL).
- D&C time / (n log n) flat at 370–410 ns → theory confirmed.
- Brute force wins for n ≤ 32 (overhead); vertical-line input is D&C's worst (+11 %).
*Visual: fig1_runtime_loglog.png + fig2_normalised.png.*

---
## Slide 4 — Recommendation
- **Use D&C** (with brute force for n < 32): guaranteed bound, 40 % less memory than grid.
- Grid is 1.1–4.6× faster on spread data but O(n²) worst case and slower on clusters.
- Limitation: synthetic data, CPython only; real GPS needs projection.
- Follow-up: real OpenStreetMap points + C++/NumPy rerun.
- Links: design doc · source & tests · results/ (CSV + graphs) · full report.
