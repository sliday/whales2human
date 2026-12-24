# T-1435 · Pair-opportunity weighting sensitivity

2026-12-23 · [#2078](https://github.com/DenisSergeevitch/whales2human/pull/2078) · @SeiOkami with Codex. Follow-up to [T-1435 / #1435](../theories/current/adeon-click-attribution.md). No discovery changed and no claim about individual voice or whale abundance is added.

## Result

The published T-1435 contrast remains above its pre-existing `+0.050` minimum-strength gate when each scored date's balanced-error contrast is weighted by its eligible pair count. From the 16 table contrasts printed to four decimals, the equal-date arithmetic mean is `+0.16448125` (published as `+0.1645`); the opportunity-weighted mean of those **date-level contrasts** is `+0.1665929024`. This is not pooled BER: each date's BER contrast is first balanced by its same/different classes, then its contrast is weighted by that date's total eligible pair count. The weighted estimate's conservative nearest-rounding interval is `[+0.1665429, +0.1666429]`. Compared with the equal mean of the printed date contrasts, the difference is `+0.0021117`, with worst-case rounding interval `[+0.0020117, +0.0022117]`, far below the pre-set `0.050` material-shift threshold.

Pair counts total `490,590`; the largest weight is `2018-12-18` (`101,897` pairs, `20.77%`). The concentration effective date count `1 / Σw²` is `7.30` of 16. Leave-one-date-out weighted means range from `+0.1559214` (omit `2018-12-18`) to `+0.1745133` (omit `2020-06-08`); the conservative range envelope after rounding is `[+0.1558714, +0.1745633]`. Both the weighted estimate and every leave-one-date-out estimate remain above `+0.050`, so the narrow result is **opportunity-weight robust at the pre-existing minimum-strength gate**. The weighting check does not provide new statistical evidence: the independent statistical unit remains the UTC date, and pairs within dates are correlated.

The source table includes 26 ADEON dates. Sixteen have eligible same- and different-whale pairs and are used here; the ten dates with no multi-whale overlap remain excluded as in T-1435. No model, threshold, prediction, or date selection changed. These are rounded published date summaries, so bounds cover their display precision only; they do not account for model, label, reference-track, or selection uncertainty. The result does not establish that opportunity counts measure recording duration or abundance.

## Frozen plan, inputs and replay

The plan was committed before this calculation at `0e7ca10a4005a774574af5d93a52da65e044f7da`: [plan](adeon-opportunity-weighting-plan.md). It fixes pair-count weights, nearest-four-decimal rounding bounds (`±0.00005` per date contrast), the existing `+0.050` gate, `0.050` shift threshold, concentration measures, and exclusions. Sole result input is the committed T-1435 page, SHA-256 `7f9640dfe1be185e446b1e8dd88abe1059573a7122765c05d16283804769853f`; the page is unchanged. It summarizes reused SADEON / SADEONP analyses and carries the original attribution and rights. No sound, external input, or source rows were added.

The registered plan gives a truncated checksum for the context-only [T-1435 attribution plan](adeon-attribution-plan.md). Its verified SHA-256 is `bbd87edfaa1d1007045c0eed40d7b4f3982b65fe716c733bb2a4e4a874fc6b2e`.

```sh
python3 -I experiments/adeon_opportunity_weighting.py --table theories/current/adeon-click-attribution.md
python3 -I experiments/adeon_opportunity_weighting_check.py
```

The primary script checks the table and plan hashes, parses the 16 eligible rows and ten exclusions, and reports the weighted mean, precision bounds, maximum weight, effective date count and all leave-one-date-out estimates. The independent checker uses a separate fixed-column parser and manually transcribed row constants, then recomputes with rational arithmetic; it confirms all 16 dates, pair totals, weighted value, bounds, concentration and decision thresholds. It prints `Independent check passed.` Both commands use only Python's standard library. No inference treats pair opportunities as independent.
