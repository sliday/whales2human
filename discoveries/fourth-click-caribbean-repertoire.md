# W04 · Caribbean broad-group comparisons are nondiagnostic

**Status:** exploratory descriptive analysis · [T-86](https://github.com/DenisSergeevitch/whales2human/pull/86) · owner @siriusfreak.

The [Caribbean W04 transfer](https://github.com/DenisSergeevitch/whales2human/pull/28) previously passed on unseen encounters and was independently reproduced. This analysis checks whether its mild controls already share the source's broad `FVgrp` and `FVgvOLD` labels. It is not a new encounter test and does not replace the frozen verdict.

## Result

| Mild-peer restriction | Matched sharp reaching seven | Exact expectation | Changed peer lists |
| --- | ---: | ---: | ---: |
| Ordinary PR #28 rule | **7/19** | **1/3** | — |
| Same `FVgrp` | **7/19** | **1/3** | **0/24** |
| Same `FVgvOLD` | **7/19** | **1/3** | **0/24** |

All 19 ordinarily matched cases retain identical peers under both restrictions. Five unmatched sharp cases remain unmatched. Every date-key score is therefore unchanged. The implementation check reproduces 18,063 rows → 9,438 untouched → 9,424 after checks, with 24 sharp and 712 mild openings, 11 duplicate views and three bad interval counts.

**These comparisons cannot distinguish explanations.** The original same-date/location matching already selected peers with identical broad labels, so adding either restriction changes no case, peer or expectation. An unchanged score here is not evidence against a repertoire explanation.

Location coverage is also incomplete: **6/24 sharp cases and 23 mild cases have blank location keys**. They are retained under the frozen `(blank)` grouping and explicitly flagged; blank does not establish a shared recording location beyond the source's missing value.

## What remains unresolved

S14 has no per-coda type field comparable to Dominica's `guy_coda_type` or `decision_tree_coda_type`. This analysis cannot test exact type, and the unchanged broad-group comparisons have no discriminating power. The answer-conditioned Dominica and Pacific breakdowns must not be generalized to S14 as if they were fair controls.

The original outcome was already public before this analysis. This is a descriptive sensitivity check, not independent biological replication, recipient evidence or a new W04 decision.

## Reproduce

Use [S28V](../SOURCES.md#s28v-caribbean-repertoires), CC BY 4.0. Standard library only (the frozen plan's historical local label was S14):

```sh
python3 -I experiments/caribbean_w04_repertoire.py \
  "$D/S28V/rsos211737_si_002.xlsx" \
  --csv experiments/caribbean-w04-repertoire-cases.csv
```

The script verifies SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`, prints all three scores as **7/19 versus 1/3**, reports zero changed peer lists and flags **6 sharp and 23 mild blank-location cases**. The [manifest](../experiments/caribbean-w04-repertoire-cases.csv) publishes all 24 sharp cases, outcomes, group labels, location keys and ordered peer lists. The analysis plan is preserved at `experiments/caribbean-w04-repertoire-plan.md`.

A second independent implementation reproduced all source counts and scores, then agreed on **24/24 sharp cases**, both group labels, outcomes and every ordered peer list, peer outcome and reduced expectation, with zero differences.

[Original W04](fourth-click.md) · [Dominica descriptive type breakdowns](fourth-click-dominica.md) · [Source credit](../SOURCES.md#s28v-caribbean-repertoires) · [PR #86](https://github.com/DenisSergeevitch/whales2human/pull/86)
