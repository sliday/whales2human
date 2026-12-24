# T-1799 · Twelve of thirteen hunts ended before the eight-minute pause was known

**One ending was still ahead. Neither tag ended its click series at depth in
that case.** On the same nine dates as [T-1328](../current/silence-or-schedule.md),
we found **zero** endings still ahead with both last clicks at least 100 m
deep. Keeping both starts and giving A the length and final depth of another
of its hunts gave **1.54**. Our prediction of more deep endings failed.

A hunt here means a run of listed search clicks. We cannot tell when feeding
ended. A whale could notice a much shorter interruption. This audit asks
what the **full eight-minute rule** could have warned of by the original deadline.

@ormeilu with Codex · [#1799](https://github.com/DenisSergeevitch/whales2human/pull/1799)
· [first plan](https://github.com/ormeilu/whales2human/commit/2488bf5f9292b24b5549f6ebd563a8aeaa94902a)
· [conventions added before scoring](../../experiments/known-stop/plan.md)
· [all cases, dates and checks](../../experiments/known-stop/output.txt)
· [replay](../../experiments/README.md#known-stop).

## How much warning was left?

[T-1229](../current/companion-stop.md) defined a stop with eight minutes
without usual clicks. It explicitly called this retrospective. T-1328 counted
B's last click in the ten minutes from A's last click. We keep those ten
minutes. The filter for usual clicks can look 0.2 s ahead. Allowing that
delay leaves 119.8 s. With exactly eight minutes the counts are identical.
[#1274](https://github.com/DenisSergeevitch/whales2human/pull/1274) waited
three minutes and allowed ten more. [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635)
asked about a rise after a short interruption.

| Time of B's end relative to A's last click | Observed | Expected from B's own hunts |
| --- | ---: | ---: |
| Ten minutes before | 3 | 2.453 |
| From A's last click through 480.2 s | 12 | 7.975 |
| After 480.2 s and before 600 s | 1 | 0.845 |
| Both parts after the last click | 13 | 8.820 |

At each age when one of B's hunts ends, T-1328 gives each hunt still going
an equal share of that end. Splitting those shares by time reproduces its
comparison. Almost all the excess (4.02 of 4.18) had already occurred
when the gap became identifiable. Neither this calculation nor the next
estimates a probability available in real time.

The [click table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
gave 782,496 usual marks, 221 runs, 186 whole hunts and 145 after the original
clock, exposure and duplicate screens. B started 3 to under 15 minutes after
A in 24 links involving 23 B hunts. One Gulf hunt has two companions. The
band was chosen after seeing earlier outcomes. All dates are reused. The
[March 31 and April 1 records](../current/two-tags-one-lag.md#the-dominica-departures-with-this-error)
may even share an encounter. Neither contributes a nonzero deep contrast.

## Was B already climbing?

* **Dominica.** Continuous [S06 pressure](../../SOURCES.md#s06-depth-and-posture)
  passed the coverage and release screens for both tags on eight links, six
  of them among the 13 endings. On **two of those six** B was already rising
  by over 30 m per minute at A's last click (061c run 3 to 061b run 4,
  090b run 3 to 090a run 4). By decision time all six were rising and
  A had reached the top 10 m in all six. This cannot separate a response to
  earlier quiet from a shared return to the surface. The other seven of the
  13 lack this paired pressure check.
* **Norway, 29 August 2019.** The one late case is 241b run 6 to 241a run 6.
  Both last marks were shallower than 100 m. B's start lies within a minute
  of shared clicks. After scoring, we checked the last two minute starts
  at or before each instant in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
  B rose over 30 m between those samples both at A's last click and at
  the decision. A was already shallower than 200 m at the last minute start
  before its stop. These coarse samples cannot time the turn precisely.

## Could ordinary schedules do as well?

For each of the 24 links leave B's entire trajectory in place. At A's
original start substitute every other retained duration on A's tag, carrying
its endpoint depth along. Average deep late hits within each link, then sum.
This keeps the actual start lag and all of B's motion and activity. It breaks
the alignment of individual endings. It does not preserve A's trajectory,
patch quality or drift through the day. A substitute can overlap another hunt.

| Comparison | Links | Late vs own hunts | Deep late vs other A durations |
| --- | ---: | ---: | ---: |
| Original band | 24 | 1 vs 0.845 | 0 vs 1.536 |
| Both edges screened, including Gulf | 16 | 0 vs 0.089 | 0 vs 1.567 |
| Started 0 to under 3 minutes later | 16 | 2 vs 2.333 | 2 vs 2.238 |

The stricter screen drops five Norwegian links and three Gulf links. Gulf
254b run 1 has a doubtful **end**, which also leaves that tag too few
hunts to serve as B. The [clock fit](gulf-tag-depth-clock.md) is uncertain.
Moving A's stop 60 s later in the Gulf moves one early case to before.
Neither direction there, or ±3 s elsewhere, changes a late classification.
These shifts test sensitivity only. We have no calibrated arrival bounds.

Only three dates supplied a nonzero deep difference, all negative. Even
three favorable signs would give just 1/8 under independent fair signs.
Leaving any one date out gives 0 vs 0.536–1.536. Without Norway the late
count at any depth is 0 vs 0.085. Power to distinguish small effects is poor.

**Additional check after scoring.** Only seven links had a B end still
ahead at the decision. We required this on each substitute clock too,
dropping one Gulf link with no such substitute. For the same six links on
both sides we found 0 deep late ends vs 0.50. This uses future knowledge
of B's end and only describes the surviving cases.

## What remains open

A later mark brackets a gap. It gives no guarantee of uninterrupted sound
recording, tag attachment, detection completeness or who clicked.
[Shared runs](../current/click-maker.md) can belong to a third whale.
Pressure records movement even during acoustic gaps, but cannot resolve
source, masking, echoes or whether A was heard. Thus **zero cases** support
a verified listener forecast here. This leaves T-1328's original verdict
open. A shared prey patch could account for early departures.

On new encounters, verify both boundaries and recording coverage with
synchronized audio, pressure and prey observations. Choose a pause and
deadline in advance. Compare B's risk given its prior motion, search pace,
prey and both dive starts with and without the pause, especially where A
stays down after stopping.

Codex wrote and ran both programs. The second uses the separate T-1328
reconstruction, reverse duration ranks and exact fractions. A first wrapper
read that program's final, start-screened subset (19 links, 0 late). Restoring
the original denominator gave agreement by date on all 24 links and both
comparisons. This checks arithmetic on the same recordings.
