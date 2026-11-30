<!-- NOTE: the numbers below come from ONE run of `python src/main.py`.
     If you re-run on another computer, update the machine specs, the results table and the analysis numbers. -->

# PDC-A4: Parallel Performance Analyzer (Monte-Carlo estimation of π)

| | |
| --- | --- |
| **Name** | Muteeba |
| **Roll No** | 23F-0627 |
| **Course** | Parallel and Distributed Computing (PDC) - Assignment 4, Question 3 |
| **GitHub profile** | https://github.com/MuteebaShahzad |
| **Repository** | https://github.com/MuteebaShahzad/PDC-A4-23F-0627 |

This project is my solution to **Question 3** of PDC Assignment 4. It measures how well a
parallel program performs by running a **serial** and a **parallel** version of the same problem, then
computing the standard performance metrics (speedup, efficiency, cost, total overhead and serial fraction)
and drawing graphs of them.

**Chosen workload: Option 3 – Monte-Carlo estimation of π with n samples.**
We throw `n` random points into the unit square. A point is inside the quarter circle if `x² + y² ≤ 1`.
About π/4 of the points land inside, so `π ≈ 4 × inside / n`.
The parallel version splits the `n` points between `p` worker processes (Python `multiprocessing.Pool`);
each worker counts its own points and returns one integer, which is added up at the end.

## Machine specs (where the results were measured)

| Item | Value |
| --- | --- |
| CPU model | Intel(R) Xeon(R) Processor (virtual machine) |
| Physical cores | 1 |
| Logical threads | 1 |
| RAM | 3.9 GB |
| OS | Linux-6.18.44-fc-v880-x86_64-with-glibc2.39 |
| Python | 3.12.3 |

## Project structure

```
PDC-A4-23F-0627/
├── src/
│   ├── main.py        <- runs everything end-to-end
│   ├── metrics.py     <- computes the 5 metrics -> results/metrics.csv
│   └── plot.py        <- draws all figures -> figures/
├── results/
│   ├── raw_timings.csv    (every single run: workload, n, p, run, time_sec)
│   ├── metrics.csv        (median-based metrics for every (n, p))
│   └── machine_info.txt   (CPU / RAM / OS of the machine that ran it)
├── figures/
├── README.md
├── requirements.txt
└── .gitignore
```

## How to install and run

```bash
git clone https://github.com/MuteebaShahzad/PDC-A4-23F-0627.git
cd PDC-A4-23F-0627
pip install -r requirements.txt
python src/main.py
```

(On Windows use `py -m pip install -r requirements.txt` and `py src/main.py` if `pip` / `python` are not found.)

That one command runs the serial and parallel programs for p = 1, 2, 4, 8 and n = 10⁶, 10⁷, 10⁸
(5 runs each, median used), saves the CSV files, prints the table below and saves all figures.

## Results

Terminal output (median of 5 runs):

```
==================================================================================================
PERFORMANCE METRICS (median of 5 runs)
==================================================================================================
           n   p    T_S (s)    T_P (s)   Speedup   Effic.   Cost (s)    T_o (s)  Serial f
--------------------------------------------------------------------------------------------------
   1,000,000   1     0.0097     0.0152     0.641    0.641     0.0152     0.0054       n/a
   1,000,000   2     0.0097     0.0184     0.529    0.265     0.0368     0.0270    2.7771
   1,000,000   4     0.0097     0.0226     0.431    0.108     0.0903     0.0805    2.7579
   1,000,000   8     0.0097     0.0321     0.303    0.038     0.2570     0.2473    3.6296
--------------------------------------------------------------------------------------------------
  10,000,000   1     0.0769     0.0749     1.027    1.027     0.0749    -0.0020       n/a
  10,000,000   2     0.0769     0.0815     0.943    0.471     0.1631     0.0862    1.1215
  10,000,000   4     0.0769     0.0990     0.777    0.194     0.3958     0.3189    1.3829
  10,000,000   8     0.0769     0.1171     0.656    0.082     0.9372     0.8603    1.5987
--------------------------------------------------------------------------------------------------
 100,000,000   1     0.6674     0.6648     1.004    1.004     0.6648    -0.0026       n/a
 100,000,000   2     0.6674     0.6873     0.971    0.486     1.3745     0.7072    1.0596
 100,000,000   4     0.6674     0.8187     0.815    0.204     3.2746     2.6073    1.3023
 100,000,000   8     0.6674     0.8523     0.783    0.098     6.8183     6.1509    1.3167
==================================================================================================

BONUS: problem size needed to keep E >= 0.6 (rough estimate)
----------------------------------------------------------------------
  p = 2: not reachable - the overhead grows as fast as the useful work
  p = 4: not reachable - the overhead grows as fast as the useful work
  p = 8: not reachable - the overhead grows as fast as the useful work
----------------------------------------------------------------------
```

