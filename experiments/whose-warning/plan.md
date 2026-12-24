# Which tag does a late click warn about?

@alex-karo with OpenAI Codex · 2026-12-22 UTC · exploratory

[The late click](https://github.com/DenisSergeevitch/whales2human/pull/1767)
predicts a break on its own tag, while [the longest gap](../../theories/failed/marked-break.md)
failed across tags on data including our six dates below. On those same
pairs a warning shared by two hunters should raise the chance of a break
on B even when only A is late and B is on time. If each animal prepares
its own break, the same cue on B alone should work much better.

I read both results, [#1588](../../theories/failed/coda-1588.md),
[#429](../../theories/failed/next-click.md), [#1633](../../theories/failed/separate-depths.md),
the logs, open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
I used all these pairs for [#1581](../../theories/failed/depth-direction.md).
I have seen click and movement outcomes. This new comparison asks which
animal the same warning identifies at each click, before a long gap is known.
No fitting, fresh dates or reserved material. No new synchronized
observations with verified recipients identified in that inventory.

## Common clock and split

Use only Marques and the tag teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt, supplement f35af43, SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Sort each tag by sss rounded to nearest ns (ties even). Stop on duplicate
times. Use z in metres. Copy the [#1581 clocks and groups](../depth-direction/plan.md#data-and-split).
Add seconds to the second tag. Use both directions of each pair. A is
the proposed sender and B the potential recipient. Each row, including
overnight segments, aliases and excerpts, is one spent evaluation group.

| Date | Tags | Add (s) | Related views |
| --- | --- | ---: | --- |
| 2014-04-29 | sw14_119a/b | 1870.17 | Dominica S01/S06/S19A |
| 2015-03-02 | sw15_061b/c | 3833.84 | Dominica S01/S06/S19A |
| 2015-03-31 | sw15_090a/b | 1449.72 | Dominica S01/S06/S19A |
| 2018-05-20 | sw18_140a/b | 2093.46 | S04, W03 |
| 2019-08-29 | sw19_241a/b | 4230.11 | Norway S160W, protocol exposure |
| 2021-08-03 | sw21_215a/b | 13570.05 | Azores paired tags |

Exclude all other views and partial dates. In particular 078 and 091
have clock problems. Animals may recur. The offsets use earlier
retrospective matches. There are no reliable arrival bounds here.
Abstain on hearing, individual identity and causal order in every case.

## Forecast at each listed B click t

1. Require ten consecutive gaps ending at t, each 0.2–2.5 s inclusive.
   Select the last A mark at or before t−2 s, no earlier than t−3.5 s.
   Require the same ten-gap history there. This fixes a delay for a
   possible response and prevents selection by what A does next.
2. On each tag require all eleven depths finite and the last at least
   100 m. Require the two last depths to differ by at least 10 m.
   Reject possible copies if four or more of the 121 differences
   between those two sets of eleven times lie in any closed 4 ms
   window within ±3 s (discard differences outside ±3 s first).
3. Divide the last gap by the median of the five just before it.
   Use [#1767's planned ten gaps](https://github.com/boris-timofeenko/whales2human/blob/4b285ff936392efc2902457c09e34b6967687b5b/experiments/late-click/plan.md)
   and its reported moderate delay. Late means 1.05 through 1.40
   inclusive. On time means 0.95 through less than 1.05. Exclude
   other ratios on either tag. Compare ratios by integer products.
4. Predict that B's very next listed interval reaches 3 s more often
   when A is late. With no next mark count a missing outcome by cue.
   Keep every other interval, even short returns. A gap can also mean
   lost detections. No claim of silence. Count all exclusions in order.

## Comparison

Group by date, direction, floor(t/120 s) on the first clock, whether
each tag is deeper than ten intervals ago (ties with shallower), B's
current run age (10–29, 30–99 or ≥100 consecutive usual gaps since
file start or the last gap outside 0.2–2.5 s), and B's reference
median in 0.1 s bins from zero, lower edge included. These local
comparisons hold dive stage, movement, pace and effort roughly fixed.
For the primary comparison also hold B's late flag fixed. For the
positive control swap just the two flags, holding A's late flag fixed
and scoring B's own warning on the same initial sample. Also show
the primary comparison restricted to on-time B. All warnings use only
past data. Matching is retrospective.

Within each cell with n late and m on time, give both break fractions
the same weight nm/(n+m). Report unmatched counts. Normalize weights
within each date. Average dates equally. Score late minus on time in
breaks per 1,000. Report each date, delete each date in turn, and take
nearest-rank 2.5% and 97.5% quantiles of all 6^6 resamples of whole
dates with replacement. This describes sensitivity to these dates.

For the primary comparison rotate A flags in time order within each
matched cell by a uniform offset from zero through cell size minus one.
Use 999 draws, Python Random(1767), cells in sorted key order (date,
B tag, time bin, A then B direction as deeper booleans, age bin,
pace bin, B late), one randrange per cell per draw. Use the add-one
upper tail including ties to 8 decimals per 1,000. Repeat the main
contrast separately with second clock −2 and +2 s and with three
matching delays sufficient to veto a case. Count changed decisions.
Check prefix stability and independently recount matched breaks.

Require ≥10 breaks in matched rows per date for both main and own
comparisons and an own gain ≥5 per 1,000 overall. Otherwise inconclusive.
A shared warning must add ≥5 breaks per 1,000 (one extra break per
200 alerts), win on ≥5 dates, have tail ≤.05 and stay positive with
each date out, on-time B alone and each clock and copy check.
Retire this size of warning if the primary interval lies below 5.
Other failures are inconclusive. Keep all results. Next seek independently
identified arrivals with both whales tracked continuously.

Python 3.11+ from the root, D outside Git. Save every scored warning,
outcome and match status for local inspection.

```sh
python3 -I experiments/whose-warning/score.py "$D/clall.txt" "$D/warnings.csv"
python3 -I experiments/whose-warning/check.py "$D/clall.txt" "$D/warnings.csv"
```
