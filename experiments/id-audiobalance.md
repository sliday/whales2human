# Nineteen disjoint triples fit, and the balanced advantage can reverse

The [planned](id-audiobalance-plan.md) sensitivity audit of audiolink 10b8baa60 finds a maximum of **19** triples using 57 distinct PCM components. The original duration-first rule kept 14. In 63 of 64 distinct maximum sets chosen without outcomes, profile beat level after balancing by date and name. The exception, random41, favors level by 12.86 percentage points. Repeated PCM use alone therefore seems insufficient to explain the typical advantage. A universal advantage fails.

| Panel | Eligible triples / components | Mean profile | Mean level | Mean shape | Range of balanced profile minus level |
|---|---:|---:|---:|---:|---:|
| Original |2955 / 63|89.69%|54.25%|51.81%|−12.86 to +76.67 pp|
| Exclude both possible copies |2656 / 62|90.45%|56.18%|51.43%|+4.17 to +82.41 pp|

Each panel uses 64 distinct random-objective optima. These heavily overlap. The draws are neither independent recordings nor uniform over feasible sets. Ranges describe sampled solutions and are not confidence intervals. All use one type, 1+1+3. This conditions on supplying a matching label, without independent caller evidence.

On the original panel the mean balanced advantage by February query date is +42.86, +50.20, +17.94, +21.09 and +45.31 points on days 1, 2, 3, 7 and 18. February 1 is represented in 63 sets and February 18 has only one possible query. By query label the means are +47.92 (5130), +47.52 (5560), +25.46 (5561) and +13.54 (5727). Excluding 5560 from every role leaves only 53 of 64 positive contrasts. The [summary](id-audiobalance-summary.csv) and [breakdown](id-audiobalance-breakdown.csv) include all day and label exclusions without refilling.

## Duplicate guard

Across all 231 S01 vectors, clips 171 and 190 from February 1 pass the strict same-day 2 ms rule (maximum gap discrepancy 1.7 ms, different labels). Their recorder identity is unresolved. Removing both costs 299 triples. The other near pair, 189 and 235 (1.4 ms), spans two dates. These are possible resemblances, with no verified event duplication. See [matches](id-audiobalance-near.csv).

## Exact sensitivity limits

For **raw hit counts** at size 19, the exact profile advantage ranges from −4 to +18 hits over level and −7 to +19 over shape. After screening, these ranges are −3 to +17 and −6 to +19. Each extreme has a feasible [witness](id-audiobalance-packs.csv) and an independent integer [upper certificate](id-audiobalance-bounds.csv). For each objective the component prices plus the offset cover each triple's signed score times 10,000. Summing nonnegative prices once plus 19 offsets and rounding down after division by 10,000 certifies the upper bound. Size uses unit scores and zero offset. Minima use negated scores.

The extremes deliberately use outcomes and only bound sensitivity. The raw level-minimizing witnesses also reverse the balanced lead (−32.78 and −31.98 points respectively). The balanced extrema themselves are not bounded tightly here. Independent dates with more than one query per label are needed for validation.

## Local replay

[Solver](id_audiobalance.py) and [certificate and summary check](id_audiobalance_bound.py) use NumPy 2.4.6 and SciPy 1.17.1. Pack lines are CSV file lines including header line 1 in the pinned triples. The second command also works on the committed solver tables alone with the two source CSVs.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiobalance.py ../inputs ../inputs/id-audioindependence-components.csv experiments/id-audiolink-triples.csv
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiobalance_bound.py ../inputs/id-audioindependence-components.csv experiments/id-audiolink-triples.csv
```
