# W02 / #1917 · Previous excursion below 10 m and the five-click forecast

**The duration of the previous excursion below 10 m was a weaker forecast of the caller’s next long stay than the first five clicks or its earlier descent.** The sound and movement models did not separate here: they got 38 and 39 of 41 cases right. An equal-date comparison favored the sound by 23.3 percentage points over the excursion-duration rule, but its exact two-sided sign-flip p was .125. This is inconclusive, exploratory evidence from the same recordings as W02.

## What was compared

W02 used the first eligible wearer call of each excursion on seven Dominica dates. Its published outcome is `away` if no 5-second shallow visit starts within 20 minutes of click five. This reanalysis asks whether the duration of the previous excursion below 10 m predicts that outcome better than W02’s fast opening. A third, pre-coda descent forecast is the known strongest alternative.

The fixed excursion-duration rule uses the 10 m band. After W02’s five-sample trailing median, locate the last two starts of sustained shallow visits before click five. The previous excursion below 10 m starts at the first sample deeper than 10 m after the five-second shallow visit and ends at the next visit’s first sample. A duration of at least 20 minutes predicts another long stay. A previous excursion is complete only when both shallow boundaries and the departure below 10 m are observed before click five. Four first excursions have no such history and are excluded; no later call is substituted.

| Date | Eligible | Previous excursion below 10 m | Five-click opening | Earlier descent |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1 | 1/1 | 1/1 | 1/1 |
| 2014-04-24 | 2 | 1/2 | 2/2 | 2/2 |
| 2014-04-29 | 2 | 2/2 | 2/2 | 2/2 |
| 2015-03-02 | 8 | 7/8 | 6/8 | 7/8 |
| 2015-03-19 | 7 | 6/7 | 7/7 | 7/7 |
| 2015-03-26 | 9 | 5/9 | 9/9 | 9/9 |
| 2015-03-31 | 12 | 3/12 | 11/12 | 11/12 |
| **Total** | **41** | **25/41** | **38/41** | **39/41** |

The primary date-weighted difference is opening minus previous-excursion duration: **+0.232710**, exact two-sided sign-flip `p = 0.125` over all 128 sign assignments of seven date differences. It stays positive after dropping any one date, but does not meet the frozen `p ≤ .05` rule. Removing the whole 31 March date (which contains the two previously identified pairs of shared descents) leaves excursion duration 22/29, opening 27/29 and descent 28/29; the equal-date difference is +0.160384 (`p = 0.25`). These are descriptive checks on repeated and shared observations, not population-level uncertainty estimates.

Two dates tie on the primary opening comparison. Even if the other five differences all had the same sign, the smallest possible two-sided p-value would be 2/32 = 0.0625. The planned 0.05 rule was therefore unattainable on this sample.

Post-score diagnostics also show how shallow this comparison is. The previous excursion below 10 m never passed 50 m in 25/41 cases and never passed 300 m in 28/41. All 13 cases whose excursion passed 300 m lasted at least 20 minutes. Of the 16 excursion-duration misses, 11 followed excursions that did not pass 300 m. These are descriptive, post-score diagnostics; no new depth cutoff or forecast was tested, and they do not support a general inference about last-dive length.

As a post-score rival check, descent minus excursion-duration accuracy was +0.250567 date-weighted (exact two-sided sign-flip `p = 0.125`); without 31 March it was +0.181217 (`p = 0.25`). The date differences are 0, +0.5, 0, 0, +0.142857, +0.444444 and +0.666667. Three dates are tied at zero, leaving four nonzero dates; therefore the smallest attainable two-sided p-value for this comparison is 0.125. A `p ≤ .05` result is unattainable with this date-sign test and sample, even before considering dependence.

The complete miss lists use the S01 dialogue row numbers (header = row 1):

- Previous-excursion duration: `3353, 1197, 1467, 1766, 1885, 1919, 1982, 2061, 2067, 2100, 2152, 2227, 2266, 2398, 2472, 2552`.
- Five-click opening: `514, 1197, 2552`.
- Earlier descent: `232, 2472`.

## What this does and does not show

The previous-excursion-duration rule did not provide a stronger account of the W02 long-stay pattern in this subset. The opening’s point estimate was higher, while descent got one more case right. The date-level test does not establish that sound adds information beyond movement or the duration of the previous excursion below 10 m. March 31 contains repeated whales and two pairs of shared descents; omitting that entire date preserves the ranking but makes the estimate more uncertain.

The closest memory tests answer related questions on different records. T-1376 found no clear serial dependence in hunt length at its planned threshold (`p = .0524`); T-1567 later found length persistence on Gulf of California tags. #1721 tested shallow exits within one minute after a prior deep-dive cycle. Here the endpoint is W02’s ≥20-minute stay after click five, on seven already used Dominica dates. This analysis was not a new encounter, holdout, identity check or test of whether another whale heard the call. The 20-minute previous-excursion-duration cut is a fixed comparison; its departure-to-surface duration and W02’s click-five-to-return horizon have different clock origins. No general inference about last-excursion length follows.

## Reproduction and sources

Plan and frozen rules: [W02 frozen plan](../../experiments/w02-cycle-memory-plan.md). The [scorer](../../experiments/w02_cycle_memory.py) and independently written [checker](../../experiments/w02_cycle_memory_check.py) both reproduce the table and all miss lists. Python 3.11.9, NumPy 1.26.4, SciPy 1.16.2.

```sh
python3 -I experiments/w02_cycle_memory.py "$D/S01/sperm-whale-dialogues.csv" "$D/S06"
python3 -I experiments/w02_cycle_memory_check.py "$D/S01/sperm-whale-dialogues.csv" "$D/S06"
```

The W02 manifest fixes the 45 original events and outcome labels. The 41 eligible history cases use S01 dialogue rows and the 12 hash-pinned S06 v2 pressure files in [inputs.sha256](../../experiments/inputs.sha256). Credits and terms: [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. and the Dominica Sperm Whale Project; [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., CC BY 4.0. All source files stay outside the repository; only derived counts and row locators are reported.

@SeiOkami with Codex · [#1917](https://github.com/DenisSergeevitch/whales2human/pull/1917)
