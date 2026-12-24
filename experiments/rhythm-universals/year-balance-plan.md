# T-1762 · Can one Pacific year carry the late-ending coda pattern?

Owner: @SeiOkami with Codex. This is a sensitivity audit of released observations already used by T-1762; every outcome is exploratory. It cannot show biological replication.

## Question and closest result

T-1762 reports that the final within-coda gap is the longest in 66%, 69%, 64% and 69% of Pacific codas with 5, 6, 7 and 8 clicks, against respective chances 25%, 20%, 16.67% and 14.29%. Dates were equally weighted within clans, but the number of dates sampled per calendar year was not balanced. This audit asks whether each of those four excesses survives equal calendar-year weighting and how many calendar-year blocks must be removed, chosen adversarially, before the equal-year contrast reaches chance. The closest other work is #1709, which tests whether clan style carries over between eras; #24 tests year-only date blocks for accent transfer. Neither reports this terminal-rank contrast. #2018, #2050, #1933 and #1982/#2048 are treated as distinct per coordinator's survey; this test does not re-estimate their same-form timing, G4 missing-type or repertoire outcomes.

## Data and unit

Use only Hersh et al. / Pacific archive teams' S02 Pacific table version 2, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. It is the same exploratory table as T-1762. The data stays outside the public tree; publish code and aggregate summaries only. The unit for the adversarial deletion is the **calendar year**, removing that year across all clans and dates together. Clan-years and calls are not independent animals. Report the number of represented clans and clan-year/date cells by length; do not calculate an animal-level p-value, confidence interval or replication claim.

Include rows with a nonempty `clan_name`, `nclicks` exactly 5, 6, 7 or 8, and all `ICI1` through `ICI(nclicks−1)` present, finite and strictly positive. Use the raw declared intervals, without additional decimal rounding. A complete date is a calendar-valid, zero-padded `YYYY-MM-DD`. Its grouping key is `loc + date`, matching T-1762; calendar year is the first four characters of `date`, which is canonical if the separate `year` field disagrees. Count and report those disagreements and provide a sensitivity excluding them. Rows dated with a four-digit year only are excluded from the primary and counted separately; a sensitivity includes them as a single `loc + year-only` date bucket within that year, never as multiple dates. Rows with blank or otherwise incomplete dates are excluded from both year analyses and tallied by reason. No inference of silence or independent encounters is made.

## Outcomes and comparisons

For each coda, mark the final gap as a hit only when it is the unique maximum. This reproduces the original `argmax` tie rule, where an exact tie is assigned to the earliest gap and so cannot create a final-gap hit. For each length, compute each clan × date hit fraction; average dates equally within each clan, then clans equally, to reproduce the established date-balanced estimate. The chance is exactly `1/(nclicks−1)`.

For the year-balanced contrast, first average date fractions equally within each clan × year, then average represented clans equally within each year. Each calendar year's contrast is this annual estimate minus `1/(nclicks−1)`. The primary year-balanced result is the arithmetic mean of those annual contrasts, with every represented year equal. Report each annual value, its contributing clans, dates and eligible-coda count, plus the date-balanced reference. Do this separately for 5, 6, 7 and 8 clicks; do not pool lengths or tune a cutoff.

For each length, sort annual contrasts from largest to smallest. For `r = 0..K−2`, remove the `r` largest annual contrasts and calculate the mean of the remaining `K−r` years. The **sharp minimum adversarial deletion count** is the first `r` whose remaining mean is `≤ 0` (at or below chance), requiring at least two years remain; if none exists report “not overturned while retaining two years.” This is exact: for any fixed `r`, dropping the `r` largest annual contributions minimizes the remaining mean. Also report the leave-one-year-out minimum and maximum. This is a robustness bound over observed year labels, not a randomization or inferential p-value.

A prespecified tie sensitivity assigns a coda with `t` exactly equal maximal gaps a fractional hit `1/t` when the final gap is among those maxima, otherwise 0; rerun all four summaries and deletion bounds. Decimal strings are compared exactly, with no extra quantization. The partial-date and `year`-mismatch sensitivities above use the same frozen equations.

## Interpretation and failure

If a length's year-balanced contrast is `≤ 0`, or deleting one or a few years can reach `≤ 0`, repeated-year sampling is a viable explanation for that length's pooled excess. If the contrast stays positive after every single-year deletion, this weakens only the single-year concentration explanation; it does not address annotation segmentation, identity, within-year duplicate events or shared clan history. A year-balanced positive result is not independent population transfer. Preserve all four outcomes and any counterexample, even if mixed.

## Replay and provenance

After this plan is committed, implement and run the small standard-library-only scorer from the repository root. Put the exact pinned input at `$D/S02/pacific_coda_data.csv` and invoke:

```sh
python3 -I experiments/rhythm-universals/year_balance.py "$D/S02/pacific_coda_data.csv"
```

The scorer must verify the SHA-256 before reading rows. Before reporting a result, independently recalculate annual contrasts and the sorted deletion bound in a second implementation, and verify the historical date-balanced percentages from direct source rows. No source rows, coordinates, private paths or raw table will be committed.

## Dated implementation correction, before the scored replay · 2026-12-23

The first mechanical replay treated the CSV literal `#N/A` as an eighth clan. The T-1762 reader uses pandas' default missing-value handling, which treats this exact token as missing, and the plan requires a named clan. Exclude `clan_name == "#N/A"` as missing in every pass. The first replay is discarded; no outcome from it is used in the result. The exact-token exclusion is an input-parsing correction, not a change to the frozen contrast, weighting, cutoff or date rules.