Where: **S = T_S / T_P**, **E = S / p**, **C = p × T_P**, **T_o = p × T_P − T_S**,
**f = (1/S − 1/p) / (1 − 1/p)** (Karp–Flatt serial fraction, not defined for p = 1).

### Figures

**Execution time vs. p**

![Execution time vs p](figures/time_vs_p.png)

**Speedup vs. p (dashed line = ideal linear speedup)**

![Speedup vs p](figures/speedup_vs_p.png)

**Efficiency vs. p**

![Efficiency vs p](figures/efficiency_vs_p.png)

**Total overhead vs. p**

![Total overhead vs p](figures/overhead_vs_p.png)

**Dashboard (all four plots together)**

![Dashboard](figures/dashboard.png)

## Analysis

**Overall result.** These measurements were taken on a machine with only **one physical core**, so the
`p` worker processes could not really run at the same time; the operating system had to time-share them on
that single core. This explains why the speedup curve stays at or below 1 instead of following the ideal
line S = p. For n = 10⁸ the speedup is 0.97 (p = 2), 0.82 (p = 4) and 0.78 (p = 8). Real parallel hardware
would be needed to see a rising curve.

**Overhead sources.** The total overhead T_o = p·T_P − T_S grows with p for every n. Part of it is a
*fixed* cost: creating the process pool, sending the arguments to the workers and getting the results back.
It can be seen at p = 1, n = 10⁶, where the parallel program needs 0.0152 s against 0.0097 s for the serial one
(about 5 ms extra). This fixed cost hurts small problems most: for n = 10⁶ and p = 8 the overhead (0.247 s) is
about 25 times the useful work (0.0097 s). The second part grows with n: for n = 10⁸ the overhead rises from
0.71 s (p = 2) to 6.15 s (p = 8), because with one core the extra processes only add context switching and
cache misses, not extra computing power.

**Efficiency trends.** Efficiency falls as p increases, and for large n it is close to 1/p (0.49 at p = 2,
0.20 at p = 4, 0.098 at p = 8), which is exactly what happens when p processes share a single core.
Bigger problems are more efficient than small ones at the same p (at p = 2: E = 0.27 for n = 10⁶ but 0.49 for
n = 10⁸), because the fixed start-up cost is spread over more useful work. Cost C = p·T_P also grows from
0.66 s to 6.8 s for n = 10⁸, so this run is not cost-optimal.

**Scalability limits and parallel fraction.** The Karp–Flatt serial fraction is larger than 1 here
(1.06 to 3.6), which is not possible for a real serial part of a program. It shows that the lost performance
comes from the hardware limit and the overhead, not from the algorithm. Looking at the program itself, the only
serial parts are creating the pool and adding up p integers, and the workers do not communicate while
computing. So Monte-Carlo π is "embarrassingly parallel" and its parallel fraction should be close to 100%;
by Amdahl's law it should scale almost linearly up to the number of physical cores on a multi-core machine.
Beyond that number, speedup cannot grow. The bonus estimate printed above says that E ≥ 0.6 is "not reachable"
on this machine, because the overhead grows as fast as the work itself. On a machine with enough cores the
isoefficiency idea applies: when p doubles, n must grow so that T_S stays at least 1.5 times T_o.
