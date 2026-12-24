# Which caller check could rule out a better depth forecast?

[T-1573](https://github.com/DenisSergeevitch/whales2human/pull/1573)
· @GusevV1987 · 22 December 2026 · exploratory, one reused encounter
· [First plan](../../experiments/listener-choice/plan.md)
· [Checks](../../experiments/listener-choice/checks.md)
· [Replay](../../experiments/README.md#t-1573-listener-choice)

**I expected that changing just the names could never save 2 m per
forecast. That expectation failed.** The original adjustment made
the mean error worse, 19.98 → 20.56 m. Choosing the caller after
seeing both outcomes can reach the target with four changes,
20.63 → 18.13 m. We cannot establish that those names were wrong.
[T-1372’s rejection of this adjustment as evidence of avoidance](sonar-clearance.md)
stands.

**One click could rule out the gain on these 26 cases.** Under
the planned timing assumptions, all 53 lists reaching the target
require B to have made the twelfth click of stretch 33. If it was A,
even the best choices elsewhere give 20.01 → 18.66 m, saving just
1.34 m. We found this after scoring. The check would need to verify
both the caller and the pulse match. A bad match on 33 or 35 could
undo the conclusion. With no timing restrictions we would need to
verify the source of four clicks. We have no such identifications.

*Added 2026-12-24 ([#2481](https://github.com/DenisSergeevitch/whales2human/pull/2481)):* Both whales, 241a/b, were in a sonar experiment ([S164F](../../SOURCES.md#s164f-double-deployments)). Of the same 26 cases [T-1372](sonar-clearance.md) counts 21 in minutes without sonar ([sonar audit](../../experiments/sonar-audit/README.md)).

## Why the two errors change together

A and B are sw19_241a and b on 29–30 August 2019 in Norway. Keep
the entire deployment together. No training, new dates or independent
replication. Use [Marques and the tag teams’ click lists, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [Wensveen and colleagues’ minute records, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
Assume attachment during the retained intervals. The recorded depths
permit this comparison but cannot establish continuous attachment.

[T-1338’s matching](../current/click-maker.md) yields 2,050 pairs of
marks in 50 stretches. As in T-1372, credit the whale whose list
keeps its pace at the opening while the other’s breaks. Abstain on
20 openings. Four of the remaining 30 lack a late enough reading.
Reversing the names loses the same four for lack of recent history.
No collisions across stretches or further follow-up losses.

**22 December, after scoring.** The plan linked the matcher and
said “log”. These details matter for a recount. [Combining all five
links per match](../../experiments/listener-choice/checks.md#recount-the-openings)
and looking back through earlier stretches gives the 50 above.
Checking just the most recent stretch gives 51 with 2,044 pairs.
On the original 50, using base 10 instead of the natural logarithm
would name 35 openings instead of 30. We kept the original rules.

For each potential listener take its first minute reading at least
10 s after both twelfth marks on the [printed alignment](../current/pressure-time.md).
All 52 issues reproduce with later clicks and readings removed.
Predict depth 60 s later by continuing the last minute’s vertical
speed. Compare adding 10 m away from the other whale’s latest depth,
25 or 35 s old. Floor both predictions at zero. We use the printed
times for this replay. A real-time forecast would need a way to get
the other tag’s reading in time.

Changing the caller changes the recipient, time, baseline and
outcome. It reverses the adjustment in 24 of 26 cases. On stretch 33
with A calling, forecast B at 39.84 s after the mark on B. Its
absolute errors are 55.58 → 65.58 m. With B calling, forecast A at
14.47 s after the mark on A. Its errors are 24.22 → 14.22 m.
Switching adds 20 m to total savings by counting a different forecast.

## How much could names buy?

Mean absolute errors and savings in metres, equally weighted over 26
stretches. Positive means the adjustment helped. Compare across a row.
Each gives both errors for one list, including when different lists tie.

| Caller choices | Full speed | Add 10 m | Saved |
| --- | ---: | ---: | ---: |
| Opening vote | 19.98 | 20.56 | −0.58 |
| Reverse every vote | 33.60 | 35.65 | −2.04 |
| Worst, freely chosen | 30.40 | 37.47 | −7.07 |
| Best, freely chosen | 24.77 | 20.33 | +4.44 |
| Worst with one clock | 30.26 | 35.04 | −4.78 |
| Best with one clock | 19.78 | 16.42 | +3.36 |
| Keep A on 33, best with one clock | 20.01 | 18.66 | +1.34 |

The target is 52 m total. The opening list lost 15.05 m. Each
adjustment can change absolute error by at most 10 m, so one name
can move the total by at most 20 m. Three changes cannot close the
gap even freely (20.49 → 18.76 m, +1.73). Switching 19, 26, 33 and
35 from A to B is one four-change solution.

Assume a wearer emitted each twelfth click, its tag marked the
direct pulse and the other mark belongs to that click. Give the
two clocks any relative starting offset. With **1 ms error per mark
and drift up to 50 parts per million**, 2,372 lists pass the timing
check. Of these, 53 reach 2 m. Counting possible lists gives no
probabilities. Some allowed lists may require impossible paths.

Keeping A on 33 forces A on 23, 32 and 35 under that clock.
Together these choices cost 60 m against the best free list.
[Two further conflicts](../../experiments/listener-choice/checks.md#why-one-click-matters)
give the 1.34 m cap. With **20 ms and 100 ppm** four lists reach
the target while keeping A on 33, best 20.88 → 18.76 m (+2.11).

## Which clicks would be worth checking?

Suppose an independent check identifies **A** as the source of
each listed twelfth click. These are the fewest such confirmations
of original names that could put the best gain below 2 m. Each row
gives one sufficient set. All other names are chosen in hindsight.

| Timing assumptions | Verify A on stretches | Full speed → adjusted at best gain (m) | Saved (m) |
| --- | --- | ---: | ---: |
| 1 ms, 50 ppm | 33 | 20.01 → 18.66 | +1.34 |
| 20 ms, 100 ppm | 19, 33 | 20.91 → 19.56 | +1.34 |
| 20 ms, 100 ppm, any one timing failure | 19, 26, 33 | 23.26 → 21.90 | +1.37 |
| No clock restriction | 19, 26, 33, 35 | 24.13 → 22.76 | +1.37 |

The [failure check](../../experiments/listener-choice/checks.md#one-bad-match)
keeps the forecast at the affected stretch. Dropping it or allowing
a third caller would change the question. The table says which
measurements could disprove the rescue. It gives no reason to
expect A to be confirmed.

After scoring we also [checked the movement these lists require](../../experiments/listener-choice/checks.md#two-receivers-in-motion).
With direct arrivals at both tags and sound speeds of 1,400–1,600 m/s,
all 53 require one tag to average over 4.37 m/s for about a minute
between stretches 30 and 31. No such speed was measured, and one
timing failure on 26, 30, 31 or 35 weakens or removes that bound.

## Is there a case for a response?

The largest possible gain was greater at the actual forecast times
than in the [earlier comparisons](../../experiments/listener-choice/checks.md#would-earlier-movement-do-as-well).
One encounter cannot tell us how much that contrast varies between
encounters. The opening vote lost to full speed. It helped 10 times,
tied four and hurt 12. The proposed listener was already moving away
in 20 cases.

In 11 of 52 possible forecasts the entire speed minute followed
the twelfth mark. The count ranges from eight to 11 when we shift
both click origins by one second either way. A prompt response could
be inside that baseline. A small real response could also lose
with a fixed 10 m step.

Shared dive phase, prey and sonar remain rivals. [An outside whale](https://github.com/DenisSergeevitch/whales2human/pull/1370)
could fool both labels, and the nearer tag might simply keep a
cleaner list. A recorder registering a click establishes neither
hearing nor a response.

Check stretch 33 against independently known wearer and foreign
clicks, blind to movement, or measure the clock independently.
Even a verified B there would leave the other changes open. Testing
a new forecast still needs new encounters, identified callers and a
later outcome clear of movement already in progress.
