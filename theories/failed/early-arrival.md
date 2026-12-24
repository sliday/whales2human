# Can missed calls explain why a 200 ms warning failed to improve the forecast on 23 May?

T-2015 · [#2015](https://github.com/DenisSergeevitch/whales2human/pull/2015) · Exploratory reanalysis · 23 December 2026 · @astandrik with OpenAI Codex · [T02](../current/shared-rhythm.md) · [Plans and replay](../../experiments/early-arrival/README.md) · [Date scores](../../experiments/early-arrival/results/dates.csv)

**The warning failed to improve Brier loss on 23 May.** We asked whether a
marked start by another whale, before its third click was available, helped
predict a wearer-labelled start in the next 200 ms. The observed gain was
+.000921 on 20 May 2018 and −.000259 on 23 May. The second day's
[clip bootstrap](#uncertainty-within-each-encounter) includes zero. We retire
the rule because it required improvement on both days. We cannot establish
that the warning makes forecasts worse in another encounter.

On the complete set of clips, both observed Brier signs survive every assignment
of 16 possible missing calls to either role or neither, with a separate offset
of up to 20 ms per added call. That check holds the set of recordings fixed.
A different sample of clips can change the result. Dropping one file and
adding two calls in another gives a small positive score on 23 May. We retain
all eligible files.

[Short replay from labels](../../experiments/early-arrival/README.md#primary-forecast-from-labels) ·
[Paired clip sums](../../experiments/early-arrival/results/influence.csv) ·
[Independent recount by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2015#pullrequestreview-6477220219)

## What this adds

The contribution is an audit of **when** information becomes available and
**where** omissions could change an inference. The same records can support
a strong association between starts and a poor forecast. We give a bound on
models that wait for the third click, a finite test of omitted calls at measured
locations, and a separate worst case for unobserved starts anywhere. We claim
no priority for conditional choice models, interval covering or Brier algebra.

| Earlier work | What we use or share | Question resolved here |
|---|---|---|
| [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) · @Takexito | Matched pauses on the older tags and the two May dates. Its review withdrew a reaction-time inference from a short lag alone. | Can altering only the options with two intervals available reproduce early and total counts together? |
| [#1647](https://github.com/DenisSergeevitch/whales2human/pull/1647) · @yesetsissenov | The detector, corrected second-judge decisions and overlapping May recordings. | Which of its finds can change the **forecast** when their sender and presence are unknown? |
| [#1810](https://github.com/DenisSergeevitch/whales2human/pull/1810) and [#1820](https://github.com/DenisSergeevitch/whales2human/pull/1820) · @ormeilu | The 860 older returns, earlier wearer state and acceleration ending .3 s before the mark. | Does an opening still help on an operating clock that includes misses and false alarms? |
| [#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887) · @weals-theater | It uses two intervals to predict the **shape** of a listed return. The [later comparison](https://github.com/DenisSergeevitch/whales2human/pull/1898) missed one benchmark. All seven dates occur in our older panel. | How much of an *onset* excess remains beyond what a model waiting for that prefix can match? We do not rescore its shape task. |
| [#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895) · @AndreyBobrov | Whole exchanges rank current dive situations. This motivates a past-only vertical trend in our older controls. | We keep phase ahead of the prediction deadline. May has no equivalent sensor adjustment. |
| [#1994](https://github.com/DenisSergeevitch/whales2human/pull/1994) · @storozhukkk | Its [simulation](https://github.com/DenisSergeevitch/whales2human/blob/6896eae47817ed16b4a7ac4c79ecbba1d7e5fc31/theories/failed/content-loss.md) deletes calls after planting type dependence in S19A. It uses S04 to motivate masks. | We insert candidates measured on S04 audio, regenerate eligible forecasts and test their signs without planting an answer. |

[The nearest May forecast, #864](audible-start.md), already found an inconclusive
second date and a change of sign when comparing an opening with ordinary clicks.
It also tested single-sheet deletion with refitting. Our comparison is the
additional early indicator **given a completed-prefix indicator**. Both columns
come from older dates, stay frozen and face the combined challenge above.
[The two-pulse detector in #1808](https://github.com/DenisSergeevitch/whales2human/pull/1808)
also asks about timeliness. [#1310](https://github.com/DenisSergeevitch/whales2human/pull/1310)
tests matching of coda types and [#1836](https://github.com/DenisSergeevitch/whales2human/pull/1836)
uses two opening gaps. None of these recording views adds an independent encounter here.

## Two different clocks

[The joining studies](../current/joining-summary.md) ask whether a wearer-labelled
start B1 falls near another labelled start A1. Matching on elapsed time within
pauses is useful retrospectively. A listener model also needs to say what it knows
*before* B1. One interval is available at A2, two at A3. We use A3 as the cutoff for
a two-interval rhythm feature. A single click can already carry other information.
A and B are annotation roles. We do not assume stable individual identity or
equate an unmarked interval with silence.

### The retrospective constraint

Keep [the original matched waits](../current/wearer-join.md)
after the [earlier state](earlier-state.md) and [movement](click-edge.md) checks
on 13 dates in 2014–16. Separately use [the May sets](../current/may-wearer-join.md).
Each return has a set of alternatives, including itself, on the same tag at the
same elapsed wait. Fit the baseline on other dates. Older controls include earlier
calls, pressure, pitch, acceleration and a preceding vertical trend. The May
comparison has four acoustic history terms including retrospective end labels.
May lacks a corresponding depth adjustment.

The [older exclusions](earlier-state.md) take 1,002 intervals to 959 returns
after 43 censored waits. The sensor and wear screens remove 91 returns and
eight more have no remaining rival. In May 19 of the original 27 sheets have
roles. The matched comparison uses 248 events in 258 intervals. The forward
comparison below additionally excludes two disputed files. All items in
[the date table](../../experiments/early-arrival/results/dates.csv) are reused.
These are two samples of calls on different dates. Neither animal identity
across dates nor complete observation of silent time is known. [Details and dates](../../experiments/early-arrival/plan.md).

For a proposed time t, C means at least one marked A1 in [t−1,t). G means that
one of those starts has A3 strictly before t, even allowing zero processing delay.
E is C without G. O denotes no start in that window. Allow any nonnegative
multipliers on G, even separate ones chosen after seeing the answers, with
positive total weight. For baseline masses g,e,o and new unnormalized G mass r,
the expected contribution from E is

    e / (e + o + r) ≤ e / (e + o).

Take the bound as zero if e+o is zero. Changing G cannot change the E to O odds.
Sum the bounds to obtain U. Let X be observed C minus baseline expected C, and
R = (observed E − U)/X for positive X. This is a scale for a **mismatch of
expected counts**. It need not lie between zero and one. A finite sample can
exceed its expectation. There is no identified fraction of causal responses.

| Recorded panel | Sets | Positions | C | Expected C | G | E | Upper expected E | R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | 860 | 98,058 | 229 | 145.511 | 62 | 167 | 110.902 | 67.19% |
| [S04](../../SOURCES.md#s04-may-recordings) | 248 | 12,817 | 53 | 30.009 | 14 | 39 | 22.319 | 72.55% |

The earlier endpoint convention (t−1,t] gives 233 and 53. It includes four
otherwise unavailable joins in the older panel. Uniform baselines give 71.68%
and 77.14%. Refitting without 2 March 2015 or sw140b gives 71.74% and 85.86%.
Screening duplicates with all 30 sheets gives 69.55%. Omitting two disputed
sheets gives 66.96%. Removing A trains whose first five clicks span less than
half a second gives 73.80% in S19A.
The planned test required R ≥ 50% under both baselines in both panels. It passes. With **A2** as the cutoff the ratios fall to
21.99% and 42.58%. The obstruction is weaker for a single interval.

If total expected C must also match observed C, the suprema for E fall to
107.207 and 21.607. These optimizers use a limiting weight. C alone is reachable
with unrestricted weights, while weights in [1,3] cannot even match C (upper
limits 199.190 and 42.445). [Independent linear programs](../../experiments/early-arrival/geometry.py)
check the numerical sections. [Joint timing stress](../../experiments/early-arrival/joint.py)
lets each occurrence move independently, holding sets and baselines fixed.
With ±20 ms on the first and third marks, R stays at least 50.44% and 66.39%.
The integer-millisecond half-margin first fails at 21 and 54 ms respectively in
this enlarged uncertainty set. These limits do not estimate measurement error.

**Correction, 24 December 2026.** The earlier `joint.json` bounded observed
and expected C separately. Its `min_excess` and `max_excess` could therefore
count the same winner inside the window for one term and outside for the
other. For winner indicator wᵢ, baseline probability pᵢ and membership cᵢ
in C, use X = Σ(wᵢ − pᵢ)cᵢ. To minimize X, give each winner its smallest
allowed cᵢ and each rival its largest. Reverse the choices for the maximum.
These extrema are attainable in the per-position relaxation, where repeated
uses of a call may differ. At ±100 ms the S19A minimum is **+4.804106**
instead of −.401717. The early-count residual can still be negative there.
The [joint half-margin](../../experiments/early-arrival/joint.py) already
used consistent choices. Its 21 and 54 ms cutoffs and the forecast scores
below are unchanged.

**Attempts to refute direction.** Doubling the E to O odds at unchanged total
non-G probability saves .027446 and .028772 nats per winner. An eight-second
displacement gives −.019532 and −.014703. But on removing 2 March the mirrored
future cue scores **+.025661** against **+.018698** for the real past cue. A
direct past-versus-future comparison loses .022223 nats in S19A. Linked-date
sign diagnostics give tails .393 and .500. Moving A starts within two-second
cells retains 45.20 of 83.49 excess joins and 12.06 of 22.99. Shared bursts
can produce the same algebra without any response, as a [control](../../experiments/early-arrival/test_controls.py)
demonstrates. These results block a directional interpretation.

### A forecast every 200 ms

Keep every eligible 200 ms tick after a previous
B start aged 1–8 s. Target a B start in [t,t+.2). At t, use A1 in [t−.8,t−.02);
G requires A3 before t−.02. The 20 ms recognition assumption and the use of
annotated roles are optimistic. The availability of a labelled first click at
that latency has not been demonstrated. Compare B history plus G with the same
design plus E. Logistic coefficients for both May days come solely from older
data. The older scores leave out linked dates together. H denotes B history. The
comparison in the first table below adds E to H+G.
Brier gain is mean squared error before the extra feature minus the error
afterwards. Positive is better. The [forecast plan](../../experiments/early-arrival/forward-plan.md)
requires improvement in **both** losses on **each** May date among other checks.
A loss on one date suffices to retire this rule. This clock was a locally planned
follow-up after the matched comparison. Neither study was registered on new data.

| Test | Ticks | Starts | Brier gain | Log gain, nats |
|---|---:|---:|---:|---:|
| Older dates | 26,211 | 1,017 | +.000299 | +.001643 |
| With preceding movement | 26,211 | 1,017 | +.000220 | +.001232 |
| With movement, excluding 2 March in fitting and scoring | 18,286 | 678 | +.000109 | +.000514 |
| May 20 | 2,648 | 107 | +.000921 | +.004813 |
| May 23 | 2,108 | 69 | −.000259 | +.000032 |
| May pooled | 4,756 | 176 | +.000398 | +.002694 |

Eight of 13 older dates improved on Brier, nine with movement. Excluding all 54 ticks
within a 16 s look-back intersecting [#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927)
and refitting gives +.000221. Four ticks use an implicated pressure sample. No
matched older position intersects such a window. The two observed May Brier signs also
hold for 0, 100 and 300 ms assumed lags on the original labels. A separate causal
impulse detector using past B labels and matching recent acoustic activity loses
.0000104 Brier overall, worsening both days. It finds 79.84% of ticks with E at
9.49% precision. [The earlier waveform attempt](audible-start.md) is relevant.

### Uncertainty within each encounter

We added this diagnostic after [@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2015#pullrequestreview-6477220219).
Each May date represents [one encounter](../../tools/encounters.csv).
The nine clips on 20 May come from two tags, the eight clips on 23 May from
one tag. Keep the older fits and all original labels fixed. Sample whole clips
uniformly with replacement within a day, drawing as many clips as that day
contains. Use the **same draw for both models**. For multiplicities kᵢ, clip
gain sums dᵢ and eligible tick counts nᵢ, the score is Σkᵢdᵢ / Σkᵢnᵢ.
This weights each scored tick equally within a draw.

| Day and loss | Observed gain | 2.5th percentile | 97.5th percentile | Fraction ≤ 0 |
|---|---:|---:|---:|---:|
| 20 May · Brier | +.00092085 | +.00008888 | +.00190860 | .013685 |
| 20 May · log | +.00481278 | +.00046253 | +.01028327 | .009000 |
| 23 May · Brier | −.00025920 | −.00056927 | +.00004155 | .942610 |
| 23 May · log | +.00003238 | −.00076325 | +.00083545 | .461553 |

For m clips each composition represents m! / ∏kᵢ! ordered draws. We enumerated
all 24,310 compositions for 20 May (9⁹ draws) and 6,435 for 23 May (8⁸ draws).
Use the first ordered value whose cumulative mass reaches each percentile.
[The aggregate check](../../experiments/early-arrival/check_summary.py) works
with exact fractions of the published decimal sums. [An independent reader](../../experiments/early-arrival/independent.py)
rebuilds the tick features, fits by BFGS and counts ordered draws by extending
the multiplicity vectors one draw at a time. All four nonpositive counts agree.
The largest endpoint difference between our two implementations is below
4×10⁻¹¹ in the reference runs.

The reviewer quoted [.00007, .00193] for 20 May. Our enumerated endpoints
differ slightly, with the same conclusion. Both computations include zero
for 23 May. The finite enumeration has no Monte Carlo error.
The intervals describe
variation in the mix of clips. Adjacent clips can share activity. The procedure
does not estimate variation across training samples, independent encounters
or whales, and its tail fractions are not test p-values. Holding the number
of draws per tag fixed on 20 May (four and five) gives Brier percentiles
[+.00009842, +.00192218]. That still samples only one encounter.

### The history comparison and displaced control

H contains B's own history. G marks an opening with a third click already
available. E marks a recent opening without any ready third click. The
[planned first step](../../experiments/early-arrival/forward-plan.md) adds G
to H. The main step adds E to H+G. For the control, recompute both outside
indicators as of t−8 s, refit on the same training dates and leave history,
eligibility and targets at t. Each entry is **Brier gain / log gain** per tick.

| Panel | H → H+G | Add E | H → H+G displaced | Add E displaced |
|---|---:|---:|---:|---:|
| Older | −.000007 / +.000059 | +.000299 / +.001643 | −.000008 / −.000018 | −.000060 / −.000365 |
| May pooled | +.000024 / +.000180 | +.000398 / +.002694 | −.000014 / −.000003 | +.000010 / +.000029 |
| 20 May | +.000064 / +.000306 | +.000921 / +.004813 | −.000023 / −.000027 | −.000001 / −.000057 |
| 23 May | −.000026 / +.000022 | −.000259 / +.000032 | −.000002 / +.000028 | **+.000023 / +.000137** |

The real early indicator beats displacement on both pooled cohorts.
**On 23 May the displaced indicator does better on both losses.** The
small positive log gain alone therefore cannot establish that the opening
time matters. The stated requirement of positive gains on each May day
already fails on Brier. These clock scores have a different denominator
from the retrospective comparison above.

### Timing convention and plan history

We knew the [#864 May panel](audible-start.md) before writing the
[original local forecast plan, a781265f4](https://github.com/astandrik/whales2human/blob/a781265f44587e41219eec6f0ce2de14f2718b0d/experiments/early-arrival/forward-plan.md).
After scoring we [added the pressure screen, be59144a5](https://github.com/astandrik/whales2human/commit/be59144a525aea1b15f7265dab9697e5f157fcde).
The [public copy at af16fa2be](https://github.com/astandrik/whales2human/blob/af16fa2bec98f0c0f38405758e609bb3be89ba07/experiments/early-arrival/forward-plan.md)
also updates a commit reference. The first public push followed scoring. These are
exploratory results on reused dates.

The original phrase “due within .5 s” was ambiguous. The [published implementation](https://github.com/astandrik/whales2human/blob/a02c9f6786a13da749314ab4373ab641f31e6f99/experiments/early-arrival/clock.py#L23-L46)
used |t − due| ≤ 0.5 with exact times, where due repeats the latest gap
between starts. One older tick on sw061b lies on the boundary. A floating-point
subtraction can change its flag. In the post-review alternative due falls
in [t,t+.5). Refitting after that change gives Brier and log gains of
+.000888 and +.004885 on 20 May, −.000302 and **−.000129** on 23 May.
This changes the sign of the small second-day log gain. The original rule
remains primary. [Exact features, tags and bounds](../../experiments/early-arrival/forward-plan.md#exact-b-history).

## Calibration on the second date

On 20 May, 26 of 159 exposed ticks had a start (16.35%). Those 159 ticks
account for 83% of the observed Brier gain. Mean predictions moved
from 5.26% to 10.73%. On 23 May, 7 of 84 did (8.33%), while predictions went from
7.26% to 14.48%. On the latter day, the mean shift loses .000146 Brier and
variation around the mean loses .000269. Refit changes on other ticks save
.000156. On these clips the model overshoots and allocates larger changes poorly. Even a step
of .97224 fixed from older out-of-fold predictions loses .000243 on 23 May.

A different question is how much any repair **confined to E ticks** could save.
With the baseline p fixed elsewhere, the absolute ceiling is Σ_E(p−y)² divided
by all eligible ticks, attained by predicting the outcomes perfectly on E. It
is .003150 on 23 May and at most .003664 under the 16-find challenge below.
An increase-only correction has ceilings .002810 and .003211. This rules out
.005 for this restricted rule on that day. We borrowed the number from
[an earlier risk target](risk-availability.md) as a design reference. It is
not a threshold for a biological effect. The actual two refitted columns also
differ on non-E ticks, outside this particular bound.

## Which missing calls could matter?

[The detector audit by @yesetsissenov](../current/missing-codas.md) supplied a
defined candidate pool. We reproduced the 54 screened-in sequences on 19 launch
sheets with role labels, including the 32 accepted by that second AI judge.
All previously listed calls retain their original roles.

* **Matched test.** On adding all 32 as A, 79 of 12,817 positions change cells,
  including one winner. No E winner becomes G. Even all 54 candidates change only
  one winner. Allow any subset as A, with independent relative errors up to 20 ms
  for old and additional first and third clicks. The adjusted lower bound on R
  is still 63.88% (69.07% uniform), letting different copies of an observation
  disagree. B timings, comparison sets and history probabilities are fixed here.
* **Forecast.** Exclude sw140b 27 and sw143a 8 per the clock plan. In the 17
  remaining files there are 16 candidates including nine accepted. Assign each
  to A, B or neither. Rebuild B history, eligibility, E, G and outcomes. The
  fitted coefficients stay frozen. Allow each insertion to move as one train by
  −20, 0 or +20 ms. This gives 7¹⁶ joint configurations, represented by 2,885
  local evaluations. At a trial gain h, the minimum of summed gain minus h times
  tick count separates by clip. The zero gives the minimum mean gain. A second
  implementation grouped attainable sums by total count and used a fresh BFGS
  fit. The endpoints agree within 1.3×10⁻¹². Enumeration counts are not
  probabilities of the assignments.

| Gain in Brier | Three shifts, extrema | Any real shift within ±20 ms, outer bounds |
|---|---:|---:|
| 20 May | +.000662 to +.001024 | +.0006380 to +.0010417 |
| 23 May | −.000462 to −.000158 | −.0004876 to −.0001535 |
| Pooled | +.000173 to +.000497 | +.0001515 to +.0005094 |

The [continuous calculation](../../experiments/early-arrival/continuous.py)
uses the fact that possible B starts never change order within each assignment.
At a tick a start straddling t is either too recent for eligibility or still
to come. Bound count, age, click availability and outcome under each role reading,
allow either action at uncertain eligibility, and enclose both logits and their
difference. With σ the logistic function and fixed logit change d, σ(z+d)−σ(z)
has no interior extremum except z=−d/2 for d≠0. Multiply its range by the range
of 2y−p−q and intersect with direct squared-error bounds. Summing across ticks
conservatively drops shared timing constraints. This is a floating-point
evaluation of algebraic bounds, without directed rounding. Log loss on the
second date can change sign. The Brier statement is specific to that score.

### A failure that requires two changes

[Whole-file sensitivity](../../experiments/early-arrival/influence-plan.md) was added after the main comparison.
On the listed rows, five of nine files improve on 20 May and two of eight on 23 May.
Equal file weights give +.000938 and −.000277. With no change to the labels,
reversing the sign requires omitting at least four files on the first day and three
on the second. All 510 and 254 nonempty proper subsets were checked respectively.
Of the older 11 linked date groups, eight improve after movement adjustment.
Omitting one group at a time from those issued forecasts gives +.000140 to +.000257.
The group sign-flip diagnostic gives .0542 for that score. Dependence between
nearby days and reuse of training data limit this diagnostic.

There are **two minimum deletion sets per day**. In the table a plus joins
the files omitted together. File stems use `sw<tag>_Coda_<number>`.

| Date | Set 1 | Set 2 |
|---|---|---|
| 20 May | sw140a_Coda_2 + sw140a_Coda_15 + sw140b_Coda_11 + sw140b_Coda_13 | sw140a_Coda_2 + sw140b_Coda_11 + sw140b_Coda_13 + sw140b_Coda_25 |
| 23 May | sw143a_Coda_1 + sw143a_Coda_5 + sw143a_Coda_7 | sw143a_Coda_1 + sw143a_Coda_6 + sw143a_Coda_7 |

We recompute the remaining tick count and error sums after each deletion. The [deletion check](../../experiments/early-arrival/influence.py)
retains both sets per date in `influence.json` alongside the original example.

Only sw143a clip 7 can reverse a daily sign in combination with reannotation
and one file deletion. It contributes 65 of 84 E ticks and 72.36% of the second
day's net loss. In sw143a clip 2 take the three accepted finds in corrected
chronological order. Assign the first to A and the second to B, omit the third
(`AB-`), and leave all times unchanged.

| 23 May Brier gain | All eight files | Without clip 7 |
|---|---:|---:|
| Listed only | −.000259 | −.000099 |
| AB- in clip 2 | −.000164 | **+.000030** |

This is the only reversal in the 27 unshifted assignments restricted to those
three candidates. It passes the overlap and 6 dB screens. Requiring all three
to exist gives none in eight assignments. With three offsets per added call
the corresponding counts are 9/343 and 0/216. Scenario counts have no sampling
probabilities. There is no evidence for excluding clip 7. [Per-file sums](../../experiments/early-arrival/results/influence.csv)
and [role coefficients](../../experiments/early-arrival/results/readings.csv)
allow a direct check by subtracting the contribution of clip 7.

### Can shrinking the update help?

Replacing p by p+λ(q−p) saves
λ(L−λQ) in summed squared error, L=2Σ(y−p)(q−p), Q=Σ(q−p)². In the original
23 May table the hindsight optimum is .10725, saving .0000038. Two of the three accepted
candidates suffice for L<0. No single candidate suffices.
For at least one allowed reading *every* positive step has negative sample gain.
The counterexample survives requiring no overlapping B trains and requiring
added B calls to be within 6 dB below the faintest labelled B or louder.
The three candidates are 3.48–5.59 dB above that reference. These filters
challenge an attribution. They cannot prove it.

In corrected detector order in sw143a clip 2, the negative-slope readings are
`–BA`, `B–A` and `BAA`, where a dash omits a candidate. All 24 others have
positive slope. The coarse continuous envelope was inconclusive for `ABA`.
Splitting at all A thresholds and bisecting the B interval into at most eight
parts per A cell made its lower bound positive, checked at 125 intermediate
points. The finding is about the three accepted candidates only. If the third
is absent or belongs to B, or the first belongs to A, the slope is positive
regardless of the other two. No fixed pair of readings settles every case.
Give each annotator a separately shuffled copy of all eight files from the day.
Keep these hints from reviewers. The shrinkage result concerns the slope near zero.
The AB- example above concerns the full update after a recording is lost.

### Beyond the detector

The candidate list cannot bound all missing sound. At fixed matched B and baseline
probabilities we find a sharp threshold for May. **Four missing A starts always
preserve R ≥ 50%. Five can defeat it.** Here the adversary can place the
extra starts anywhere. A hidden start a can affect many rows in the same stream during (a,a+1].
Allow any O→E, O→G or E→G inside the union, overrelaxing physical timing.

For each set let s=e+o, w be its winner mass, u the covered nonwinner O mass.
At a trial fraction t in [0,1] the worst change sends a covered winner to G
and covered nonwinner O to E. At fixed winner state, each unit moved from O to E
costs 1/s−t, taking s after the possible winner move. Moving an unconfirmed
winner to G reduces s, increasing that price. To charge that interaction once,
bound u jointly with covering the winner inside that set. Give it unit bonus,
run the same interval recursion, then subtract one. This gives outcome-specific
upper charges for a second global weighted interval recursion with one shared
window budget. Sort times by stream and then time. For each last point either skip
it or end a one-second window there and add the previous optimum up to its open
left endpoint in that stream with one fewer window. Earlier streams remain in
that previous optimum. This bounds the joint loss without counting a covered
alternative twice. [Derivation and limits](../../experiments/early-arrival/omission-plan.md).

[Exact rational verification](../../experiments/early-arrival/certificate.py)
renormalizes the stored binary probabilities in every set, then rounds losses
up and margins down at scale 10¹². For four windows the initial margin is at least
5.185511495282, the loss at most 5.153094890662. Excess stays positive. With five
artificial trains in four clips, each starting .5 s before a selected E winner
with .15 and .15 s gaps, the margin is at most −.012776365702, R≈49.94%.
Each fits within recorded time and is at least 32.56 ms from an existing mark.
A fresh fit and second reader give both signs too. The insertions are a
mathematical counterexample. They have no acoustic evidence. The older panel
gives only a bracket of 8–14 additional trains. For erasing even a positive
residual the corresponding brackets are 12–17 (May) and 24–47 (older).
These calculations do not cover changing listed calls or re-estimating the
matched histories after insertion.

## Waveforms and next test

[The stereo check by @egbred](../current/stereo-caller-label.md) found 31
directionally separated pairs among 36 measurable out of 37 on sw061b. We matched
the overlapping raw samples of all 37 [S07](../../SOURCES.md#s07-wham-clips)
pairs without using their table offsets. B1 precedes A2 in 18 and A3 in 29.
With both passbands, competitor screens, full and first-click delay separation,
no nearby competing mark and over 20 ms clearance, **12** precede A2 (39–458 ms,
median 230) and **17** precede A3 (57–622 ms). The sets overlap. A second delay
estimator agrees in 12/12 at 4 µs and 11/12 at 8 µs. The two microphones share
one tag on one date, 2 March 2015. Under the [direct-path inequality](../../discoveries/paired-starts.md)
and correct source assignment, a later-arriving click cannot have triggered that
earlier B1. No minimum reaction time is needed. Multipath, errors in the marks,
prior signals and common causes remain open.

On S04, clipping at 33 of 53 B starts limits direct validation. The strict
three-peak test verified the early order in only 13 of 39. In the second view
b19, suffix timing of a15 rows 17 and 16 puts B1 about 306 ms before A2.
Only 30 of 9,902 jointly displaced templates do as well, but **1,237** do when
only B moves. The other pair fails. Do not infer a confirmed B1 assignment.

The [whole-train check](../../experiments/early-arrival/train-plan.md) masks
listed b19 clicks and withholds each tested mark when fitting the offset.
Among five eligible unlisted templates, three qualify for review. Row 8 is known
from #1647. Rows 9 and 16 are outside its four two-view cases and its eight
screened b19 finds. They recover 5/5 and conservatively 8/9 marks. The ninth is
sensitive to half-millisecond binning. Neither individual trimmed score is matched
by 9,902 shifts. The maximum across the five shifted templates matches or beats
row 9 on 76 shifts and row 16 on none. Preserving endpoints and permuting intervals
gives rank 1/24 and 1/40,320, respectively. Without endpoint scores the latter
is second. No eligible unlisted template survived the edge rule in the other
overlap. These are descriptive specificity checks on selected records.
The search excluded b19 from both forecast samples. Its candidates change neither
of the two May scores. [#1583](https://github.com/DenisSergeevitch/whales2human/pull/1583)
also challenges stereo separation on the same 37 pairs under frequency weighting.
Our two-band screen checks temporal order and leaves source attribution unresolved.

## Practical use and credit

Thanks to [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2015#pullrequestreview-6477220219)
for the independent recount with Claude Opus 5.5 and a second analyst.
They reproduced the label-only forecasts, the file contributions and the May
bound on the original labels. The review prompted the bootstrap, exact clock
description, omitted controls, history and deletion clarifications, and
[short label replay](../../experiments/early-arrival/primary.py). It did not
validate the sensor variants, candidate-insertion bounds or audio attribution.

For a reviewer with only the public summaries, [the short audit](../../experiments/early-arrival/check_summary.py)
recombines date and file sums. For a dataset curator, keep clip 7, check the
three candidates in clip 2 and monitor false alarms before claiming an early
warning. For a new study, record the detector's actual output time and identify
both sources independently on fresh, synchronized encounters.

The [source and input table](../../experiments/early-arrival/README.md#inputs)
credits the original teams. The Dominica Sperm Whale Project collected the
recordings. We used Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) for dates,
calls and the reference rhythms. Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
and [S1821W](../../SOURCES.md#s1821w-wear-estimates) supply sensor histories and
estimated wear bounds. Sensor coverage does not continuously verify attachment.
The pressure exclusion uses [S2015P](../../SOURCES.md#s2015p-pressure-fault-intervals), the pinned list from [#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927).
Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings) provide May sheets and
sound. Paradise et al. [S07](../../SOURCES.md#s07-wham-clips) supply stereo excerpts
of an old encounter. Source attribution, earlier work and uncertainty travel
with the original recordings.

@astandrik owns this contribution. OpenAI Codex designed, implemented, ran and
wrote the study. OpenResearch checked the attainable region, uncertain categories
and window costs on synthetic inputs. It also checked the bootstrap weights
on synthetic clips. A second implementation checked 110,875
positions and cropped histories at 30,967 ticks. Lean checks abstract rational
identities. The field calculations, animal identities and biological interpretation
are outside those proofs. There has been no human blind review of these candidates
as part of this study.

### Other checks and method sources

* [@Takexito's #737](https://github.com/DenisSergeevitch/whales2human/pull/737)
  already reports an early joining excess and explicitly withdrew the inference
  that short delays alone rule out responses. Here the decisive comparison is
  with the **arrival of the particular later click** and with the mass assigned
  to options lacking that prefix. [#917](pre-entry-cues.md) also studies
  information available before entry.
* [Kang et al. (2026), S2015K](../../SOURCES.md#s2015k-excitation-and-inhibition) allow excitation and
  inhibition in models of animal calls. We allow both in the audit without
  fitting a Hawkes process. The coarse-cell comparison is motivated by
  [conditional jitter](../../SOURCES.md#s1028j-timing-resolution). It is a
  descriptive control, without a claim of within-cell exchangeability.
* [#1972](https://github.com/DenisSergeevitch/whales2human/pull/1972)
  contrasts fixed forecasts and updated histories for a different behavior.
  Here the matched constraint holds the baseline fixed, while a changed B
  assignment on the grid changes the history, score clock and outcome together.
  [#1986](https://github.com/DenisSergeevitch/whales2human/pull/1986)
  flags a current-start leak in a different analysis. The clock check here
  crops every history before its forecast and tests a simultaneous start.
* [#749](https://github.com/DenisSergeevitch/whales2human/pull/749) and
  [#1087](https://github.com/DenisSergeevitch/whales2human/pull/1087)
  precede the May paired-view analysis. These are the same recordings.
  The proposed additions are leads for blind annotation, not corrections
  to the archive. No part of this work identifies an independent recipient.
