# CS 143 — Nearest Pair in a Large Coordinate Set (DSA II)

Find the two closest points out of n points on a map, using **brute force** (O(n²)) and **divide and conquer** (O(n log n)).

## What is where

| Folder / file | What it is |
|---|---|
| `src/closest_pair.py` | The two algorithms: `brute_force` and `divide_conquer` |
| `src/generators.py` | Makes test points (random, all on one vertical line, a grid) |
| `src/cli.py` | Reads points from a file and prints the closest pair |
| `src/compare.py` | Makes random points and runs both algorithms side by side |
| `tests/test_closest_pair.py` | 12 correctness tests |
| `tests/data/` | Small input files + `expected_outputs.md` (answer key) |
| `bench/benchmark.py` | Speed test: writes `results/*.csv` |
| `bench/plot.py` | Draws the 2 graphs |
| `results/` | Measured times (`summary.csv`, `raw_timings.csv`), computer info, graphs |
| `report/` | Design and analysis report, slide outline |

## How to run

Run all tests:
```bash
python3 -m unittest discover -s tests -v
```

Run each test file (use `--algo brute` instead of `--algo dc` for brute force):

The 6-point hand-worked example. Expected: #0 (2, 3) and #5 (3, 4), distance 1.414214
```bash
python3 src/cli.py tests/data/sample6.txt --algo dc
```

Duplicate points. Expected: #0 (1, 1) and #2 (1, 1), distance 0
```bash
python3 src/cli.py tests/data/duplicates.txt --algo dc
```

Only 1 point. Expected: `invalid input: need at least 2 points`
```bash
python3 src/cli.py tests/data/invalid_one_point.txt --algo dc
```

A NaN coordinate. Expected: `invalid input: bad coordinate in point (1, nan)`
```bash
python3 src/cli.py tests/data/invalid_nan.txt --algo dc
```

Random points, both algorithms side by side (number of points is optional, default 1000):
```bash
python3 src/compare.py 1000
```

Re-run the speed test (about 1–2 minutes, overwrites `results/`):
```bash
python3 bench/benchmark.py
```

To undo the speed test and get back the original results:
```bash
git checkout -- results/
```

Redraw the graphs. First install matplotlib (only once):
```bash
python3 -m pip install --user matplotlib
```

Then draw the 2 graphs into `results/`:
```bash
python3 bench/plot.py
```

## Main result

| n | Brute force | Divide and conquer |
|---|---|---|
| 2,000 | 315 ms | 9.4 ms (34× faster) |
| 100,000 | ~13 min (estimated) | 0.67 s |
