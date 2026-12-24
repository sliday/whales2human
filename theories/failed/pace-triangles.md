# T02 · Does a pace ranking survive a change of company?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and later challenges](../../experiments/pace-triangles/plan.md)

**The three-date prediction failed.** Only 2 of 11 inferred orders held. Same-day extremes held in all 11 selected triples but the entire ranking held in five. Two tag-context tests lacked four comparable dates. No claim of social dominance, intentional adjustment or listener behavior.

## Three whales, three different dates

In the [S01](../../SOURCES.md#s01-dominica-dialogues) Dominica catalogue, use 1,508 calls through 2010 after the [#1275](../current/caller-by-type.md) screen. A shorter mean gap inside a call means faster pace. For a given unit, coda type and click count, take the median pace per identified whale per day. If A was faster than B and B faster than C on two different earlier dates, predict A faster than C on their next eligible comparison. The two links may occur in either order. The [plan](../../experiments/pace-triangles/plan.md) fixes the latest chain per endpoint pair and target day. This uses different calls for every edge. Co-occurrence on a date cannot establish conversation.

| Comparison | Successes | Target dates | Equal-date accuracy |
|---|---:|---:|---:|
| Three-date chain | 2/11 | 9 | 14.8% |
| Direct comparison of the earlier endpoint paces | 3/11 | 9 | 25.9% |
| Chain with at least two calls per cell | 2/11 | 9 | 14.8% |
| Chain with dates at least two days apart, added later | 2/7 | 6 | 25.0% |

Five trials each came from units F and J on 1+1+3, one from U on 5R1. On 2 February 2005 the chain through 5560 favored 5130 over 5561 and failed. On 12 February 2010 the chain through 5561 correctly favored 5727 over 5560. Leaving out any one target date gave 4.2–16.7%. Permuting daily pace among IDs within unit, type, count and date, then rebuilding chains, gave mean 50.2% (999 draws, central 95% 16.7–85.7%). These are reference values. The small, overlapping sample does not establish reversal. Some dates are years apart.

**Same-day check.** Rank three animals on odd-numbered calls per ID and compare the extreme two on even calls. All 11 retained their order over eight dates. Four triples reuse the same four IDs on 4 May 2008. The middle animal stayed between the extremes in only 5/11. Splitting by first and second half of CSV rows instead gave 9/11 extremes and 4/11 full rankings. Row order need not be time order. Selecting extremes can make this task easier.

**Like-for-like check after scoring.** For 20 pairs on 12 dates, predict the identical even-row target from odd rows that day or from the last qualifying date of the same two IDs. Scores were 14/20 vs 13/20, or 61.1% vs 63.9% giving dates equal weight. The contrast between the two 11-case samples is not an estimate of change over time.

## Changes around another marked role

The tag table identifies a wearer F, but X and Y are local labels that may pool other animals. We cannot assign a specific partner. Use consecutive marks with adjacent starts over 2 ms through 8 s, same type and effective count for F. Cap at three cases per REC per condition in onset order. Score conditional on the last F type. Overlap can mean an earlier series has yet to finish. This retrospective comparison does not measure hearing.

**Plasticity.** In X F Y F compare absolute log changes in F's mean gap when X and Y differ vs repeat. Six switches vs 93 repeats. Four switches came from 061b. On the three comparable dates (061b, 078a, 090a), changes averaged .0521 vs .0332, a difference of .0189 below the planned .02. Removing 061b gave .0054 and capping at one per REC gave .0031. Excluding overlapping calls left two switches on one date and a difference of −.0065. Against a median of earlier same-type F calls, five switches on two dates gave opposite directions across dates.

**Return.** In F X F F after a factor of at least 1.05 between the first two F paces, the last was closer in log pace to the first in 4/9 cases. For F F F the result was 7/25. Only 061b and 085a supported both conditions. On those dates the comparison was 4/6 vs 3/12, a +42.4 point equal-date difference. The third exposed date, 078a, scored 0/3 but had no controls. Excluding overlap gave 0/2 exposed returns, with just one comparable day. Replacing first pace with the earlier same-type median left 1/4 vs 3/8 and zero mean difference on two comparable dates. Absence of another mark does not show departure or the end of an exchange.

## Limits and replay

All recordings previously explored. Catalogue overlap with [#1267](../current/typical-pace.md) and #1275. Tag views 106a, 114b, 119b, 061b, 078a, 085a and 090a overlap [#1708](https://github.com/DenisSergeevitch/whales2human/pull/1708). S01 restores sections in S19A on the same clock. No independent replication. Credits to Gero and DSWP for field data, Sharma et al. and Project CETI for S01, Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment). No raw files included, separate redistribution terms unclear.

Next test the same identified trio on repeated days with the same type, verified individual sources and known changes of partner. Compare direct same-pair forecasts to indirect chains before inferring a hierarchy. Roughly 194 independent outcomes are needed for a 60% vs 50% comparison under the plan's assumptions.

Python 3.12.14, NumPy 2.3.5, curl. No manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/DominicaCodas.csv"
python3 -I experiments/pace-triangles/run.py "$D" > "$D/out"
python3 -I experiments/pace-triangles/check.py "$D" "$D/out"
```

Edge lines give unit, type, count, target and training dates, IDs in predicted order, chain and direct credit. Window lines give REC, CSV rows including header and score. Codex wrote and ran both scripts. Decimal enumeration independently checks edges, odd/even extremes, full order count, 20 matched pair predictions and 133 main windows. Simulation and remaining sensitivities use primary code only.
