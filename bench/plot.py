"""Draw graphs from results/summary.csv.  Needs matplotlib:
    pip install matplotlib
    python3 bench/plot.py
"""
import csv
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
LABEL = {"brute": "Brute force O(n²)", "dc": "Divide & conquer O(n log n)",
         "grid": "Grid hashing O(n) expected"}
COLOR = {"brute": "#d1495b", "dc": "#2e86ab", "grid": "#3a9e5c"}

rows = list(csv.DictReader(open(os.path.join(RES, "summary.csv"))))
data = defaultdict(lambda: defaultdict(list))
for r in rows:
    data[r["dataset"]][r["algorithm"]].append(
        (int(r["n"]), float(r["median_s"]), int(r["comparisons"]), int(r["grid_ops"] or 0)))

# 1. runtime vs n (log-log), uniform data
fig, ax = plt.subplots(figsize=(7, 4.5))
for alg, pts in data["uniform"].items():
    pts.sort()
    ax.loglog([p[0] for p in pts], [p[1] for p in pts], "o-", label=LABEL[alg], color=COLOR[alg])
ax.set_xlabel("number of points n"); ax.set_ylabel("median runtime (s)")
ax.set_title("Runtime vs n, uniform random points (log-log)")
ax.grid(True, which="both", alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(RES, "fig1_runtime_loglog.png"), dpi=150)

# 2. normalised time:  t / (n log2 n)  for dc, t / n for grid -> flat line = matches theory
import math  # noqa: E402
fig, ax = plt.subplots(figsize=(7, 4.5))
for alg in ("dc", "grid"):
    pts = sorted(data["uniform"][alg])
    pts = [p for p in pts if p[0] >= 256]
    if alg == "dc":
        y = [p[1] / (p[0] * math.log2(p[0])) * 1e9 for p in pts]; lab = "D&C: t / (n log n)  [ns]"
    else:
        y = [p[1] / p[0] * 1e9 for p in pts]; lab = "Grid: t / n  [ns]"
    ax.semilogx([p[0] for p in pts], y, "o-", label=lab, color=COLOR[alg])
ax.set_xlabel("n"); ax.set_ylabel("normalised time (ns)")
ax.set_title("Does observed growth match the theory? (flat = yes)")
ax.grid(True, alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(RES, "fig2_normalised.png"), dpi=150)

# 3. D&C across datasets (stress test)
fig, ax = plt.subplots(figsize=(7, 4.5))
for ds, st in (("uniform", "o-"), ("clustered", "s-"), ("vertical_line", "^-"), ("lattice", "d-")):
    pts = sorted(data[ds]["dc"])
    ax.loglog([p[0] for p in pts], [p[1] for p in pts], st, label=ds)
ax.set_xlabel("n"); ax.set_ylabel("median runtime (s)")
ax.set_title("Divide & conquer on different input shapes")
ax.grid(True, which="both", alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(RES, "fig3_dc_datasets.png"), dpi=150)

# 4. small-n crossover
fig, ax = plt.subplots(figsize=(7, 4.5))
for alg, pts in data["uniform"].items():
    pts = sorted(p for p in pts if p[0] <= 512)
    ax.plot([p[0] for p in pts], [p[1] * 1e6 for p in pts], "o-", label=LABEL[alg], color=COLOR[alg])
ax.set_xscale("log", base=2); ax.set_yscale("log")
ax.set_xlabel("n"); ax.set_ylabel("median runtime (µs)")
ax.set_title("Small inputs: where brute force is still competitive")
ax.grid(True, which="both", alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(RES, "fig4_small_n_crossover.png"), dpi=150)
print("graphs written to", RES)
