"""
main.py - runs the whole project end-to-end with ONE command:

    python src/main.py

Chosen workload: Option 3 - Monte-Carlo estimation of pi

Idea: throw n random points into the unit square (x and y between 0 and 1).
A point is inside the quarter circle when x*x + y*y <= 1.
About pi/4 of the points land inside, so  pi is roughly 4 * inside / n.

What this file does:
  1. Runs the serial version and the parallel version for every (n, p),
     5 times each, and measures the time of every run
  2. Saves all timings to results/raw_timings.csv
  3. Calls metrics.py -> results/metrics.csv  (speedup, efficiency, ...)
  4. Calls plot.py    -> figures/             (all the plots)
"""
import os
import csv
import time
import platform
import statistics
from multiprocessing import Pool

import numpy as np
import psutil

# ---------------- Settings ----------------
SIZES = [10**6, 10**7, 10**8]   # problem sizes n (number of random points)
PROCS = [1, 2, 4, 8]            # numbers of worker processes p
RUNS = 5                        # repeat every measurement 5 times
CHUNK = 1_000_000               # points generated at once (keeps memory small and fast)


# ---------------- The actual work ----------------
def count_inside(samples, seed):
    """Throw 'samples' random points and count how many fall inside the quarter circle."""
    rng = np.random.default_rng(seed)    # every worker gets its own seed
    inside = 0
    done = 0
    while done < samples:
        k = min(CHUNK, samples - done)   # size of this batch
        x = rng.random(k)
        y = rng.random(k)
        inside += int(np.count_nonzero(x * x + y * y <= 1.0))
        done += k
    return inside


def serial_pi(n):
    """Serial version (T_S): one process does all n points. Uses fast NumPy arrays."""
    inside = count_inside(n, 0)
    return 4 * inside / n


def parallel_pi(n, p):
    """Parallel version (T_P): split the n points between p worker processes."""
    share = n // p
    jobs = []
    for i in range(p):
        samples = share
        if i == p - 1:
            samples = n - share * (p - 1)   # last worker also takes the leftover points
        jobs.append((samples, 1000 + i))    # (how many points, seed)

    # The time to create the pool is counted too, because it is a real parallel overhead
    with Pool(processes=p) as pool:
        results = pool.starmap(count_inside, jobs)   # each worker returns its own 'inside' count

    return 4 * sum(results) / n


def time_it(func, *args):
    """Run func(*args) once and return (time in seconds, result)."""
    start = time.perf_counter()
    result = func(*args)
    end = time.perf_counter()
    return end - start, result


# ---------------- Machine info (for the README) ----------------
def get_machine_info():
    cpu = platform.processor()
    if os.path.exists("/proc/cpuinfo"):             # on Linux this file has the CPU name
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                cpu = line.split(":")[1].strip()
                break
    ram_gb = psutil.virtual_memory().total / 1024**3
    return {
        "CPU model": cpu,
        "Physical cores": psutil.cpu_count(logical=False),
        "Logical threads": os.cpu_count(),
        "RAM": f"{ram_gb:.1f} GB",
        "OS": platform.platform(),
        "Python": platform.python_version(),
    }


# ---------------- Main program ----------------
def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results_dir = os.path.join(root, "results")
    figures_dir = os.path.join(root, "figures")
    os.makedirs(results_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)
    raw_csv = os.path.join(results_dir, "raw_timings.csv")
    metrics_csv = os.path.join(results_dir, "metrics.csv")

    # Print and save machine info
    info = get_machine_info()
    print("Machine info:")
    with open(os.path.join(results_dir, "machine_info.txt"), "w") as f:
        for key, value in info.items():
            print(f"  {key}: {value}")
            f.write(f"{key}: {value}\n")

    serial_pi(100_000)   # small warm-up run so the first measurement is not unfairly slow

    # ----- Part A: run all experiments -----
    rows = []
    for n in SIZES:
        print(f"\nProblem size n = {n:,}")

        # Serial version, 5 runs
        times = []
        for run in range(1, RUNS + 1):
            t, pi_value = time_it(serial_pi, n)
            rows.append(["pi_serial", n, 1, run, t])
            times.append(t)
        print(f"  serial       median = {statistics.median(times):.4f} s   (pi ~ {pi_value:.5f})")

        # Parallel version, p = 1, 2, 4, 8, 5 runs each
        for p in PROCS:
            times = []
            for run in range(1, RUNS + 1):
                t, pi_value = time_it(parallel_pi, n, p)
                rows.append(["pi_parallel", n, p, run, t])
                times.append(t)
            print(f"  parallel p={p}  median = {statistics.median(times):.4f} s   (pi ~ {pi_value:.5f})")

    # Save every single measurement
    with open(raw_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["workload", "n", "p", "run", "time_sec"])
        writer.writerows(rows)
    print(f"\nSaved {len(rows)} timings to {raw_csv}")


if __name__ == "__main__":
    main()
