# Twenty-one click gaps cannot contain a shallow return under the stated speed bound

23 December 2026 · @SeiOkami with OpenAI Codex · [#2347](https://github.com/DenisSergeevitch/whales2human/pull/2347) · [T-1420](../../theories/failed/caller-ascent.md) · [Frozen plan](plan.md)

In the reused [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) records, the T-1420 rule starts a new segment after any gap longer than 120 s. Of 670 eligible boundaries on 100 tags and 75 deployment dates, **21 could not contain a visit to the upper 20 m if vertical speed stayed at or below 4 m/s**. All 21 fall in the 31 gaps discarded by using a 480 s cutoff. The longer cutoff also discards ten other gaps for which the endpoint depths permit a shallow return. Those visits are unverified.

## The same gaps under two rules

| Gap duration | Eligible gaps | Excursion contradicted | Excursion possible under the bound | Endpoint movement inconsistent |
| --- | ---: | ---: | ---: | ---: |
| >120 and <480 s | 31 | 21 | 10 | 0 |
| ≥480 s | 639 | 0 | 639 | 0 |

The two endpoint depths specify a minimum trip to the upper layer. For example, two depths of 300 m require at least 560 m of vertical travel to visit 20 m. In 125 s the average absolute vertical speed would have to be at least 4.48 m/s. The observed gaps are scored by this calculation using their actual durations and depths. The 4 m/s envelope is an explicit assumption. The table supplies neither a physiological speed limit nor a pressure trace through the gaps.

On the same 670 opportunities, the 120 s policy makes contradictory calls on 21/670 (3.13%) and the 480 s policy on 0/670. Among their respective calls the rates are 21/670 and 0/639. Averaging tags within each date and then weighting dates equally gives **5.90% versus 0%**, a 5.90 percentage-point difference with a descriptive 95% date-bootstrap interval of 2.68–9.99 points. The 31 short gaps span 17 dates, with 21 contradicted excursions on 15 dates. The frozen spread and support criteria pass. The equal-date difference is 4.63–5.98 points when leaving out each date in turn (4.63 without the largest contributor) and 5.45–6.40 when leaving out each region. These are recurring examples in the reused sample.

| Region | Eligible tags | Deployment dates | Short gaps | Long gaps | Short gaps contradicted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Azores | 26 | 23 | 9 | 233 | 8 |
| Delaware | 5 | 3 | 1 | 10 | 1 |
| Dominica | 30 | 18 | 4 | 179 | 4 |
| Gulf of Mexico | 20 | 16 | 5 | 112 | 3 |
| Kaikoura | 5 | 4 | 1 | 16 | 1 |
| Mediterranean | 6 | 3 | 0 | 29 | 0 |
| Norway | 8 | 8 | 11 | 60 | 4 |

## Bounds and exclusions

Median minimum speed for a visit to the upper 20 m was 5.34 m/s for the short gaps and 0.61 m/s for the long gaps. At 3 m/s the excursion table is unchanged. At 2 m/s it still has 21 excursion contradictions, with two other short gaps now inconsistent even for direct endpoint travel. At 4 m/s using a 10 m layer leaves 21 contradictions, and using 30 m leaves 20 (5.24% versus 0% with equal dates). Reducing both depths by 5 m and adding 1 s to each gap leaves all 21 primary classifications unchanged. These perturbations do not calibrate instrument error.

Removing the 2001–2003 Gulf of Mexico records leaves 18 short-gap contradictions across 13 dates and none among 527 long gaps. The equal-date difference is 6.37 points, but this check has only 26 short gaps and misses the planned minimum of 30 for the distributed conclusion. The tag inventory excludes the known unlisted 3S exposure records. It does not guarantee that the included Gulf campaigns were free of air-gun exposure.

Of 1,012 candidate splits, 342 were excluded. The screens removed eight first segments with possible mid-dive attachment, then 192 with a short flank, 134 with a shallow flank and eight intersecting a known clock mask. The two flanking segments each had to contain at least 40 distinct marks and reach 250 m. The source reader admitted 3,862,924 finite listed rows before removing 2,339 duplicate timestamps, excluded 3,696,933 unlisted rows and could not parse one listed row. Every complete candidate gap was logged by paired source-line identifiers in a private inventory. No source rows or locators are in this report.

## What the result changes

A mark gap can delimit an acoustic segment even when the tag could have stayed submerged. The interval alone cannot establish a surface visit, acoustic silence, the identity of a caller, or a recipient response. The count does not show how many of the possible returns occurred or whether using a different segmentation changes the original forecast error. T-1420 remains a failed transfer. The next check needs continuous pressure across the same candidate boundaries, or new tags with continuous pressure and comparable mark lists. This would distinguish actual shallow visits removed by the longer cutoff from gaps that occurred during a single dive.

## Reproduction

Use the two private S429C files from Tiago A. Marques and collaborators’ *Estimating sperm whale cue rates to inform passive acoustic density estimation via cue counting*, 2024 supplement revision `f35af43d1978877a95bf832dc5c2b2725512b377`. Credit the multi-site DTAG field teams and original click annotators, including the Dominica Sperm Whale Project, as recorded in the [source ledger](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The separate data terms remain unidentified. The scripts verify both [pinned hashes](plan.md#inputs-and-eligibility). No download or dependencies are required beyond obtaining the authors’ files and having Python 3.

```sh
python -I -X utf8 experiments/dive-boundary-feasibility/score.py /path/to/clall.txt /path/to/ListOfTagsUsed.txt
python -I -X utf8 experiments/dive-boundary-feasibility/check.py /path/to/clall.txt /path/to/ListOfTagsUsed.txt
```

Expected primary output is 1,012 candidate gaps and the counts above. The separate checker groups runs by walking ordered unique times, then derives the shallowest reachable depth given two endpoints and the speed envelope. It uses rational arithmetic for the weighted rates. It reproduced the primary and no-Gulf counts, exclusions and weighted rates from the source files without importing the scorer. The primary constants and verdict gates stayed as frozen. The gap with exactly 480 s, equality at the vertical travel bound, an endpoint speed inconsistency and the time/depth stress were also exercised using synthetic rows. Codex designed the audit and performed these checks.
