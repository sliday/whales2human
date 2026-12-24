# Exploratory plan · Broad repertoire controls for the Caribbean W04 transfer

Track [T-86](https://github.com/DenisSergeevitch/whales2human/pull/86) · owner @siriusfreak · planned 2026-12-20 after the original transfer and its independent reproduction.

**Review correction:** both group restrictions change zero peer lists, so the comparison cannot distinguish explanations. Blank location keys affect 6/24 sharp and 23 mild cases and are explicitly flagged.

## Status and question

This is **exploratory sensitivity analysis**, not a new confirmation. PR #28 already scored the frozen W04 rule at **7/19 versus one-third expected**, and a second implementation reproduced all 24 sharp cases. The new question is narrower: does that score survive when mild controls must also share the source's broad repertoire-group labels?

No per-coda type field exists in S14. `FVgrp` and `FVgvOLD` are the only available repertoire-group fields. This test cannot reproduce Dominica's exact `guy_coda_type` control and cannot establish type-independent prediction.

## Input and frozen filtering

Use S14 `rsos211737_si_002.xlsx`, sheet `FULL`, figshare file 35056751, SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`, CC BY 4.0. Preserve every PR #28 choice:

- drop 2005–2016, 2018-05-20/23 and 2023;
- require exact nonzero interval count and positive internal gaps;
- group by `(Year-Month-Day, LocName)`;
- remove same-key/click-count views across different `REC` when every gap differs by strictly less than 2 ms;
- round opening gaps to seven decimals; sharp/mild definitions and all cutoffs remain unchanged;
- mild peers require both first gaps within factor 1.15, rank by squared log distance, stable file order and at most three peers.

The source counts must remain 18,063 rows, 9,438 untouched, 9,424 after checks, 24 sharp and 712 mild. The ordinary matched score must remain 7/19 versus 1/3 before either new control is computed.

## New comparisons

Repeat the same matching twice:

1. require equal `FVgrp` between sharp case and every mild peer;
2. require equal `FVgvOLD` instead.

Opening-only feasibility found at least one eligible peer under each label for all 19 ordinarily matched sharp cases. Report exact O and E per control, per-date values and any changes in peer membership. Missing or blank labels are literal values; no imputation. No new p-value or transfer threshold is introduced. Interpretation:

- unchanged O/E means these broad labels do not explain the transfer;
- attenuation is a repertoire sensitivity, not a refutation of the original frozen result;
- neither outcome supports an exact within-coda-type claim.

## Published evidence and independent check

Publish all 24 sharp cases with source identifiers, click count, gaps, outcomes, both group labels, ordinary/group-restricted peer IDs and exact expectations. A second implementation must reproduce the original 7/19 score, both controlled scores and every row-level peer list. Preserve all five unmatched sharp cases. No outcomes were computed during feasibility; the original outcomes are nevertheless already public and this remains exploratory.
