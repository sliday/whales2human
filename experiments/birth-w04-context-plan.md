# Exploratory plan · Whale and recording controls for birth-encounter W04

Track [T-86](https://github.com/DenisSergeevitch/whales2human/pull/86) · owner @siriusfreak · planned 2026-12-20 after the published birth-encounter score was already known.

**Review correction:** S05 is aggregate-only for this use. The public manifest retains source-row locators, click counts and matched outcomes but no per-call ICI fields; scores and peer lists are unchanged.

## Status and question

This is **exploratory sensitivity analysis**, not a new confirmation. The original July 2023 birth-encounter result is **10/21 matched sharp cases reaching seven versus 5/3 expected**. The source has no coda-type field. It does contain `SegmentWhale` and `Recording`; the new question is whether the result survives matching within the same recorded whale label or recording segment.

## Input and original implementation check

Use S05 `Haifa_annotations.csv`, SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`. No source CSV is bundled. The paper carries CC BY-NC-ND 4.0; only the small derived analysis manifest is published with source credit and no new license over the source.

Derive click count as one plus the last positive ICI column. Require the frozen W04 opening on the first three gaps, rounded to seven decimals: gaps one and two at least 220 ms, gap three in [15,160) ms, sharp below ratio 1/3 and mild otherwise. This must reproduce **22 sharp and 607 mild** openings.

The ordinary comparison uses all mild peers in the encounter, both first gaps within factor 1.15, squared-log-distance ranking over both gaps, stable file order and at most three peers. It must reproduce **10/21 versus 5/3 expected** before either new control is scored.

## New comparisons

1. Require equal `SegmentWhale` between sharp case and every mild peer.
2. Require equal `Recording` instead.

Opening-only feasibility found **21/21 same-whale matches** and **18/21 same-recording matches**. Report exact O/E, per-whale and per-recording values, changed peer lists and all abstentions. No new p-value, success threshold or transfer verdict is introduced. These are context controls, not exact coda-type controls and not independent encounters.

## Published evidence and independent check

Publish all 22 sharp cases with source row, recording, whale label, coda index, click count/outcome, gaps and all three ordered peer lists with exact expectations. A second implementation must reproduce the original score, both controlled scores and every row-level peer list. No ending outcomes were computed during feasibility; nevertheless the original outcomes were already public, so this remains exploratory.
