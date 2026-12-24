# Does a tag still show a brief acceleration peak at coda clicks during a likely free ascent?

24 Dec 2026 · @gulldan with OpenAI Codex · [T-2648](../../discoveries/click-imprint.md) · exploratory single-record falsification

Closest is [#1953](../tag-off/README.md), sharing sw14_106a on 16 April 2014. It reports calls past a wear cutoff, without testing click-scale changes there. A peak at the marked times while this tag was rising freely would challenge the need for an attached whale to produce that coincidence. [#2396](https://github.com/DenisSergeevitch/whales2human/pull/2396) asks about jerk and sustained rotation around codas. Our [order](order-plan.md) and separate local phase results concern search marks on this date and others. The source audit found no S429C marks on 106a during that ascent. We know the coda coverage below and earlier scores on this file. We have not inspected the present contrasts.

## One chosen window

Use the unmodified 10 Hz A of [S06](../../SOURCES.md#s06-depth-and-posture) sw14_106aprh10.mat, SHA-256 `22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c`. Use [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. All Tag = sw106a rows. No focal or name filter. Onset is TsTo. Add ICI1 through ICI(nClicks−1) cumulatively in seconds. No absolute or inter-tag clock adjustment. Stop on hash or rate failure, invalid or missing required values, negative intervals, missing support or zero scale. Missing annotations say nothing about silence.

The [published ascent](../tag-off/results/find.txt) was selected for slow upward travel and steady gravity direction. Use the record interval [30720,31440) s. This selection uses acceleration and may suppress our outcome. The deployment record gives [an estimated end of wear](../behaviour-labels/deployments.csv) of 30598 s and floating by 32040 s. This is strong circumstantial evidence for release, with no independent physical verification. No marked codas remain from 32040 s. The only date is already used.

Keep codas with first and last click inside the record interval after trimming 48 s from both ends, left inclusive and right exclusive. We counted 43 codas, 361 marks across three REC sections in this interval before choosing the comparison. Also apply the identical calculation to [9925,30598) s with 48 s trimmed at both ends for presumed wear, 44 codas. No fitting on either part. For the ascent also omit each REC in turn and separately trim 120 s at both ends instead of 48 s. Rebuild the marks after each omission.

## Preserve the train and its overlaps

Measure sensor time from sample 0. At each integer n with n and both neighbours inside the **untrimmed** interval take d[n] = A[n−1] − 2A[n] + A[n+1]. Use s = median Euclidean length of d over those centres. Set e[n] = natural log(1 + (length(d[n])/s)²). This is an axis-independent measure of short changes, with less influence from occasional large excursions.

Let I be the sorted set of distinct integers floor(10t + 0.5) for all retained click times t. Count a sample only once across calls and overlapping marks. Report number of codas, marks, unique centres and the overlap of I with I+5. For a common shift k native samples take E(k) as the mean of e[n+k] for n in I. The test uses C(k) = E(k) − (E(k−5)+E(k+5))/2. This contrasts the marked instant against both shoulders half a second away, while allowing nearby clicks to contaminate the shoulders. E and C can reuse samples. For sensitivity to timing, report C also at k = −2,−1,1,2. Also show ascent results using only first clicks. No choice of new lag.

Move the entire list to both sides without changing any spacings. Controls are all 762 integer shifts with 20 ≤ |k| ≤ 400. Report zero-shift E and C against the two directional control means and the fraction (1 + count of control C ≥ C(0))/763. This is a descriptive rank on dependent shifts, with one recording. It is not a test on hundreds of animals or independent trials.

A candidate peak requires C(0)>0, E(0) above each directional control mean, and the fraction ≤0.05. Require positive C and E above both means again for each section omission and the 120 s guard. Require the injection sensitivity below. No such requirements on presumed wear or first clicks. A failure cannot establish that coupling needs attachment.

## What could we detect?

Add a pulse of amplitude s to raw A at each mark, distributed linearly over floor(10t) and the following sample in proportion to closeness. Superimpose overlapping pulses, all with the same direction in tag axes within a trial. Use all six signed axes separately. Place the whole list successively at −7,…,−1,+1,…,+7 seconds relative to the recorded times, always on the original sensor background. Measure coincidence at the planted times. Recompute the scale after injection, keeping it fixed across the test shifts. Apply the whole peak rule including omissions and the stricter guard for the ascent. In each trial plant **all** of the 48 s selection even when measuring a subset. All pulses are placed after selecting the ascent, so there is no test of whether the detector of release would still select it. Run the identical 14 positions without injection. On presumed wear score the main peak rule alone. Require at least 67 of 84 planted ascent trials and at most 1 of 14 unplanted positions passing. These are controlled perturbations on a single record, not estimates for random whales.

Quantify attenuation from closely spaced marks without background. Plant the full list with unit pulses on one axis at original times, compute e and C with fixed s=1 and divide |I|·C(0) by the sum of the corresponding isolated contributions. For one isolated mark with distance a = |10t − floor(10t+0.5)| the contribution is log(1+(2−3a)²). This ratio allows both attenuation and reinforcement. It is specific to this simulated impulse.

Verify the main contrast and trial counts separately. Commands and results in `phase-free.md`. Differences in recording level, tag loading, clocks, coda type, changing noise or annotation could all mask a real response. A coincidence on a free instrument would not identify the source of the sound or explain the search result by itself.

## 24 Dec 2026 · quality check after seeing the scores

The table permits a repeated click time under the original rule. CSV line 3313 (header line 1) has 25 clicks, zero ICI18 and a duration 0.1485417 s longer than the sum of the first 24 intervals. A positive interval follows those fields. Do not guess the missing time. Keep the original output, then exclude every coda with a nonpositive interval among the first nClicks−1 intervals and repeat the complete ascent check. Count exclusions. Also print the number of wearer flags in the original 48 s screen and number of distinct REC sections under the 120 s guard. These checks have no role in selecting the original contrasts.
