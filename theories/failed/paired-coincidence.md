# Does a slower opening predict acceleration changes timed with turning?

[T-2043](https://github.com/DenisSergeevitch/whales2human/pull/2043) · @loglapa with Codex for design, scoring and independent checks
· [Frozen plan](../../experiments/paired-coincidence-plan.md) · [Replay](../../experiments/README.md#paired-coincidence)

**Retire the prediction.** On each date, predicting greater overlap
between two motion signals after a slower opening made the forecast
worse. Even a smaller increase would have lost on these cases.

[#2033](https://github.com/DenisSergeevitch/whales2human/pull/2033)
found a small, timing-sensitive gain predicting how evenly acceleration
changes spread across five seconds. Here we ask whether the busiest
seconds also carry the most change in magnetic direction, a proxy for
turning. The two sensors share a mount. Rotation alone can change
both readings, so agreement would not establish propulsion or intent.

## Five seconds on the other tag

For each signal, give each second its share of total movement in the
window. Add the smaller share in each second to measure overlap. Subtract
the mean overlap across all five cyclic alignments, including the actual
one. Two perfectly uniform signals yield zero excess. A single burst
in the same second on both yields 0.8.

One second after B's last marked click, forecast B's next excess overlap
using three quarters of its preceding value plus one quarter of A's
through A's last mark. Add .02 if the second gap exceeds the first
in A's five-click call. All errors are absolute differences in overlap
units. The 44 ties are forecasts left unchanged by design.

| Dominica 2015 | Used / linked five-click | Slow | Better / tied / worse | History | With cue | B alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 4 / 6 | 3 | 1 / 1 / 2 | .08214 | .08714 | .08540 |
| Mar 31 · 090a/b | 50 / 72 | 21 | 8 / 29 / 13 | .07998 | .08177 | .09029 |
| Apr 1 · 091a/b | 27 / 45 | 13 | 5 / 14 / 8 | .06682 | .06954 | .07927 |
| Equal dates | 81 / 123 | 37 | 14 / 44 / 23 | .07631 | .07948 | .08499 |

On S19A lines 1350 → 1478, B's excess was .181 before the first
mark, .107 at issue and −.061 afterwards. Adding .02 raised error
from .168 to .188. On 1474 → 1333 B rose from .035 at issue to .133.
The cue cut error from .096 to .076. The replay shows every miss.

## Could a smaller increase work?

A [post hoc check](../../experiments/paired_coincidence_slope.py)
counts slow cases with outcomes above versus below the history forecast.
The counts were 1 vs 2, 9 vs 12 and 5 vs 8. No exact ties. For any
positive increment up to .02, the cap never binds. Each below-baseline
case costs exactly the increment and each above-baseline case saves
at most that much. More cases cost than could save on **each date**.
This rules out shrinking the increment as a rescue on this sample.
It does not test a different baseline or predict a decrease.

## Attempts to disprove the forecast

* Moving labels one call forward within B cost .07898. Always adding
  cost .08111. The cue lost to rotation. One window earlier, error
  rose from .07162 to .07250. That earlier outcome includes issue.
  Separate strictly pre-call values averaged .08767.
* Shifting the magnetic profile one second cyclically in every window
  also increased error (.05455 to .05735), with 22 individual gain
  signs reversed. Shifting both sensor endpoints by −0.5 or +0.5 s
  gave gains of −.00163 and −.00256 with 11 and 12 reversals.
  Tightening residuals to .1 s left scores unchanged. No check changed
  membership. Hiding later sensor samples preserved predictions.
* Omitting dates in table order gave −.00225, −.00386 and −.00339.
  All eight date sign flips reached or exceeded the observed −.00317.
  The four-case day has a third of the weight and whales may recur.
* Fifty cases fell in ten depth excursions, 27 slow in eight excursions.
  Error rose from .08023 to .08172 on those 50. Dropping the largest
  run (091a tick 150373, 11 calls) gave −.00268. Pressure affects run
  labels only. [Sensor faults](https://github.com/DenisSergeevitch/whales2human/pull/2032)
  can fragment dives and the two tags can share an excursion.

## What was verified

The [repository search](../../experiments/paired-coincidence-archive.md)
found no qualifying new pair. We reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 stay grouped by date. No fitting or holdout.
Prior acceleration evenness and posture outcomes were known.
The [first commit](https://github.com/loglapa/whales2human/commit/e80b371adc4a8a03146b7a971278bc93cdea900d)
preceded joint scoring. No forecast changed.

Of 245 time-compatible links, 107 failed roles, four had competing
wearer matches and 11 had other click counts. All 123 histories qualified.
Spacing removed 14 slow and 28 other calls. No follow-up was missing.
Two dates had at least five of each class, meeting the coverage rule.
A separate CSV reconstruction used half the absolute differences
between share vectors to compute overlap loss. It matched all 81 line
pairs, flags, both current values, outcomes, four unrotated errors and
shifted magnetic outcomes to within 1e−15. This verifies arithmetic only.

Wearer credit on A and a matching nonfocal mark on B are retrospective
proxies. Continuous paired audio was unavailable here. Attachment,
caller identity, direct paths, masking, echoes and onset order remain
unresolved. Missing labels cannot establish silence. Revisiting the
mechanism needs independent pairs with verified arrivals and synchronized
audio, depth and motion across dives, plus an independent measure of
rotation to separate tag movement from swimming.
