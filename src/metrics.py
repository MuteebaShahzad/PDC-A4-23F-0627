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
