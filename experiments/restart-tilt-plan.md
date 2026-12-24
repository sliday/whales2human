# Does the second tag steady when regular clicks resume on the first?

2026-12-24 · @Shalimov04 with OpenAI Codex · exploratory · child of
[T-429](../theories/current/stillness.md)

A lull in turning near **codas** on these deployments also appeared before
the call. Perhaps renewed regular search clicks give a second animal a
reason to steady itself. This predicts less change in apparent tilt on B
over the next four seconds after a break in A's marked train than after
continuous marking. A shared dive phase and a movement cycle already
underway on B could do this too. [#529](https://github.com/DenisSergeevitch/whales2human/pull/529)
looks at matching direction after a change of pace. Here only the size of
tilt change matters, with no compass.

## Observations and clocks

All five dates are spent, including other tags, coda extracts and alternative
annotations. These are the same deployments in the Marques et al. click
release [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and
Jacobs et al. v2 [S06](../SOURCES.md#s06-depth-and-posture). Before freezing
I saw previous research, variable names, counts of candidate gaps on A and
their recorded depths. I have not compared B's tilt after these gaps.
There is one direction of effect to test. No result here confirms it across
the many questions tried on these dates.

Use only these pairs in both directions. Add the last column to local
seconds of the second tag to express times on the first tag's clock
([#429 offsets](pace_transfer.py)). Within a fold omit the entire test date
from fitting.

| Date | Tags | Addition (s) |
| --- | --- | ---: |
| 2014-04-29 | sw14_119a,b | 1870.17 |
| 2015-03-02 | sw15_061b,c | 3833.84 |
| 2015-03-19 | sw15_078a,b | 1224.22 |
| 2015-03-31 | sw15_090a,b | 1449.72 |
| 2015-04-01 | sw15_091a,b | 2011.47 |

Verify [clall.txt](pace_transfer.py) and the ten
[prh10 files](after-tagging/inputs.sha256). As in the former reader,
sort all marks per tag by local time rounded from decimal seconds to the
nearest nanosecond (ties to even), then depth and source row. Ignore click
depth for scoring. S06 sample zero is at zero. For 091a omit decisions
within 80 s inclusive of local 6432 s and subtract 11.23 s beyond this gap
for sensor indexing only ([source](after-tagging/after_tagging.py)).
Use the last sample at or before the decision. On both sensors it must be
at least 60 s from zero and at least 60 s before the earlier of file
duration (samples / 10) and these suspected releases in local seconds
([W02 flags](recipient_pitch.py)) 119a 33470, 119b 31620, 061b 26830,
078a 35600, 090b 32485. For other tags use file duration.

## Decisions

* Use seven consecutive A marks. The first two and last three intervals
  must each be 0.25 to 1.50 s inclusive. Class the third interval as a
  restart for 2 to 30 s inclusive or continuation for 0.25 to 1.50 s.
  Forecast at t = seventh mark + 1 s to allow some travel time. This
  cannot establish arrival or that the gap was silent.
* Per ordered pair in time order take the first qualifying pattern of
  **each** class per floor(t / 10) bin before any other screen. Use both
  tags' marks in (t − 10, t] for all click history features and the copy
  screen. Require at least five B marks. Reject if four or more A minus B
  delays within ±3 s lie in any closed interval 4 ms wide
  ([delay count](pace_transfer.py)). Repeat with three as a stricter
  limit. Deployment labels and divergent mark trains support separate
  sources. Copies, other animals and echoes remain possible.
* Require pressure depth p at t at least 100 m on each tag. Require finite
  p at t and 8 s earlier. For the accelerometer use every integer second
  relative to the decision sample from −16 through 0 on both tags and
  1 through 4 on B. Average the ten samples of A (the three-axis sensor
  channel) ending at each such index. Skip missing, nonfinite or zero
  vectors. Record unavailable follow-up separately.
* L(u) is the natural log of one plus the mean of four successive angles
  in degrees from u − 4 through u. Each angle is the smaller angle between
  adjacent mean vectors. This measures apparent tilt including acceleration.
  The target is B's L(4). Use B's L(−8) for a lead check ending before the
  resumed train. The latter can overlap the gap.
* Match each retained restart in time order to one unused continuation
  on the same ordered pair 12 to 300 s away inclusive. Minimize the sum
  of squared differences divided by squared scales. Use time (180 s),
  each tag's depth (50 m), vertical speed (0.5 m/s, current depth minus
  depth 8 s earlier divided by 8) and L(0) (0.5), plus B's L(−4) (0.5),
  count (5) and seconds since most recent mark (1). Break ties by earlier
  time. Abstain if no match. Matching is an offline comparison. Neither
  prediction uses information about its match.

## What would count

Fit ordinary ridge on all matched decisions of the other four dates with
intercept, population standardization on training rows (use 1 for zero
spread) and penalty 10 on slopes in **summed** squared error. Predict B's
L(4) from the match variables other than time, B's median interval in
the ten-second history and A's median of the final three intervals.
The alternative subtracts exactly 0.10 at restarts only, without clipping.

Average within each date first, then equally across dates. Report baseline
and alternative mean squared errors on restarts and the same subtraction
as a decoy on continuations. Require a positive reduction on restarts and
a larger reduction there than on continuations on **each** date. Also
require a larger mean B tilt deficit (continuation minus restart) for L(4)
than for L(−8), and positive average restart gain and advantage over the
decoy when rebuilding with the stricter delay limit and with B's clock
shifted by −1 and +1 s separately (move its marks and sensor zero).
Report leave-one-date-out means of the date gains and the exact fraction
of date sign flips giving at least the observed mean advantage, a
descriptive symmetry check. Below ten matches on any primary date or if
a sensitivity loses a whole date call the test inconclusive. Otherwise
retire the prediction if any requirement fails. A pass motivates a frozen
test on fresh synchronized encounters with independently localized sound.

## Post hoc wear check, 2026-12-24

The primary results are already known. An audit of the selected windows
found six tag end margins below zero on 091a/b, the worst about −43.4 s,
relative to [S1821W](../SOURCES.md#s1821w-wear-estimates). These are
sensor checks, potentially two per decision. Preserve all original
results. Record the count per tag, unique decisions and affected pairs.
This check can weaken confidence in the primary sample. It cannot rescue
the retired forecast.

Before rematching, rerun the primary sample at the nominal offsets with
the original four-delay screen. After the original sensor screens require
the full interval from t − 40 through t + 4 on **both** tags to lie
within the [wear estimates](behaviour-labels/deployments.csv), leaving
30 s at either end as in [#1821](../theories/current/before-answer.md).
The 40 s covers even the longest seven-mark history (38.5 s). Include
equality. Use exact decision time in local seconds, t minus each tag's
offset. On 091a subtract 11.23 s after local 6432 s as in the
[sound comparison](behaviour-labels/sound.py). The existing ±80 s
exclusion keeps the entire interval clear of that break. The table uses
[sensor time](behaviour-labels/README.md). Its SHA-256 after normalizing
CRLF to LF must match the S1821W ledger.

Refit on the resulting matched pairs and report the same primary metrics,
losses by date, and difference in eligible samples. Use the original
unchanged baseline, correction and scoring rules. No other variants are
planned for this diagnostic.
