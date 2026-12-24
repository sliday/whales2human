# Plan · Does the previous coda say when a rapid coda ends, beyond counting?

@aklto with Claude Code (Claude Opus 5.5) · 22 December 2026 · branch
`w01-previous-template` · **exploratory** (all recordings and W01
outcomes have been seen before; no model below has been fitted yet)

## Progress check this could move

Stage 2, **Pattern**, check **settled** (now 3 of 4). The rival named in
the stage note is "counting alone". [T-1177](../theories/failed/w01-count-clock.md)
built that rival (R2: click number, opening pace, elapsed time before and
through the current click, previous gap, recent tempo) and found the W01
100 ms trigger adds nothing stable to it. [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591)
found W01's excess over rhythm-matched peers inconclusive. So W01 itself
does not settle. The lane allows a different forecast of how a call ends.

**What would pass:** the template model P below beats the frozen R2
rival on held-out log loss in **both** split A (trained on Caribbean
development dates, tested on the Pacific) and split B (Pacific
leave-one-year-out), each with all safeguards in the decision rule.
That would show that something other than counting, elapsed time and
tempo (the shape of the call that came before) forecasts how a call
ends on recordings not used to fit it, across oceans. I would then
propose settled 3 → 4 for the maintainer to judge, with the caveat that
the forecast is a new one. Anything short of PASS leaves the bar where it is.

## Question

