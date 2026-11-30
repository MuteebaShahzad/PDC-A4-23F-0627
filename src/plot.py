"""
plot.py - reads results/metrics.csv and saves all the plots to figures/

Run on its own:   python src/plot.py
(main.py also calls it automatically)
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")            # draw straight to files, no window needed
import matplotlib.pyplot as plt


def n_label(n):
    """Legend text like  n = 10^6"""
    power = int(round(np.log10(n)))
    return f"n = $10^{{{power}}}$"


def finish_axes(ax, title, ylabel, p_values):
    """Things every plot needs: title, axis labels with units, ticks, grid, legend."""
    ax.set_title(title)
    ax.set_xlabel("Number of processes (p)")
    ax.set_ylabel(ylabel)
    ax.set_xticks(p_values)
    ax.grid(True, alpha=0.3)
    ax.legend()


# ---------- one function per plot; each draws on the axes 'ax' it is given ----------
def draw_time(ax, table):
    p_values = sorted(table["p"].unique())
    for n in sorted(table["n"].unique()):
        part = table[table["n"] == n]
        ax.plot(part["p"], part["T_P"], marker="o", label=n_label(n))
    ax.set_yscale("log")   # n changes by 100x, so a log axis keeps all lines visible
    ax.set_ylim(bottom=table["T_P"].min() / 5)   # free space at the bottom for the legend
    finish_axes(ax, "Execution time vs. number of processes",
                "Execution time T_P (seconds, log scale)", p_values)


def draw_speedup(ax, table):
    p_values = sorted(table["p"].unique())
    for n in sorted(table["n"].unique()):
        part = table[table["n"] == n]
        ax.plot(part["p"], part["speedup"], marker="o", label=n_label(n))
    ax.plot(p_values, p_values, "k--", label="Ideal linear speedup (S = p)")   # dashed ideal line
    finish_axes(ax, "Speedup vs. number of processes",
                "Speedup S = T_S / T_P (times faster)", p_values)


def draw_efficiency(ax, table):
    p_values = sorted(table["p"].unique())
    for n in sorted(table["n"].unique()):
        part = table[table["n"] == n]
        ax.plot(part["p"], part["efficiency"], marker="o", label=n_label(n))
    ax.set_ylim(0, 1.1)
    finish_axes(ax, "Efficiency vs. number of processes",
                "Efficiency E = S / p (no unit)", p_values)


def draw_overhead(ax, table):
    p_values = sorted(table["p"].unique())
    for n in sorted(table["n"].unique()):
        part = table[table["n"] == n]
        ax.plot(part["p"], part["overhead"], marker="o", label=n_label(n))
    finish_axes(ax, "Total overhead vs. number of processes",
                "Total overhead T_o = p*T_P - T_S (seconds)", p_values)
