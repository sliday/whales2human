# T02 · How stable is a fast or slow coda?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan, controls and later checks](../../experiments/pace-stability/plan.md)

**The previous minute was a useful reference for the next marked pace.** This does not tell us when a personal signature expires. The extreme pair often stayed ordered but the middle caller sometimes overtook one of them. Knowing the social unit narrowed the candidate list. Matching depth did not clearly help identify callers.

## What the eleven wins meant

[#1723](https://github.com/DenisSergeevitch/whales2human/pull/1723) compared two ranks selected from a triple. Use the same eight dates, eleven triples and named calls. Four triples share four whales on 4 May 2008. Pace means average gap inside one coda, with shorter gaps faster. Within unit, date, type and click count, rank three IDs by their median on odd rows per ID, then use even rows. CSV order is not necessarily chronological.

| Comparison | Odd vs even | First vs second half |
|---|---:|---:|
| Fastest still beats slowest | 11/11 | 9/11 |
| Fastest remains first | 8/11 | 7/11 |
| Middle remains middle | 5/11 | 4/11 |
| Slowest remains last | 8/11 | 6/11 |

On 23 January 2005, for example, 5560 still beat 5561 but lost first place. The equal-date advantage of mean extreme retention over middle retention was 28.1 points (21.9 for halves). Adjacent pairs retained order 71.9% of the time by date. These are different questions.

* Assign test medians to names in all 6,718,464 ways across the eligible groups, keeping overlapping triples together. Only 10,935 assignments (0.16%) match the perfect endpoint order. But 310,624 (4.62%) match or exceed the extreme-position advantage. That misses our upper 2.5% criterion. Removing each date leaves a 25.0–32.1 point advantage.
* Retain each animal's calls and randomly split them again. Of 999 draws, 991 had eleven untied training triples and 202 of those retained all eleven endpoint orders. In 126/999 the extreme-position advantage reached the observed one. The average advantage was 12.9 points. This preserves differences between animals and the effect of choosing the widest separation. It is not a test against random names.

Extreme order carries information within these recordings. A special status for extreme animals is unresolved. This is a follow-up to an observed perfect score, not an independent significance test.

## How far back to look

For each marked target compare two earlier completed codas of the **same** ID, type and count. Pick the nearest start in each time range within a tag. For longer horizons use catalogue daily medians. Errors are absolute natural log ratios, smaller is better. Dates count equally. Each row uses its own matched targets. Counts can overlap across rows.

| Recent vs older reference | Cases | Dates | Recent error | Older error | Recent wins |
|---|---:|---:|---:|---:|---:|
| Under 1 min vs 1–10 min | 105 | 11 | .0378 | .1248 | 81 |
| Under 1 min vs 10–60 min | 52 | 6 | .0291 | .2591 | 50 |
| Under 1 min vs at least 1 hour | 92 | 9 | .0355 | .1226 | 79 |
| 2–30 days vs 31–365 days | 11 | 8 | .0798 | .1492 | 7 |
| 2–30 days vs over 365 days | 17 | 8 | .0383 | .0712 | 13 |

All five passed the descriptive .02 error margin and stayed positive deleting any date. Two-sided sign-flip fractions over dates were 6/2048, 2/64, 2/512, 28/256 and 14/256 respectively. They describe sensitivity under sign symmetry. Days share whales, target windows share references and comparisons were multiple. No monotone curve or boundary can be read from these different samples.

**After scoring.** At the same depth band the short reference won 62/85, 40/42 and 56/67. Adding the same REC requirement left 28/40 wins across five dates for 1–10 minutes and zero comparisons for longer lags. For that first contrast the error advantage fell to .0582, sign fraction 6/32. Keeping only one target per tag gave 10/15, 6/6 and 11/12. Changes of recording context and local persistence remain plausible. Requiring equal daily reference sample sizes left zero and three comparisons respectively, only one of the three favoring recent pace.

**Is the information personal?** Following [#1267](typical-pace.md), compare own pace with other named members of the same unit on the very same reference date, holding type and count fixed. For 2–30 days own pace won 24/40 over 14 dates (.1175 vs .1759). At 31–365 days it won 3/6 over three dates. Beyond a year it won 20/40 over 19 dates (.1623 vs .1636). Only seven targets qualified at both the short and longest horizons. On these, own mean error exceeded the group's at both horizons. No stable lifetime estimate.

## Can context identify the caller?

Leave the entire target date out and classify one complete call by distance from name-specific average log gap vectors, weighting training dates equally. The 1,309 catalogue queries on 37 dates require another same-unit candidate and training data for the true name. The candidate set changes. Uniform guessing is recalculated on the same rows.

| Available information | Accuracy by date | Uniform | Difference |
|---|---:|---:|---:|
| Click count | 26.6% | 6.5% | 20.1 points |
| Count and type | 27.3% | 11.4% | 15.8 points |
| Add known unit | 49.6% | 29.3% | 20.2 points |
| Also supply same-day names | 80.5% | 68.7% | 11.8 points |

The known unit gain over type after adjusting for chance was 4.45 points, below the planned five. Same-day names come from labelled outcomes, with just one candidate on 290 rows. This is an optimistic availability check, unsuitable for field use. Removing singletons left 1,019 queries and a gain over unit of only 0.82 points after chance adjustment.

On the separate tag panel, holding the candidate list fixed and excluding adjacent days, training only at matching depth gave 30.2% vs 30.6% on 426 calls over ten dates (uniform 13.7%). A post-score restriction to known unit gave 58.4% vs 55.9% on 127 calls over seven dates, with no gain on one date deletion. Depth matching reduces training material. This test cannot exclude a depth effect. Group membership and a verified list of nearby callers are different data.

## Replay

All views previously used. S01 DominicaCodas through 2010 follows [#1275](caller-by-type.md), 1,508 eligible calls. S19A registered days and depth join follow [#1572](caller-depth.md) with the plan's filters, yielding 1,240 focal calls on 13 dates from 14 IDs. The S01 dialogue view restores sections only. No new encounter, individual receiver or hearing claim. Credits to Gero and DSWP, Sharma et al. and Project CETI [S01](../../SOURCES.md#s01-dominica-dialogues), Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture). Pinned originals, repository-derived depth table, no raw input redistribution. Separate redistribution terms unclear.

Python 3.12.14, NumPy 2.3.5, curl. No manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/DominicaCodas.csv"
python3 -I experiments/pace-stability/run.py "$D" > "$D/out"
python3 -I experiments/pace-stability/check.py "$D" "$D/out"
```

Trio rows show training order and retention scores. Clock rows show bin, date, target, recent and older references and errors. ID rows alternate credit and chance, followed by a singleton or joint support flag. CSV lines count the header. Codex wrote both implementations. The independent reader checked 22 triple partitions, 277 time contrasts, 1,735 ID predictions and 86 matched identity comparisons. Permutations and remaining sensitivity summaries use the main program.

Next test fixed lags on the same target calls in continuous recordings of individually identified whales, comparing the animal's own earlier series against a contemporaneous group member at similar depth.
