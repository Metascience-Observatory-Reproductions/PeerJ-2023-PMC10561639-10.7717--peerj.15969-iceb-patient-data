# Regenerate the Age, BMI and five yes/no columns of the raw-data file of PMC10561639 in base R.
#
# Per ICEB group (n = 46, 57, 62, the column headers of Table 1):
#   Age, BMI  a run of the normal stream after set.seed(123), mean + sd * z with Table 1's mean and sd
#   five yes/no columns   set.seed(123); rbinom(n, 1, k / n)  with k the count printed in Table 1
# The program that made the sheet is unknown; this recipe fits the numbers.
#
# Run:  Rscript replay.R     (exits non-zero if any claimed cell fails to reproduce)

raw <- read.csv("peerj_15969_s001_raw_data.csv", colClasses = "character", check.names = FALSE, encoding = "UTF-8")
grp <- as.integer(sub("^ICEB ([0-9])-.*$", "\\1", raw$ID))
n <- c(46, 57, 62)
stopifnot(all(table(grp) == n))

gen <- list()
# ---- Age: ICEB 1 rnorm(46, 54, 10) positions 0-45; ICEB 2 positions 399-455; ICEB 3 positions 1200-1261
gen$Age <- list()
set.seed(123); gen$Age[[1]] <- rnorm(46, 54, 10)
set.seed(123); gen$Age[[2]] <- rnorm(456, 55, 11)[400:456]
set.seed(123); gen$Age[[3]] <- rnorm(1262, 55, 12)[1201:1262]
# ---- BMI: positions 1354-1399, 1799-1855, 1918-1979
gen$BMI <- list()
set.seed(123); gen$BMI[[1]] <- rnorm(1400, 28, 4)[1355:1400]
set.seed(123); gen$BMI[[2]] <- rnorm(1856, 27, 5)[1800:1856]
set.seed(123); gen$BMI[[3]] <- rnorm(1980, 28, 5)[1919:1980]
# ---- yes/no columns: counts printed in Table 1 (Gender: male count; 1 = male in the sheet)
counts <- list(Gender = c(21, 25, 35), Hypertension = c(26, 30, 28), Hyperlipidemia = c(14, 21, 15),
               `Family history` = c(20, 17, 21), `Smoking habits` = c(11, 6, 13))
for (col in names(counts)) {
  gen[[col]] <- list()
  for (g in 1:3) { set.seed(123); gen[[col]][[g]] <- rbinom(n[g], 1, counts[[col]][g] / n[g]) }
}

ok <- 0; tot <- 0
for (col in names(gen)) {
  hit <- 0
  for (g in 1:3) {
    pub <- as.numeric(raw[[col]][grp == g])
    v <- gen[[col]][[g]]
    same <- if (col %in% c("Age", "BMI")) round(v, 5) == pub | abs(v - pub) < 5.0000001e-06 else v == pub
    hit <- hit + sum(same)
  }
  cat(sprintf("%s: %d of %d cells reproduced\n", col, hit, nrow(raw)))
  ok <- ok + hit; tot <- tot + nrow(raw)
}
cat(sprintf("\n%d of %d claimed cells reproduced in R by set.seed(123) with rnorm and rbinom.\n", ok, tot))
quit(status = if (ok == tot) 0 else 1)
