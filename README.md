# Reproducing data in "Effect of the index of cardiac electrophysiological balance on major adverse cardiovascular events in patients with diabetes complicated with coronary heart disease" with a random number generator

**Summary**

- 1,155 cells of the paper's Supplemental Information 1 ("Raw data", 165 rows) are reproduced exactly: the columns Age and BMI (330 values, to the file's 5 decimals) and the five 0/1 columns Gender, Hypertension, Hyperlipidemia, Family history and Smoking habits (825 values).
- The recipe is R's `set.seed(123)` with `rnorm` (Age, BMI) and `rbinom(n, 1, k/n)` (the 0/1 columns), run separately for the three ICEB groups with the means, SDs and counts printed in Table 1.
- The paper presents the file as "Raw data" of enrolled patients and describes no simulation or random generation; its only named software is SPSS.
- The three outcome columns (stroke, myocardial infarction, cardiovascular death) are not reproduced by any generator tried, and their counts differ from Table 2 in 7 of 9 cells.

## Paper

Yuan Lin, Fang Zhou, Xihui Wang, Yaju Guo, Weiguo Chen. "Effect of the index of cardiac electrophysiological balance on major adverse cardiovascular events in patients with diabetes complicated with coronary heart disease". *PeerJ* 11, e15969 (2023). DOI: [10.7717/peerj.15969](https://doi.org/10.7717/peerj.15969). Europe PMC: [PMC10561639](https://europepmc.org/article/PMC/PMC10561639).

## Table or Dataset

The values are in Supplemental Information 1, `peerj-11-15969-s001.xlsx`, sheet `Sheet1`: 165 rows (IDs `ICEB 1-1` to `ICEB 3-62`), 10 data columns, and a legend row under the header. The supplement is titled "Supplemental Information 1 Raw data." The Data Availability statement says "The raw data is available in the Supplemental Files." The legend row says, for Age, "Accurate to the present day, ensuring that the data remains a continuous variable." (from the spreadsheet, not the article), and "1: Male; 0: Female" for Gender.

What the paper says about the study (Methods): "A total of 920 diabetic patients were enrolled in this longitudinal study." Table 1 is "Baseline characteristics of the participants." with column headers ICEB 1 (n = 46), ICEB 2 (n = 57) and ICEB 3 (n = 62). The Results say: "Upon completion of the follow-up, 46 (5.0%) major adverse cardiac events were observed in the normal ICEB group, 57 (6.2%) in the low ICEB group, and 62 (6.8%) in the high ICEB group." The sheet's three blocks have 46, 57 and 62 rows. The paper does not say how the 165 rows relate to the 920 patients. The statistics section names "SPSS 19.0 software"; no simulation, random generation or R is mentioned anywhere in the article.

## Finding

Each column, within each ICEB group, equals a run of one seeded stream. In R:

```r
# Age and BMI: mean + sd * z, with Table 1's mean and sd; each line starts from set.seed(123)
set.seed(123); age1 <- rnorm(46, 54, 10)                   # ICEB 1, stream positions 0-45
set.seed(123); age2 <- rnorm(456, 55, 11)[400:456]         # ICEB 2, positions 399-455
set.seed(123); age3 <- rnorm(1262, 55, 12)[1201:1262]      # ICEB 3, positions 1200-1261
set.seed(123); bmi1 <- rnorm(1400, 28, 4)[1355:1400]       # positions 1354-1399
set.seed(123); bmi2 <- rnorm(1856, 27, 5)[1800:1856]       # positions 1799-1855
set.seed(123); bmi3 <- rnorm(1980, 28, 5)[1919:1980]       # positions 1918-1979
# the five 0/1 columns: k is the count printed in Table 1 (Gender: the male count)
set.seed(123); hypertension1 <- rbinom(46, 1, 26/46)       # same for every column and group
```

- **Ranges.** Age 25.73–81.37, BMI 13.85–42.08 over the 165 rows (`checks.py`, observation 2). The values are printed with 5 decimals; the largest |published − generated| is 4.98e-06.
- **Normal columns.** All six (mean, SD) pairs printed in Table 1 (54 ± 10, 55 ± 11, 55 ± 12 and 28 ± 4, 27 ± 5, 28 ± 5) are the parameters of the six runs; the window start differs for each run (see Technical notes).
- **0/1 columns.** Within a group, the five columns use the same uniform draws (each restarts `set.seed(123)`), so they are nested sets of rows (observation 6). The rate given to `rbinom` is the Table 1 count over n; the resulting counts in the file differ from Table 1 by 1 or 2 in 11 of 15 cells (observation 3).
- **Not said in the paper.** The paper does not say any of these values were simulated or generated.

Run `python replay.py` (NumPy only; R's generator is re-implemented) or `Rscript replay.R` (base R). Both print, as their last line, `1155 of 1155 claimed cells reproduced ...` (replay.py: `... by set.seed(123) with rnorm and rbinom ...`; replay.R: `... in R by set.seed(123) with rnorm and rbinom.`).

## Published vs generated values

First two and last row of each ICEB group (generated values rounded to 5 decimals). All 165 rows, with unrounded values and differences, are in `compare.csv`.

<table>
<tr><th rowspan="2">Sheet row</th><th rowspan="2">ID</th><th colspan="2">Age</th><th colspan="2">BMI</th><th colspan="2">Gender</th><th colspan="2">Hypertension</th><th colspan="2">Hyperlipidemia</th><th colspan="2">Family history</th><th colspan="2">Smoking habits</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
<tr><td>3</td><td>ICEB 1-1</td><td>48.39524</td><td>48.39524</td><td>31.6123</td><td>31.6123</td><td>0</td><td>0</td><td>1</td><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
<tr><td>4</td><td>ICEB 1-2</td><td>51.69823</td><td>51.69823</td><td>36.02229</td><td>36.02229</td><td>1</td><td>1</td><td>0</td><td>0</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td></tr>
<tr><td>48</td><td>ICEB 1-46</td><td>42.76891</td><td>42.76891</td><td>25.73556</td><td>25.73556</td><td>0</td><td>0</td><td>1</td><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
<tr><td>49</td><td>ICEB 2-1</td><td>51.10003</td><td>51.10003</td><td>21.84418</td><td>21.84418</td><td>0</td><td>0</td><td>1</td><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
<tr><td>50</td><td>ICEB 2-2</td><td>54.19088</td><td>54.19088</td><td>20.55318</td><td>20.55318</td><td>1</td><td>1</td><td>0</td><td>0</td><td>1</td><td>1</td><td>1</td><td>1</td><td>0</td><td>0</td></tr>
<tr><td>105</td><td>ICEB 2-57</td><td>25.72985</td><td>25.72985</td><td>26.96249</td><td>26.96249</td><td>0</td><td>0</td><td>1</td><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
<tr><td>106</td><td>ICEB 3-1</td><td>62.4382</td><td>62.4382</td><td>25.64796</td><td>25.64796</td><td>1</td><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
<tr><td>107</td><td>ICEB 3-2</td><td>45.90988</td><td>45.90988</td><td>31.43068</td><td>31.43068</td><td>0</td><td>0</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>0</td><td>0</td></tr>
<tr><td>167</td><td>ICEB 3-62</td><td>64.03954</td><td>64.03954</td><td>31.91639</td><td>31.91639</td><td>1</td><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
</table>

## Supporting observations

`python checks.py` prints these with their numbers:

1. **Sizes.** The sheet has 165 rows (46 + 57 + 62), equal to Table 1's group sizes and to the 46, 57 and 62 events in the Results, i.e. 17.9% of the 920 patients named in the Methods.
2. **Table 1 mean ± SD against the file.** Recomputed from the file, 5 of 6 cells equal the printed values. Age in ICEB 2 is 54.66 ± 11.74 in the file (rounds to 55 ± 12); Table 1 prints 55 ± 11, which is the SD given to the generator.
3. **Table 1 counts against the file.** 4 of 15 counts equal the file's; 11 differ by 1 or 2 (for example Gender, ICEB 1: file 23 male, Table 1 21). The printed percentages equal count/n in only 3 of 12 cells (for example ICEB 3 hypertension: 28/62 = 45.2%, printed 51%).
4. **Table 2 against the file.** The three outcome columns give counts that differ from Table 2 in 7 of 9 cells. Table 2's three counts add up to n in every group, but only 161 of the 165 rows have exactly one event (3 rows have none, 1 has two).
5. **Table 2 p-values.** A chi-square test on the printed counts gives p = 0.68, 0.50 and 0.77 for stroke, myocardial infarction and cardiovascular death; the table prints 0.82, 0.08 and 0.02. The Methods name "Chi-square tests" for categorical data but not which test gave these p-values or the odds ratios.
6. **Nested 0/1 columns.** In each group the five 0/1 columns are nested sets of rows (each contained in the next, after flipping the sense of some). Hypertension is the opposite of Gender in 157 of 165 rows. No row has Smoking habits = 1 together with Hyperlipidemia = 0 or Family history = 0.
7. **Table 1 p-values.** Recomputed one-way ANOVA p for Age is 0.99 on the file and 0.87 on the printed means and SDs (printed: 0.5); chi-square p values on the file counts are 0.15, 0.58, 0.43, 0.18, 0.18 for Gender to Smoking habits (printed: 1, 0.9, 0.3, 0.2, 0.08).

## Not explained

- **The three outcome columns** (Non-Fatal Stroke, Non-Fatal Myocardial Infarction, Cardiovascular Death; 495 cells) are not reproduced. `scan_outcomes.py` (output in `screen/outcome_scan.txt`) tried `rbinom` with the Table 2 counts (290 of 495 cells agree; an independent column with the same rates agrees in about 282), single-threshold and three-interval windows over `set.seed(123)` positions 0–59,999 and over `set.seed(1)` to `set.seed(300)` (positions 0–2,499): no window fits. They may come from another procedure, a different language or a real record.
- **The program.** Each block restarts `set.seed(123)` at a different stream position (0, 399, 1200, 1354, 1799, 1918); the gaps between them are not explained, and no single seed-once program was found. The values and window starts could also result from selecting among several runs.
- **Tables 3 and 4** (hazard ratios, spline model) need time-to-event data, which the file does not contain, so they cannot be rechecked.
- The relation of the 165 rows to the 920 patients is not stated in the paper.

## Open checks

- Whether the authors hold a different data file or an earlier version (thesis, preprint) of this cohort; none was searched for or found here.

## Technical notes

- Stream: R's default Mersenne Twister with R's seed scrambling; `replay.py` rebuilds it with NumPy's `MT19937`. `rnorm` is R's inversion method (two uniforms per normal, `BIG = 2^27`), so "stream position" counts normals; `rbinom(n, 1, p)` is R's inversion algorithm with one uniform per draw.
- Normal blocks, group: positions, map. ICEB 1: Age 0–45 `54 + 10 z`, BMI 1354–1399 `28 + 4 z`. ICEB 2: Age 399–455 `55 + 11 z`, BMI 1799–1855 `27 + 5 z`. ICEB 3: Age 1200–1261 `55 + 12 z`, BMI 1918–1979 `28 + 5 z`.
- The screen reported only Age and BMI; the 0/1 columns were found in review.
- Age and BMI are compared after rounding the generated value to the file's 5 decimals.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | peerj-11-15969-s001.xlsx [Sheet1], column 'Age' | — (R's generator) | R: `set.seed(123)`, then `rnorm(1262, 55, 12)` | 1200–1261 | 62 of 62 |
| F1B2 | peerj-11-15969-s001.xlsx [Sheet1], column 'BMI' | — (R's generator) | R: `set.seed(123)`, then `rnorm(1980, 28, 5)` | 1918–1979 | 62 of 62 |
| F1B3 | peerj-11-15969-s001.xlsx [Sheet1], column 'Age' | — (R's generator) | R: `set.seed(123)`, then `rnorm(456, 55, 11)` | 399–455 | 57 of 57 |
| F1B4 | peerj-11-15969-s001.xlsx [Sheet1], column 'BMI' | — (R's generator) | R: `set.seed(123)`, then `rnorm(1856, 27, 5)` | 1799–1855 | 57 of 57 |
| F1B5 | peerj-11-15969-s001.xlsx [Sheet1], column 'Age' | — (R's generator) | R: `set.seed(123)`, then `rnorm(46, 54, 10)` | 0–45 | 46 of 46 |
| F1B6 | peerj-11-15969-s001.xlsx [Sheet1], column 'BMI' | — (R's generator) | R: `set.seed(123)`, then `rnorm(1400, 28, 4)` | 1354–1399 | 46 of 46 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `peerj_15969_s001_raw_data.csv` | the 165 rows of Sheet1 transcribed, with the paper's column names (`excel_row` and `ID` first) |
| `table1_baseline.csv`, `table2_events.csv` | Tables 1 and 2 as printed |
| `replay.py` | regenerates the 1,155 cells with NumPy only; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.R` | the same recipe in base R |
| `checks.py` | consistency checks that need no generator (observations 1–7) |
| `scan_outcomes.py`, `screen/outcome_scan.txt` | the attempts on the three outcome columns |
| `transcribe.py` | rebuilds the three CSVs from `sources/` (needs `openpyxl`) |
| `compare.csv` | published, generated and diff per cell |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the article XML and the supplement; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Funding). "This work was supported by Key R & D projects of science and Technology Department of Shaanxi Province—General Projects (2018SF-114), the Key R & D projects of science and Technology Department of Shaanxi Province—General Projects (2019JM-136) and the Hospital Natural Science Project (2019KY0106). The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
