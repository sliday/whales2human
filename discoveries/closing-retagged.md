# T-78 · W01 reproduced in retagged Dominica annotations

**The original ending rule reproduced on a second annotation table: 49 of 51 matched forecasts ended within two clicks versus 31.17 expected from ordinary matched controls.** This is a cross-annotation result on the same encounters, not a new population or independent biological replication.

## Frozen result

The [plan](../experiments/retagged-closing-plan.md), commit `443f0226dcf6a856a06113d470f9c5ecf32f1965`, preserved the [W01](closing.md) opening, first 100 ms crossing, two-click allowance and same-date matching before suffix outcomes were read.

| Result | Ended within two | Comparison |
| --- | ---: | ---: |
| All retagged forecasts | **65 / 70** | Five dates |
| Matched forecasts | **49 / 51** | **31.1667 expected** |
| Matched advantage | **+34.97 percentage points** | **O−E = +17.8333** |
| Equal-date fractions | **94.41%** | **68.23% expected** |

| Date | Matched hits | Matched expectation | O−E | Leave-date-out O−E |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5/5 | 4.6667 | +0.3333 | +17.5000 |
| 2015-03-02 | 33/34 | 20.5000 | +12.5000 | +5.3333 |
| 2015-03-19 | 1/1 | 1.0000 | 0 | +17.8333 |
| 2015-03-26 | 3/4 | 1.5000 | +1.5000 | +16.3333 |
| 2015-03-31 | 7/7 | 3.5000 | +3.5000 | +14.3333 |

The preregistered reproduction test required at least 30 matched forecasts on four dates, O−E≥5, at least a ten-point advantage, more positive than negative dates, and a positive difference after deleting each contributing date. All conditions passed. The exact five-date sign-flip result was **p=0.0625**, reported descriptively; it was not a decision gate. The whole-date bootstrap interval for O−E was **+2.1667 to +41.00**, seed `20261220`.

The largest date supplied 34 of 51 matched forecasts. Removing it reduced but did not erase the advantage. One matched date was exactly tied; no date favored the controls.

## Counts, exclusions and misses

There were 208 rows with at least nine clicks on the seven development dates. The frozen filters excluded ten duplicate views, one row with a missing required ICI field and six rows with a nonpositive later internal gap. This left **109 eligible calls**, 39 without a crossing and **70 forecasts**. Nineteen forecasts had no matched control; 51 matched.

The initial feasibility screen counted 110 eligible calls and 71 forecasts before applying the plan's all-internal-positive validation. The six later-zero rows account for the final 109/70. The matched denominator of 51 did not change, and no rule was relaxed.

Remaining-click counts across all forecasts were **8 zero, 41 one, 16 two and five with three or more**. The five raw misses were source rows 3228 (13 remaining), 471 (4), 1347 (19), 1734 (3) and 1814 (3). Rows 471 and 1734 were also the two matched misses. The [case manifest](../experiments/retagged-closing-cases.csv) publishes every forecast, trigger, outcome, ordered control set and exact expectation.

## Reproduce

Use Python 3.11+ standard library. The analysis imports the existing launch `closing.opening` rule and checks the source hash.

```sh
D="$HOME/whales2human-inputs"
python3.11 -I experiments/retagged_closing.py \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  --csv experiments/retagged-closing-cases.csv --details
```

Expected primary line:

```text
Matched: 49/51 vs 31.1667 expected; O-E=+17.8333; advantage=+0.3497; sign-flip p=0.062500; verdict=reproduces
```

## Independent check

A second implementation reproduced the matched score, all five date values, leave-date-out effects, sign flips and bootstrap without reading the primary script. Its first raw count retained six rows with nonpositive later internal gaps. Applying the plan's explicit positive-internal-ICI guard reconciled the raw count to **65/70** without changing the 51 matched cases. It then agreed on **all 70/70 forecast rows**, dates, recorders, triggers, remaining clicks, outcomes, ordered controls and reduced expectations, with zero differences.

## What this does not settle

The retagged table describes the same seven development deployments as S01. Shared encounters and inherited coda boundaries can preserve an annotation rule without establishing a biological ending. This result does not identify a listener, hearing, intention or meaning. The two-click allowance was originally chosen after inspecting Caribbean outcomes, so this is reproduction of a frozen rule, not independent confirmation of a new population.

The next decisive test is a blind reannotation of new encounters with continuous post-ending coverage. The present result supports computational and annotation robustness, not that final claim.

[Original W01](closing.md) · [Source credit](../SOURCES.md#s19a-retagged-deployment) · [PR #78](https://github.com/DenisSergeevitch/whales2human/pull/78)
