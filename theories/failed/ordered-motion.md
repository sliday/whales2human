# T02 · Do three openings predict slower vertical movement?

2026-12-23 · @Nafarion with OpenAI Codex · [#1846](https://github.com/DenisSergeevitch/whales2human/pull/1846)
· exploratory · **retire this order rule**.

When the second of three openings was tighter than the first, we
expected a decrease in absolute vertical speed. The fitted sign was
opposite on all eight distinct training sets. Keeping the order
slightly **increased** error in both panels. Unordered features gave
a small later improvement, but a similar improvement occurred for
motion ending well before the sound. **Too few separate windows
to rule out modest effects.**

[#1217](opening-vertical-speed.md) found that an opening change in the
wearer's own calls raised vertical speed error to .130 m/s vs .087
carrying speed forward. Here an earlier external cue might lead a
turn that an animal's own call merely accompanies. We test other
local voices at a fixed time horizon, including where the wearer stops
calling. The two error scales are not directly comparable.

## Observation

[Initial plan](https://github.com/Nafarion/whales2human/blob/9ee3ec2a6d765fb18fe8e8013404f9fa4cc70d8b/experiments/ordered-motion/plan.md)
and [full protocol with amendments](../../experiments/ordered-motion/plan.md).
Following [#1658](../../experiments/third_contour.py), use three
consecutive marked series a,b,c from one local non-wearer label
within a recorder section. Onsets spaced 1–10 s, first two gaps
at least .01 s and together at most .8 s. The forecast time t is
.8 s after c starts. No subsequent call required. This targets movement
instead of [another ending](sequence-cue.md) and tests order beyond
[recent sound cues](../current/listener-map.md) and the related
[listener plan](https://github.com/DenisSergeevitch/whales2human/pull/1816).

Forecast the change in magnitude of net vertical velocity between
the prior five seconds ending at t−1 and the ten seconds from t+1
to t+11. Use archived pressure, actual sample rates (including 12.5 Hz
on 134a), zero-based floors, recorder time as written. Keep prior
motion through t−1 only. Restrict to S1639B attachment bounds with
30 s before release. No heading. No calibration of acoustic travel,
echoes or direct path. The local labels and attachment bounds are
retrospective. Prefix truncation checks available archive samples,
not possible upstream smoothing. Signed depth change within each
window misses reversals. Surface detection, shared activity, previous
movement and changing callers can all affect this outcome. There is
no named sender or verified receipt.

## Forecast results

Mean absolute error in m/s with equal dates. One tag per date.
Development uses seven S19A dates through March 31 2015, excluding
each evaluation day and calendar neighbors. Transfer uses earlier
training only with the same exclusion against seven already examined
later dates. S01 restores sections of the same 061b recording only.
No unseen confirmation or multiplication of encounters by tag.

- Carry predicts no change. M knows prior motion and depth. C adds
  onset lags, recent marked activity and c's opening timing.
- U adds the mean and absolute difference of log spans from first to
  third click in a,b. O adds the signed difference b minus a. R
  reverses its sign at test. I adds products with speed, shallow
  depth and multiple other labels, IR reverses all signed terms.

| Panel | Carry | M | C | U | O | R | I | IR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 579 early |.068916|.078596|.077931|.077070|.077090|.077122|.077519|.077485|
| 189 later |.084644|.079303|.077985|.076291|.076350|.076234|.077032|.076543|

O beat U on 3/7 dates in each panel. Date mean gain and descriptive
standard error −.000020 ± .000033 and −.000059 ± .000107.
After single-date deletions with refitting, ranges −.000308 to
+.000185 and −.000206 to +.000198. I beat O on 2/7 and 1/7.
Squared errors U/O/I .011659/.011665/.011848 and
.011595/.011624/.011800. On sw106a row 3234 the observed change
was −.154 and O predicted −.003. Overlap and shared training make
windows dependent.

| Tag | Windows | Carry | M | C | U | O | I |
|---|---:|---:|---:|---:|---:|---:|---:|
| 106a | 10 | 0.08566 | 0.08560 | 0.09112 | 0.09054 | 0.09054 | 0.09026 |
| 114b | 3 | 0.04360 | 0.02168 | 0.03025 | 0.03477 | 0.03493 | 0.03615 |
| 119a | 7 | 0.09131 | 0.11371 | 0.10842 | 0.10497 | 0.10497 | 0.10523 |
| 061b | 419 | 0.09128 | 0.10678 | 0.10650 | 0.10696 | 0.10683 | 0.10649 |
| 078a | 38 | 0.04306 | 0.06854 | 0.05324 | 0.04867 | 0.04871 | 0.04775 |
| 085a | 62 | 0.05852 | 0.06317 | 0.06127 | 0.06293 | 0.06293 | 0.06391 |
| 090a | 40 | 0.06898 | 0.09069 | 0.09471 | 0.09064 | 0.09072 | 0.09260 |
| 091a | 31 | 0.07245 | 0.06739 | 0.06926 | 0.06843 | 0.06815 | 0.07149 |
| 097a | 18 | 0.12226 | 0.11830 | 0.11581 | 0.11421 | 0.11427 | 0.11446 |
| 100b | 43 | 0.10073 | 0.09413 | 0.09352 | 0.09508 | 0.09518 | 0.09487 |
| 103a | 43 | 0.07613 | 0.07066 | 0.07350 | 0.07304 | 0.07307 | 0.07299 |
| 115b | 27 | 0.10358 | 0.08633 | 0.08628 | 0.08530 | 0.08526 | 0.08491 |
| 133a | 13 | 0.03789 | 0.05424 | 0.04970 | 0.04700 | 0.04691 | 0.04703 |
| 134a | 14 | 0.07947 | 0.06407 | 0.05782 | 0.05097 | 0.05161 | 0.05005 |

From 1,507 and 381 other starts came 1,273 and 275 candidate triples.
Spacing removed 272 and 32, opening eligibility 413 and 54, clock
limits 9 and 0. No further target losses. Only 87 groups supplied
windows, 12 with one. March 2 contributed 419/579. Jointly reversing
earlier order at random by group and refitting 999 times, O beat 669
and 478, I beat 575 and 227. Each needed 950. Circular one-row
controls for O scored .077126 and .076287, for I .077355 and .075802.
These are diagnostics using wraparound, never deployed forecasts.

## Can these dates resolve an effect?

[Denis's support review](https://github.com/DenisSergeevitch/whales2human/pull/1846#pullrequestreview-6471966090)
independently counted the windows. **The results were already known**
when this arrived. Commit 2acaa0a46 recorded them before the review.
The stricter floor and simulations below were specified afterwards
in 7b515f985. They cannot make the original design prospective.

Separate 42-second windows per date in table order are 2, 1, 3, 63,
4, 13, 9 then 8, 4, 8, 8, 4, 2, 4. Set a minimum of five per date
so that no one window contributes over 20% on that date in the
disjoint analysis. Require four such dates per panel and at least
52 separate training windows per fold (twice the 26 O slopes). Only
three dates each qualify. Holding out 061b leaves 32 training windows.
The stricter design is under-supported. Refitting on qualifying dates
alone gives O vs U .075715 vs .075727 on 521 and .081092 vs .081287
on 117, small reversals without adequate support. Fitting and testing
only on disjoint windows gives .06765 vs .07064 early and .07513 vs
.07404 later. This differs from subsetting fixed forecasts below.

We injected a signed change in m/s per doubling of opening span,
holding the actual features fixed. Use U forecasts plus sign-randomized
residuals and the injected change, clipping future absolute speed
at zero. Share signs within 170 time cells or across each of 14
dates. Refit on every draw. The lighter check requires average and
majority wins over U in both panels. Full adds the original slope,
comparators, deletion and 999-swap criteria. Each cell gives passes
out of 2,000 per scheme.

| m/s per doubling | 42 s lighter | 42 s full | date lighter | date full |
|---|---:|---:|---:|---:|
|0|224|0|109|0|
|.025|354|0|407|0|
|.05|764|5|702|0|
|.10|1458|115|1466|33|
|.20|1952|1267|1957|751|
|.40|2000|1993|2000|1928|

Of the values tried only .40 reached 80% full sensitivity in both
schemes. This is an illustration, not an estimated biological threshold.
At .10 the full rule passed only 5.75% or 1.65% of trials. Clipping
affected about 5–11% of outcomes. Shared fits, signal in the residuals,
overlap across cell boundaries, few dates and simulated changes that
need not form continuous paths limit interpretation. Linear operators
were checked against direct fits and the original swap counts.

## Where the order comparison fails

- Without 061b, O vs U .08329 vs .08298 and .07760 vs .07780.
  Also dropping 106a (attachment concern) and 091a (skipped seconds)
  gives .08255 vs .08217 and .07841 vs .07841. Displacing sensor
  time by either half second improves O over U slightly later but
  still loses earlier. These small differences are clock sensitive.
- Excluding test IDN in training leaves O behind U on both panels,
  .07733 vs .07731 and .07562 vs .07558. Same for excluding Unit,
  .07690 vs .07688 and .08092 vs .08080. Neither field identifies
  which animals were present at the moment. In contexts with multiple
  other labels, I loses to O on 277 and 28 cases. In shallow water
  I beats O on 224 early cases and loses on 29 later.
- On 95 and 38 disjoint windows O vs U .07558 vs .07571 and
  .07403 vs .07378. Late U also lost to C (.07356).

## A gain without order?

Post-score challenges 2acaa0a46 and 37c603c73. U beat C by .00086
and .00169 m/s, winning 4/7 and 6/7 dates. The absolute difference
alone gave .07628 and .07689, the mean alone .07899 and .07719.
With no acoustic shape at all, motion plus lags and counts scored
.07570 and .07951. Without pitch and A, U still improved on C in both
panels. Huber fitting gave U .07676 and .07926 vs C .07751 and .08061.
Earlier U lost after removing 061b (.08298 vs .08113).

- U beat 950 and 998 of 999 circular shifts of its extra summaries
  within role and section. Whole-group means gave .07769 and .07806.
  These controls break local alignment and can use future information.
- When a different, strictly earlier pair was available, immediate vs
  distant summaries scored .07682 vs .07654 on 444 early and .08125
  vs .08309 on 127 later cases. For pairs of similar windows 12–60 s
  apart, exchanging the unordered features **helped** on three of five
  early dates (one tie, .07439 exchanged vs .07629 local, 152 pairs). Local
  won on four of six later dates (.08332 vs .08388, 52 pairs).
- On the 579 and 179 windows eligible under all clock shifts, the
  gain of U over C was .00086 and .00110. Moving the motion windows
  60 s earlier gave .00015 and .00094. That later-panel gain also
  describes motion completed **before a**. Moving motion 60 s later
  gave −.00054 and +.00009. A shared behavioral state remains viable.
- Alternate labelled tags from the same dates gave .08803 vs .08014
  on 94 windows across four early dates, .14312 vs .14497 on 49
  across two later dates. These targets can be different wearers.
  Excluding any of the three calls matching a wearer on another tag
  by gap pattern left 560 and 168 primary windows. U still improved
  on C. Only 75 and 21 alternate windows remained, same split signs.
  The exclusion can remove true signals by that other wearer.

For a new test, separate continuing dive state from a time-local
response on new synchronized, localized pairs. Freeze the unordered
baseline and test matched times before and after the sound.

## Replay

Python 3.12, NumPy 2.3.5, SciPy 1.17.0, curl and Bash. At repository
root use an empty external directory. Allow space for 27 MAT files.
Use the v2 archive and frame-qc/files.tsv hashes if direct links change.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/S06"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/yesetsissenov/whales2human/e33605985a5ebffab84a531f1ef7bdd573ea38a1/experiments/behaviour-labels/deployments.csv -o "$D/deployments.csv"
python3 -I experiments/frame-qc/get_inputs.py "$D/S06"
python3 -I experiments/ordered-motion/run.py "$D" > "$D/main"
python3 -I experiments/ordered-motion/check.py "$D" > "$D/check"
python3 -I experiments/ordered-motion/compare.py "$D/main" "$D/check"
python3 -I experiments/ordered-motion/context.py "$D"
python3 -I experiments/ordered-motion/align.py "$D"
python3 -I experiments/ordered-motion/resolution.py "$D"
```

A separate Codex implementation reconstructed events, sensor summaries
and main predictions by augmented least squares. Expect verified 768
with maximum discrepancy below 1e−10. Main result columns M,C,U,O,R,I,
IR,carry. Context averages give no shape,C,U,mean only,difference only,
two ordered spans,group mean,C and U without pitch and A,Huber C and U.
Align averages give C,U and the exchanged control where available.
Resolution prints lighter, pre-swap and full pass counts.
Sensitivity fits and draws use the main implementation.

[Credits](../../SOURCES.md) include Gero and DSWP field recordings,
Assayag et al. S19A, Sharma et al. S01, Jacobs et al. S06 v2
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), derived
velocity and posture features), @yesetsissenov S1639B intervals.
Other redistribution terms unclear. No source data supplied.
