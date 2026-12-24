# Exploratory plan · Exact coda-type and clan controls for Pacific W04

Track [T-86](https://github.com/DenisSergeevitch/whales2human/pull/86) · owner @siriusfreak · planned 2026-12-20 after the published Pacific score was already known.

**Review correction:** `coda_type` is assigned from the complete call and determines endpoint length in this source. The type-restricted result is descriptive, not a fair repertoire control. On the same 14 retained cases the ordinary reference is 2 versus 1.5 and only row 3517 changes peers; dropping five cases accounts for the other half of the original +1.

## Status and question

This is **exploratory sensitivity analysis**, not a new confirmation. The original main-Pacific W04 result is **5/19 matched sharp cases reaching seven versus four expected**, much weaker than the Caribbean result. The new question is whether that weak remainder survives matching on the source's exact `coda_type` or `clan_name`.

## Input and original implementation check

Use S02 `pacific_coda_data.csv`, OSF file `9hwmj` version 2, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. No source CSV is bundled.

For every row with at least four clicks, compute the frozen W04 opening from the first three gaps, rounded to seven decimals: gaps one and two at least 220 ms, gap three in [15,160) ms, sharp when gap three divided by mean(gap one, gap two) is below 1/3, otherwise mild. Group by the source ISO `date`. This must reproduce **24 sharp and 87 mild openings**.

The ordinary matched comparison uses up to three mild codas on the same date, both first gaps within factor 1.15, squared-log-distance ranking, stable file order and exact peer fractions. It must reproduce **5/19 versus 4 expected** before any new comparison. Five unmatched sharp cases remain abstentions.

## New comparisons

1. Require equal literal `coda_type` between sharp case and every mild peer.
2. Require equal literal `clan_name` instead. Empty and `#N/A` clan labels are missing: cases without a nonmissing clan-matched peer abstain, and missing is never treated as a biological clan.

Opening-only feasibility found **14/19 same-type matches** and **19/19 same-clan matches**. Report O, E, per-date values, peer-list changes and all abstentions. No new p-value, success threshold or transfer verdict is introduced. Interpretation is limited to sensitivity of the already-published weak result.

## Published evidence and independent check

Publish all 24 sharp cases with source row/date/location/coda number, click count and outcome, type and clan labels, gaps, ordinary/type/clan peer identifiers and exact expectations. A second implementation must reproduce the original score, both controlled scores and every row-level peer list. No ending outcomes were computed during feasibility; nevertheless the original outcomes were already public, so this remains exploratory.
