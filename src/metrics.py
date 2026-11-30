"""
metrics.py - reads results/raw_timings.csv and computes the performance metrics
for every (n, p) pair.

Run on its own:   python src/metrics.py
(main.py also calls it automatically)
"""
import os
import numpy as np
import pandas as pd


# ---------------- The 5 metric formulas ----------------
def speedup(t_serial, t_parallel):
    """S = T_S / T_P   (how many times faster the parallel version is)"""
    return t_serial / t_parallel


def efficiency(s, p):
    """E = S / p   (1.0 means every process is used perfectly)"""
    return s / p


def cost(p, t_parallel):
    """C = p * T_P   (total process-time that was paid for)"""
    return p * t_parallel


def total_overhead(p, t_parallel, t_serial):
    """T_o = p * T_P - T_S   (time spent on everything except the useful work)"""
    return p * t_parallel - t_serial


def serial_fraction(s, p):
    """Karp-Flatt serial fraction: f = (1/S - 1/p) / (1 - 1/p).
    For p = 1 the formula divides by zero, so we return NaN (not defined)."""
    if p == 1:
        return float("nan")
    return (1 / s - 1 / p) / (1 - 1 / p)


# ---------------- Compute everything ----------------
def compute_metrics(raw_csv, out_csv):
    """Read the raw timings, take the median of the 5 runs, compute all metrics, save them."""
    raw = pd.read_csv(raw_csv)

    # Median time of the 5 runs for each (workload, n, p)
    medians = raw.groupby(["workload", "n", "p"])["time_sec"].median().reset_index()
    serial = medians[medians["workload"] == "pi_serial"]
    parallel = medians[medians["workload"] == "pi_parallel"]

    rows = []
    for _, row in parallel.iterrows():
        n = int(row["n"])
        p = int(row["p"])
        t_p = float(row["time_sec"])
        t_s = float(serial[serial["n"] == n]["time_sec"].iloc[0])   # serial time for the same n

        s = speedup(t_s, t_p)
        rows.append({
            "n": n,
            "p": p,
            "T_S": t_s,
            "T_P": t_p,
            "speedup": s,
            "efficiency": efficiency(s, p),
            "cost": cost(p, t_p),
            "overhead": total_overhead(p, t_p, t_s),
            "serial_fraction": serial_fraction(s, p),
        })

    table = pd.DataFrame(rows).sort_values(["n", "p"]).reset_index(drop=True)
    table.to_csv(out_csv, index=False)
    return table


# ---------------- Print a clean table ----------------
def print_table(table):
    print("\n" + "=" * 98)
    print("PERFORMANCE METRICS (median of 5 runs)")
    print("=" * 98)
    print(f"{'n':>12} {'p':>3} {'T_S (s)':>10} {'T_P (s)':>10} {'Speedup':>9} "
          f"{'Effic.':>8} {'Cost (s)':>10} {'T_o (s)':>10} {'Serial f':>9}")
    print("-" * 98)
    last_n = None
    for _, r in table.iterrows():
        if last_n is not None and r["n"] != last_n:
            print("-" * 98)          # line between different problem sizes
        last_n = r["n"]
        f = "n/a" if np.isnan(r["serial_fraction"]) else f"{r['serial_fraction']:.4f}"
        print(f"{int(r['n']):>12,} {int(r['p']):>3} {r['T_S']:>10.4f} {r['T_P']:>10.4f} "
              f"{r['speedup']:>9.3f} {r['efficiency']:>8.3f} {r['cost']:>10.4f} "
              f"{r['overhead']:>10.4f} {f:>9}")
    print("=" * 98)
