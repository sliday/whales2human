# T-2029 · Paired feeding-start alignment

Exploratory reuse of Norwegian one-minute tables. [Plan](plan.md) ·
[Finding and limitations](../../theories/failed/feeding-start-alignment.md) ·
[PR #2029](https://github.com/DenisSergeevitch/whales2human/pull/2029).

The scorer groups marked minute rows into bouts when separated by at most 1,
3, or 5 valid unmarked rows. For each A bout, it compares B's chance of a new
bout onset within 120 seconds of A's onset with the chance around the earliest
later positive A minute at least 120 seconds into that same bout. It requires
the full two-tag coverage window and finite depths at both anchors. Direction
means are averaged within pair; pairs are then weighted equally. It tests B
clock shifts of −30, 0, and +30 seconds. Missing or non-baseline rows break
the series. The flags do not identify exact onsets, callers or received sound.

The S148M `mtab.Rd` and S160W `Supplementary_data.Rdata` inputs are not
included. Use the pinned files listed in the [plan](plan.md) in an external
directory `$D`. The tested environment was Python 3.11.9, `rdata==1.0.0`,
`numpy==1.26.4`, and `pandas==2.2.3`. Run from the checkout root:

```sh
python -I experiments/paired-feeding-start-alignment/score.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata" > "$D/t2029-score.txt"
python -I experiments/paired-feeding-start-alignment/check.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata" --score-output "$D/t2029-score.txt"
```

The checker reconstructs the row sequences and compares all 81 `SUMMARY` and
`GROUP` lines from source. For an additional source-locator audit, save the
case-level outcomes outside the checkout and compare the two files:

```sh
python -I experiments/paired-feeding-start-alignment/score.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata" --case-out "$D/t2029-score-cases.csv" > "$D/t2029-score.txt"
python -I experiments/paired-feeding-start-alignment/check.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata" --score-output "$D/t2029-score.txt" --case-out "$D/t2029-check-cases.csv"
diff -u "$D/t2029-score-cases.csv" "$D/t2029-check-cases.csv"
```

The private audit contained source-row locators and is not part of this
contribution. No source records or row-level result tables are redistributed.

At the published clocks the equal-pair 2019 onset-minus-control contrasts
were −8.60, −12.78 and −13.96 percentage points at the three gap rules. All
four 2019 groups had eligible paired anchors under each rule, and the contrast
stayed negative in every corrected ±30-second clock sensitivity. Relative to the superseded convention, case outcomes differ for 0/387 cases at 0 s, 35/387 at −30 s, and 35/387 at +30 s (70/774 nonzero-shift outcomes total); eligible anchor counts are unchanged. At −30/+30 s, corrected contrasts are −10.451389/−5.682870, −10.970395/−2.878289, and −11.527778/−3.472222 pp. The superseded convention gave −10.03/−6.10, −3.57/−10.28, and −3.54/−11.46 pp. The earlier 2005/2017 panel varied with clock setting and is not independent confirmation.
