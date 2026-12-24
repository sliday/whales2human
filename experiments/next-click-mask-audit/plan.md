# T-429 · Apply the listener's shared-click veto to the 3 ms calibration

@SeiOkami with OpenAI Codex · 2026-12-24 · exploratory measurement audit

[T-429](../../theories/failed/next-click.md) reports that 38 of 40 simulations recovered a 3 ms sinusoidal modulation of B's next click interval by A's phase. [The simulation](../next_click_after.py) reuses masked controls and masked A cues but lets synthetic B anchors through without the shared-click veto applied to [the actual test](../next_click.py). Does using the same eligibility lower recovery? The rival is that restored anchors barely affect the decision. The estimand is recovery under this simulated cue, conditional on these reused recordings. The negative result on actual time series is outside this audit.

## Input and scope

Use only the `sss` and `tag` fields of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`). Credit Tiago A. Marques, supplement revision `f35af43`, and the original tag teams including DSWP. Terms unspecified, local input only. Use NumPy 1.26.4 and Python 3.11.9 for the reference. The linked published programs are pinned to blobs `e1c07219328e1926f7ad82efb3c449ef522a312e` and `9f028f42d029be2dfe7bd39a1fe7f6f85f85de57`, respectively.

Take finite elapsed times for exact tags, sort and deduplicate, then retain marks with both original adjacent gaps strictly >0.2 s (9 s at edges). Add the listed offset to the second recorded stream. Use this forward pair order, then the same order reversed with negated offsets.

| Deployment prefix | Ordered suffixes and offsets (s) |
| --- | --- |
| sw14_119 | ab 1870.17 |
| sw15_061 | bc 3833.84 |
| sw15_078 | ab 1224.22, ac 2466.84, bc 1242.62 |
| sw15_090 | ab 1449.72 |
| sw15_091 | ab 2011.47 |
| sw18_140 | ab 2093.46 |
| sw19_241 | ab 4230.11 |
| sw21_215 | ab 13570.05 |
| sw15_078 | c2 to d 586.55 |

For 078, c includes t ≤ 16346.25 s and c2 t > 16346.25 s on that tag. There are no other d links. Keep both pieces, all views and both directions in the same date group. No other matches or joins, including S06, are used. The acoustic 091 offset needs no pressure correction. The original 241 inclusion reconstructs calibration only. Report dropping 241 as the prespecified exposure sensitivity within the leave-date-out table. All eight dates were used by T-429. There is no fit/test split or reservation.

## Veto, plant and identical reference

At the nominal pair clock, search both ways for runs of four consecutive gaps matching strictly within 2 ms each and first marks strictly within 2.5 s. For each first mark, test the other array's left insertion index plus integers from −9 through +9, with full valid runs only. Mark all five clicks on the scanned side and project their times onto the other clock. Union projected and native marks over all eligible partner pairs per tag. The veto excludes anchors strictly within 30 s of any union mark, inclusive eligibility at exactly 30 s. Use the same rule for A in both arms and for unplanted B in the reference.

For B define gap g[i] from click i to i+1. Starting with i=3 and requiring i+1, retain anchors whose last three gaps each differ from their median by strictly <30%, median strictly between .25 and 1.5 s, and next gap strictly <1.5 times that median. Clip g[i]−g[i−1] to ±.05 s. A's cue is eligible at its click if its preceding gap is strictly between .25 and 1.5 s, the ratio to the gap before it differs from 1 by strictly <.3, and the veto permits it. Index 0 is ineligible. These rules preserve B's own prior pace and local click conditions in the comparator.

Use NumPy default_rng([100, seed, 3]), seeds 0–39. In the stated direction order draw sign from [−1,1], uniform magnitude 130–1100 s, then phase turn and delay phase independently uniform on [0,6.28). With pair offset plus this signed shift, propagate B times x from the first B mark by successive original gaps. At x find the latest A mark at or before x minus the shifted offset and delay .85+.65 sin(delay phase+x/380) s. Add .003 sin(2π times elapsed since that mark divided by its preceding gap + turn) to the next interval only if A is eligible, elapsed <1.5 s, and the original interval is strictly between .25 and 1.5 s. These are simulated arrivals. The plant keeps indices and length. Recompute B's gap eligibility on the planted times in both arms. The published arm scores all eligible planted anchors. The corrected arm additionally excludes each planted anchor whose original click index maps to a vetoed unplanted time. The veto follows that observation through the intervention. Do not re-match copies or veto against the shifted timestamp. Use identical planted arrays and references between arms.

At each lag −2, −1, 0, 1, 2, 3, 4 s, look up the latest A mark at or before B anchor minus offset, clock shift and lag. Keep eligible marks with A index >0 and elapsed <1.5 s. Bin by floor(B time / 60). In each minute demean B's clipped changes e, and let z=exp(2πi × elapsed / A's preceding gap). The lag score is the sum of |Σez|²−Σe² over minutes divided by the square root of the sum of (Σe²)² over minutes. Average the seven lag scores. A lag with ≤50 anchors or zero denominator is undefined. Standardize each direction by its unplanted scores at shifts ±120, ±130, … ±1190 s, with finite-score mean and population SD and both vetoes. Equal-weight available directions per date, then equal-weight dates. An invalid pooled reference, zero reference SD or missing date-level result stops the calibration with diagnostics.

## Readout and replay

One trial is one seed. Use upper rank p=(1 + number of 216 reference pools ≥ seeded pool)/217. Full recovery requires all-date p≤.01, p≤.05 excluding each date in turn and p≤.05 on 061, 140, 241 and 215 alone, using the corresponding reference pools. Report counts at each cumulative gate, the four paired full-recovery cells and per-direction/lag anchor removals. Give a paired 95% interval (2.5th and 97.5th percentiles, NumPy linear interpolation) from 10,000 uniform resamples of 40 seed pairs using default_rng(429). Report all-date and leave-one-date-out primary-gate contrasts. Call the reduction material if corrected full recovery is <36/40 and the net loss is ≥4/40. Otherwise report the measured contrast without upgrading sensitivity. If the original full arm fails to reproduce 38/40, flag the discrepancy before evaluating the claim.

Run from the repository root with `python -I -X utf8 experiments/next-click-mask-audit/score.py DATA/clall.txt`. Independently recount seed outcomes from direction-level output with `python -I -X utf8 experiments/next-click-mask-audit/check.py DATA/clall.txt`. No actual-clock outcome will be recalculated. The shifts, rolling click histories and planting constrain this replay, while waveform-confirmed source credit, independently timed arrivals and shared dive phase remain untested. #2413 and #2415 concern measured actions around sounds. #2370 and #2382 concern shared-emission checks. This comparison holds the duplicate detector fixed and audits plant eligibility.
