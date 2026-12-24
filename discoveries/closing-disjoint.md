# In 71 Pacific pairs the slowdown side has 6 to 10 more endings

W01 · [#2656](https://github.com/DenisSergeevitch/whales2human/pull/2656)
· @d0kukin with OpenAI Codex · 24 December 2026 · exploratory
· [Plan](https://github.com/d0kukin/whales2human/blob/7b3909e95ca073c470cc9834e22b314ea90e1e9e/experiments/pacific-disjoint-plan.md)
· [Replay](../experiments/README.md#pacific-pairs-without-reuse)

**The same comparison call appeared 15 times.** What happens if each
call can appear just once, on either side? The original [W01](closing.md)
list gives at most **71 pairs**. Every set that large has more endings
within two clicks on the side that slowed. Yet **18 of 28 dates must
tie**. Outside two field efforts, one pair carries the entire minimum.

## What counts as a pair?

On the Pacific recordings of Hersh, Gero, Rendell, Cantor, Weilgart and
colleagues ([S02 v2](../SOURCES.md#s02-pacific-codas)), 2,069 of 24,237
rows reach nine clicks. The W01 opening screen keeps 354 on 56 dates.
From click nine, forecast at most two further clicks at the first
gap of at least 100 ms. There are 69 abstentions and 268 hits on
285 forecasts across 47 dates. None of the 37 rows with uncertain dates
qualify. All dates were used before.

A peer has reached that same click on the same date without crossing
100 ms from click nine. Use [W01's three nearest](closing.md#could-a-listener-just-count-clicks)
within 100 ms elapsed and 10 ms opening pace. The 156 forecasts without
a peer drop out. That leaves 123 hits in 129 forecasts against 105.17
from averaging their peers. The 249 candidate pairs use 91 distinct
peers. Of these, 43 appear repeatedly (row 19310 as often as 15 times)
and 29 also make a matched forecast of their own.

Follow [#843 on Dominica](../theories/current/disjoint-peers.md).
Allow each row one use in total. Maximize the number of pairs, then
hold it fixed and find the least and most extra hits on the slowdown
side. Scores are +1 if only the forecast hits, −1 if only its peer hits,
zero otherwise. A call that first triggers later can be a peer now.
The bounds use the outcomes. They describe sensitivity to pair selection.

## Which dates decide?

| Records used | Matched forecasts | Dates | Largest set | Extra hits | All eligible peers instead of three |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 129 | 28 | 71 | +6 to +10 | 79 pairs, +6 to +13 |
| Without Galápagos 2013 | 85 | 21 | 49 | +4 to +8 | 53 pairs, +5 to +10 |
| Without Ogasawara 2007–08 | 118 | 23 | 63 | +3 to +4 | 71 pairs, +3 to +6 |
| Without both | 74 | 16 | 41 | +1 to +2 | 45 pairs, +2 to +3 |

The planned test passed. Removing any one date gives a minimum of
+5 to +7. Removing either [field effort](../theories/failed/clan-shared-ending.md)
alone also leaves a positive minimum. We removed **all** rows from
each effort before rematching, across clans. The last row and column
are checks. Without both efforts, the minimum depends on **9 February
2007**, rows 23635 and 23634 (FP). Without that date as well, it is zero.

| Extra hits possible at maximum size | Recording dates |
| --- | --- |
| +1 only | 2007-02-09, 2008-09-20, 2013-02-11, 2013-02-15, 2013-02-16 |
| +1 or +2 | 2007-10-11, 2008-09-23 |
| 0 or +1 | 1989-05-02, 2008-09-25 |
| −1 only | 2013-04-10 |
| 0 only | 1985-04-16, 1989-04-20, 1999-10-23, 2000-07-31, 2000-08-05, 2000-08-06, 2000-08-07, 2007-05-26, 2007-10-15, 2008-06-13, 2011-10-03, 2013-02-13, 2013-02-17, 2013-04-11, 2013-05-22, 2014-03-30, 2014-05-16, 2014-05-17 |

On 2 May 1989 pair 19226 with 19229. Both end at click 19. At click
15 row 19341 ends, but its peer can have either one click left (19235,
tie) or three (19233, win). Both choices give two disjoint pairs that
day. On 10 April 2013 the only pair goes against W01. At click nine
row 1767 still has three clicks left and its peer 1764 has two.
Row numbers count the CSV header as 1.

## Two checks after scoring

**How many pairs can tie?** At most **65**. On every date the minimum
at full size can fall by at most one, even if we drop several pairs.
The seven dates with a positive minimum have no losing pair. On each
other date at most one forecast has a losing peer. The code checks
this bound. Giving up five of 71 pairs can therefore take away at most
five of the six extra hits. To tie at 65, take a minimum set and remove
six winning pairs.

**One comparison sits exactly on the pace limit.** At click ten on
11 October 2007, rows 20401 and 20420 have opening paces 46.5 and
56.5 ms. W01's Python floats give a difference of
`0.010000000000000002` s, just outside the limit. With exact decimals
it is 10 ms and 20420 ranks third (26 + 4 × 10 = 66 ms), displacing
20439 (73 ms). Both give a tie against 20401. But now 20379 and 20401
need the **same** peer, 20420, to tie. At most one tie fits among the
three pairs that day. The minimum rises from +1 to +2.

This was the only swap in the original list. Exact decimals give
**+7 to +10** overall and +5 to +8 without Galápagos 2013. The other
two rows and all four uncapped bounds stand. The [planned float
result](../experiments/pacific-disjoint-plan.md) remains primary.

## Limits

Codex reused the integer solver from #843. A separate local program by
the same agent read the CSV click by click and used weighted graph
matching. With the planned arithmetic it agreed on every candidate,
size and bound in all eight comparisons. The [post hoc checks](https://github.com/d0kukin/whales2human/commit/6347c21f7985ca32d936ef29cdba53bbffc7ad2b)
also gave 65 as the maximum of pair count minus extra hits.

Disjoint rows can still share callers and annotation conventions.
The bounds cover a changed subset of forecasts. They cannot estimate
the bias from reuse or establish that a whale stopped, that a listener
heard the gap, or that it had advance warning. Test the rule on new
continuous recordings with independently identified callers and blind
marking of both endings.
