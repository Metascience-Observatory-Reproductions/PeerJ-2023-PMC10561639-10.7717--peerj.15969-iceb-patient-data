"""Consistency checks on the raw-data file and Tables 1 and 2 of PMC10561639 that need no generator.
Prints numbered observations.   Run:  python checks.py   (numpy only)
"""
import csv
import itertools
import math
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "peerj_15969_s001_raw_data.csv", newline="", encoding="utf-8")))
grp = np.array([int(r["ID"].split()[1].split("-")[0]) for r in rows])
col = lambda c: np.array([float(r[c]) for r in rows])  # noqa: E731
t1 = {r[0]: r[1:4] for r in list(csv.reader(open(HERE / "table1_baseline.csv", encoding="utf-8")))[1:]}
t2 = {r[0]: r[1:4] for r in list(csv.reader(open(HERE / "table2_events.csv", encoding="utf-8")))[1:]}
t2p = {r[0]: r[5] for r in list(csv.reader(open(HERE / "table2_events.csv", encoding="utf-8")))[1:]}
n = [int((grp == g).sum()) for g in (1, 2, 3)]
YN = {"Gender": "Gender (male/female)", "Hypertension": "Hypertension", "Hyperlipidemia": "Hyperlipidemia",
      "Family history": "Family history", "Smoking habits": "Smoking habits"}
OUT = {"Non-Fatal Stroke": "Non-fatal stroke", "Non-Fatal Myocardial Infarction": "Non-fatal myocardial infarction",
       "Cardiovascular Death": "Cardiovascular death"}


def header(k, title):
    print(f"\n[{k}] {title}")


def half_up(x, d=0):
    return math.floor(x * 10 ** d + 0.5) / 10 ** d


def first_int(s):
    return int(re.match(r"\d+", s).group())


# ---------------------------------------------------------------------------------------------------
header(1, "Size of the file against the paper's text")
print(f"  rows: {len(rows)} = {n[0]} (ICEB 1) + {n[1]} (ICEB 2) + {n[2]} (ICEB 3); Table 1 headers: n = 46, 57, 62")
print("  Methods and Abstract: 'A total of 920 diabetic patients were enrolled'; the Abstract also says '46 (5.0%) MACE were "
      "observed in the normal ICEB group, 57 (6.2%) in the low ICEB group, and 62 (6.8%) in the high ICEB group'")
print(f"  46/920 = {100 * 46 / 920:.1f}%, 57/920 = {100 * 57 / 920:.1f}%, 62/920 = {100 * 62 / 920:.1f}%; "
      f"46 + 57 + 62 = {46 + 57 + 62} rows, i.e. {100 * 165 / 920:.1f}% of 920")

# ---------------------------------------------------------------------------------------------------
header(2, "Age and BMI: mean and SD of the file against Table 1 (SD with n - 1)")
ok = 0
for var, key in (("Age", "Age (years)"), ("BMI", "BMI (kg/m2)")):
    x = col(var)
    for g in (1, 2, 3):
        v = x[grp == g]
        m, s = v.mean(), v.std(ddof=1)
        pm, ps = (int(t) for t in re.findall(r"\d+", t1[key][g - 1]))
        same = half_up(m) == pm and half_up(s) == ps
        ok += same
        print(f"  {var} ICEB {g}: file {m:.2f} +/- {s:.2f}  ->  {half_up(m):.0f} +/- {half_up(s):.0f}; Table 1 prints {pm} +/- {ps}  "
              f"{'equal' if same else 'DIFFERENT'}")
print(f"  {ok} of 6 cells of Table 1 equal the rounded statistics of the file")
print(f"  Age ranges: " + ", ".join(f"ICEB {g} {col('Age')[grp == g].min():.2f}-{col('Age')[grp == g].max():.2f}" for g in (1, 2, 3))
      + "; BMI ranges: " + ", ".join(f"ICEB {g} {col('BMI')[grp == g].min():.2f}-{col('BMI')[grp == g].max():.2f}" for g in (1, 2, 3)))
print(f"  Age values with no fractional part: {int(np.sum(col('Age') == np.round(col('Age'))))} of {len(rows)}; "
      f"the legend row of the sheet says 'Accurate to the present day, ensuring that the data remains a continuous variable.'")

# ---------------------------------------------------------------------------------------------------
header(3, "Yes/no columns: counts of the file against Table 1")
same = diff = 0
pct_ok = 0
for c, key in YN.items():
    x = col(c)
    cells = []
    for g in (1, 2, 3):
        k_file = int(x[grp == g].sum())
        k_tab = first_int(t1[key][g - 1])                      # for Gender: the male count before the slash
        same += k_file == k_tab
        diff += k_file != k_tab
        cells.append(f"ICEB {g}: file {k_file} / Table 1 {k_tab}")
        if "%" in t1[key][g - 1]:
            pct = int(re.search(r"\((\d+)%\)", t1[key][g - 1]).group(1))
            pct_ok += pct == half_up(100 * k_tab / n[g - 1])
    print(f"  {c:15s} " + "; ".join(cells))
print(f"  {same} of 15 counts are equal, {diff} differ (by 1 or 2). Printed percentages equal count/n rounded in "
      f"{pct_ok} of 12 cells of Table 1; the other {12 - pct_ok} differ by 1 to 5 percentage points")
for key in ("Hypertension", "Hyperlipidemia", "Family history", "Smoking habits"):
    bad = []
    for g in (1, 2, 3):
        k = first_int(t1[key][g - 1])
        pct = int(re.search(r"\((\d+)%\)", t1[key][g - 1]).group(1))
        if pct != half_up(100 * k / n[g - 1]):
            bad.append(f"ICEB {g}: {k}/{n[g - 1]} = {100 * k / n[g - 1]:.1f}% printed {pct}%")
    if bad:
        print(f"    {key}: " + "; ".join(bad))

