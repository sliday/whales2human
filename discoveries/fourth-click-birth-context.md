# W04 · Birth-encounter effect survives whale and recording controls

**Status:** exploratory sensitivity analysis · [T-86](https://github.com/DenisSergeevitch/whales2human/pull/86) · owner @siriusfreak.

The July 2023 birth encounter is a large part of the original Caribbean W04 result. Its published matched score is **10/21 sharp cases reaching seven versus 5/3 expected**. This analysis tests whether the source's `SegmentWhale` or `Recording` labels explain that association. The outcomes were already public; this is not a new encounter test or transfer verdict.

## Result

| Mild-peer restriction | Matched sharp reaching seven | Exact expectation | O−E |
| --- | ---: | ---: | ---: |
| Ordinary encounter-wide rule | **10/21** | **5/3** | **+25/3** |
| Same `SegmentWhale` | **10/21** | **1/3** | **+29/3** |
| Same `Recording` | **8/18** | **1/2** | **+15/2** |

The implementation check reproduces **22 sharp and 607 mild** openings. One sharp case has no ordinary peer. Same-whale matching retains all 21 ordinarily matched cases but changes 18 of 22 peer lists. Same-recording matching retains 18 and changes 20 of 22 lists. The expectation falls rather than rises under both restrictions.

**Descriptive result:** the association remains on cases testable within the recorded whale label and recording segment. These source-local controls do not establish absence of other context effects. The answer-conditioned [Dominica](fourth-click-dominica.md) and [Pacific](fourth-click-pacific-repertoire.md) type breakdowns answer a different, non-causal question.

## Limits

`SegmentWhale` is a source-local annotation, not proof of a stable individual identity. `Recording` segments share one encounter and are not independent replicates. The source has no coda-type field, so this analysis cannot exclude the exact repertoire explanation. It reuses known outcomes and introduces no new p-value, transfer threshold or causal claim.

## Reproduce

Use [S05](../SOURCES.md#s05-birth-encounter), `Haifa_annotations.csv`. Standard library only:

```sh
python3 -I experiments/birth_w04_context.py \
  "$D/S05/Haifa_annotations.csv" \
  --csv experiments/birth-w04-context-cases.csv
```

The script verifies SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7` and must print **10/21 vs 5/3**, **10/21 vs 1/3**, and **8/18 vs 1/2**. The [manifest](../experiments/birth-w04-context-cases.csv) publishes all 22 sharp cases and all three ordered peer lists with exact expectations. Consistent with S05's aggregate-only permission, it publishes source-row locators and click counts but **no per-call ICI values**. The plan is preserved at `experiments/birth-w04-context-plan.md`.

A second implementation reproduced all three scores and agreed on **22/22 cases**, every ordered peer source-row list, peer outcome and reduced expectation, with zero differences.

[Original W04](fourth-click.md) · [Source credit](../SOURCES.md#s05-birth-encounter) · [PR #86](https://github.com/DenisSergeevitch/whales2human/pull/86)
