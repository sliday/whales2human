# Exact onset counts depend on the crop boundary

[Post hoc plan](id-clockexact-plan.md) · [Admissible placements](id-clockexact-placements.csv) · [Exact tails and omissions](id-clockexact-summary.csv)

[The simulation](id-nameclock.md) closely reproduced the exact
merged-component reference. Requiring each row to fit its own
WAV changes the fraction of placements with at least the observed
alternation-minus-nesting contrast. With other peaks held fixed
it rises from **0.04857 to 0.07979**. Dropping February 7 raises
the latter to 0.19268.

| View | Observed | Merged mean | Merged tail | Own WAV mean | Own WAV tail |
|---|---:|---:|---:|---:|---:|
| Clean, 18 | 11 | 4.479 | 0.00674 | 5.093 | 0.01232 |
| Clean subset, 11 | 5 | 1.909 | 0.09093 | 2.343 | 0.12793 |
| Matched, 11 | 5 | 1.808 | 0.10359 | 2.105 | 0.12557 |
| With blockers, 11 | 5 | 1.551 | 0.04857 | 2.050 | 0.07979 |

Every observed placement fit. The native bounds allowed 66,711 to
85,244 distinct relative starts per component-view after exclusions,
with at least 38.8% of start pairs retained. Nevertheless components
197 and 217 could produce neither pattern with blockers in their
own WAV bounds. Only 217 was fixed under merged bounds. Both remain
in the denominator. The full clean native comparison gave tails
0.01792–0.04644 after omitting each date. The result weakens on the
subset surviving peak detection, even using its original annotations.

## Counting method

For integer offsets x and y, remove forbidden intervals around every
fixed blocker on each axis. Remove diagonal bands where moving marks
are within 441 samples. On each remaining rectangle intersected with
an allowed band, order is constant. Reflect y and use triangular
counts with inclusion-exclusion for the two cumulative limits on
x−y. Convolve integer contrast counts across components. Each exact
fraction includes ties and assumes independent uniform placements
conditional on these constraints.

Native bounds retain every marked sample and evaluated peak inside
the original clip, allowing margins to change. They cannot establish
that such placements are equally likely given how recordings were
selected. These fractions describe conditional models on reused data.
They do not validate synchronization or independent callers.

## Replay

Run nameclock first. Use the same input paths plus S07 WAV 1–362.
If the two scripts are in separate directories, pass the nameclock
experiments path as the last argument. An independent allowed-shift
mask count verifies all 80 placement totals. Tests check all outcome
counts against 500 small enumerations and seven direct product tails.

```bash
python3 -IB experiments/id_clockexact.py ../inputs "$tmp/anchors.csv" "$tmp" experiments
python3 -IB experiments/id_clockexact_check.py
git diff --exit-code -- experiments/id-clockexact-*.csv
```
