# T-806 · Returning individual codes

@weals-theater with OpenAI Codex · 2026-12-22 · [#806](https://github.com/DenisSergeevitch/whales2human/pull/806) · [Original plan](https://github.com/weals-theater/whales2human/blob/6d5a12dd788117c81a164f1f3f33f65f1bec77af/experiments/individual-history-plan.md) · [Replay](../../experiments/README.md#t-806-returning-individual-codes)

**For a supplied individual code, does its earlier repertoire improve on the other codes in its unit?** Among 774 named fives over 28 dates, mean multiclass Brier loss was 0.3644 for own history, 0.6574 for peers and 0.4970 for both. All four tests met the original full-sample margins and stayed positive after any single target-date omission. The H2 gain over combined history has a 95% date interval of −.0129 to .2766. Removing unit F reversed the length gain. 7 February 2005 supplies 94.9% of the H4 mean. Omitting it leaves gains of .00157 over zero and .00418 over the delayed control, both below .01.

## Scope and decisions

[S82R](../../SOURCES.md#s82r-recording-identifiers) by Diamant, Gruber, Gero & Beguš (2026), Project CETI and the Dominica Sperm Whale Project, 3c0fe9dc. Historical keys 1–4930 of allcodas. These calls overlap S01. Only this workbook is read. No separate data license established. Use the original links and keep inputs outside the repository.

Forecast before the date, conditional on the supplied code and for H2 on a named five. H3 also supplies its 1+1+3 label. H4 uses co-recording and both observed rates, so it measures association. The four margins and positive leave-date checks follow the original plan unchanged.

Unlike #767, which predicted a unit, the unit is fixed here. The earlier work and eligible coverage were known. Read all 4,930 positive complete gap vectors at 0.1 µs resolution. Remove every copy of the four repeated rows within date before restricting to plain four-digit IDN. This leaves 1,615 rows for 23 codes across 46 unit-days. Repeat with all 1,619 coded rows. Anonymous and ambiguous rows cannot form peers.

For each stratum take every strictly earlier day of the same unit. Require three rows each from the target code and from all other codes pooled. Use empirical probabilities, or median summed gap seconds for H3. Compare with pooling both and with weighting each peer equally regardless of count. Give each target code equal weight within a unit-day after averaging its rows, then units within date and dates equally. Assess relative reductions after averaging. H2 uses sum of squared errors over 1+1+3, 2+3, 5R1, 5R2 and 5R3. Exclude NOISE for H2 only among fives and require 1+1+3 for H3.

For H4 use all lengths. Subtract own earlier five rate from the rate in this REC, requiring three prior and two current rows per code. Average products across unordered code pairs, recordings, units and dates successively. Require both partners have a previous eligible day with two or more marks across recordings and three still earlier. Substitute each latest such residual in turn and average the two products as control.

## Evidence

| Target | Rows / dates | Own | Other codes | Combined | Equal peers |
| --- | ---: | ---: | ---: | ---: | ---: |
| H1 five vs other, Brier | 1,282 / 33 | .12374 | .24490 | .20074 | .23406 |
| H2 type, Brier | 774 / 28 | .36440 | .65742 | .49702 | .68726 |
| H3 absolute seconds | 485 / 23 | .18315 | .25850 | .23307 | .24189 |

H1 and H2 required .01 and .02 less loss than peers respectively and any improvement over combined. H3 required 5% over both and gained 29.15% and 21.42%. H4 across 38 pairs in 26 recordings over 16 dates gave .02886 against zero and −.00751 delayed, clearing both .01 margins. All four cover F, J and U, exceeding six dates and two units.

Holding forecasts fixed, omit one date. Gains over peers and combined ranged .1071–.1499 and .0640–.1024 for H1, .2423–.3281 and .1019–.1616 for H2, 24.80–32.56% and 16.56–24.32% for H3. H4 gains ranged .00157–.03130 over zero and .00418–.03970 over lag. The sign survives but full margins can vanish.

Dropping F reverses H1 (−.01091 and −.01224) and shrinks H4 to .00266 over zero and .00779 over lag. Dropping J or U preserves those margins. All single-unit omissions keep H2 gains at least .2807 and .1257, H3 at least 11.04% and 6.08%. Restoring repeats leaves all decisions unchanged with H1 and H2 gains over peers .12116 and .29352, H3 29.32%, and H4 product .02912.

At keys 1057, 1979 and 2052 the own vs peer losses were respectively 1 vs .0725, 2 vs .0352 and .52055 vs .06750 s. Codes 5727 and 5561 in DOM20100304_0005 part 1 have product −.01979 vs +.07411 delayed.

## How much do the target dates matter?

The maintainer flagged 7 February 2005 and requested date-grouped uncertainty. This [exploratory review check](../../experiments/coda-806-dates.md) keeps the original forecasts, historical libraries and eligibility fixed. Resample whole target dates with replacement 100,000 times per test, pairing every method within each draw. The table gives the mean gain and the central 95% of these draws. Positive favors own history. H1 and H2 use Brier differences. H3 uses the reduction divided by the rival's mean absolute error in each draw.

| Test | Over pooled peers | Over combined history | Over equally weighted peers |
| --- | ---: | ---: | ---: |
| H1 | .1212 [.0409, .1905] | .0770 [.0081, .1354] | .1103 [.0370, .1738] |
| H2 | .2930 [.0858, .5111] | .1326 [−.0129, .2766] | .3229 [.1114, .5448] |
| H3 | 29.15% [9.67%, 45.45%] | 21.42% [3.26%, 37.93%] | 24.28% [0.37%, 43.15%] |

H2 improves on the peer libraries across this interval. The comparison with combined history allows a small loss. H3's interval against combined history extends below the planned 5% gain. These are unadjusted sensitivity intervals for the observed mix of dates. Repeated codes, overlapping historical libraries and shared unit conditions limit any population interpretation. The replay also prints each method's interval.

### The H4 average depends on 7 February 2005

The mean product was .02886 [−.00111, .08510] against zero. The delayed product averaged −.00751 [−.01941, .00071], giving a paired gain of .03637 [−.00155, .10437]. Both gain intervals include zero. The same-recording product was positive on 8 of 16 dates and exceeded the delayed product on 9 of 16.

| Date | Unit | Same REC | Delayed | Difference |
| --- | --- | ---: | ---: | ---: |
| 2005-02-03 | F | .00348 | .00025 | .00323 |
| **2005-02-07** | **F** | **.43819** | **−.08113** | **.51932** |
| 2005-02-17 | F | −.00066 | −.00398 | .00331 |
| 2005-03-09 | F | .00000 | .00000 | .00000 |
| 2008-03-23 | F | .01081 | −.02521 | .03602 |
| 2008-05-04 | J | .00072 | .00046 | .00026 |
| 2009-01-31 | J | −.00329 | −.00380 | .00051 |
| 2009-02-09 | F | .00218 | .00231 | −.00013 |
| 2009-02-18 | F | −.00458 | .00303 | −.00761 |
| 2010-01-23 | F | .00552 | .00151 | .00401 |
| 2010-02-01 | U | −.00775 | −.00170 | −.00606 |
| 2010-02-11 | U | .02546 | −.02637 | .05183 |
| 2010-02-12 | F | −.00279 | .00665 | −.00944 |
| 2010-03-04 | F | −.00636 | .00713 | −.01350 |
| 2010-03-30 | J | −.00027 | .00054 | −.00081 |
| 2010-04-13 | J | .00110 | .00010 | .00100 |
| All 16 dates | | .02886 | −.00751 | .03637 |
| Other 15 dates | | .00157 | −.00261 | .00418 |

The 7 February product contributes .43819 / 16 to the mean, or 94.9% of the total. Omitting that target date leaves both gains positive and below .01. The plan requires positive signs after deletion and applies the .01 margins only to the full sample. A change in activity shared by the entire unit that day could move both rates together. Substituting a residual from another date also removes that shared state. The delayed control therefore cannot isolate an interaction between the two whales.

## Check and limits

A separate script refilters each earlier history directly, uses a count identity for multiclass Brier and reconstructs per-row weights. It caught an initial H4 coding error that restricted the calculation to 1+1+3 (10 pairs, both means zero). Applying the planned all-length rule gives matching means to eight decimals on all four tests. No thresholds changed. For the date check a separate local calculation extended the explicit row weights to equal peers, multiplied date scores by draw counts and verified all interval endpoints to eight decimal places on the same workbook.

These overlapping historical calls supply codes. Attribution, global label construction, recording context and repeated animals may explain the gains. H3 conditions on a label that may use duration. No caller identification, independent transfer, hearing, directed reply or meaning follows. Date omissions are sensitivity checks, without an independence assumption.

**Next test.** Repeat on new dates from other units with independently checked attribution and types fixed in advance.

[Within-type caller-code follow-up](../../experiments/paired-id-shape/README.md) ([#2455](https://github.com/DenisSergeevitch/whales2human/pull/2455)): within a shared excerpt on both dates, normalized rhythm matched supplied codes at 67.22% by unit. The date-swap tail and date-omission checks failed.
