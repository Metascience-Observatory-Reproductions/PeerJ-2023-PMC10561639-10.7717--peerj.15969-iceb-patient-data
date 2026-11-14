"""Evidence for the "Not explained" section: the three outcome columns (Non-Fatal Stroke, Non-Fatal
Myocardial Infarction, Cardiovascular Death) are NOT reproduced by the recipe of replay.py.

Three attempts, all with R's generator as implemented in replay.py:
  A. rbinom(n, 1, k / n) after set.seed(123), k = the count printed in Table 2 (the recipe that
     reproduces the five yes/no columns from Table 1): how many cells of each column agree.
  B. a column that is 1 exactly when a contiguous window of uniforms is below (or above) one threshold,
     the way the five yes/no columns are built: windows starting at every position 0-59,999 of
     set.seed(123), and at every position 0-2,499 of set.seed(s) for s = 1..300.
  C. the three outcomes as consecutive probability intervals of one uniform draw (what R's
     sample(c(...), n, replace = TRUE, prob = ...) does), over the same windows.
Prints the numbers; python scan_outcomes.py > screen/outcome_scan.txt   (numpy only, about a minute)
"""
import csv
import itertools
import re
from numpy.lib.stride_tricks import sliding_window_view as windows

import numpy as np

from replay import COLUMNS, HERE, N, RAW, SEED, r_rbinom1, r_runif

OUT = ["Non-Fatal Stroke", "Non-Fatal Myocardial Infarction", "Cardiovascular Death"]
rows = list(csv.DictReader(open(HERE / RAW, newline="", encoding="utf-8")))
grp = np.array([int(r["ID"].split()[1].split("-")[0]) for r in rows])
y = {c: np.array([int(r[c]) for r in rows]) for c in OUT}
t2 = list(csv.reader(open(HERE / "table2_events.csv", encoding="utf-8")))[1:]
K = {r[0]: [int(re.match(r"\d+", r[i]).group()) for i in (1, 2, 3)] for r in t2}
TABLE2 = dict(zip(OUT, ["Non-fatal stroke", "Non-fatal myocardial infarction", "Cardiovascular death"]))


def separable(W, v):
    """for each window row: do the 1-cells and 0-cells split at one threshold?"""
    a_max = np.max(np.where(v == 1, W, -np.inf), axis=1)
    a_min = np.min(np.where(v == 1, W, np.inf), axis=1)
    c_max = np.max(np.where(v == 0, W, -np.inf), axis=1)
    c_min = np.min(np.where(v == 0, W, np.inf), axis=1)
    return (a_max < c_min) | (a_min > c_max)


def three_intervals(W, cat):
    ok = np.zeros(len(W), dtype=bool)
    lo = [np.min(np.where(cat == k, W, np.inf), axis=1) for k in range(3)]
    hi = [np.max(np.where(cat == k, W, -np.inf), axis=1) for k in range(3)]
    for a, b, c in itertools.permutations(range(3)):
        ok |= (hi[a] < lo[b]) & (hi[b] < lo[c])
    return ok


print("A. rbinom(n, 1, k / n) after set.seed(123), k = Table 2 count: cells equal to the published column")
tot = 0
exp = 0.0
for c in OUT:
    parts = []
    for g in (1, 2, 3):
        gen = r_rbinom1(SEED, N[g], K[TABLE2[c]][g - 1] / N[g])
        eq = int(np.sum(gen == y[c][grp == g]))
        tot += eq
        p = K[TABLE2[c]][g - 1] / N[g]
        exp += N[g] * (p * p + (1 - p) * (1 - p))        # expected agreement with an independent 0/1 column of the same rate
        parts.append(f"ICEB {g}: {eq} of {N[g]}")
    print(f"   {c:34s} " + "; ".join(parts))
print(f"   total {tot} of {3 * len(rows)} cells; an independent 0/1 column with the same rates would agree in {exp:.0f} on average")

print("\nB/C. windows of consecutive uniforms")
streams = [("set.seed(123), positions 0-59,999", r_runif(SEED, 60000))]
streams += [(f"set.seed({s}), positions 0-2,499", r_runif(s, 2500)) for s in range(1, 301)]
hitsB = hitsC = 0
for name, u in streams:
    for g in (1, 2, 3):
        n = N[g]
        W = windows(u, n)
        for c in OUT:
            hitsB += int(separable(W, y[c][grp == g]).sum())
        yy = {c: y[c][grp == g] for c in OUT}
        one = (yy[OUT[0]] + yy[OUT[1]] + yy[OUT[2]]) == 1
        cat = np.where(yy[OUT[0]] == 1, 0, np.where(yy[OUT[1]] == 1, 1, 2))[one]
        hitsC += int(three_intervals(W[:, one], cat).sum())
print(f"   streams scanned: 1 long stream of set.seed(123) and set.seed(1) ... set.seed(300) (2,500 positions each)")
print(f"   B. windows at which an outcome column is one threshold of the draws: {hitsB}")
print(f"   C. windows at which the three outcomes are consecutive intervals of the draws: {hitsC}")
print("   (rows with no outcome or two outcomes are left out of C)")
