# T-34 · Does one voice help forecast how long another will click?

2026-12-23 · @Arseniy3221 with OpenAI Codex · [#2431](https://github.com/DenisSergeevitch/whales2human/pull/2431) · [original result](rubato-following.md) ·
[plan](../../experiments/rubato-consistency/plan.md) frozen in `19bfc1dbc` ·
[replay](../../experiments/README.md#t-34--one-duration-per-call) ·
[all scores](../../experiments/rubato-consistency/output.txt)

**Inconclusive on real calls.** At the first marked click of a new series,
adding the preceding other voice's duration improved predictions on four
of six dates. The plan required five. The same two dates lost at the main
comparison by enough to leave the uncertainty interval spanning zero.
We cannot tell whether a particular whale heard and followed another.

**The simulated 25% result depends on how a call is reused.** We reproduced
[#34](https://github.com/DenisSergeevitch/whales2human/pull/34). Giving each
call a single duration wherever it appears moved the first passing step
from 25% to 35%. Neither percentage measures how much whales adjust.

## A forecast at the first click

B has just started. P is B's most recent marked call. H is a completed
call from another role A after P began, with P's click count. Predict B's
log duration from P's log duration, its count, time since each start and
activity over ten seconds. Compare adding H's log duration. Both models
know that H occurred. Neither sees B's new count or a later call.
Each date is predicted from the other scoring dates. Lower squared error
is better. The last column shifts H by one eligible example within the
same excerpt, roles and count, retaining local context.

| Date | Starts | History | With H | Rotated H |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 4 | .046929 | .042651 | .047351 |
| 2014-04-29 | 8 | .005703 | .009609 | .006126 |
| 2015-03-02 | 341 | .066307 | .058604 | .061938 |
| 2015-03-19 | 55 | .042119 | .033910 | .042244 |
| 2015-03-26 | 137 | .012408 | .015347 | .012722 |
| 2015-03-31 | 85 | .031494 | .023232 | .025571 |
| Equal date mean | 630 total | .034160 | .030559 | .032659 |

The mean improvement was .003601 (95% whole-date bootstrap −.000534
to .007412). Removing March 2 left .002781. Rotation changed 587 inputs
and still improved on history by .001501. This control retains repeated
cues and can use later information. It is a diagnostic only. Four votes
out of six favored H at all three minimum leads, with mean gains .003561
at zero seconds and .007597 at one second. The primary lead was .3 s.

Of 3,030 development rows we excluded 588 on secondary tags, 238 lacking
P, five invalid P and 1,568 lacking H. Of 254 forecasts with H longer
than P, one had no positive target duration. All 377 others were scored.
Only one start on sw114a, so April 24 gave no forecast. On 281/630
starts the added cue raised squared error. For example, at CSV line 970
(P 946, H 968), it added .103723 despite helping on average that day.
On March 26, line 1712 (P 1710, H 1711) added .067248. The header is
line 1. Use `--details` to see every prediction error. Truncating each
excerpt before the target while supplying only its role and start left
all decisions unchanged. A separate last-start scan found the same 630
and date counts.

## How much does B's longer history explain?

**With a longer history the other duration helped on only three dates.**
The last call was the original baseline to keep the comparison close
to [#34](rubato-following.md). There is no reason to assume it captures
B's usual pace. [@solucas1 independently reproduced the principal results](https://github.com/DenisSergeevitch/whales2human/pull/2431#issuecomment-8013866660)
and suggested this stronger rival. We saw those results before our
[follow-up plan](../../experiments/rubato-consistency/plan.md#2026-12-24-utc--response-to-the-independent-recount)
at `21cbaa198`. All dates are reused.

For 570 of 630 starts we could add the mean log duration of up to three
older calls by B with P's count in the preceding five minutes. We used
log P for the other 60. Older history alone improved on the original
baseline by .002169 on average (5/6 dates). Adding H to this longer
history saved **.002450** (exact date interval −.000626 to +.005444),
down from .003601. It hurt on 302 starts, helped on average by .004463
when weighting each start equally and beat the rotated gain of .000653.
The date criterion still failed. Better estimates of B's pace may
account for part of H's contribution.

The first calculation differed from the reviewer's .0020. In a
[post hoc check](../../experiments/rubato-consistency/history_check.txt)
planned at `929f53380`, adding a flag for whether older history existed
gave .002004 (−.001558 to +.005261), agreeing to the reported precision.
A constant fallback with the flag gave .008346 and a positive interval,
but only four dates improved. April 16 alone contributed +.033029 on
just four starts. None of these variants met the five-date requirement.

**What could this comparison detect?** On fixed predictors, shuffle
held-date residuals within each date and pull simulated log durations
toward log H. Under the original history model, both the five-date and
positive lower-limit criteria passed in 2, 22, 149 and 195 of 200 worlds
for pulls of 0, 10%, 20% and 30%. With a circular shift retaining
local runs the counts were 5, 13, 151 and 198. With longer history and
shuffling they were 4, 18, 141 and 186. Our 10% pass rate differs from
the reviewer's 41%. Our [implementation and complete scores](../../experiments/rubato-consistency/history.txt)
specify the held-date residuals, seed and exact interval. The two
simulations need not be identical. They omit rotation, date removal
and lead gates. A response that reappears as history keeps its recorded
predictor value in this fixed design. These checks cannot bound following
in a real conversation. Small effects could readily go undetected.

Two least-squares methods agreed. A separate reverse scan checked the
older calls. At all 630 starts, inserting the target at the cutoff or
1 ms later left the inputs unchanged, while inserting it 1 ms earlier
changed the decision. The onset and role themselves remain given.

## Does the forecast need the latest call?

**The latest duration beats an earlier one on all six dates, yet the
simpler forecast has lower average error.** This additional [audit](../../experiments/rubato-consistency/plan.md#2026-12-23-utc--audit-of-cue-order-after-the-onset-result)
was planned after seeing the 630-start result and published in
[`08ba463cf`](https://github.com/Arseniy3221/whales2human/commit/08ba463cfbd176d1db9e32328882af1158730a4c)
before calculating the comparisons. No new data or refitting on the subset.

Keep both original date-held-out models. Give the richer one three
versions of the same input, leaving everything else fixed. Use the latest
duration H, an older duration O from the same role with the same click
count ending before P started, or the mean of their logs. Only 273 of 630
starts remain. At 296 H began before P ended, and at another 61 no older
mark qualified. The [output by date](../../experiments/rubato-consistency/order.txt)
splits exclusions by cue length and gives the largest misses.

With dates weighted equally, mean squared log error was **.034725 with
history and timing alone**, .036803 with H, .042476 with O and .039142
with their mean. The latest duration beat history on three dates. It beat
O by .005673 on average and by .004159 to .006449 after dropping each
date in turn. For H versus either substitute only one of 64 whole-date
sign patterns matched the observed advantage. This reference assumes
symmetry and cannot account for repeated animals or shared training.
The simpler model still wins on average, so the planned verdict is
**inconclusive**.

Two dates have just two examples each, while March 2 has 172.
H did worse than O on 124 individual starts. At line 969 (P 961,
H 967, O 956) using the latest duration added .085913 squared error.
A [second implementation](../../experiments/rubato-consistency/order_check.py)
rebuilt the 630 and 273 cases from CSV, solved the regressions by QR
and matched the three main mean errors to nine decimal places.

A stale duration could fit the current situation poorly even without
a response. This substitution changes one model input and leaves both
clocks fixed. It tests the forecast's reliance on that input, with no
new evidence of identity or arrival. Stop here until fresh paired
recordings can separate shared tempo drift from a response.

## Why try to break the earlier test?

The [parent calculation](../../experiments/rubato_bound.py) restricts B's
new call T to P's count and requires a later call F from H's role. It asks
whether H or F better explains the change from P. The coefficient difference
D favored the later call, −.124495 (95% date interval −.303 to +.014),
even though H improved held-date predictions on five dates. This is a
different, retrospective sample. The onset test above also changes the
baseline, lead and tag rules. We cannot assign the difference to one filter.

We recovered 546 targets in 57 excerpts on six dates, 542 five-click and
four four-click. The original exclusions were 13 short or invalid, 645
without P, 1,605 without H, 196 without F and 25 duplicate targets across
excerpts. The last screen is on different REC strings even on the same
tag. It does not independently resolve competing attributions of cues.

For a positive control the parent moves each target's log duration partway
toward H. But 459 targets also occur elsewhere, 268 uses as P, 232 as H
and 283 as F. For instance, line 166 moves toward 165 when 166 is a target
and reverts to its recorded duration when it supplies H for 167 (P 165,
F 168). The new simulation carries the changed value forward, then reads
each reference from the same map. No tuple changes. At .25 no updated H
ended after T started and no F began by T's updated end.

| Injection | D | 95% date interval | Positive omissions | Dates helped | Pass |
| --- | ---: | --- | ---: | ---: | --- |
| .25, targets only | +.156628 | +.020826 to +.265157 | 6/6 | 6/6 | yes |
| .25, one value per call | +.056652 | −.078861 to +.289318 | 6/6 | 6/6 | no |
| .30, one value per call | +.105214 | −.018125 to +.341207 | 6/6 | 6/6 | no |
| .35, one value per call | +.157250 | +.046970 to +.398709 | 6/6 | 6/6 | yes |

**Exact resampling check, 24 December.** The intervals above are the
planned 2,000 draws. Enumerating all 46,656 date resamples gives
[+.022416, +.260783], [−.078861, +.266783], [−.018125, +.323066]
and [+.046970, +.379375] in table order. No fit was singular. All four
decisions agree with the sampled calculation and the independent review.

Removing March 2 (253 targets) left D +.086199 versus +.031948 at .25.
An [independent calculation](../../experiments/rubato-consistency/recount.py)
by the same agent reconstructed the CSV tuples, followed cue chains
backward and solved the centered equations. It agreed to six decimals.

**Post hoc diagnostic** recorded in `08d2e96d1`. Restoring only F to its
recorded value at .25 returned D to +.161132 (interval +.001222 to
+.344528). The decision narrowly passed with identical prediction errors.
Thus changing the comparison call alone can flip this gate. The simulation
holds the original selection and timestamps fixed and only alters selected
targets. It does not rebuild clicks, reselect windows or estimate detection
probability across new encounters. The original grid remains valid for
the original perturbation.

## Limits and next test

[Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues),
[article](https://doi.org/10.1038/s41467-024-47221-8). Shane Gero and
the Dominica Sperm Whale Project collected and annotated the recordings.
Sharma, Gero and colleagues curated them. We used the pinned dialogue
CSV only. Separate table terms at that revision are unclear. No rows or
audio are bundled. The [encounter register](../../tools/encounters.csv)
and [plan](../../experiments/rubato-consistency/plan.md) bind every view
of each date together. These are previously studied dates, some whales
may recur, and two scoring dates have fewer than ten starts.

Each comparison uses one recorder's annotated seconds. No clock alignment
or offset is applied. The source team's photo and acoustic evidence supports
retrospective local roles. The table cannot validate role at the first
click, tag attachment, sample clock drift, filter delay, first arrivals,
echoes, masking or clipping. Even a one-second margin cannot establish
arrival at B. The outcome is the duration of an already marked start,
never an inference of silence or a decision to begin. Movement and shared
conditions can still explain the association.

On new encounters, localize both callers independently on synchronized
tags and an array, bound arrival before B starts, measure both animals'
preceding movement and evaluate both directions. Keep a single value per
call in simulated exchanges and measure false alarms under shared drift.

## Related work checked after scoring

On 23 December we checked upstream through `5da0d7f26` and the open PRs.
These checks did not change any inclusion, score or decision.

- [T-1816](heard-codas-next-move.md) tested actual tag movement over
  10 and 60 seconds. The recorded stream ranked 618th among 1,000
  alignments. Our forecast concerns the length of a call already starting.
- [#2263](https://github.com/DenisSergeevitch/whales2human/pull/2263)
  tested a fixed adjustment to the first gap at onset. We predict whole
  duration with coefficients learned on other dates. One gap can repeat
  even as total duration changes.
- [#2307](https://github.com/DenisSergeevitch/whales2human/pull/2307)
  tests whether two labels might represent one caller.
  [#2332](https://github.com/DenisSergeevitch/whales2human/pull/2332)
  finds tempo agreement even in a control where the later series starts
  before the first interval is available. Its result is sensitive to
  date weighting. Neither check identifies a listener in our sample.

These analyses reuse Dominica recordings. None independently tests the
effect of assigning a single simulated duration to each T-34 source line.
