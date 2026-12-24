# Does more time spent clicking predict less vertical travel on another tag?

**Retire this forecast.** One extra second marked as regular clicking
on A beyond expectation lowered our prediction for B by 10 cm.
The adjustment helped on only one of three Norwegian deployments.
B's own history beat the adjusted forecast on all three. No change
to the earlier [pitch result](../current/search-pitch.md).

T-549 follow-up · @venglov with OpenAI Codex · 23 December 2026 ·
[Plan](../../experiments/search-travel-plan.md) frozen locally at
`f7581b0c53c789a2966f6dd41e32dbfb5b0545ed` before scoring ·
[Reproduce](../../experiments/README.md#search-time-and-vertical-travel)

## A nearly unchanged depth can hide a round trip

On 18 July 2005, tag 199c ended one minute just **3.5 cm** deeper
than it started. Its mean depth that minute was **8.61 m shallower**
than its starting depth. To produce that average the measured depth had to decrease
by at least that much and then increase by at least 8.64 m. That gives **17.26 m**
of vertical travel at minimum. Its absolute mean pitch was only 0.059
in archive units. See [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
R row 3983, paired with 3285.

[Earlier work](../current/search-posture.md) asked about posture.
Opposite tilts can cancel in the minute average. Here we add the
absolute distances from starting depth to mean depth and from mean
depth to the next boundary depth. This lower bound assumes all
three describe the same pressure trace. It misses some turns and
cannot separate pressure noise from movement. A small bound cannot
prove that B stayed level.

In **44 of 155** scored minutes with absolute mean pitch ≤0.10 the
bound reached 10 m. **Eleven** of those 44 would be missed by using
net movement alone (post hoc decomposition). Across all 690 minutes
the mean raised the bound above net movement in 102 cases.
[Minute curvature](bend-minute.md) instead measured signed departure
from a straight line. The [retracing study](https://github.com/DenisSergeevitch/whales2human/pull/1774)
used different dates and counted clicks. This study measures marked
search time and includes steady travel.

## What was predictable?

At the start of B's minute, forecast the bound over the next 60 s.
Both wearers must have five complete prior baseline minutes and
positive regular clicking in the preceding minute. Require both
starts at least 100 m deep. Use A's complete minute ending 30 to
under 90 s earlier (observed 35–88 s). A zero means zero marked
regular time, compatible with other sounds. The immediate alternative
to a shared feeding layer is B's own movement and search history.

Following [#216](regular-time.md) and [#549](../current/search-pitch.md),
fit on the other two deployments, never splitting directions or
overnight extensions. H uses B's depth, prior motion including earlier
bounds, pitch, strokes and activity. C adds the corresponding A
history, its movement and buzzes through the cue minute, and the depth
gap. Estimate A's expected regular seconds from these same inputs on
training groups. F subtracts one tenth of the excess seconds in metres
from raw C. Floor forecasts at zero. The [plan](../../experiments/search-travel-plan.md)
specifies every feature and the ridge penalty of 20.

Mean squared errors in m². Savings are C minus F. Each group has
equal weight. Counts of helped, equal and hurt compare F against C.

| Group | Scored | Excess + / 0 / − | Repeat last | B alone H | Both C | Add cue F | Savings | Help / tie / hurt |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 199 | 368 | 228 / 2 / 138 | 682.39 | 564.98 | 636.42 | 633.41 | +3.01 | 194 / 5 / 169 |
| 182 | 141 | 90 / 1 / 50 | 401.49 | 315.99 | 333.87 | 338.96 | −5.09 | 57 / 6 / 78 |
| 186 | 181 | 89 / 0 / 92 | 618.44 | 644.34 | 664.78 | 664.92 | −0.14 | 90 / 1 / 90 |
| Overall | 690 | 407 / 3 / 280 | 567.44 | **508.43** | 545.02 | 545.76 | **−0.74** | 341 / 12 / 337 |

All groups passed the support floor of 50 cases and ten excesses
of each sign. Error rose **0.136%** against the required 1% reduction.
At 199b→c rows 3768→4466, A logged 49.6 s versus 30.34 s expected.
B travelled at least 103.63 m. The adjustment moved the forecast
from 35.03 to 33.11 m. This is also a miss in #549. At 186b→a
24785→24030, zero regular time helped, moving 25.32 to 29.40 m
against 84.61 m. Individual gains have different magnitudes.

## Challenges

* Savings in m² by direction were +5.95, −3.55 and +5.96 on
  199 (a→b, b→c, c→a), −4.73 and −5.45 on 182, +2.77 and −3.02
  on 186 (a→b first). Dropping one group's scores gave −2.62 to
  +1.43 m². Three groups with overlapping windows give little
  precision. The 690 minutes are dependent.
* With B's prior travel bound **not already decreasing**, 355
  forecasts saved 2.81 m² on average (+7.28, −0.30, +1.46).
  The earlier interval may already include a response. These
  summaries cannot date turn onset.
* Rotating excess within direction and UTC hour equalled or beat
  the observed gain 933 times in 1,999 draws (corrected tail .467,
  central 95% −4.84 to +3.22 m², 688 movable). Shifts preserve
  local order apart from wraparound, but may bridge dives.
* Reversing the correction yielded MSE 546.31. Shifting A by
  −20 or +20 s changed the sign to savings of +0.67 and +0.45
  (693 or 692 cases, 461 or 524 original pairs retained). A 60
  to <120 s buffer gave −0.06 on 691 with 319 retained. Reversing
  the trio gave −0.73 on 713 with 322 retained. Training stayed
  fixed. Hiding later measurements changed no primary inputs.
* Codex independently rebuilt pairs from all time differences,
  added twice the mean's distance outside the endpoint interval
  to absolute net change and fitted augmented least squares.
  All pairs and forecasts agreed within 5 × 10⁻¹². Same data,
  same analyst, no independent replication. No forecast changed.

## Records and exclusions

Reconstructed from **Saana Isojunno, the 2005 and 3S crews and
coauthors**, [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
17 February 2020, CC BY 4.0. They collected, annotated and
processed the minute summaries. Following [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al.](../../SOURCES.md#s101t-paired-tag-times) as documented
in #216, retain distinct wearers independently of their timing.
All records are reused, including other measurements of the same
deployments. The following intervals are first to exclusive end
in UTC on the S148M clock. Each ends the following day.

| Start date | Tag | Start | End | Rows |
| --- | --- | --- | --- | ---: |
| 2005-07-18 | 199a | 11:35:47.2 | 13:14:47.2 | 1,539 |
| 2005-07-18 | 199b | 13:13:15.2 | 02:32:15.2 | 799 |
| 2005-07-18 | 199c | 15:27:12.2 | 04:19:12.2 | 772 |
| 2017-07-01 | 182a | 17:36:35 | 13:44:35 | 1,208 |
| 2017-07-01 | 182b | 17:36:16.2 | 05:59:16.2 | 743 |
| 2017-07-05 | 186a | 19:00:51.2 | 11:44:51.2 | 1,004 |
| 2017-07-05 | 186b | 23:40:58.2 | 13:30:58.2 | 830 |

Sequential exclusions, one possible A per B. Of 691 forecasts, 57
of 57 shorter and 633 of 634 longer (≥30 s) had follow-up. At
2424→3899, 199b's record ended before the next depth sample.

| Group | B rows | B baseline or depth | B history | B shallow or inactive | A coverage | A shallow or inactive | No follow-up | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 3,110 | 0 | 498 | 1,441 | 191 | 611 | 1 | 368 |
| 182 | 1,951 | 1,233 | 10 | 428 | 2 | 137 | 0 | 141 |
| 186 | 1,834 | 752 | 12 | 378 | 372 | 139 | 0 | 181 |

We assumed no delay beyond bin closure. Start_UTC removes the
common 2005 offset in relative times. Clock drift, filter delay
and sound travel time remain unbounded here. [The range audit](norway-pair-separation.md)
warns the 2017 whales may have been kilometres apart. There is
no independent check of attachment throughout, competing callers,
echoes, direct arrivals, masking or hearing. Baseline selection
cannot remove all shared prey or exposure effects.

**Next test.** On new close pairs with synchronized sound and
continuous pressure, verify the received clicks and compare true
vertical travel against this bound and earlier motion. Do that
before drawing conclusions about listening from the posture proxy.
