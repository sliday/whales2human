# T-2720 · Check the answers jointly

[Results and limits](../../theories/current/reply-witness.md) · [Plan](plan.md) · [PR #2720](https://github.com/DenisSergeevitch/whales2human/pull/2720)

## Use the diagnostic on another study

First decide which facts a simulation is meant to keep. Separate draws
conditional on a regression design need not form a possible sequence.
Apply these checks when you need a claim about one chronology.

1. Fix the clock, source rule and query rows. If one retained mark
   already answers another question, that window must be positive.
2. For a single recording, query role and horizon, let a hit mean an
   outside start in (e,e+H]. A positive fully covered by negative windows
   is impossible. [windows.py](windows.py) tests rows of binary draws
   via the nearest negatives. It can also enforce the two checks as a
   sensitivity. This changes the distribution.
3. With only the hit probabilities available, use [intervals.py](intervals.py).
   Within one query role, merge equal origins after verifying identical
   probabilities. Sort increasing origins and pass ordinary Python
   numbers or exact fractions. A positive deficit gives an impossible
   block (zero-based inclusive indices). Otherwise the last return value
   maps one uniform draw in (0,1] to compatible hit labels.

```python
from fractions import Fraction as F
from intervals import coupling   # from this directory

print(coupling([0, 1, 2], [F(1,4), F(3,4), F(1,4)], 2)[:2])
# (Fraction(1, 4), (0, 2))
gap, block, draw = coupling([0, 1, 2], [F(1,4), F(1,2), F(1,4)], 2)
assert draw(F(1,4)) == [True, True, False]
```

This construction handles arbitrary point starts for **one role**.
It leaves clock error, multiple simultaneous role constraints, cue
eligibility, refractory periods, later covariates, coverage and the
distribution of dependence open. Never turn a future witness into a
forecast feature. For repeated reply attributes instead key by target,
undo the transformation, then compare like references ([targets.py](targets.py)).

### Why the probability check is exact in that scope (post hoc)

Let q be the marginal hit probabilities for distinct increasing origins
e. On every block i through k with e[k] ≤ e[i]+H, require

```text
sum(max(q[j] - q[j+1], 0) for j in range(i, k)) <= q[i].
```

Within such a block a zero on both sides of a hit is impossible.
Thus a binary vector has at most one fall, and a fall requires a hit
at i. Taking expectations and bounding each positive probability drop by
the chance of a fall gives necessity. Testing only triples can miss a
failure. With five mutually overlapping windows, (1,2,1,2,1)/3 passes
every triple but has total drop 2/3 against 1/3.

For sufficiency put L[0]=0, L[j+1]=L[j]+max(q[j]−q[j+1],0) and
R[j]=L[j]+q[j]. Both endpoints are nondecreasing. Place a uniform point
on a circle of circumference one. Mark j if it falls in (L[j],R[j]]
modulo one. This has probability q[j]. For i<j<k in such a block,
L[k] ≤ R[i]. Every point in the middle interval belongs to the first
or the last before projection, hence also after projection. A positive
window cannot be covered by negatives, since coverage by equal-width
intervals requires bracketing negatives at most H apart. Choose one
uncovered point per positive window. This realizes the labels. Checking
only the furthest k per i suffices, linear time after sorting. Use
exact fractions for boundary decisions. The printed empirical audit
counts deficits above 1e−10 to avoid floating noise.

## Which prior results share which assumptions?

The [two result tables](../../theories/current/reply-witness.md) map
19 case builders to the timing or repeated-target check. Only those
builders enter the simulation audit. These other links explain the
choice of check and the limits of generalization.

| Prior work | Shared step and lesson for this audit |
|---|---|
| #429, our review there, #488 and #505 | Moving a click clock can change the apparent order of motion. A click correction need not apply to codas. Two pressure views can share one source. Keep one clock per recording, stress timing and count each known start once. |
| #300 → #454, #642 and #931 | A forecast needs the recipient's own recent movement. Gains can change sign after removing dates or one influential turn. Keep prior behavior in the original baseline and report omissions separately from refitting. |
| #507 → #1338 and #1349 | Distance bounds depend on which makers qualify and which time block is lost. Drop entire groups of questions and state exactly which events still serve as witnesses. |
| #1654 and #1663 | A new date and a new individual are different splits. We check the six later dates for contradictions only. |
| #2595 → #2618 and #2623 | Following a role through a file can cross a conversation boundary. Rebuild the long windows on the alternate split. |
| [#1300](../floor-windows.md) → [#1385](../../theories/failed/floor-holding.md#transfer-to-three-new-dates) | @aumkara already found 143/281 forced returns on the #255 transfer. Its p-values were withdrawn. The fixed-start check here extends that diagnostic to the #2103 design. |
| [#343](../../theories/failed/identified-floor.md#audit-after-scoring) → [#1761](../../theories/failed/floor-holding.md#how-often-the-rule-passes-when-no-whale-answers-another) | Recording time can drive the #255 cue. Rebuilding the whole sequence and controlling the start of marking addressed this. Here the fitted baseline stays fixed to isolate dependence. |
| [#965](../../theories/current/linked-answers.md) | One target can also be used as a later predictor, bounding the possible gains. Here even a shared quantile can assign two values to one target. |
| #2103 → #2601 | More Monte Carlo draws refine a conditional rate. They cannot enforce common starts or unique target attributes. |
| #2712 and the [pause guide](../../theories/current/pause-summary.md) | Shared pace or prior history could mimic a response even on a feasible timeline. A future simulator must rebuild histories. |


## Replay

From the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.
Keep D outside the repository. Use the original files, preserving line
endings. The programs verify their pins. The article by Sharma et al.
is CC BY 4.0. Separate reuse rights for the S01 and S19A tables are
unclear. Both stay with the authors.

| Input in D | Source and use | SHA-256 |
|---|---|---|
| dialogues.csv | [S01](../../SOURCES.md#s01-dominica-dialogues) · [Sharma et al. 2024, CETI and DSWP](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), timestamps, roles and gaps | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| roles.csv | [S19A](../../SOURCES.md#s19a-retagged-deployment) · [Assayag, Gero, Paradise and Diamant 2026, DSWP](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), post hoc conversation sensitivity only | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/reply-witness/intervals.py
python3 -I experiments/reply-witness/check_intervals.py
python3 -I experiments/reply-witness/windows.py "$D/dialogues.csv" --verify --details
python3 -I experiments/reply-witness/targets.py "$D/dialogues.csv"
python3 -I experiments/reply-witness/targets.py "$D/dialogues.csv" --rarity
python3 -I experiments/reply-witness/intervals.py "$D/dialogues.csv"
python3 -I experiments/number-scope/make.py "$D/dialogues.csv" "$D/roles.csv" "$D/split.csv"
python3 -I experiments/reply-witness/intervals.py --split "$D/split.csv"
python3 -I experiments/reply-witness/plant.py
python3 -I experiments/reply-witness/couplings.py "$D/split.csv"
python3 -I experiments/reply-witness/check.py "$D/split.csv" --split
python3 -I experiments/reply-witness/check.py "$D/split.csv" --local
```

The split output path must be unused. [#2623](../number-scope/README.md)
maps starts in four files to nearest same-tag S19A bouts. The derived
input must hash to `b7013c22dbb8baaf3d834ede29ca33bfa72933671dab76d5a277df52e5b1a1d2`.
Do not commit it. No manual event matching. Historical generator
[reply_power.py](../reply_power.py) SHA-256
`cbd01944a0c3cc9d17832d441591f8e64b8b91d0ecaaa2205a2877231b227762`.
The scripts use the repository's own scorer modules as of the PR.

### Reading the output

- Primary replay uses the exact cases, covariates, unit ridge, local
  clocks and gain functions of [#2103](../../theories/current/reply-power.md)
  on the [seven and six dates](../s01-recording-dates.tsv). For each cue,
  the baseline covers recent starts, with test-specific count and duration
  terms. Its fitted logit plus w times standardized cue gets a common
  offset to preserve mean response. Share a uniform by the first later
  other-role row or draw separately. Missing successors have private
  keys. Seed [draw,30,shared]. A null sets w=0. Draws are paired across
  effect sizes. The original roles can be reused across conversations.
- Expect 45 panels (9 × 4 plus 9 strict). Binary flags strict/shared/doubled
  index the design. REC and roles count files and file-role combinations.
  The *_rows columns count window-draw pairs and *_worlds count draws
  with any conflict. Omission minima drop query blocks after fitting.
  Robust removes marginal arrivals or two shared clicks as witnesses.
  Date lines give ID, strict flag, tag, cases, forced cases, fixed and
  free conflicting row-draw counts. No observation is counted twice
  within a union. All eligible observed panels pass or the run stops.
- Raw, free and both are median slopes in original coding. The *_low
  columns count slopes at or below the observed one. Free clears positives
  already covered by negatives. Both first forces known hits and then
  clears covered positives. Clearing adds no new negative coverage.
  Post hoc log10_clear is log10 probability of no fixed conflict.
  Multiply minimum presence probabilities within each forced cluster
  across independent clusters. In the nine historical shared doubled panels the
  largest probability is about 10^−74.86. Dependence within a cluster matters.
- **Independent checks.** A separate Codex worker wrote [check.py](check.py)
  before seeing the primary implementation. It reads S01 directly, rebuilds
  eligibility, features, target IDs and predictions, solves the offset by
  root finding and checks every endpoint cell. The verification switch
  compares arrays in memory for both overlap rules. Row sets, assignments,
  flags and edited labels agreed exactly. Maximum held-out prediction
  difference was below 2e−15, conditional probabilities below 3e−10
  (Newton stopping precision and bisection). No failed fits. Additional
  local comparisons matched the other three panels per test too.
  The initial plan described two different overlap rules. The
  [clarification](https://github.com/weals-theater/whales2human/commit/3f9457feab4ca249938d1a40395cb0d4699aee91)
  retains both. For #254 that distinction removes 507 of 1,670 cases.
- The planned 1,000 feasible and planted toy records (seed 429) had
  0 false flags and 1,000 detections of each planted conflict. Individual
  exact 95% bounds are 0–.00369 and .99631–1. The planted patterns are
  deterministic. This checks software only. The post hoc construction
  passed 22,143 exact half-grid examples. An independent [enumeration
  and linear program](check_intervals.py) checked 587,620 thirds-grid
  vectors across 196 overlap patterns, plus 1,200 linear programs.
  No disagreements, 430,226 and 916 feasible respectively.
- The secondary replay uses the original .3 calibration. Report actual
  median links because the strength is fitted using 21 calibration draws.
  A separate reconstruction checked the ten observed case and target
  lists and event transformations. Pairwise comparisons reproduced the
  range checks using the same draws. This check shares the generator.
  #256 asks about a different wait, outside the 19 tested models.
- **Exploratory.** The interval proof, probability screens, conversation
  split, rarity decomposition and calibration comparisons followed the
  first results. Calibration uses the 476th smallest slope in draws 0–499
  under zero effect. Count strict exceedances in 500–999 under the null
  and doubling. Compare original, edited with old cutoff and edited with
  its own cutoff. This isolates a calibration error, with no new
  biological threshold.
  Removing rows by a future outcome is inappropriate for real forecasting.
- [plant.py](plant.py) independently varies bias and signal in a toy.
  Each of 10,000 panels has 96 matched pairs, X=−1,+1. Four one-second
  Poisson counts have rate log(1+exp(βX))/2. Use adjacent pairs of
  seconds to give three overlapping windows with hit probability
  logistic(βX). Set β=0 or log(2), then add a fixed hit at 1.5 s to
  the first 48 positive-arm records. Omit both affected windows in
  **both** pair members. Test the sign of the paired difference of mean
  hits, one-sided .05, discarding ties. Ten rates get simultaneous
  Clopper–Pearson bounds. Expect 397/10,000 and 9,998/10,000 after
  masking. Equal marginal probabilities drawn independently instead
  yielded 239,559 impossible 010s among 1,920,000 null records versus
  none on timelines. The mask is exogenous only here.

## Keeping the probabilities fixed (post hoc)

[couplings.py](couplings.py) tests a narrower alternative to editing
draws. Use the same fitted probability for each of 950 questions from
the combined split and strict overlap screen. Compare one independent
uniform per question, one per historical next-start cluster, and the
circle construction with independent uniforms either per chain of windows
or per recording and query role. A chain breaks when the gap in successive
origins exceeds 10 seconds. The last construction can tie far-apart rows.
Neither construction models decisions by a whale.

For each null and doubled fit, take 10,000 draws, seed 2720 restarted
per mode and effect. Check all circular cells with exact fractions of
the fitted floating probabilities, reconstruct allowed start points and
recover each marginal. There are 1,327 cells for the 377 chains and
1,160 for the 210 local roles per fit. All 9,948 checks pass. Free
conflicts vanish for the two circle constructions. Fixed conflicts
remain in every draw. A separate replay with 4,096 draws per fit
confirmed these patterns for independent and role draws.

- **low** counts doubled slopes at or below the observed one. At most
  15/10,000 for either test. **sd0** and **sd1** report null and
  planted spread. Calibrate a one-sided diagnostic at the 4,751st
  ordered null slope in the first 5,000. In the second half count
  null exceedances using the independent cutoff (own_cut), then null
  and doubled exceedances using each scenario's cutoff (null, planted).
- **T-2623** repeats [the closest deletion](../number-scope/after.txt)
  with conversation boundaries alone. Choose #267 because its shared
  figure was 19/400 and its margins allow the free construction.
  Keep the .693 effect, offset and standardization on all 1,394 cases.
  Exclude 2 March **only** when fitting the 664-case slope.
  Seed [draw,30,mode] with modes 0–3 in the order above. Columns
  give the all-date count for 10,000 draws, deletion counts for the
  first 400 and first 10,000, then a fresh count on draws 10,000–109,999.
  The larger run followed near-threshold results. Its four simultaneous
  exact 95% intervals (Bonferroni) quantify Monte Carlo error only.
  This is a selected sensitivity, with no adjustment for choosing the
  question and no new biological test.

A separate worker repeated the deletion without seeing the large-run
counts. [check.py](check.py) reads the split CSV directly, solves the
intercept by root finding and uses differences of integer parts to count
hits. For each model take ten batches of 10,000, seeds
[267,429,2720,block,60267,batch], block 0 for roles and 1 for chains.
Check freedom to place point starts by reconstructing the windows at all
eligible endpoints. Expect 5,398 and 4,666 lower-tail draws respectively.

## Keeping only local dependence

A further post hoc challenge to the 5% crossing. Use the independent
#267 deletion fit above and the same 1,394 hit probabilities. The new
rule fixes the joint distribution of the circle labels on **every**
same-role block spanning at most H. It does not fix the distribution
of non-overlapping windows.

Within one recording and role, order origins. Let A(j) be the previous
indices whose origins are at most H behind j. Sample the next bit from
the circle law given the bits in A(j) only. The circle on this short
block may start at zero because translating all its arcs together leaves
the joint law unchanged. A(j) is a subset of the previous block ending
at j−1, so by induction its distribution is already correct. The next
draw restores the full law on A(j) plus j. Every required block lies
in one of these. Hence all marginal probabilities and all constraints
against a covered hit hold. Independent draws across roles are allowed
only because this check omits the fixed starts and cross-role constraints.

Among extensions of these **full local laws**, this gives the unique
maximum-entropy distribution of the binary labels. By the chain rule,
joint entropy is the sum of each label's entropy conditional on its
entire past. Conditioning just on A(j) can only increase each term and
gives a fixed upper bound. The construction attains it. Equality requires
the same conditional probabilities on every history of positive mass.
Unreachable histories do not affect the distribution. This statement
does not extend to marginal probabilities alone or to physical event times.

[check.py](check.py) uses exact fractions for the local tables, then
samples with the same batch convention as above and block code 2.
The newest bit is least significant. A first prototype of the separate
integer implementation reversed that order and failed its consistency
check before scoring. After correction it used integer arc lengths
on the retained 664 rows only, seed [267,2720,91043,1], 25 batches of
4,000. The two implementations agree within simulation error. For the
three rates from check.py (role, chain, local), use exact two-sided
binomial intervals at 1−.05/3. This exploratory comparison is separate
from the four fresh rates in the first implementation.
