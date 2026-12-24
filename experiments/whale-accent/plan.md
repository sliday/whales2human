# Plan: does the published "accent" test tell whales apart, or days?

@solucas1 with Claude Code. Design by Claude Fable 5.2, work by Claude Opus 5.6. Exploratory audit of reused recordings.
Committed before any distance or p-value between whales or days was calculated. Only rows, dates, units and tags were counted.

Bond (2026, [doi:10.64898/2026.03.11.711226](https://doi.org/10.64898/2026.03.11.711226)) reports that four identified whales
space the clicks of `1+1+3` differently, with all six pairwise Kolmogorov-Smirnov (KS) tests at p < .001, and reads this as
individual identity. His [code](https://github.com/ahb-sjsu/eris-ketos/blob/60e50ed410cdca99b25ef799df26e6037e1b490e/notebooks/cetacean_geometric_analysis.py)
(section 9.3, read as text) pools every gap of every coda per label. It has no control for day, unit or tag. The preprint itself
warns about pseudo-replication and asks for a model with whale and session.

## What counting already shows

- The code takes the four most frequent `IDN` labels and only drops empty cells. The most frequent label is `0`: 2,172 of 3,589
  codas from 11 units and 47 dates. Every other label sits in one unit, and on tags `0` is carried by every voice except the
  wearer. We infer from this that `0` means "not identified". The source files do not define it.
- The other three are 5586 (270 codas, unit A), 5151 (217, unit U) and 5560 (156, unit F). Three units, no shared tag. 5586 was
  recorded on one tag on one day, spelled two ways in the file.

## Closest results

[T-785](../../theories/failed/duet.md) and [#1201](../id-verification.md) link two whales across two shared days (`1+1+3`:
duration 11 of 14, spacing 8 of 14). [#1501](../../theories/failed/caller-variability.md) and
[#1275](../../theories/current/caller-by-type.md) classify single codas. All use the same 2005–2010 recordings and the tags of
2014–2016 as this audit, so nothing here is independent of them. None measures how far one whale differs from itself between
days, or how often the published test calls one whale two.

**What tells the explanations apart.** Compare, inside one unit, the same whale on two days (A), two whales on one day (B) and
random halves of one whale's day (H). An accent predicts A ≈ H < B. An effect of the day predicts B ≈ H < A.

**Prediction.** A > H, and A ≥ B. It fails if the interval for A − H includes 0, or if A < B with a detected same-day difference
between whales. This is a test of timing only. There is no recipient, behaviour or horizon.

## Data

1. [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, SHA-256
   `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, 8,719 rows.
2. Dates split on `/` or `-`, read as day, month, year.
3. `CodaType` `1+1+3`, five clicks, `ICI1`–`ICI4` above 0 and the rest 0.
4. Identical `ICI1`–`ICI4` strings on one date: keep the lowest key.
5. Drop `IDN` `0` and `9999`.
6. Early is key ≤ 4930 (boat, 2005–2010). Late is key > 4930 (tags, 2014–2016), where a named whale is always the tag wearer.
7. A cell is one whale on one date with at least 10 codas.
8. Recording names for early rows from [S82R](../../SOURCES.md#s82r-recording-identifiers) `Results.xlsx`, sheet `allcodas`,
   SHA-256 `eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29`.

## Distance

T is the mean, over 200 draws, of the KS distance D between the gaps of 10 codas from each side, drawn without replacement
(40 gaps against 40). Equal numbers matter because the p-value of KS falls with sample size. H splits a cell of at least 20 codas
into two disjoint tens. The p-value is the asymptotic one. It is the rule under audit, never our evidence. Seed 20261223.

| Class | Pairs | Average |
| --- | --- | --- |
| H | Same whale and day, random halves | Whales, after cells |
| R | Same whale and day, two recordings with 10 each | Whales, after cells |
| A | Same whale, two days | Whales, after pairs |
| B | Two whales of one unit on one day, early only. The two late pairs are on different tags and are reported apart | Dates, after pairs |
| C | Two whales of one unit on different days | Pairs of whales |
| X | Different units, descriptive | Pairs of whales |

## Tests

- **D1, day.** A − H per whale that has both. Bootstrap over whales, 5,000 resamples, 95% interval.
- **D2, whales on one day.** Shuffle whale labels over the codas of each early date. Statistic: mean over dates of D between whole
  cells, whose sizes the shuffle keeps. 2,000 shuffles, one-sided.
- **D3, whales across days.** Units F and J. Statistic: mean over units of C − A. Shuffle whale labels over cells within a unit,
  keeping the number of cells per label and never giving two cells of one date one label. 10,000 shuffles, one-sided.
- **D4.** A − B with whales and dates resampled separately.

All are reported without correction for number of tests.

## Gate, run before any real score

300 made-up worlds per setting. All four gaps are multiplied by s = 1.00, 1.03, 1.05, 1.075, 1.10 or 1.15.

- D1: each whale's codas are dealt to its days at random, then half of its days (rounded down, at least one) are scaled.
- D2: labels are shuffled within a date, then the lower label is scaled.
- D3: labels are shuffled as in D3, then half of the made-up whales in each unit are scaled.

Gate worlds use 499 shuffles and 50 draws. A test passes with at most 8% detections at s = 1.00 and at least 80% at s = 1.10.
The 10% is our choice, without an outside anchor. If the bootstrap of D1 gives too many false detections, use a t interval over
whales instead. A test that fails at s = 1.10 is **undecided**, with the smallest effect it can find.

## Verdicts

| Verdict | Condition |
| --- | --- |
| Reproduced | The literal published steps give p < .001 for all six pairs |
| The published test does not isolate whales | D1 passes its gate, its interval is above 0, and A ≥ B |
| Accent supported under controls | D2 and D3 pass their gates with p < .05. Can hold together with the row above |
| No whale effect above the smallest detectable one | D2 and D3 pass their gates, both p ≥ .05 |
| Undecided | Anything else |

## Also reported

- Share of T draws with p < .05 and < .001 in each class, and the published test on whole cells for every A pair.
- The published whales against themselves: 5151 over three tags, 5560 over its days.
- Minimum of 8 and 15 codas. Tempo and spacing apart (mean log gaps per cell). KS on `Duration`, one value per coda. A by era
  and by at most 60 days or more. Dropping each whale, each date and unit J. B within one recording. Duplicate kept.

A second program, written from this plan with the standard library only, must match all counts, whole-cell D to 1e−9 and class
means to .01. Only counts and distances are published.

## Gate result, recorded before the score

Share of made-up worlds detected ([gate.txt](gate.txt)). D1 and D2 pass. **D3 fails** and is undecided whatever it shows.

| Test | s = 1.00 | 1.03 | 1.05 | 1.075 | 1.10 | 1.15 | Spacing, 1.10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D1, bootstrap | .013 | .233 | .730 | .997 | 1 | 1 | 1 |
| D2 | .060 | .467 | .973 | 1 | 1 | 1 | 1 |
| D3 | .047 | .050 | .090 | .117 | .173 | .300 | .323 |

## After the score

- `posthoc.py` was added. Its shuffle inside one recording was not planned. D2 mixes whales with recordings, and class R turned out
  as large as class A.
- R in `run.py` also uses tag recordings (31 pairs, 7 whales, 0.320). The plan took recordings for early rows only (4 pairs,
  4 whales, 0.348 in the second program).
- Added on 24 December after an outside review: ordered halves of a day, tags and boats apart, days up to 60 apart, whales in both
  classes. D1 compares days with random halves only, and its gate deals codas at random too. It cannot tell a day from slow change
  inside a day.
- D3 gave p = .036. It stays undecided because its gate failed first.
- The p-value here is the Kolmogorov limit. The finite-sample version gives higher shares of rejections in every class, in the
  same order ([check.txt](check.txt)).
