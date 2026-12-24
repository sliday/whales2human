# Which direction wins when pitch and vertical travel disagree?

2026-12-23 · @sotnik000 with OpenAI Codex · exploratory
· [T01](../../theories/current/dive-intention.md)

[#777](../../theories/failed/sweep-lag.md) counted changes in agreement
**after** click four on overlapping Dominica dates. [Gap order](../../theories/failed/depth-order.md)
tested deeper travel after acceleration. Here disagreement must already
exist **before** the first mark. If a quickening opening predicts a turn
toward the nose, it should predict shallower travel for nose-up and deeper
travel for nose-down. A generic dive cue has the same sign for both.
Test this interaction against a model that already has the generic cue.
Pitch and pressure may simply be out of phase during ordinary swimming.

## Scope fixed before scores

Reuse the [S01](../../SOURCES.md#s01-dominica-dialogues) and
[S06 v2](../../SOURCES.md#s06-depth-and-posture) observations from
[#1741](../../theories/current/count-repeat-transfer.md). Earlier studies,
including [#728](../../theories/failed/depthcurve.md), and our own count
analyses are known. No score for this rule has been seen. No reserved data.
Use the seven primary tags, dates and conservative stop bounds in the
[early table](../count-surprise/plan.md#recordings-and-clocks), then test
once on 091a, 097a, 100b, 115b and 134a in the
[later table](../count-surprise/transfer-plan.md#prior-exposure-and-fixed-samples).
Omit 103a (no S01), 133 (uncertain clock) and all sibling views. Group
by date, even across REC. No extra encounters from alternate labels.
Repeated animals possible. Check [early](../inputs.sha256) and
[later hashes](../recipient-pace.sha256). No raw waveform decisions.

* A is any external label (Whale > 1), B the tag wearer. At 0.8 s after
  onset require three marks by then, each of the first two gaps at least
  10 ms. Use only these gaps. Exclude another series marking in the
  same tag from 2 ms before onset through issue inclusive. No assigning
  wearer calls to individuals. Count prior marked **starts** in this REC
  in the 10 s before onset, separately for wearer and outside. These
  annotations cannot establish silence, direct arrival, two verified
  voices, reception or action order. Issue on the recorder clock.
* Use native S06 ticks starting at zero, no correction. Each reading is
  the median in the preceding half second, left inclusive, right
  exclusive. Use depth (positive down) and pitch (positive up) at onset,
  2 and 5 s before it and at issue. Require complete finite history and
  issue before stop. Require pitch at onset and preceding 2 s depth change
  both positive or both negative. Keep weak conflicts to expose noise.
  Predict depth at issue + 5 s minus depth at issue, in metres. Log missing
  future depth separately. Do not select by future marks or movement.
* Print case locators, predictions, misses, exclusions, prior sign and
  whether motion already switched by issue. Recheck decisions with later
  clicks hidden. Verify the principal tally and forecasts independently.

## Test

Let n be +1 for nose down, -1 for up. Set q = (gap1 - gap2)/(gap1 + gap2).
Both ridge fits use n, onset depth, signed depth changes ending there over
2 and 5 s, pitch now and 2 and 5 s earlier, changes in depth and pitch
from onset to issue, both start counts, log summed gap seconds, |q| and q.
Add only n q. Fit a free intercept and penalty 10 on slopes standardized
by training population SD (constant columns zero), equal rows on the
seven earlier dates. Also predict zero and persistence of the previous
five-second displacement ending at onset. No tuning. Compare mean
squared error within date, then average dates equally. Show both orientations,
wins, leave-one-test-date-out gains and a 95% percentile interval resampling
test dates (all ordered samples). Few dates limit resolution.

Require a positive added slope, at least 2% lower later error than the
base, better than both simple forecasts, gains on a majority of dates and
in both orientations, and positive gain after dropping the busiest test date.
Compare to 999 seeded (20261223) independent circular shifts of q within
each test REC in issue order, freezing fits and shifting both uses of q
together. Require gain above the 95th percentile. Retain singletons.
As a lead placebo rebuild eligibility, sensors and fits with motion
10 s earlier but the same acoustic marks. Require smaller relative gain
there. Also report clock offsets of +/-0.5 s, a stronger conflict
(|pitch| >= 5 degrees and |2 s change| >= 0.05 m), and greedy spacing
of at least 6 s within date. No replacement primary. Retire a failed
forecast. With fewer than three test dates, fewer than ten cases per
orientation in test or fewer than half movable, label evidence on the
mechanism inconclusive regardless of point scores.

Replay from root with Python 3.14, NumPy 2.5.5 and SciPy 1.18.1:
`python3 -I experiments/tilt-or-travel/score.py S01.csv S06_FOLDER`.
No model of how a whale should respond, only a test on recorded signals.