At each risk-set click j ≥ 9 of a W01-eligible rapid coda (the same
opportunities as T-1177: clicks 9 up to W01's first trigger, or the last
click), does knowing the **previous coda in the same recording** (its
click count, and whether its opening rhythm matches this coda's) improve
the forecast "at most two more clicks" beyond R2?

- **Acoustic distinction:** the previous coda's length relative to j,
  gated by rhythm match.
- **Prediction time:** click j of the current coda; the previous coda is
  complete by then.
- **Caller / recipient:** none. Unit is the annotated coda; this is a
  forecast of the sound, not of a listener. The previous coda may be
  from any caller (S02 has no caller labels).
- **Behaviour / horizon:** whether the coda's last marked click is
  within j..j+2.
- **Expected direction:** "ahead" (previous length within j..j+2 with a
  matching rhythm) raises the probability of ending; "more to come"
  (previous length > j+2, matching) lowers it.

## Data

- [S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv`
  and [S02](../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv`,
  hash-checked by `closing.py` against `experiments/inputs.sha256`.
- Eligible codas exactly as `closing.py` selects them (opening screen,
  Dominica cross-tag duplicate filter, seven development dates). T-1177
  reports 115 Dominica codas on 5 dates and 354 Pacific codas on 56
  dates.
- **Previous coda.** S01: the row in the same `REC` file with the
  largest `TsTo` below this coda's `TsTo` (any length, any whale, the
  raw table before any filter). S02: the row immediately above in file
  order if it has the same `date` (any length); otherwise none.
- **Already examined before this plan (structure only, no model):**
  S02 file order. 23,284 of 23,980 within-date steps advance
  `coda_number` by one. Within dates there are 16,323 runs of
  `coda_type` for 4,162 date-type pairs, so rows are not sorted by type,
  and consecutive same-type pairs are 7,914 against 4,451 for shuffled
  order. 75 of 257 dates are not a single increasing block. S02 has no
  times, so file order as recording order is an **assumption**.

## Models (logistic, ridge 1 on standardised features, fit on training codas only)

- **R2 (rival, frozen from T-1177, unchanged code):** click-number bins
  (9, 10, 11, 12, 13–15, ≥16), log opening pace, log elapsed time to
  click j−1, log previous gap, log mean of the three previous gaps, log
  elapsed time through click j.
- **P (primary):** R2 plus three features:
  - `match`: the previous coda has ≥ 9 clicks and the median over shared
    gaps i = 1..min(j−1, n_prev−1) of |ln(g_i / g_prev,i)| is ≤ 0.20;
  - `ahead·match`: match and j ≤ n_prev ≤ j+2;
  - `exceeded·match`: match and n_prev < j.
  (Matching with n_prev > j+2 is the reference "more to come".)
- **P0 (secondary):** R2 plus `has_prev`, `ahead`, `exceeded` without the
  rhythm gate.
- **W:** R2 plus the 100 ms trigger (T-1177's W, for reference).
- **PW:** P plus the trigger (does W01 add to P?).

Thresholds 0.20 and the two-click window are fixed here and will not be
tuned.

## Splits

- **A.** Train on S01 development codas, test on all S02 codas.
- **B.** S02 leave-one-year-out (14 years): train on the other years.
- No S03 split: T-1177 had 18 S03 codas and S03 has no recording order
  we have checked.

## Score and decision

Per-coda sum of log loss in bits over its opportunities; codas averaged
within date; dates weighted equally. Gain = loss(R2) − loss(P).

**PASS** if, in both A and B: gain > 0; the 95% whole-year bootstrap
(9,999 draws over the 14 S02 years, dates within year kept) excludes
zero; leaving out any one year keeps gain > 0; gain ≥ 1% of R2's loss;
and removing Galápagos 2013 or Ogasawara 2007–2008 (the blocks behind
W01's matched advantage) keeps gain > 0.
**FAIL** if gain ≤ 0 in A or in B.
**INCONCLUSIVE** otherwise.

## Strongest competing explanations and controls

1. **Same-date repertoire, not sequence.** Codas on one date share types,
   so any earlier coda might do as well. Control: replace the previous
   coda by a random **earlier** coda of the same recording (S01 `REC`,
   S02 date), refit, 200 draws. Report the placebo gains and the share
   of draws whose gain reaches the observed one. This decides whether
   the gain is about the immediately preceding call; it is not part of
   PASS, because a repertoire forecast is still beyond counting.
2. **S02 file order is not recording order.** Cannot be removed with S02
   alone. Split A's training uses real S01 times; if order were random
   in S02, the sequence-specific part (control 1) should be near zero.
3. **Annotation habit.** One annotator cutting codas consistently within
   a session would also make neighbouring codas end alike (T03 rival).
   Not separable here; stated as a limit.
4. **Counting with more flexibility.** R2 is a simple parametric model.
   Diagnostic only: R2 with extra click-number × log-gap interactions
   (R3) to see whether P's gain survives a richer counter.

## What would make the prediction fail

Gain ≤ 0 in either split. The previous coda's length would then add
nothing to counting, elapsed time and tempo for forecasting endings.

## Independent recount

A separately written checker (own loading of both CSVs, own previous-coda
linkage, SciPy L-BFGS fit) recomputes R2 and P losses, the gains, the
year bootstrap and the verdict for both splits.

## Related open work

- [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591)
  (W01 vs rhythm-matched other-year peers, inconclusive): matches the
  current coda's own prefix to peers from other years; here the
  information is the preceding call in the same recording.
- [#1564](https://github.com/DenisSergeevitch/whales2human/pull/1564)
  (blind raw-audio W01), [#184](https://github.com/DenisSergeevitch/whales2human/pull/184)
  (W01 length ceiling), [#154](https://github.com/DenisSergeevitch/whales2human/pull/154)
  (thresholds): W01 itself, no previous-call information.
- [#422](https://github.com/DenisSergeevitch/whales2human/pull/422),
  [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111),
  [#593](https://github.com/DenisSergeevitch/whales2human/pull/593),
  [#1170](https://github.com/DenisSergeevitch/whales2human/pull/1170)
  and merged [T-1530](../theories/failed/call-memory.md): forecast the
  **next coda's count or type at its start** from earlier calls, on S01
  or S19A only. None asks whether that history adds to an in-call
  stopping model that already sees count, elapsed time and tempo, and
  none uses the Pacific collection.
- Local claim `w01-missed-click-rival` (missed-click explanation of the
  trigger gap) is a different rival.
