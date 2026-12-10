"""
Draw 2 graphs from results/summary.csv. Needs matplotlib:
    python3 -m pip install --user matplotlib
    python3 bench/plot.py
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..", "results")

rows = list(csv.DictReader(open(os.path.join(RESULTS, "summary.csv"))))


def series(dataset, algorithm):
    pts = [(int(r["n"]), float(r["median_s"])) for r in rows
           if r["dataset"] == dataset and r["algorithm"] == algorithm]
    return [p[0] for p in pts], [p[1] for p in pts]


# Graph 1: brute force vs divide and conquer (log-log)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.loglog(*series("uniform", "brute"), "o-", color="#d1495b", label="Brute force O(n²)")
ax.loglog(*series("uniform", "dc"), "o-", color="#2e86ab", label="Divide & conquer O(n log n)")
ax.set_xlabel("number of points n")
ax.set_ylabel("median time (seconds)")
ax.set_title("Brute force vs divide & conquer (random points)")
ax.grid(True, which="both", alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(RESULTS, "fig1_runtime.png"), dpi=150)

# Graph 2: divide and conquer on normal input vs its hardest input
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.loglog(*series("uniform", "dc"), "o-", color="#2e86ab", label="random points")
ax.loglog(*series("vertical_line", "dc"), "^-", color="#e07a2f", label="all points on one vertical line")
ax.set_xlabel("number of points n")
ax.set_ylabel("median time (seconds)")
ax.set_title("Divide & conquer: normal input vs hardest input")
ax.grid(True, which="both", alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(RESULTS, "fig2_dc_hard_input.png"), dpi=150)

print("graphs saved in", RESULTS)
