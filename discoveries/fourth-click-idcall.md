# T-72 · W04 direction in IDcall, but an underpowered formal test

**Three of nine matched sharp openings reached seven clicks versus 0.333 expected from mild peers.** The direction agrees with [W04](fourth-click.md), but the frozen requirement was at least ten matched sharp cases. One of the ten sharp openings had no eligible peer, so the preregistered verdict is **underpowered**, not a successful reproduction.

## Frozen comparison

The [plan](../experiments/idcall-w04-plan.md), commit `15b617938d6f46398e6b8777f3f005912e725287`, was committed before reading eligible coda-length outcomes. It preserved the W04 and PR #28 rules: two initial gaps of at least 220 ms, gap three in `[15,160)` ms, sharp below one third of the initial mean, up to three same-date mild peers within factor 1.15 on each initial gap, and a seven-click outcome.

The source is the [IDcall historical Caribbean subset](../SOURCES.md#s19-idcall-watkins-and-balearic-codas), OSF version 2. Filtering `CAR` rows through 1995 gave 1,551 archive rows and 1,542 valid calls with at least four clicks. Opening-only screening found ten sharp and 253 mild cases before outcomes were scored.

| Result | Sharp reaching seven | Matched expectation | Difference |
| --- | ---: | ---: | ---: |
| Matched primary, 9 cases on 4 dates | **3 / 9** | **0.3333** | **+2.6667** |
| Raw sharp | **3 / 10** | — | — |
| Raw mild | **8 / 253** | — | — |

| Date | Observed | Expected | Difference | Leave-date-out difference |
| --- | ---: | ---: | ---: | ---: |
| 1981-11-20 | 1 | 0 | +1.0000 | +1.6667 |
| 1984-03-20 | 0 | 0 | 0 | +2.6667 |
| 1990-04-02 | 1 | 0 | +1.0000 | +1.6667 |
| 1990-10-14 | 1 | 0.3333 | +0.6667 | +2.0000 |

The descriptive whole-date bootstrap interval was **+1.00 to +4.00**, seed `20261220`; it does not repair the support failure or establish independent encounters. Three dates had positive differences and one was zero. The largest-date deletion remained positive.

## Why this is not a positive transfer

The frozen decision first required **10 matched sharp cases on at least four dates**. Only nine matched. Sharp row **19785**, `10/14/1990:57:WAT1497`, had five clicks and no mild peer and was not replaced or imputed. The observed difference of 2.6667 also remained below the separate reproduction threshold of three. No opening, peer tolerance or decision threshold changed after scoring.

The [case manifest](../experiments/idcall-w04-cases.csv) lists all ten sharp source rows, archive keys, outcomes, ordered peers and exact expectations. It includes the abstention and seven misses. Reproduce with Python 3.11+ standard library:

```sh
D="$HOME/whales2human-inputs"
python3.11 -I experiments/idcall_w04.py \
  "$D/idcall/IDcallR_SpermWhaleCodas.csv" \
  --csv experiments/idcall-w04-cases.csv --details
```

Expected primary line:

```text
Primary: 3/9 vs 0.3333 expected; O-E=+2.6667; verdict=underpowered
```

## Broad-group sensitivity

Restricting every mild peer to the sharp case's `grpvar` leaves **all ten peer lists unchanged**. The score remains **3/9 versus 1/3**, with the same four date values and underpowered verdict. This exploratory comparison reuses the known outcomes; it shows that the broad source grouping does not explain the direction, but does not supply an exact coda-type control or new encounters.

```sh
python3.11 -I experiments/idcall_w04.py \
  "$D/idcall/IDcallR_SpermWhaleCodas.csv" \
  --group --csv experiments/idcall-w04-group-cases.csv --details
```

Expected line: `Same-grpvar sensitivity: 3/9 vs 0.3333 expected; O-E=+2.6667; verdict=underpowered`. The [group manifest](../experiments/idcall-w04-group-cases.csv) and [frozen plan](../experiments/idcall-w04-group-plan.md) publish the comparison.

## Crosswalk to the PR #28 historical sample

The [S28V workbook](../SOURCES.md#s28v-caribbean-repertoires) behind PR #28 was compared with every sharp IDcall row. A match requires the same annotated click count and every inter-click interval within **0.1 ms**. All **10/10 IDcall sharp rows have exactly one S28V candidate**; there are no ambiguous or unmatched rows. At source precision every matched interval difference is zero.

| IDcall sharp row | IDcall coda | S28V coda | S28V sheet row | Outcome |
| --- | --- | ---: | ---: | ---: |
| 18729 | WAT0358 | 19810347 | 354 | 7 clicks |
| 19464 | WAT1176 | 19900339 | 894 | 7 clicks |
| 19793 | WAT1505 | 19900668 | 1300 | 7 clicks |

The [forward manifest](../experiments/idcall-w04-s14-crosswalk.csv) lists all ten matches, candidate counts and maximum differences. The [reverse manifest](../experiments/idcall-w04-s14-missing.csv) records the S28V sharp coda absent from the IDcall sharp set: **19900686**, 1990-10-14, ten clicks, S28V sheet row 1318. No raw Caribbean IDcall row through 1995 matches its complete interval vector within 0.1 ms.

Consequently PR #28's historical comparison was **4/10 versus 1/3**, whereas this cross-release reanalysis gives **3/9 versus 1/3**. One earlier seven-click sharp case is absent here and each release has one unmatched sharp case. All ten present sharp cases are likely shared observations, not independent biological encounters. This explains the changed numerator and denominator; it does not turn the underpowered result into a successful transfer.

Reproduce the crosswalk with Python 3.11+ and `openpyxl==3.1.5`:

```sh
python3.11 -I experiments/idcall_w04_crosswalk.py \
  "$D/idcall/IDcallR_SpermWhaleCodas.csv" \
  "$D/vachon/rsos211737_si_002.xlsx" \
  --csv experiments/idcall-w04-s14-crosswalk.csv \
  --reverse-csv experiments/idcall-w04-s14-missing.csv
```

Expected summary: `unique=10, ambiguous=0, unmatched=0` and `missing_from_IDcall_sharp=1`.

## Independent check

A second standard-library implementation reproduced the source counts, 9-case matched result, four date values, raw fractions, repertoire groups and bootstrap interval without reading the primary script. It then agreed on **all 10/10 sharp keys**, source rows, outcomes, ordered peer rows, peer outcomes and reduced expected fractions, including the empty-peer abstention. There were no one-sided or mismatched cases. A separate group-control implementation independently reproduced **3/9 versus 1/3** and agreed on **10/10 ordinary and 10/10 same-`grpvar` manifest rows**, with zero changed peer lists. An independent crosswalk check agreed on **10/10 forward and 1/1 reverse manifests**, all three hit mappings, zero ambiguous candidates, zero interval differences at source precision and no raw IDcall candidate for 19900686.

## Claim limit and next test

This is an underpowered cross-release reanalysis of PR #28's already scored historical Watkins subset. The documented full-ICI crosswalk makes all ten sharp cases likely shared observations, so they must not enter independent encounter splits. Both releases can inherit coda-boundary conventions and repertoire composition. Dates and `grpvar` labels are not identified whales. No recipient, hearing, intention or silence is inferred.

The useful next evidence is a new encounter sample with at least ten matched sharp cases; further threshold searches or unmatched-case imputation on this archive would not supply it.

[Original W04](fourth-click.md) · [Plan](../experiments/idcall-w04-plan.md) · [PR #72](https://github.com/DenisSergeevitch/whales2human/pull/72)
