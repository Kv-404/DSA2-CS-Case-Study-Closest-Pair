# CS 143 — Nearest Pair in a Large Coordinate Set (DSA-II)

| Deliverable | Where |
|---|---|
| Algorithm design document | `report/Design_and_Analysis_Report.md` — Part A |
| Analytical report (5–7 pages) | same file — Part B |
| Source code | `src/closest_pair.py` (algorithms), `src/generators.py` (test data), `src/cli.py` (I/O) |
| Tests + expected outputs | `tests/test_closest_pair.py`, `tests/data/*.txt`, `tests/data/expected_outputs.md` |
| Benchmark package | `bench/benchmark.py`, `results/raw_timings.csv`, `results/summary.csv`, `results/environment.txt` |
| Graphs | `results/fig1..fig4_*.png` |
| Four slides | `report/Slides_4.md` |

## Run it
```bash
python3 -m unittest discover -s tests -v        # all tests (no libraries needed)
python3 src/cli.py tests/data/sample6.txt --algo dc   # brute | dc | grid
python3 bench/benchmark.py                      # ~2 min, writes results/
pip install matplotlib && python3 bench/plot.py # graphs
```

## Viva prep — be ready to answer
1. Why sort by x *and* keep y-order? (median split; strip early break; merge avoids O(n log² n))
2. Why at most 7 strip comparisons? (8 squares of δ/2 in a δ×2δ box)
3. Why squared distances? (monotonic, exact for ints, no √)
4. Why is grid only *expected* O(n)? (random order → rebuild prob ≤ 2/k)
5. Why did brute force win at n = 8? (constant factors / overhead)
6. Why do the algorithms return different pairs on the lattice? (tie-breaking, not a bug)
