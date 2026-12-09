"""
Benchmark harness.  Usage (from project folder):
    python3 bench/benchmark.py            # full run (~2-4 min)
    python3 bench/benchmark.py --quick    # smoke run

Writes:
    results/raw_timings.csv    every single run (raw evidence)
    results/summary.csv        median / min / max per (dataset, n, algorithm)
    results/environment.txt    hardware + software context
Then run bench/plot.py to draw the graphs.

Method:
  * same input list is given to every algorithm (fair comparison)
  * time.perf_counter, 5 repeats, report MEDIAN (robust to OS noise)
  * gc disabled during timing; validation is NOT timed (validate_input=False)
  * peak memory measured in a separate tracemalloc run (tracemalloc slows code)
  * every fast result is checked against brute force when n <= BRUTE_MAX,
    and fast algorithms are cross-checked against each other above that.
"""
import csv
import gc
import os
import platform
import statistics
import subprocess
import sys
import time
import tracemalloc

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from closest_pair import ALGORITHMS, validate  # noqa: E402
import generators as G  # noqa: E402

OUT = os.path.join(HERE, "..", "results")
REPEATS = 5
BRUTE_MAX = 3200

SIZES = [8, 16, 32, 64, 128, 256, 512, 1000, 2000, 3200,
         5000, 10000, 20000, 50000, 100000, 200000]
DATASETS = ["uniform", "clustered", "vertical_line", "lattice"]


def env_info():
    try:
        cpu = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"],
                                      text=True).strip()
    except Exception:
        cpu = platform.processor()
    return {
        "cpu": cpu,
        "os": platform.platform(),
        "python": sys.version.split()[0],
        "implementation": platform.python_implementation(),
        "repeats": REPEATS,
        "timer": "time.perf_counter, gc disabled",
    }


def time_once(fn, pts):
    gc.collect(); gc.disable()
    t0 = time.perf_counter()
    r = fn(pts, validate_input=False)
    t1 = time.perf_counter()
    gc.enable()
    return t1 - t0, r


def peak_mem(fn, pts):
    tracemalloc.start()
    fn(pts, validate_input=False)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


def main(quick=False):
    os.makedirs(OUT, exist_ok=True)
    sizes = [s for s in SIZES if s <= (5000 if quick else 10**9)]
    reps = 2 if quick else REPEATS
    with open(os.path.join(OUT, "environment.txt"), "w") as f:
        for k, v in env_info().items():
            f.write("%s: %s\n" % (k, v))

    raw = open(os.path.join(OUT, "raw_timings.csv"), "w", newline="")
    rw = csv.writer(raw)
    rw.writerow(["dataset", "n", "algorithm", "run", "seconds"])
    summ = open(os.path.join(OUT, "summary.csv"), "w", newline="")
    sw = csv.writer(summ)
    sw.writerow(["dataset", "n", "algorithm", "median_s", "min_s", "max_s",
                 "comparisons", "grid_ops", "peak_mem_kb", "dist2", "correct"])

    for ds in DATASETS:
        gen = G.GENERATORS[ds]
        for n in sizes:
            pts = validate(gen(n, 42))
            answers = {}
            for name, fn in ALGORITHMS.items():
                if name == "brute" and n > BRUTE_MAX:
                    continue
                times = []
                res = None
                for k in range(reps):
                    t, res = time_once(fn, pts)
                    times.append(t)
                    rw.writerow([ds, n, name, k, "%.6f" % t])
                answers[name] = res
                mem = peak_mem(fn, pts) // 1024 if n <= 50000 else ""
                ref = answers.get("brute", answers.get("dc"))
                correct = "oracle" if name == "brute" else (
                    "PASS" if res.dist2 == ref.dist2 else "FAIL")
                sw.writerow([ds, n, name, "%.6f" % statistics.median(times),
                             "%.6f" % min(times), "%.6f" % max(times),
                             res.comparisons, res.grid_ops, mem, res.dist2, correct])
                print("%-14s n=%-7d %-6s median=%.4fs comps=%-9d %s" % (
                    ds, n, name, statistics.median(times), res.comparisons, correct),
                    flush=True)
    raw.close(); summ.close()


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
