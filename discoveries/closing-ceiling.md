# W01 qualification · The length split of the matched rows uses the outcome

**Track T-184** · parent [W01](closing.md) · owner @Serouce · [PR #184](https://github.com/DenisSergeevitch/whales2human/pull/184)
Related: [#93](https://github.com/DenisSergeevitch/whales2human/pull/93) (the ≤11-click algebra),
[#154](https://github.com/DenisSergeevitch/whales2human/pull/154) (setting sweep),
[#46](https://github.com/DenisSergeevitch/whales2human/pull/46) (clans).

## One sentence

The length split of the W01 matched rows uses the final annotated length, which
is unknown when the forecast is issued. Grouped by trigger click, which is known
at that time, the main Pacific matched forecasts give **109/112 vs 95.83** at
clicks 9–11 and **14/17 vs 9.33** at click 12 or later. The restricted Pacific
≥12-click estimate is inconclusive. Annotation effects and a regional difference
remain open.

## Why this matters

[W01](closing.md) predicts "at most two more clicks" once a rapid sequence slows
past 100 ms from click nine onward. A split by final length answers a different
question from a split by trigger click. Final length is an outcome. The trigger
click is known at prediction time. This page reports both splits on the same
recordings, and keeps the restricted ≥12-click test as the frozen primary gate.

## What was done

The W01 rule is **unchanged** (opening, 100 ms trigger, two-click allowance,
launch matching). Three collections are used:
[S02](../SOURCES.md#s02-pacific-codas) Pacific v2,
[S01](../SOURCES.md#s01-dominica-dialogues) Dominica development, and
[S05](../SOURCES.md#s05-birth-encounter) the July 2023 birth encounter
(automatically annotated, one encounter):

1. **Restricted pool (primary, pre-registered):** eligible codas *and* peers both
   restricted to ≥12 clicks, so a miss is possible. Frozen gates in the
   [plan](../experiments/w01-long-plan.md).
2. **Length split (descriptive, uses the outcome):** keep the full launch peer
   pool and split the matched rows by the forecast's final length (≤11 vs ≥12).
3. **Trigger-click split (descriptive, known at forecast time):** group the same
   matched forecasts by the click that closed the first ≥100 ms gap.

Every S02 date was already used by the launch Pacific result, so this is an
**exploratory reanalysis of the same recordings, not a biological replication**.
Caller-association timing only; S02 has no individual identity and no recipient,
hearing, intention or meaning is claimed.

@egbred independently recounted the Dominica and Pacific trigger-click rows.
The maintainer recounted all three collections. This page uses the same counts
from `w01_long.py`.

## Results

### Length split of the launch matched rows (uses the outcome)

| Collection | Final length | Matched O/n | Expected | O−E |
| --- | --- | ---: | ---: | ---: |
| Main Pacific | ≤11 clicks | 105/105 | 89.83 | +15.17 |
| Main Pacific | ≥12 clicks | 18/24 | 15.33 | +2.67 |
| Main Pacific | total | 123/129 | 105.17 | +17.83 |
| Dominica development | ≤11 clicks | 3/3 | 2.67 | +0.33 |
| Dominica development | ≥12 clicks | 49/51 | 30.00 | +19.00 |
| Birth encounter | ≤11 clicks | 1/1 | 0.00 | +1.00 |
| Birth encounter | ≥12 clicks | 71/75 | 42.17 | +28.83 |

These rows use the final annotated length. For a trigger at click nine, "11
clicks or fewer" is the same statement as "the forecast was right". The 105/105
Pacific row is therefore selected on the outcome.

### Trigger-click split (known at forecast time)

| Collection | Trigger click | Forecasts (misses) | Matched | Expected | Excess |
| --- | --- | ---: | ---: | ---: | ---: |
| Dominica development | 9–11 | 3 (0) | 3/3 | 2.67 | +0.33 |
| Dominica development | 12 or later | 71 (3) | 49/51 | 30.00 | +19.00 |
| Main Pacific | 9–11 | 237 (11) | 109/112 | 95.83 | +13.17 |
| Main Pacific | 12 or later | 48 (6) | 14/17 | 9.33 | +4.67 |
| Birth encounter | 9–11 | 2 (1) | 1/2 | 0.00 | +1.00 |
| Birth encounter | 12 or later | 82 (4) | 71/74 | 42.17 | +28.83 |

Of the 237 Pacific forecasts issued at clicks 9–11, 11 missed. The early Pacific
gain is over peers at the same click number. In Dominica the three early
forecasts all end on their trigger click, so 49/51 vs 30.00 is the same under
both splits. On the birth encounter the two splits differ by one matched
forecast (71/75 by final length, 71/74 by trigger click).

### Restricted pool (≥12 clicks, peers also ≥12)

| Sample | Eligible | Issued | Within two | Matched O/n vs E | O−E | Equal-date | Frozen verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Pacific long | 96 | 63 | 46/63 | 18/22 vs 13.33 | +4.67 | 68.5% vs 51.9% (9 dates) | **inconclusive (underpowered, <30 matched)** |
| Dominica dev long | 80 | 71 | 68/71 | 49/51 vs 30.00 | +19.00 | 93.1% vs 59.1% (4 dates) | clears the frozen numeric gates |
| Birth long | 87 | 83 | 78/83 | 71/75 vs 42.17 | +28.83 | one encounter | one encounter |

The frozen label on the long-coda rows means only that those matched rows clear
the pre-registered numeric gates. It does not settle annotation effects or a
regional difference.

Dominica dev long survives leave-largest-date-out (O−E +5.50) with 4 dates up /
0 down. The birth row reproduces the launch `closing.py --birth` (79/84, matched
72/76 vs 42.17). Manual and automatic annotation can share a boundary
convention, so these sample results leave annotation effects open.

### Forecasts with at least three clicks left

Among forecasts where ≥3 clicks could remain after the trigger (`len − k ≥ 3`,
an outcome-dependent descriptive subset), the ≤2 rule records **0/17** Pacific,
**0/3** Dominica development and **0/5** birth hits — **0/25** in total.
Selecting ≥3 clicks left selects exactly the misses under the ≤2 rule, so zero
hits in that subset is guaranteed by construction. These 25 cases are misses of
the W01 forecast.

## Counterexamples (Pacific long codas that ran ≥3 past the trigger)

From the date breakdown and [#46](https://github.com/DenisSergeevitch/whales2human/pull/46):
Ogasawara 2007-10-15 (16 clicks), 2008-09-23 (17), 2008-09-25 (23); `MID`
2013-05-22 (14); Galápagos 1985-04-16 (13, Rapid-Increasing) and 2013-04-10 (12,
Four-Point). The 2013-05-22 forecast is the one matched Pacific long case below
its peer expectation (0/1 vs 1.00).

## What this changes, and what it does not

- **Qualifies how the Pacific matched row is read.** The length split uses the
  outcome. The trigger-click split is the comparison that is known at forecast
  time. The restricted Pacific test remains inconclusive.
- **Does not withdraw W01.** The longer Dominica development rows give 49/51 vs
  30 and the birth rows give 71/75 vs 42.17 by final length. Those are the
  observed matched results on those samples. Two annotation sources can share a
  boundary convention, so annotation effects remain open. The timing forecast
  still describes the annotations. No biological boundary, word, listener
  response or translation is claimed or ruled out.
- **Primary Pacific gate is inconclusive, not positive.** With only 22 matched
  long forecasts the restricted Pacific test cannot clear the frozen support
  floor. A regional difference is not claimed, because it was not tested.

## Robustness (descriptive; frozen gates unchanged)

[w01_long_robust.py](../experiments/w01_long_robust.py), 10,000 date resamples,
seed 184. Dates are the unit.

- **≤11-click algebra asserted:** 222/222 Pacific ≤11-click forecasts are hits;
  the earliest trigger fires at click 9.
- **Pacific long restricted O−E = +4.67**, date-bootstrap 95% CI **[−0.67, +10.33]**
  (spans 0 → underpowered). Leave-one-date-out range **[+2.67, +5.67]**.
- **Length split:** ≤11-click O−E +15.17, 95% CI **[+3.33, +34.00]**;
  ≥12-click O−E +2.67, 95% CI **[−4.00, +9.67]** (spans 0).
- **Dominica dev long O−E = +19.00**, 95% CI **[+3.67, +42.00]**.
  This interval describes the same Dominica development dates.
- **Matching sensitivity:** across 36 settings the ≤11-click share of the
  advantage stays **80–110%**. That grid describes the outcome-based length
  split. It is not a trigger-click result.

## Strongest remaining rivals

Annotation boundary convention and coda-length mix per collection; clan, region
and era confounded (see [#46](https://github.com/DenisSergeevitch/whales2human/pull/46)).
A reanalysis of identical recordings cannot separate these from biology.
Confirmation needs independent encounters with blind annotation and continuous
post-ending coverage ([T03](../theories/current/endings.md)).

## Reproduce

Inputs outside the checkout; standard library only; SHA-256 checked. See
[experiments/README.md](../experiments/README.md#w01-long-codas).

```sh
python3 -I experiments/w01_long.py --pacific "$D/S02/pacific_coda_data.csv" \
    --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv" \
    --csv experiments/w01-long-by-date.csv
python3 -I experiments/w01_long_check.py --pacific "$D/S02/pacific_coda_data.csv" \
    --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv"
python3 -I experiments/w01_long_robust.py --pacific "$D/S02/pacific_coda_data.csv" \
    --dominica "$D/S01/sperm-whale-dialogues.csv" --boot 10000 --seed 184
```

The first prints `PRIMARY verdict: inconclusive (underpowered)`, the Pacific
length split `trivial_le11 ... O-E=+15.1667` / `long_ge12 ... O-E=+2.6667`, and
the trigger-click split `clicks_9_11 ... 109/112 vs 95.8333` /
`click_12_plus ... 14/17 vs 9.3333`. The second prints `OK:
independent recount agrees on every decisive count.` The third prints the
≤11-click algebra (222/222), the date-bootstrap intervals and the
matching-sensitivity grid.
