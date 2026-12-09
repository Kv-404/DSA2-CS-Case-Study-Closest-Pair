# CS 143 — Nearest Pair in a Large Coordinate Set (DSA II)

Find the two closest points out of n points on a map, using **brute force** (O(n²)) and **divide and conquer** (O(n log n)).

## What is where

| Folder / file | What it is |
|---|---|
| `src/closest_pair.py` | The two algorithms: `brute_force` and `divide_conquer` |
| `src/generators.py` | Makes test points (random, all on one vertical line, a grid) |
| `src/cli.py` | Reads points from a file and prints the closest pair |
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

Solve the example file (use `--algo brute` for brute force):
```bash
python3 src/cli.py tests/data/sample6.txt --algo dc
```

Re-run the speed test (about 1–2 minutes, overwrites `results/`):
```bash
python3 bench/benchmark.py
```

Redraw the graphs (needs matplotlib):
```bash
pip install matplotlib
python3 bench/plot.py
```

## Main result

| n | Brute force | Divide and conquer |
|---|---|---|
| 2,000 | 315 ms | 9.4 ms (34× faster) |
| 100,000 | ~13 min (estimated) | 0.67 s |
