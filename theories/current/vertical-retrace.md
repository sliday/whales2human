# T-1774 · Does a busier click minute precede more vertical backtracking on another tag?

**Inconclusive.** Only two of four dates supplied the required ten matches, short of the three needed. In the minute after the busier interval the other tag retraced 0.93 m on average against 1.98 m after the quieter interval, giving each contributing date equal weight. Accounting for movement already underway left **−1.00 m** against a predicted gain of at least 1 m. A one-minute clock change could reverse the sign.

@loglapa · [#1774](https://github.com/DenisSergeevitch/whales2human/pull/1774) · 23 December 2026 · Codex designed, scored and independently recounted this exploratory comparison. [Frozen plan](../../experiments/vertical-retrace/plan.md) · [Replay](../../experiments/README.md#vertical-retracing) · [Counts, intervals and all misses](../../experiments/vertical-retrace/output.txt).

## A turn can disappear in net depth

Down 10 m and back up 10 m counts as 10 m retraced. We sampled depth every 20 seconds and took the smaller of total ascent and descent each minute. A local search might increase this distance without changing net depth. Unlike [company below](../failed/company-below.md), this uses variation within ongoing bouts. All four deployment dates overlap that work. There is no independent replication.

From [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) we compared two minutes on the same directed pair, matching depth, depth change, B's own mark count and bout, with at least ten extra marks on A in the busier minute. We matched before checking B's next minute. Each contrast below subtracts the less busy case. The score subtracts the concurrent contrast from the next one. The earlier minute ends when counting begins.

| Deployment | Grid / eligible / unused | Matched | Missing high / low | Complete / positive | B bouts | Earlier / concurrent / next (m) | Score (m) |
|---|---|---:|---|---|---:|---|---:|
| 2002-09-11 | 1246 / 167 / 119 | 24 | 5 / 4 | 16 / 5 | 8 | −1.05 / +0.30 / −1.19 | −1.49 |
| 2003-09-10 | 1352 / 277 / 223 | 27 | 1 / 6 | 20 / 8 | 12 | +0.08 / −0.73 / −2.38 | −1.65 |
| 2010-08-10 | 618 / 41 / 39 | 1 | 1 / 0 | 0 / 0 | 0 | unavailable | — |
| 2010-08-16 | 1029 / 141 / 133 | 4 | 1 / 0 | 3 / 1 | 3 | −3.90 / +0.27 / +0.40 | +0.12 |

One 2002 match lost both sides. Of 39 complete matches, 14 improved, five tied and 20 went the other way. For example, on 2002 a→c the change at second 55800 versus 55680 was −15.77 m. Windows can overlap and B can recur across partners. Bouts defined by long mark gaps are proxies for dives. Seven of eight date sign assignments reached the observed score or higher under symmetry. Omitting one contributing date gave −1.57 to −0.68 m, including −0.68 without the largest date (2003).

| Seconds added to A | Complete | Original matches lost / new | Score (m) |
|---:|---:|---|---:|
| −300 | 34 | 35 / 30 | −1.92 |
| −60 | 29 | 34 / 24 | −0.17 |
| 0 | 39 | 0 / 0 | −1.00 |
| +60 | 38 | 29 / 28 | +1.47 |
| +300 | 36 | 34 / 31 | +1.08 |

Clock changes largely replace the sample. Even a five-minute displacement can beat the nominal result. The earlier contrast was already −1.62 m. Neither an opposite effect nor an acoustic response follows. Shared prey, dive phase, [possible exposure in 2003](../../experiments/med-stop-plan.md) and movement-dependent detection could all matter. Missing depth at click times selects for continued marking.

## Checks after scoring

The 78 B minutes represent 72 distinct tag and time combinations.
All six repeats occurred in 2002. The [prefix check](../../experiments/vertical-retrace/verify.py)
reproduced all 56 matches, including incomplete ones, after removing
marks beyond each matching decision. Truncating files initially
shortened the grid to the last click, skipping the decision tick.
Holding the observation end at the decision tick isolates future marks
from this boundary effect. The original grid and scores are unchanged.

An additional review calculation initially counted only four complete
matches. It discarded the current minute whenever an older candidate
expired. Keeping the current minute available for later comparisons
reproduced all 39 matches and all four clock controls. The published
scorer and tick-based recount already handled this case correctly.

## What remains open

The [archive screen](../../experiments/vertical-retrace/archives.md)
found 14 dataset records including versions and components, and no
direct hits for these deployment IDs. None documented an accessible
pair of continuous audio and pressure streams synchronized across
multiple dives. These dates differ from our previous six cycles but
have already been studied by others.

All ten tag streams lack validated caller and arrival assignments here. A shared click, an echo or different detection efficiency can change counts. Elapsed timestamps cannot bound direct travel time, masking, filter delay or clock drift. Attachment, hearing and the order of reception and turning remain unresolved. A sharper test would repeat the fixed comparison on new dates with continuous pressure even through click gaps, verified attachments, independently aligned dual audio and competing direct-path picks, checking pre-arrival turns against the earliest plausible arrival.

The plan was unchanged. The initial hash call required newer Python and stopped before scoring. With portable hashing and iteration, [the scorer](../../experiments/vertical-retrace/score.py) ran on Python 3.9.6. A [separate reconstruction](../../experiments/vertical-retrace/check.py) binned marks onto ticks and summed upward and downward travel separately. It reproduced all complete counts and date scores. No additional cutoffs were tried.
