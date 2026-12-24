# T-1968 · Neither stereo delay band improves the ending-profile forecast

[#2000](https://github.com/DenisSergeevitch/whales2human/pull/2000) rechecks the [#1968 ending-profile test](https://github.com/DenisSergeevitch/whales2human/pull/1968), where stereo delay pooling missed its 5% gate and lost to level. This reanalysis asks whether endpoint delay shifts are stable across frequency bands. It uses the same one-day sw061b S07/S19A panel as [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) and [#1881](https://github.com/DenisSergeevitch/whales2human/pull/1881). It does not add an encounter or establish caller identity.

On the 60 common targets, errors rose in both delay bands. Lag stability
across bands remains unresolved at the scale of matched within-coda lag
variation.

## Test

The fixed [plan](../../experiments/stereo-band-stability/plan.md) used 1 ms click windows and measured TDOA independently in 4–12 and 16–32 kHz bands, at the same #1968 click positions. It kept common codas with all four opening and ending clicks measurable in both bands. The endpoint measure is each band's mean lag over the last two clicks minus the mean over the first two. We compared the absolute difference between band shifts with #914's same-coda split-half 95th percentile of 0.59 µs. We also repeated #1968's profile prediction against its single-opening and level baselines on the common rows.

All 219 WAVs in the pinned S07 manifest and the S19A retag table matched their recorded SHA-256 hashes. Of 218 mapped codas, 115 passed the two-band click screens; 60 had the required two prior codas and formed the common scoring set in five clusters (26, 6, 7, 1 and 20). The other rows were short/incomplete (16), collided (21), clipped (5), failed the broad lag screen (2), or failed a band lag screen (59). These are first-failure counts. The scorer visits the first, second, penultimate and last clicks in that order. At each click it checks collision before crop, clipping, profile, broad lag and band lag, and stops at the first failure. A coda with an earlier lag or clipping failure and a later collision therefore contributes only to the earlier reason. Removing only the two band checks while keeping click order recovers the 30 collisions reported in #1968. Of the 59 band failures, nine then fail a later collision check, one fails the broad lag check and 49 pass. Checking every click for collision before any other measurement instead counts 31. The 12 ms isolation rule is unchanged. All 115 two-band passers lie within the 164 codas that passed the parent broad-band screen.

The equal-cluster median absolute difference between low- and high-band endpoint shifts was **0.7813 µs**, compared with #914’s 0.59 µs scale reference. Cluster medians were 0.7813, 0.3255, 4.2969, 10.2865 and 0.7161 µs. Only 23/60 codas were within 0.59 µs; 51/60 had same-sign shifts or at least one shift within that near-zero band. The median gap between bands was 2.0182 µs at endings and 1.7578 µs at openings.

The two bands selected the same prior coda in 32/60 cases. The replay compares the floating-point distances between mean opening lags in µs without explicit decimal rounding. Equal distances are resolved by later ending time, then lower S19A row number. For targets 48 and 50, upper-band candidates 45 and 46 both have mean lag −7.421875 µs and tie in the replay, so both targets pick row 46. To compare distances on the lag grid, convert each click lag in µs to the nearest signed integer index with `round(lag_us × 120000 × 32 / 1000000)` and compare the absolute differences between the sums of the two opening indices. The review’s unrounded implementation gave 31/60 matches and a +31.0% upper-band error increase. Resolving the ties on the grid reproduces 32/60 and +31.3%.

The endpoint shift discrepancy had a small descriptive association with channel imbalance (Spearman ρ = 0.1068 across the 60 codas). For each click, take channel RMS from the original unfiltered, untapered samples in [−2, +8) ms around the shared peak centre (1,200 samples per channel at 120 kHz, the same centre as the 1 ms lag window). Convert the per-click ratio to dB as `20 log10(RMS_left / RMS_right)`. Subtract the mean dB of the first two clicks from the mean dB of the last two and take the absolute value. The ranks use the full-precision absolute dB changes and absolute differences in endpoint lag shifts in µs.

On the same 60 targets, the plan's mean squared error averages over the 30 profile coordinates per target, then over targets within each cluster and equally across clusters. The scorer and row ledger use the sum across coordinates at the target step. The two scales differ by a factor of 30.

| Forecast | Mean squared error per coordinate | Sum of squared errors across coordinates |
| --- | ---: | ---: |
| Single opening | 0.004205071 | 0.126152136 |
| Nearest TDOA, 4–12 kHz | 0.005058215 | 0.151746462 |
| Nearest TDOA, 16–32 kHz | 0.005519502 | 0.165585072 |
| Nearest level | 0.004638850 | 0.139165499 |

Relative to the single-opening baseline, errors rose 20.3%, 31.3% and 10.3%, respectively. TDOA selection remained worse than level in both bands. Leave-one-cluster-out TDOA gains versus single ranged from −32.2% to −10.7% in the lower band and −50.1% to −11.1% in the upper band.

| Delay band | Targets where delay and level chose different priors | Delay beat single opening | Delay beat level |
| --- | ---: | ---: | ---: |
| 4–12 kHz | 25 | 8 | 7 |
| 16–32 kHz | 25 | 7 | 7 |

The last two columns count strictly lower error on the disagreement targets
in that band. The review replay prints all 50 band-specific cases and their
losses with `--cases`.

## Matched lag controls after review

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2000#pullrequestreview-6488412682) asked for a control on the same 60 codas, with the
same four click windows, filters and lag estimator. Let `c1` through `c4`
be the low-minus-high band lags for the first, second, penultimate and last
clicks. The observed gap is `abs(c3 + c4 − c1 − c2) / 2`. The two matched
controls are `abs(c1 − c2 + c3 − c4) / 2` and
`abs(c1 − c2 − c3 + c4) / 2`. Both use the same lag estimates and absolute
weights. Balancing the signs within the opening and ending pairs removes a
common shift of either pair. Differences within each pair can still reflect
real acoustic variation as well as measurement noise.

| Cluster | Codas | Endpoint gap (µs) | First control (µs) | Second control (µs) |
| --- | ---: | ---: | ---: | ---: |
| 0 | 26 | 0.7813 | 0.4557 | 0.5208 |
| 1 | 6 | 0.3255 | 0.9766 | 0.5208 |
| 2 | 7 | 4.2969 | 10.8073 | 10.5469 |
| 3 | 1 | 10.2865 | 10.5469 | 10.8073 |
| 5 | 20 | 0.7161 | 0.3906 | 0.5859 |
| Median of cluster medians | 60 | **0.7813** | **0.9766** | **0.5859** |

The endpoint gap falls between the two matched control medians. In
paired coda comparisons it is above, tied and below the first control in
33, 5 and 22 cases, and the second in 29, 9 and 22. The exploratory two-sided
paired Wilcoxon signed-rank statistics are 647.0 and 600.5, with approximate
reference p values of .300 and .557. The replay uses integer half-grid
units for exact ties and drops zero differences from the signed-rank
statistic. All codas share one deployment. These p values describe the
paired comparisons and carry no independent-encounter inference.

## Reading and limits

Neither band improves the profile forecast on the common targets. The
endpoint gap is comparable to within-coda dispersion in the matched
controls, so band stability remains unresolved at this measurement scale.
The RMS-ratio association was small. Multipath, source direction, tag
motion, filtering and low signal-to-noise remain possible explanations.
The common set is smaller than #1968's 111 targets and uneven across
clusters, including one cluster with a single target. This is a diagnostic
on one previously used tag/date. Interpreting the lag requires calibrated
recordings and independent source localization across deployments.

## Replay

The [scorer](../../experiments/stereo-band-stability/run.py) uses NumPy, SciPy and SoundFile. The separate [checker](../../experiments/stereo-band-stability/check.py) independently verifies the pinned inputs and recomputes the row-ledger aggregates. Keep raw inputs outside the repository.

```sh
python3 -I experiments/stereo-band-stability/run.py --s07 "$D/S07" --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/stereo-band-stability/check.py --s07 "$D/S07" --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/stereo-band-stability/review.py --s07 "$D/S07" --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

The third command rebuilds the four click lags for the 60 targets in the
ledger written by the first. Expect the three equal-cluster medians
`0.781250 0.976563 0.585938` and 25 prior disagreements per band.
