# T-86 · W04 across Dominica annotations, with answer-conditioned repertoire breakdowns

**Status:** cross-annotation reproduction on reused encounters · descriptive repertoire analysis · [T-86](https://github.com/DenisSergeevitch/whales2human/pull/86) · owner @siriusfreak.

**Corrections:** S19A contains retagged versions of the same seven S01 development encounters, not new biological encounters. The six F04-spent dates and the one additional recorder were also initially misidentified; the corrected opening-only coverage is below. Full-coda type labels use information unavailable at click four, so their comparisons are descriptive breakdowns, not evidence that repertoire explains the forecast.

## Frozen numeric comparison

The [plan](../experiments/retagged-w04-plan.md), commit `ecc1ba61d8a2d5704a034fc38f38156b4309434a`, was committed before reading seven-click outcomes and preserved PR #28's opening, peer matching and decision thresholds. Its independence statement was incorrect: S19A reuses the seven S01 development deployments under another annotation release. The score checks reproducibility across annotations; it cannot add biological replication.

Opening-only screening found **62 sharp and 364 mild openings on six development dates**. Every sharp case had a same-date mild control. The filters excluded 262 duplicate views, 12 rows with nonpositive internal gaps and one row with a missing required ICI field from 2,950 rows with at least four clicks.

| Result | Sharp reaching seven | Comparison |
| --- | ---: | ---: |
| Matched primary | **29 / 62** | **7.6667 expected** |
| Raw sharp | **29 / 62** | — |
| Raw mild | **20 / 364** | — |
| Equal-date fractions | **55.25%** | **19.11% expected** |
| Same-`guy_coda_type` descriptive subset | **13 / 45** | **13.0000 expected** |
| Same-decision-tree descriptive subset | **23 / 56** | **21.5000 expected** |

Primary O−E was **+21.3333**. It exceeded frozen `O >= 2E` and `O-E >= 3`. Five dates were positive, one was zero and none was negative. Exact whole-date sign flips gave **p=0.03125**; the 10,000-resample whole-date bootstrap interval was **+4.8333 to +45.6667**.

| Date | Sharp hits | Expected | O−E | Leave-date-out O−E |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1/2 | 0.8333 | +0.1667 | +21.1667 |
| 2014-04-29 | 0/1 | 0 | 0 | +21.3333 |
| 2015-03-02 | 17/44 | 3.8333 | +13.1667 | +8.1667 |
| 2015-03-19 | 4/4 | 1.6667 | +2.3333 | +19.0000 |
| 2015-03-26 | 3/7 | 1.0000 | +2.0000 | +19.3333 |
| 2015-03-31 | 4/4 | 0.3333 | +3.6667 | +17.6667 |

Removing the 44-case dominant date leaves **12/18 versus 3.8333 expected**, O−E = **+8.1667**. The script's frozen numeric verdict is **reproduces** across annotations, not a new-encounter transfer.

## Descriptive full-call-label breakdowns

The source's `guy_coda_type` makes the composition visible:

| Repertoire | Sharp cases | Reached seven | Matched mild expectation |
| --- | ---: | ---: | ---: |
| 1+1+3 | 22 | 0 | 2.5000 |
| 6i | 11 | 0 | 0.6667 |
| 7D1 | 2 | 2 | 0.3333 |
| 7D2 | 10 | 10 | 1.0000 |
| 8D | 1 | 1 | 0 |
| 8R | 7 | 7 | 1.6667 |
| 9R | 7 | 7 | 1.1667 |
| 10R | 2 | 2 | 0.3333 |

All 22 `1+1+3` and all 11 `6i` sharp cases miss seven; all 29 hits come from labels whose annotated forms reach at least seven. The second `decision_tree_coda_type` field gives **23 observed versus 21.50 expected** on 56 matched cases.

These labels are assigned from the **complete coda**, including its endpoint. They are not available to a forecaster at click four. Conditioning on them therefore selects cases and controls using the answer. The **13 versus 13** and **23 versus 21.50** comparisons describe composition and selection; they do not estimate an incremental within-type effect and cannot establish that repertoire explains the primary advantage. A fair alternative must use repertoire information available by click four.

## Reproduce the primary comparison

Python 3.11+ standard library:

```sh
D="$HOME/whales2human-inputs"
python3.11 -I experiments/retagged_w04.py \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  --csv experiments/retagged-w04-cases.csv --details
```

Expected lines:

```text
Matched sharp: 29/62 vs 7.6667 expected; O-E=+21.3333; sign-flip p=0.031250; verdict=reproduces
Exploratory same-repertoire matches: 45/62; observed=13; expected=13.0000
Exploratory same-decision-tree-type matches: 56/62; observed=23; expected=21.5000
```

The [manifest](../experiments/retagged-w04-cases.csv) publishes every sharp source row, both labels, opening, outcome, ordered mild peers and exact expectation. All 33 misses remain visible.

## Corrected opening-only reserve coverage

The six F04-spent dates contain `sw091a/b`, `sw097a`, `sw100a/b`, `sw115b`, `sw133a/b` and `sw134a`. Simultaneous tag views are grouped before openings or matches are counted. `sw078b` belongs to the 2015-03-19 development encounter and is excluded. `sw069b`, `sw071a`, `sw075a` and `sw080a` are absent from this source.

```sh
python3.11 -I experiments/retagged_w04.py \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --coverage
python3.11 -I experiments/retagged_w04.py \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --later-coverage
```

Across the six F04-spent dates, **800 rows** with at least four clicks yield 80 duplicate-view exclusions, one nonpositive-ICI exclusion, **12 sharp and 49 mild openings**. Sharp counts are five on 2015-04-01, three on 2015-04-10, four on 2016-05-12 and zero on 2016-05-13. **Seven** sharp cases have ordinary matches—four on April 1 and three on April 10. Only one has a same-decision-tree match: source rows **2787 and 2774** on April 1. None has a same-`guy_coda_type` match.

`sw103a` is the only recorder additional to S01. `--later-coverage` inspects its **127 rows** with at least four clicks and finds **no eligible opening**. No ending outcomes are scored in either reserve. These data cannot supply the next type-blind or within-repertoire test.

## Independent check

A second implementation reproduced all primary counts, date values, descriptive type scores and the frozen verdict, then agreed on **all 62/62 sharp rows**, outcomes, ordered peers and reduced expectations. Its initial bootstrap used the 95th rather than 97.5th percentile upper index; the frozen interval calculation then matched **+4.8333 to +45.6667** exactly. The maintainer identified the reserve-date and answer-conditioning errors; the corrected implementation and coverage were checked again before publication.

## Claim limit and next test

This is a cross-annotation result on reused Caribbean encounters, not a new population or biological replication. It predicts an annotated seven-click boundary, not a recipient response, hearing, intention or biological silence. Full-call repertoire and annotation conventions remain competing descriptions, but the answer-conditioned comparisons cannot decide between them.

The next decisive test must freeze a **type-blind comparison using information available by click four on genuinely new encounters**. The present reserves do not provide that sample.

[Original W04](fourth-click.md) · [Source credit](../SOURCES.md#s19a-retagged-deployment) · [PR #86](https://github.com/DenisSergeevitch/whales2human/pull/86)
