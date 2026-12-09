"""
Speed test. Run from the project folder:
    python3 bench/benchmark.py        (takes about 1-2 minutes)

For each data set and size n, it runs each algorithm 5 times and keeps
the MEDIAN time (the middle one, so one slow run does not matter).
It also records memory, number of distance checks, and whether the
answer matches brute force.

Writes:
    results/raw_timings.csv   every single run
    results/summary.csv       one row per (data set, n, algorithm)
    results/environment.txt   which computer and Python were used
"""
import csv
import os
import platform
import statistics
import subprocess
import sys
import time
import tracemalloc

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from closest_pair import brute_force, divide_conquer  # noqa: E402
import generators as G  # noqa: E402

RESULTS = os.path.join(HERE, "..", "results")
REPEATS = 5
SIZES = [8, 16, 32, 64, 128, 256, 500, 1000, 2000, 5000, 10000, 50000, 100000]
BRUTE_MAX = 2000          # brute force is too slow above this
DATASETS = {
    "uniform": lambda n: G.uniform(n, 42),
    "vertical_line": lambda n: G.vertical_line(n, 42),
}
ALGORITHMS = {"brute": brute_force, "dc": divide_conquer}


def main():
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "environment.txt"), "w") as f:
        f.write("machine: %s %s\n" % (platform.system(), platform.machine()))
        try:   # Mac: real chip name, e.g. "Apple M4"
            chip = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
        except Exception:
            chip = platform.processor() or "unknown"
        f.write("processor: %s\n" % chip)
        f.write("python: %s\n" % platform.python_version())
        f.write("repeats: %d (median reported)\n" % REPEATS)
        f.write("timer: time.perf_counter\n")

    raw = csv.writer(open(os.path.join(RESULTS, "raw_timings.csv"), "w", newline=""))
    raw.writerow(["dataset", "n", "algorithm", "run", "seconds"])
    summary_file = open(os.path.join(RESULTS, "summary.csv"), "w", newline="")
    summary = csv.writer(summary_file)
    summary.writerow(["dataset", "n", "algorithm", "median_s", "min_s", "max_s",
                      "comparisons", "peak_memory_kb", "dist2", "correct"])

    for dataset, make in DATASETS.items():
        for n in SIZES:
            points = make(n)
            answer = brute_force(points)[0] if n <= BRUTE_MAX else None
            for name, algorithm in ALGORITHMS.items():
                if name == "brute" and n > BRUTE_MAX:
                    continue
                times = []
                for run in range(REPEATS):
                    start = time.perf_counter()
                    result = algorithm(points)
                    times.append(time.perf_counter() - start)
                    raw.writerow([dataset, n, name, run, "%.6f" % times[-1]])

                tracemalloc.start()
                algorithm(points)
                peak_kb = tracemalloc.get_traced_memory()[1] // 1024
                tracemalloc.stop()

                if answer is None:
                    correct = "not checked (n too big for brute)"
                elif name == "brute":
                    correct = "oracle"
                else:
                    correct = "PASS" if result[0] == answer else "FAIL"
                median = statistics.median(times)
                summary.writerow([dataset, n, name, "%.6f" % median, "%.6f" % min(times),
                                  "%.6f" % max(times), result[3], peak_kb, result[0], correct])
                print("%-14s n=%-7d %-6s median=%.5fs checks=%-8d %s"
                      % (dataset, n, name, median, result[3], correct), flush=True)
    summary_file.close()


if __name__ == "__main__":
    main()
