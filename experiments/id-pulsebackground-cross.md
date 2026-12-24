# Post hoc cross-window test found no consistent trailing preference

[Plan](id-pulsebackground-cross-plan.md) · [Query scores](id-pulsebackground-cross-scores.csv)
· [Dates and omissions](id-pulsebackground-cross-results.csv)

The [main result](id-pulsebackground.md) compared one trailing cut
to another. Here the query is the center, while candidates come from
equal nominal displacements before or after their own marks. A denotes
AMAR384 and B AMAR705. Both directions use exactly the same pairs.
The trailing preference failed the planned checks.

| Panel and query | Center rank | Rank before / after | Nearest before / after | Swap before / after |
|---|---:|---:|---:|---:|
| Transfer A | 66.67 | 54.25 / 54.13 | 53.04 / 53.60 | 56.75 / 56.88 |
| Transfer B | 67.52 | 50.43 / 54.20 | 48.87 / 54.39 | 50.05 / 57.54 |
| Interior A | 64.73 | 49.64 / 52.11 | 49.36 / 51.43 | 48.34 / 53.89 |
| Interior B | 64.78 | 50.72 / 52.20 | 51.23 / 52.48 | 51.01 / 51.60 |

Percentages on 793 transfer and 2,711 interior queries per direction,
weighted as in the main analysis. Rank compares with all other
candidates in the same block. Nearest compares with just the closest
in time on the candidate receiver. Swap asks whether assigning two
centers to their own paired cuts has lower total squared distance
than reversing the assignment. It cancels additive profiles common
to the block. The two directions are dependent, with identical
center-to-center swap scores of 73.31% and 72.15% by construction.

Transfer A favored the trailing side by rank in only two of six
date omissions (after minus before −1.71 to +1.89 percentage points).
Interior B favored it by swap in only two of four (−0.81 to +3.01).
The reverse comparisons favored the trailing side on both metrics
in all omissions. The full day breakdown appears in the results CSV.

| Unflagged queries | Rank before / after | Nearest before / after | Swap before / after |
|---|---:|---:|---:|
| Transfer A, 254 | 55.19 / 49.15 | 56.17 / 46.23 | 56.66 / 54.01 |
| Transfer B, 254 | 51.74 / 56.15 | 47.35 / 58.08 | 51.14 / 55.76 |
| Interior A, 905 | 50.95 / 48.84 | 51.25 / 48.20 | 48.74 / 53.28 |
| Interior B, 905 | 49.86 / 51.31 | 49.43 / 51.76 | 52.06 / 52.22 |

Unflagged queries retain all alternatives. Equal 8 ms displacement
and pairwise differencing do not control actual time residuals,
variable pulse widths, noise or other arrivals. The results cannot
determine whether the later fragment is an echo.

Use the [original replay](id-pulsebackground-replay.md) to prepare
the fixed cache, then run the first command. The second rebuilds
summaries from the committed scores alone.

```sh
python3 -IB experiments/id_pulsebackground_cross.py ../inputs ../cache2223
python3 -IB experiments/id_pulsebackground_cross.py --replay
```

All forward center ranks and nearest decisions matched the pinned
input. Direct differences of assignment costs agreed with twice the
dot product of paired contrasts. CSV replay was byte-identical.