# ---------------------------------------------------------------------------------------------------
header(4, "Outcome columns against Table 2")
for c, key in OUT.items():
    x = col(c)
    cells = []
    for g in (1, 2, 3):
        cells.append(f"ICEB {g}: file {int(x[grp == g].sum())} / Table 2 {first_int(t2[key][g - 1])}")
    print(f"  {c:32s} " + "; ".join(cells))
ev = sum(col(c) for c in OUT)
print(f"  events per row in the file: 0 events {int((ev == 0).sum())} rows, 1 event {int((ev == 1).sum())} rows, "
      f"2 events {int((ev == 2).sum())} rows")
for g in (1, 2, 3):
    s = sum(first_int(t2[k][g - 1]) for k in OUT.values())
    print(f"  Table 2, ICEB {g}: counts add up to {s} of n = {n[g - 1]}")
bad = [(int(rows[i]['excel_row']), rows[i]['ID']) for i in np.where(ev != 1)[0]]
print(f"  rows without exactly one event (Excel row, ID): {bad}")

# ---------------------------------------------------------------------------------------------------
header(5, "Table 2 p-values: Pearson chi-square (3 groups x event yes/no, 2 df, p = exp(-chi2/2)) on the printed counts")
for key in OUT.values():
    k = np.array([first_int(t2[key][g]) for g in range(3)], float)
    obs = np.array([k, np.array(n) - k])
    exp = obs.sum(1, keepdims=True) * obs.sum(0, keepdims=True) / obs.sum()
    chi = ((obs - exp) ** 2 / exp).sum()
    print(f"  {key:32s} counts {k.astype(int).tolist()} of {n}: chi2 = {chi:.2f}, p = {math.exp(-chi / 2):.2f}; Table 2 prints p = {t2p[key]}")
print("  The Methods name Chi-square tests for categorical data but not which test gave the Table 2 p-values or its odds ratios.")

# ---------------------------------------------------------------------------------------------------
header(6, "Yes/no columns share one pattern within each group")
names = list(YN)
for g in (1, 2, 3):
    X = np.array([col(c)[grp == g] for c in names]).astype(int)       # 5 x n_g
    pats = {tuple(X[:, i]) for i in range(X.shape[1])}
    best = None
    for flips in itertools.product((0, 1), repeat=5):
        Y = np.where(np.array(flips)[:, None] == 1, 1 - X, X)
        order = sorted(range(5), key=lambda i: Y[i].sum())
        chain = all(np.all(Y[order[j]] <= Y[order[j + 1]]) for j in range(4))
        if chain:
            best = [("not " if f else "") + nm for nm, f in zip(names, flips)]
            break
    print(f"  ICEB {g}: {len(pats)} distinct 5-cell row patterns of the 32 possible; "
          + (f"the five columns are nested sets of rows (each contained in the next, smallest to largest) when read as: {best}"
             if best else "the five columns are not nested"))
rest = [int(np.sum(col(a) == 1 - col(b))) for a, b in (("Gender", "Hypertension"), ("Hyperlipidemia", "Family history"))]
print(f"  rows where Hypertension is the opposite of Gender: {rest[0]} of {len(rows)}; rows where Hyperlipidemia equals "
      f"Family history: {int(np.sum(col('Hyperlipidemia') == col('Family history')))} of {len(rows)}")
print(f"  rows with Smoking habits = 1 and Hyperlipidemia = 0: {int(np.sum((col('Smoking habits') == 1) & (col('Hyperlipidemia') == 0)))}; "
      f"with Smoking habits = 1 and Family history = 0: {int(np.sum((col('Smoking habits') == 1) & (col('Family history') == 0)))}")

# ---------------------------------------------------------------------------------------------------
header(7, "Table 1 p-values recomputed: one-way ANOVA (Age, BMI) and Pearson chi-square (yes/no rows)")
from scipy import stats  # noqa: E402  (scipy is only needed here)
t1p = {r[0]: r[4] for r in list(csv.reader(open(HERE / "table1_baseline.csv", encoding="utf-8")))[1:]}
for var, key in (("Age", "Age (years)"), ("BMI", "BMI (kg/m2)")):
    x = col(var)
    p_file = stats.f_oneway(*[x[grp == g] for g in (1, 2, 3)]).pvalue
    # from the printed mean +/- SD and group sizes
    ms = [tuple(int(t) for t in re.findall(r"\d+", t1[key][g])) for g in range(3)]
    gm = sum(m * k for (m, _), k in zip(ms, n)) / sum(n)
    ssb = sum(k * (m - gm) ** 2 for (m, _), k in zip(ms, n))
    ssw = sum((k - 1) * s * s for (_, s), k in zip(ms, n))
    F = (ssb / 2) / (ssw / (sum(n) - 3))
    print(f"  {var:4s} one-way ANOVA p = {p_file:.2f} on the file, {stats.f.sf(F, 2, sum(n) - 3):.2f} on the printed means and SDs; Table 1 prints p = {t1p[key]}")
for c, key in YN.items():
    x = col(c)
    kf = [int(x[grp == g].sum()) for g in (1, 2, 3)]
    kt = [first_int(t1[key][g]) for g in range(3)]
    pf = stats.chi2_contingency(np.array([kf, np.array(n) - kf]), correction=False)[1]
    pt = stats.chi2_contingency(np.array([kt, np.array(n) - kt]), correction=False)[1]
    print(f"  {c:15s} chi-square p = {pf:.2f} on the file counts {kf}, {pt:.2f} on the Table 1 counts {kt}; Table 1 prints p = {t1p[key]}")
