# Plan: does one whale's pause follow the other's, or was that chosen by the cut?

@solucas1 with Claude Code. Design by Claude Fable 5.2, work by Claude Opus 5.6. 24 December 2026. Exploratory audit of reused
recordings. Committed before any decoupled stream, score or attack was run on the real table. What we had already seen is listed
[below](#already-seen).

Assayag, Gero, Paradise and Diamant (2026, [doi:10.1080/09524622.2026.2684665](https://doi.org/10.1080/09524622.2026.2684665))
report that a coda of a second whale can be predicted from up to ten preceding codas of a first whale, and name the delay between
codas among the features that carry this. Their [public notebook](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/codaspred.ipynb)
computes the timing part. We read it as text and ran none of it. Call the whale whose coda comes first A and the other B. Both
gaps start at the end of A's coda:

- **CI** runs to A's own next coda.
- **CB** runs to B's coda, which is the next row of the table.

The notebook (cells counted from zero) fits a two-part Gaussian mixture to CI and CB together (cell 34). Inside one part, cluster 1,
it prints Pearson r = 0.938 (cell 42). Over all non-overlapping pairs it prints 0.253 (cell 46). A transformer trained inside
cluster 1 has mean squared error 0.128 with one gap and 0.058 with four, beside a printed "Baseline MSE" of 0.82 (cells 273–274).

**We have not read the article's full text**, only its abstract through an automatic reader. We do not know whether it prints these
numbers or how it words them. This audit is about the notebook's computation.

## The suspected errors

1. **The part is chosen with the answer.** The mixture sees CB, the value to be predicted. The gap CI − CB is below 1.28 s in
   cluster 1 and above 1.06 s in cluster 0. In any band that narrow CI and CB must agree.
2. **The cue comes after the answer.** B's coda is the next row, so A's next coda starts later. CI ≥ CB in 1,145 of 1,145 rows. CI
   is not known when B starts.

## Rival explanations

| Explanation | S1: r in the band when the whales are decoupled | S2: more pairs in the band than decoupled | S3: still so with A's *previous* gap |
| --- | --- | --- | --- |
| Only the choice of rows | about 0.9 | no | no |
| A joins B's coda, or both start together | about 0.9 | yes | no |
| B anticipates A's next coda | about 0.9 | yes | weakly |
| B times itself on A's past rhythm: a forecast | about 0.9 | weakly or no | yes |

**Closest results, all on these 14 dates.** [T-314](../../theories/failed/sequence-heldout.md) added A's earlier codas to a forecast
of B, with CB as a second target. [T-561](../../theories/failed/answer-rows.md) found answer rows among the training rows of the
notebook's ICI1 model. [T-902](../../theories/failed/arrival-order.md) and [T-737](../../theories/current/wearer-join.md) found more
near-simultaneous starts than chance, about 2 and 2.5 times. So S2 is expected to agree with them and is a consistency check. New here
are S1, S3 and the link to the printed numbers. **What tells the explanations apart** is whether decoupled whales give the same r (S1)
and whether A's previous gap, which is known in time, puts B in the band more often than decoupled whales (S3).

## Rows

[S19A](../../SOURCES.md#s19a-retagged-deployment) table, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`,
3,933 rows sorted by `Tag`, then `TsTo`. Tag sw133b has no `Focal` value and forms no pairs. It is dropped (157 rows). The date is the
year at the end of `Date` plus the day of year in the tag name: 14 dates, 22 tags.

- **Pair.** Row i and row i + 1 share `Tag`, one has `Focal` 1 and the other 0, and `TsTo` differs by at most 7 s.
  CB = `TsTo`(i+1) − end(i), with end = `TsTo` + `Duration`.
- **CI**(i): from end(i) to the next row with the same `Tag`, `Focal` and `Whale`, if that row starts within 7 s of `TsTo`(i).
- **a1**(i): A's previous gap, from the end of the previous row with the same `Tag`, `Focal` and `Whale` to `TsTo`(i), if that row
  started within 7 s before.
- g = CI − CB, and ĝ = a1 − CB.
- Set S: CI known and CB > 0. Set S′: a1 known and CB > 0.

## Gate 1: the printed numbers

All must match, or there is no verdict. Pairs by kind 340 / 412 / 316 / 440. CI known 2,801. Both known 1,145, r .22770. S = 623, r
over S .25252. Mixture (standardized CI and CB, full covariance, seed 42): clusters of 400 and 223, cluster 1 r .93764, Spearman
.91732, 354 rows with CB > 2 s. Sequences in cluster 1 at lengths 2 to 5: 381, 283, 218, 170, pooled variance .825.

## Decoupled whales

1,000 draws, `numpy.random.default_rng(20261224)`, tags in sorted order. For each tag draw a size from U(3, 23) s, then a sign, and add
it to `TsTo` of all `Focal` = 0 rows. Sort by tag and time and rebuild every pair and gap. Each caller keeps its own rhythm. Only the
link between the two is broken.

## Scores

- **S1.** Median over draws of Pearson(CI, CB) among S rows with g ≤ 1.2733 s, the largest g in published cluster 1. Also at 0.5, 1.0
  and 2.0 s, and for a mixture refitted on each draw (the cluster with the smaller mean g).
- **S2.** Share of S with g ≤ 1.0 s, the window of T-737.
- **S3.** Share of S′ with −0.5 ≤ ĝ ≤ 1.5 s.

For S2 and S3 the excess is the observed share minus the mean over draws, and p = (1 + draws at or above) / 1,001. By date, over dates
with at least 10 observed rows, the excess is the observed share minus pooled draw hits over pooled draw rows. Its mean over dates is
resampled over dates 10,000 times (seed 1) for a 95% interval.

- **Excess:** p ≤ .01, and positive on at least two thirds of those dates, and p ≤ .05 without 2 March 2015, and interval above 0.
- **None:** p > .10 and the interval ends below +.08.
- **Unclear:** anything else.

S1 is **reproduced** if the median is at least .85 and the 2.5th percentile at least .80, **not reproduced** at a median of .70 or less,
otherwise unclear.

## Gate 2: invented whales

Before the real draws, 20 tables per condition with 99 draws each. With 99 draws the smallest p is .01.

14 dates with 21, 4, 8, 6, 7, 2, 4, 1, 2, 2, 1, 2, 1, 1 bouts, 300 s apart. A bout lasts 10 + Gamma(2, 15) s. Two callers, each with a
period max(2.5, N(4.25, .5)), first onset at U(0, period), steps max(1.5, N(period, .6)), coda durations from .31, .64, 1.0, 1.25, 1.43 s.
Effects, each onset with probability .3: **join**, A moves to B's last earlier onset + U(0, .8). **Past lock**, B moves to the end of A's
last earlier coda + A's gap before that coda − U(.2, .7).

| Condition | S2 excess | S3 excess | S1 |
| --- | --- | --- | --- |
| No link | at most 1 of 20 | at most 1 of 20 | at least .85 in all 20 |
| Join | at least 17 of 20 | at most 1 of 20 | |
| Past lock | at most 1 of 20 | at least 11 of 20 | |

**Run on 24 December before the real draws, passed.** No link: S2 0 of 20, S3 0 of 20, lowest r .894. Join: 19 and 0. Past lock: 0 and 15.
Gate 1 also passed. [Program](score.py), pushed with this plan.

## Verdict

| S1 | S2 | S3 | Reading |
| --- | --- | --- | --- |
| reproduced | none | none | The published r comes from the choice of rows |
| reproduced | excess | none | Near-simultaneous starts are real, r measures the cut, and it is not a forecast |
| reproduced | excess | excess | Starts are partly predictable from A's past. Compare with B's own rhythm below |
| reproduced | excess | unclear | Near-simultaneous starts are real, forecast undetermined |
| not reproduced | any | any | Our premise about r is wrong. Say so |
| any other | | | Inconclusive, name the cause |

A failed gate gives no verdict. If an attack changes the reading, the verdict is inconclusive.

## Attacks

1. **One coda marked as two.** Drop S pairs where B's coda shares at least two click times within 1 ms with A's current or next coda,
   and use one tag per date (sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a, sw091b, sw097a, sw100b, sw103a, sw115b, sw133a,
   sw134a). Broken if the S2 excess halves or changes class.
2. **Other ways to decouple.** Sizes U(8, 40). Shift `Focal` = 1 instead. A separate shift for each bout (split where starts are more than
   20 s apart). Swap the `Focal` = 0 streams between bouts of one tag, aligned at bout start.
3. **Who carries it.** A = wearer only, A = other only, without sw061b, and the share of band pairs in the five largest bouts. If S3 shows
   excess, shuffle a1 inside bouts. An excess that survives is the bout's tempo and not the timing of a coda.

Also: windows .5 and 1.2733 s for S2, 0 to 1.0 s for S3, and each date left out.

## Described, not judged

- **The falling error.** In published cluster 1, shuffled five-fold least squares (seed 42) of CB on CI alone and on CI with the earlier
  gaps, lengths 2 to 6. Then CI alone on the fixed 170 rows of length 5 or more. If that is within 15% of the full input, the fall comes
  from which rows remain.
- **A one-number rule.** Error of "CB = CI minus the mean g", beside the transformer's .128.
- **A forecast in time.** S′ rows where B's previous onset is at most 7 s before A's end and B's previous interval is known. Mean absolute
  error of the median of other dates, a1 − .5, B's own last interval minus the time since its onset (at least 0), and the hindsight
  CI − .5.

## Already seen

All of gate 1. In cluster 1, g has mean .46, quartiles .20, .45, .67 and s.d. .31 s. In cluster 0 it runs from 1.07 to 5.44 s. The 1.0 s
window was fixed after these quartiles. Cluster counts per tag: sw061b holds 223 of 623 rows. One caller's successive intervals
correlate at .415. The architect tried the gate 2 generator with 40 tables per condition and 200 draws: no link 0 and 0 of 40, join 39
and 0, past lock 0 and 30.

## What this cannot show

Other voices are only partly marked and pooled. B is picked as the next row, in hindsight. Decoupling calibrates that and does not
remove it. We do not rerun the transformer. The dates are reused, so nothing here moves the progress bar, and near-simultaneous starts
do not show who heard whom.

---

## Addendum, 24 December: does the network see the answer?

Written after the scores above were read and before any network was trained on the real table. Design by Claude Fable 5.2.

**What we found while reading.** The notebook's `train_loop_trans` and `eval_loop_trans` (cell 246) call `model(src, tgt)`, and `forward`
(cell 247) hands the unshifted `tgt` to the decoder. `tgt` is the one number the model is scored on, in the test rows as well.

**What speaks against blaming the printed numbers on it.** Those cells were last run on 9 April 2025. The CI → CB cells and their tables
(273–277) were run on 2 April and carry a warning that the encoder-only model in the commented-out part of the same cells gives and the
displayed model does not. That older model gets only `src`. So the printed .128 and .058 probably come from it. Only cell 252 was run
after the displayed definitions. The repository holds one version of the notebook, so its history cannot settle this.

**Questions.** Q1: does the displayed model copy the answer on these rows? Q2: which of the two models gives the printed errors?

- **Rows.** The cluster 1 sequences of gate 1, last L values, L = 2 (381) and L = 5 (170).
- **Split.** By row 70/15/15, as in the notebook, seeds 0 to 4, the same for every model. Weights seeded with 1000 + seed.
- **Settings of cell 273.** 2 heads, 2 layers, width 32, dropout .15, Adam 1e-4, batch 16, smooth L1. Test error after every epoch.
- **Old**: encoder only, 1,001 epochs, mean of the last 200, seeds 0 to 4.
- **Shown**: the displayed model, weight decay 1e-4, clipping at 1. 301 epochs, mean of the last 100, seeds 0 to 2. One run of 1,001 epochs
  at L = 2.
- **Blind**: Shown with the answer replaced by 0 in training and test.
- **Wrong**: the trained Shown model, handed the next test row's answer. **Mean**: handed the training mean.
- **No source**: Shown with A's gaps replaced by 0 and the answer kept.
- **Plain rules on the same test rows**: training mean, CI, CI minus a constant, least squares on CI, least squares on all gaps.

**Gate 3, invented rows.** 381 rows, `default_rng(7)`, L = 2, CI = N(3.7, .9) at least .5, seed 0. *Linked*, CB = CI − N(.46, .31): Old and Blind
within .8 to 1.5 times least squares, Shown at most half of it, Wrong at least twice Blind. *Not linked*, CB = N(3.28, .9): Old and Blind at
least .8 times the error of the mean, Shown and No source at most .2 times, Wrong at least 1.5 times.

**First run, failed.** In the linked rows Blind had error .163 against .108 for least squares, 1.51 times where at most 1.5 was allowed. The
other eight conditions passed (linked: Old .103, Shown .031, Wrong 2.22. Not linked, mean .859: Old .890, Blind .857, Shown .025, No source
.025, Wrong 2.01). After 301 epochs Blind was still learning. **Changed before any real row was used:** Blind gets 1,001 epochs and the mean
of the last 200, like Old. That can only help Blind, so it makes "copies" harder to reach. The gate is repeated with the same limits on new
invented rows, `default_rng(8)`, seed 1. If it fails again there is no verdict.

**Q1.** Copies: at both lengths the median of Shown is at most half that of Blind, and Wrong is at least twice Blind in two of three seeds. Does
not copy: Shown at least .8 times Blind and Wrong at most 1.25 times Blind. Otherwise unclear.

**Q2.** A model gives the printed errors if at both lengths the printed value lies in its range over seeds widened by .67 and 1.5. It does not if
the printed value is more than 3 times outside at both. One of each names the source. Anything else is undetermined.

**No outcome says anything about the article's figure.** We have not read it, and the code it came from is not marked.

**Dated note, 24 December, after review.** The architect had already tried both networks on the `default_rng(7)` rows before the limits of gate 3
were written. The repeat on `default_rng(8)` rows had not been tried. After the score the displayed network was also trained for 1,001 epochs
(`network.py long`). The first, failed gate used seed 7, network seed 0 and 301 epochs for Blind; the program at commit b3e37f701 has the repair.
