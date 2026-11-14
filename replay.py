"""Regenerate the Age, BMI and five yes/no columns of the raw-data file of PMC10561639 with R's
set.seed(123), using NumPy only (no R needed; replay.R does the same in base R).

Paper: "Effect of the index of cardiac electrophysiological balance on major adverse cardiovascular
events in patients with diabetes complicated with coronary heart disease", Lin, Zhou, Wang, Guo, Chen.
PeerJ 11 (2023) e15969. https://doi.org/10.7717/peerj.15969

Supplemental Information 1 ("Raw data", Sheet1) has 165 rows in three blocks, ICEB 1 (46 rows),
ICEB 2 (57) and ICEB 3 (62), the group sizes of Table 1. Per block (g = 1, 2, 3):

  Age   a run of R's normal stream after set.seed(123):  mean + sd * z   with Table 1's mean and sd
  BMI   likewise
  five yes/no columns   set.seed(123); rbinom(n, 1, k / n)   with k the count printed in Table 1
        (each column restarts the seed: the five columns use the same uniform draws)

    Age    ICEB 1  rnorm(46, 54, 10)                      stream positions    0-45
           ICEB 2  rnorm(456, 55, 11)[400:456]                              399-455
           ICEB 3  rnorm(1262, 55, 12)[1201:1262]                          1200-1261
    BMI    ICEB 1  rnorm(1400, 28, 4)[1355:1400]                           1354-1399
           ICEB 2  rnorm(1856, 27, 5)[1800:1856]                           1799-1855
           ICEB 3  rnorm(1980, 28, 5)[1919:1980]                           1918-1979

R's generator is the Mersenne Twister with R's own seed scrambling; rnorm is R's default inversion
(two uniforms per normal); rbinom with size 1 is R's inversion algorithm for n*p < 30. All three are
implemented below, so no R is needed.

Run:  python replay.py     (needs only numpy; writes compare.csv; exits non-zero if any claimed cell differs)
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RAW = "peerj_15969_s001_raw_data.csv"
SEED = 123
N = {1: 46, 2: 57, 3: 62}                                   # Table 1 column headers (n = ...)
# Age, BMI: (mean, sd, stream position of the first value)
NORMAL = {"Age": {1: (54, 10, 0), 2: (55, 11, 399), 3: (55, 12, 1200)},
          "BMI": {1: (28, 4, 1354), 2: (27, 5, 1799), 3: (28, 5, 1918)}}
# yes/no columns: count printed in Table 1 for ICEB 1, 2, 3 (Gender: male count; the sheet codes 1 = male)
COUNTS = {"Gender": (21, 25, 35), "Hypertension": (26, 30, 28), "Hyperlipidemia": (14, 21, 15),
          "Family history": (20, 17, 21), "Smoking habits": (11, 6, 13)}
COLUMNS = ["Age", "BMI"] + list(COUNTS)
BIG = 134217728.0                                           # 2^27, R's rnorm inversion


def r_runif(seed, n):
    """R: set.seed(seed); runif(n)  (Mersenne Twister, R's default RNGkind)."""
    s = seed & 0xFFFFFFFF
    for _ in range(50):                                     # R's initial scrambling of the seed
        s = (69069 * s + 1) & 0xFFFFFFFF
    words = []
    for _ in range(625):                                    # word 0 is R's position counter, words 1-624 the key
        s = (69069 * s + 1) & 0xFFFFFFFF
        words.append(s)
    bg = np.random.MT19937()
    bg.state = {"bit_generator": "MT19937",
                "state": {"key": np.array(words[1:], dtype=np.uint32), "pos": 624}}
    u = bg.random_raw(n) * 2.3283064365386963e-10           # R: 32-bit word * 2^-32
    return np.where(u <= 0.0, 0.5 * 2.328306437080797e-10, np.where(1.0 - u <= 0.0, 1.0 - 0.5 * 2.328306437080797e-10, u))


def qnorm(p):
    """R's qnorm(p) (Wichura's algorithm AS 241), vectorised."""
    p = np.asarray(p, dtype=float)
    q = p - 0.5
    out = np.empty_like(p)
    c = np.abs(q) <= 0.425
    r = 0.180625 - q[c] * q[c]
    out[c] = q[c] * (((((((r * 2509.0809287301226727 + 33430.575583588128105) * r + 67265.770927008700853) * r
                         + 45921.953931549871457) * r + 13731.693765509461125) * r + 1971.5909503065514427) * r
                      + 133.14166789178437745) * r + 3.387132872796366608) / \
        (((((((r * 5226.495278852545925 + 28729.085735721942674) * r + 39307.89580009271061) * r
             + 21213.794301586595867) * r + 5394.1960214247511077) * r + 687.1870074920579083) * r
          + 42.313330701600911252) * r + 1.0)
    t = ~c
    r = np.where(q[t] < 0, p[t], 1.0 - p[t])
    r = np.sqrt(-np.log(r))
    near = r <= 5.0
    a = r - 1.6
    v1 = (((((((a * 7.7454501427834140764e-4 + 0.0227238449892691845833) * a + 0.24178072517745061177) * a
              + 1.27045825245236838258) * a + 3.64784832476320460504) * a + 5.7694972214606914055) * a
           + 4.6303378461565452959) * a + 1.42343711074968357734) / \
        (((((((a * 1.05075007164441684324e-9 + 5.475938084995344946e-4) * a + 0.0151986665636164571966) * a
             + 0.14810397642748007459) * a + 0.68976733498510000455) * a + 1.6763848301838038494) * a
          + 2.05319162663775882187) * a + 1.0)
    b = r - 5.0
    v2 = (((((((b * 2.01033439929228813265e-7 + 2.71155556874348757815e-5) * b + 0.0012426609473880784386) * b
              + 0.026532189526576123093) * b + 0.29656057182850489123) * b + 1.7848265399172913358) * b
           + 5.4637849111641143699) * b + 6.6579046435011037772) / \
        (((((((b * 2.04426310338993978564e-15 + 1.4215117583164458887e-7) * b + 1.8463183175100546818e-5) * b
             + 7.868691311456132591e-4) * b + 0.0148753612908506148525) * b + 0.13692988092273580531) * b
          + 0.59983220655588793769) * b + 1.0)
    val = np.where(near, v1, v2)
    out[t] = np.where(q[t] < 0, -val, val)
    return out


def r_rnorm_std(seed, n):
    """R: set.seed(seed); rnorm(n)  (inversion): z[k] from the uniforms 2k and 2k+1."""
    u = r_runif(seed, 2 * n)
    return qnorm((np.floor(BIG * u[0::2]) + u[1::2]) / BIG)


def r_rbinom1(seed, n, p):
    """R: set.seed(seed); rbinom(n, 1, p)  (inversion algorithm, one uniform per draw)."""
    u = r_runif(seed, n)
    pp = min(p, 1.0 - p)
    q = 1.0 - pp
    ix = np.where(u < q, 0, 1)                              # u < (1-p)^1 gives 0, otherwise 1
    return (1 - ix) if p > 0.5 else ix


def load_raw():
    with open(HERE / RAW, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def generate():
    """{column: {group: array}} of the generated values (before rounding)."""
    z = r_rnorm_std(SEED, 2000)
    gen = {c: {} for c in COLUMNS}
    for c in ("Age", "BMI"):
        for g, (mean, sd, start) in NORMAL[c].items():
            gen[c][g] = mean + sd * z[start:start + N[g]]
    for c, counts in COUNTS.items():
        for g in (1, 2, 3):
            gen[c][g] = r_rbinom1(SEED, N[g], counts[g - 1] / N[g])
    return gen


def main():
    rows = load_raw()
    groups = [int(r["ID"].split()[1].split("-")[0]) for r in rows]
    assert [groups.count(g) for g in (1, 2, 3)] == [N[1], N[2], N[3]], "block sizes differ from Table 1"
    gen = generate()
    out, tally = [], {c: [0, 0] for c in COLUMNS}
    seen = {g: 0 for g in (1, 2, 3)}
    for r, g in zip(rows, groups):
        i = seen[g]
        seen[g] += 1
        rec = {"excel_row": r["excel_row"], "ID": r["ID"]}
        for c in COLUMNS:
            pub_txt, v = r[c], gen[c][g][i]
            pub = float(pub_txt)
            if c in ("Age", "BMI"):
                ok = float(f"{v:.5f}") == pub               # the file prints at most 5 decimals
                d = pub - v
                rec[f"{c}_published"], rec[f"{c}_generated"] = pub_txt, repr(float(v))
                rec[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
            else:
                ok = int(v) == pub
                rec[f"{c}_published"], rec[f"{c}_generated"], rec[f"{c}_diff"] = pub_txt, str(int(v)), "0" if ok else str(pub - int(v))
            tally[c][0] += ok
            tally[c][1] += 1
        out.append(rec)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    for c, (ok, n) in tally.items():
        print(f"{c}: {ok} of {n} cells reproduced")
    ok = sum(v[0] for v in tally.values())
    n = sum(v[1] for v in tally.values())
    print(f"\n{ok} of {n} claimed cells reproduced by set.seed(123) with rnorm and rbinom (Age and BMI to 5 decimals, "
          "yes/no columns exactly).")
    return 0 if ok == n else 1


if __name__ == "__main__":
    sys.exit(main())
