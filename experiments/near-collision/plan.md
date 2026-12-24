# Plan · Does a hunting sperm whale dodge when its click and a neighbour's nearly collide?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 24 December 2026 · committed before any score at the true clock

## Question

A hunting sperm whale clicks about twice a second and listens for echoes. A neighbour's click that arrives at the same moment could drown them out. Bats have an answer to this: a free-tailed bat that hears another's pulse holds its own back for more than 60 ms ([Jarvis et al. 2010](https://doi.org/10.1016/j.anbehav.2010.01.004)), roughly 80 ms by a [later paper](https://doi.org/10.3389/fphys.2013.00140) of the group. **Does a sperm whale put its next click later, or sooner, when its last click and an arriving one nearly met, and only then?**

| Explanation | Listener's next gap after a near-collision |
| --- | --- |
| It dodges | Changes by some tens of ms, the same way each time |
| It minds its own hunt | As after any other click |
| The list is faulty: the neighbour's clicks are written down as its own, or its own at a wrong moment | Looks changed, but the change goes away when the listed time of that click is not used |

## Why this is still open

[T-429](../../theories/failed/next-click.md) used the same tags. [T-1171](../../theories/current/side-by-side.md) and its repeat in Norway ([#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624), open) used arrays, [T-1255](../../theories/failed/neighbour-clicks.md) sea-floor recorders. They exclude a steady push of about 3 to 4 ms. T-429, T-1171 and #1624 fit **one smooth wave** around the neighbour's rhythm. A near-collision is only about 5% of the clicks, so a dodge at those clicks alone is thinned out in the wave. In a trial with 72 wrong clocks, T-429's score found a planted dodge of 30 ms in 0 of 5 data sets and the score below in 5 of 5. T-1255 used steps of 50 ms, blurred by errors of distance. [T-451](../../theories/current/click-avoidance.md) asked about collisions in codas, not in hunting. [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) (open, not scored) asks about the smooth push elsewhere. We use none of its data.

**What separates the explanations here:** a narrow score, which can see a dodge that the wave cannot, and a second outcome that does not use the listed time of the click that collided.

## Data, and what was already seen

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), `clall.txt`, 417,146,705 bytes, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. No licence stated, so link only. Each whale's clicks come from its own tag. **No program has to part two trains**, which is the great danger with one recorder.

The eight dates, 11 pairs and clocks are T-429's "measured clocks only". **All eight dates are reused and T-429's scores on them are known** (no smooth effect; a weak lean in where clicks stand). So this is a new question to old recordings, not an independent sample. No narrow score was computed at a true clock. We looked at counts, at shared clicks and at scores with wrong clocks.

| Date | Directions | Scored clicks x partners | Minutes | Within 15 ms of an arrival, at a wrong clock |
| --- | ---: | ---: | ---: | ---: |
| 29 April 2014, Dominica | 2 | 24,964 | 277 | 1,547 |
| 2 March 2015, Dominica | 2 | 26,670 | 324 | 1,485 |
| 19 March 2015, Dominica | 8 | 57,940 | 712 | 3,373 |
| 31 March 2015, Dominica | 2 | 33,203 | 424 | 1,700 |
| 1 April 2015, Dominica | 2 | 26,447 | 360 | 1,459 |
| 20 May 2018, Dominica | 2 | 37,949 | 471 | 2,203 |
| 29 August 2019, Norway | 2 | 58,291 | 1,098 | 2,778 |
| 3 August 2021, Azores | 2 | 18,387 | 275 | 991 |

These counts are at an assumed delay of 0.5 s with the clock 200 s wrong. So about one scored click in 16 to 21 (5 to 6%) lies within 15 ms of some arrival. Of all gaps in the lists, pauses and uneven clicking included, it is 2.7%. (Corrected before the score, first given as one in 20 to 25.) The Norway pair was in a sonar experiment.

**10 September 2003** (sw03_253a, b, c, Mediterranean) was never scored click by click. Its clocks rest on single runs of 9 to 15 shared clicks, and chance alone gives up to 59. It is reported apart (`--extra`) and never enters the verdict.

## Method

Everything is in [`score.py`](score.py). Reading, clocks and filters come from T-429's [`next_click.py`](../next_click.py), unchanged.

1. **Clocks.** Seconds added to the second tag's time: 119a/b 1870.17; 061b/c 3833.84; 078a/b 1224.22; 078a/c 2466.84 and 078b/c 1242.62, both only up to 16,346.25 s of 078c; 078c/d 586.55 only after that; 090a/b 1449.72; 091a/b 2011.47; 140a/b 2093.46; 241a/b 4230.11; 215a/b 13570.05.
2. **Usual clicks.** Drop any click with a gap of 0.2 s or less on either side.
3. **Doubtful clicks.** A run of five clicks whose four gaps the partner's list repeats to 2 ms within 2.5 s. On both tags, everything less than 30 s from one is left out, for listener and partner, at true and wrong clocks alike. This removes 0.1 to 6.7% of a tag's clicks and 13% in Norway. It also removes the times when the whales were probably closest.
4. **Listener.** A click counts if the median of the three gaps before it is 0.25 to 1.5 s, each lies within 30% of that median, and the next gap is below 1.5 times it.
5. **Outcomes**, all cut at ±50 ms.
   - **Step**: the next gap minus the last gap.
   - **Skip**: the two gaps around the click together, minus the two gaps before them. The time of the click itself is not used.
   - **Before**: the last gap minus the one before it. The mirror in time.
6. **Score.** Within each minute of the listener's clock the outcome is centred on its mean. Every click is set against every partner click whose arrival lies from 1 s after to 3 s before it, in bins of 20 ms that start every 10 ms. In each minute and bin the centred outcomes are added and squared, less their own squares. All bins and minutes are summed and divided by the root of the sum over minutes of the squared own squares. Any fixed delay counts, so the unknown distance does not matter while it stays steady for a minute.
7. **Chance.** The same with the partner's clock wrong by ±120 to ±1,190 s in steps of 10 s, 216 clocks. Each direction is put in standard deviations of its own wrong clocks, then averaged within a date, then over dates. p = (1 + wrong clocks at least as high) / 217. **The unit is the date.**

## Decision, fixed now

- **YES, a dodge**: step p ≤ .025, step p ≤ .05 without any one date, and skip p ≤ .05.
- **NO dodge of 30 ms**: not YES, and at most 5 of 100 made-up data sets with a planted dodge of 30 ms give a step score as low as the real one (`--limit`). The same run names the smallest of 15, 20, 30 and 50 ms that is excluded.
- **UNDECIDED**: anything else. If step passes and skip fails, a faulty list is as good a reading as a dodge, and we say so.

Reported in every case: each date alone and left out, all three outcomes, and p against clocks wrong by only 10 to 110 s, where stage of dive and pace still match.

## Can it succeed, and can it be fooled?

[Full output](develop.txt). Real trains at a random wrong clock, a delay drifting between 0.2 and 1.5 s, 40 data sets a row unless given. "Later" means that the next gap grows when an arrival lies within 15 ms of the click.

| Planted | YES |
| --- | ---: |
| **Nothing** | **1 of 120** |
| Nothing, clocks wrong by 10 to 110 s, so pace and dive still match | 0 of 42 |
| 15 ms later | 9 |
| 20 ms later | 19 |
| **30 ms later, about 6% of a gap** | **39** |
| 50 ms later | 40 |
| 80 ms later within 40 ms, as in bats | 20 of 20 |
| 50 ms later in half of the near-collisions | 8 |
| 30 ms later, within 8 ms only | 7 |
| 30 or 50 ms *away* from the arrival: later if it came just before, sooner if just after | 0 and 2 |
| **Fault**: 30% or all near-collided clicks listed at the arrival's time | 0 and 0 |
| **Fault**: half of the near-collided clicks missing | 0 |
| **Fault**: 2% or 10% of all arrivals listed as the listener's own | 0 and 3 |

With 10% of arrivals listed, step alone passes in 40 of 40 and skip stops 37 of them. That is why skip is in the rule.

## What it cannot show

- **A dodge away from the arrival on either side.** The two directions cancel while the distance changes. The test is for a dodge that always goes the same way.
- A dodge in half of the cases or fewer, or below about 20 ms.
- **Before or after.** Both rhythms are steady, so clicks before a near-collision often nearly collide too. A planted dodge of 50 ms also moves "before". A YES would mean coordination at the click, not proven hearing.
- **How far apart the whales were.** T-429 did not know it either. If they were often out of earshot, a dodge is thinned out, and the limits are for whales that hear the neighbour all the time.
- The closest minutes, which step 3 removes. Anything about codas.
