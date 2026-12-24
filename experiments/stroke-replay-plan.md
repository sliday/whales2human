# T-426 · Can the stroke detector miss an uninterrupted rhythm?

23 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement audit

Closest are [#426](../theories/current/stroke-pause.md) and
[#427](../theories/failed/second-sensor.md) on these same 14 Dominica
dates. If a late crossing means B lost a stroke after A's coda, it
should disappear when we continue B's earlier pitch oscillation and
coincide with loss of oscillation in both three-axis records even when
their phase changes. A filter transient, a turn or a shifted oscillation
need not do either. #426 already checked vertical acceleration crossings
(6 of 15 on time), #427 a fitted magnetic crossing (7 of 14 on time).
I saw their reports including case numbers, the dominant dive and later
scores before this plan, plus the [acceleration lull](../theories/failed/acceleration-lull.md)
and [slow rhythm](../theories/failed/pitch-delay.md) counterexamples.
Only headers, hashes and tag dates checked here. No new scores yet.

## Which moments

Use [these SHA-256s](stroke-pause.sha256) for S01 dates, S19A
annotations and S06 v2 sensors. Reconstruct the corrected plan cohort
with [stroke_pause.py](stroke_pause.py) at f0a995432, default build,
no span restriction. Primary dates and tags (sw prefix omitted):

- 2014-04-16 106a/b, 04-24 114b, 04-29 119a/b.
- 2015-03-02 061b, 03-19 078a/b/c, 03-26 085a, 03-31 090a/b.
- Separate spent check only, 2015-04-01 091a/b, 04-07 097a,
  04-10 100a/b, 2016-04-12 103a, 04-24 115b, 05-12 133a, 05-13 134a.

114a has no nonwearer cue, 133b no roles. Keep all views, excerpts,
reannotations and partial dates of each tag on its modal S01 date by
codaNUM2018. No other sources enter, no training or reserved dates.
[Repeated wearers and overlap](../SOURCES.md#which-recordings-overlap)
preclude assuming independence across animals. No new paired tags with
verified strokes identified in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
[Open #1632](https://github.com/DenisSergeevitch/whales2human/pull/1632)
describes retrospective movement states, unsuitable as forecasts.

Reproduce [#426](stroke-pause-plan.md) as follows.

1. Potential A is a Focal 0 row, B the local tag wearer. Issue t is TsTo
   plus the first nClicks minus one intervals including zeros, unknown
   above 40 clicks. Compare with t = 0,10,20,… s through the last sample
   without a running annotation or one ending in (t−10,t]. Printed tag
   seconds, zero offset, first sample 0, k = floor(t fs), file rate
   (10 or 12.5 Hz). Treat the last click as a retrospective marker.
   No sound-path correction, drift bound, independent identity, echo,
   masking, hearing or real-time end recognition established.
2. Flag both views of any Focal 1 row matching another tag on its date
   in length and every available gap within 2 ms inclusive. Inspect
   starts in (t−60,t]. Reject unknown ends started in (t−30,t], flagged
   cue or flagged row running or ending in (t−30,t] (unknown by start),
   wearer running or starting since cue onset inclusive. Reject flagged
   starts in (t,t+15] retrospectively. This and follow-up availability
   are cohort screens, never predictor inputs. Count other known ends
   in (t−30,t]. Per tag keep passing cues in end then file order at
   least 10 s apart.
3. Filter pitch forward from file start with scipy.signal.butter order
   2 bandpass 0.10–0.35 Hz, lfilter from zero, nonfinite replaced by 0.
   Require k ≥ 30 fs, finite pitch and pressure for last 30 fs samples
   through k, depth ≥20 m, filtered RMS ≥1 degree and ≥4 upward marks
   (negative to nonnegative, latter sample) in (t−30,t]. Median interval
   P in [3,10] s, population SD/mean ≤.25, last mark c ≥ t−1.5P.
   F = first c + positive integer times P strictly after t. Require finite
   pitch and pressure through floor((F+P/2)fs), inclusive. Y = no upward
   mark after k through that sample. Verify 15/95 vs 825/12890 early and
   4/49 cued later. Keep phase ≥1 visible as already overdue.

## Two challenges fixed before scoring

**Continuation.** Set N = round(P fs) samples (nearest even on ties).
Regress raw pitch over the 2N samples ending at k on 1, i, cos(2πi/N),
sin(2πi/N), i = sample index minus k. Continue that fit through the
deadline, shifting its intercept to meet the observed value at k.
Preserve the actual causal filter state through k. Count how many Y
remain late with an undiminished fitted rhythm, separately by cue and
grid. Record fit quality (1 minus squared residual sum over the linear
trend's squared residual sum, zero for zero denominator). A replay miss
with quality ≥.5 refutes the necessity of a post-issue interruption
for this detector on that history. It cannot identify what happened.
Check synthetic exact sinusoids and a flat future, and overwrite future
samples to verify the continuation. No later pitch used by this rival.

**Strength without a zero crossing.** In each of the two preceding
N-sample blocks ending at k−N and k, and the next N samples after k,
fit that same four-column design separately to every raw tag-frame A
and M axis, using local i = 1…N. Strength is the Euclidean norm of
all six sin/cos coefficients per sensor. A phase shift or fixed axis
reflection alone preserves it. A straight trend contributes zero.
Require all samples finite, in file and strictly before each
[dive.py](dive.py) release flag minus 30 s if known (061b 26830, 078a
35600, 085a 34260, 090b 32485, 106a 30655, 106b 32175, 114b 23390,
119a 33470, 119b 31620, in file seconds). Otherwise mark unavailable.
Require positive earlier strengths and both recent/older ratios in
[.5,2], else classify unstable before issue. In each sensor compare
future strength to the mean of the two previous strengths. Define
loss as ratio <.5 (at least three quarters of squared amplitude lost).
Report both, one, neither and unavailable/unstable among all late cues.
The strong interpretation predicts both losses in a majority of stable
late cues. Reject that reading at ≤ half, inconclusive below five stable
late cues. This is a fixed operational prediction. Motion outside this
frequency, curved posture drift, same-tag interference or a new maneuver
can mask or mimic a pause. A and M share a mounting. No fluke validation.

**Context comparison.** Does a coda favor Y *with* both losses? Use
stable available moments, excluding phase ≥1. Pair each cue in tag
and chronological order to one unused grid moment of the same tag,
≥30 s apart from the cue, same vertical class (10 s depth difference
divided by 10, rising below −.3 m/s, descending above +.3, else level).
Minimize sum of squared differences scaled by 25 m depth, .3 m/s rate,
10° last 10 s mean pitch, 1 s period, .10 CV, 1° filtered RMS,
.2 phase (t−c)/P, 2 other ends, 600 s time, .5 per recent/older ratio
and 1 for the binary continuation miss. Ties earlier. No outcome-based
matching. Also redo requiring same dive (same uninterrupted ≥10 m
pressure run at k), and separately drop pairs with any annotated start
on either side after t through the later of deadline and next N samples.
No claim of silence. Diagnose click interference on fixed pairs by
replacing each A and M sample within .10 s inclusive of any annotated
click (cumulative available gaps from TsTo) by linear interpolation
between nearest unmasked samples **within that block** (constant at
edges, unavailable with fewer than two). Recheck stability and losses.
Also recount strength on the original late cues shifting the three
blocks together by ±1 s (round as for N), stress tests only. Neither
shift supplies a clock bound.

Report raw Y and joint event rates for pairs. For joint discordances
score the forecast of twice the odds at the cue against exchangeability,
log(4/3) if cue only, log(2/3) if grid only, zero for ties. Average
over pairs per date then equally over dates with pairs. Report range
omitting one date, and omit 061b. Require ≥5 discordances over ≥3 dates,
positive mean and positive after any date omission to retain a lead,
otherwise unsupported (too few discordances or dates = inconclusive).
Later check cannot rescue failure. Even all three early dates with
reported cue misses favoring loss give only 1/8 under independent
fair date signs. A population test is out of reach. Count dives and
show each miss by S19A line. Verify decisive counts independently by
direct least squares and filter replay from raw records.
Run python -I experiments/stroke_replay.py DATA. No thresholds to tune.
