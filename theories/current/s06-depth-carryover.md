# T-1376 · Adjacent dive-depth ranks after pressure and release checks

2026-12-23 · @SeiOkami with Codex · [#2074](https://github.com/DenisSergeevitch/whales2human/pull/2074) · [plan](../../experiments/s06-depth-carryover-plan.md) · permutation correction 2026-12-24

**After repairing pressure and stopping at tag release, the adjacent-rank product is −0.0210 across 101 dives from 18 deployments on 12 date codes.** It exceeds the shuffled mean of −0.2289 (p = .0210), with date omissions from −0.0684 to +0.0254. In the [corrected trend comparison](https://github.com/DenisSergeevitch/whales2human/pull/2074#pullrequestreview-6489065659), the release-truncated panel has an observed product of −0.3184 against −0.4622 after shuffling and refitting (p = .0326). The original and pressure-mended panels are above p .05 under this restandardized comparison. The release check was selected after the original score, following [@sergey-nechaev’s pressure review](https://github.com/DenisSergeevitch/whales2human/pull/2074#issuecomment-8009368420).

## Pressure repair and release sensitivity

| Analysis | Dates / deployments / dives | Adjacent observed / shuffle | p | Unit-SD residual observed / refit | p | Plain residual observed / refit | p |
| --- | --- | --- | ---: | --- | ---: | --- | ---: |
| Original | 13 / 19 / 120 | +.0562 / −.1975 | .0044 | −.3378 / −.4018 | .2204 | −.1774 / −.3153 | .0186 |
| Pressure mended | 12 / 18 / 115 | +.0505 / −.1919 | .0054 | −.3023 / −.3918 | .1394 | −.1801 / −.3089 | .0348 |
| Mended, cut at release | 12 / 18 / 101 | −.0210 / −.2289 | .0210 | −.3184 / −.4622 | .0326 | −.1867 / −.3499 | .0058 |

Two pressure artifacts near 25,077 and 25,094 s stood in for dive boundaries on `sw16_134a`. Repair changes that tag from six to four complete deep episodes before dropping the first. Its remaining three fall below the frozen four-dive gate, removing five scored dives and one date from the original sample. Ending at release then removes another 14 scored dives with the same 18 deployments and 12 dates. Repair alone leaves the omission range positive (+0.0096 to +0.1157). The release check changes that conclusion.

The audit independently implements the [#2032 implementation description](https://github.com/DenisSergeevitch/whales2human/pull/2032/commits/795b46f4df1a58a8bcdb31f2f60500745b2961d5) of the [#1927 pressure screen](https://github.com/DenisSergeevitch/whales2human/pull/1927). Replace nonfinite values by zero only for screening. Flag nonfinite values, depths below −5 m or above 2,000 m, and deviations over 5 m from a reflected rolling median of `int(5 * fs) | 1` samples. Mark all samples of each closed interval of `round(fs)` steps whose endpoint depths differ by over 10 m. Group flagged indices less than `10 * fs` samples apart, widen each group by `round(fs)` samples on each side and interpolate across those spans using the nearest valid samples on each side, with constant extension at a file edge. The original arrays and pins stay intact. For the release panel first repair the full record and then retain samples with `i / fs < off_whale_s` from the [T-1632 deployment table](../../experiments/behaviour-labels/deployments.csv). The audit verifies the table digest and uses the original pressure segmenter, scoring gates and shuffle seed. The direct-window replay reconstructs dive boundaries independently after the same preprocessing. The cutoff treats sample index divided by the nominal rate as elapsed time, so release timing still inherits any unobserved clock discontinuity.

Short rank sequences have a negative adjacent product on average under both random ordering and random ordering followed by fitting a line. All the observed detrended products in the table are negative. Both weighting choices show excess over their refit reference after release truncation. Unit-SD weighting shows that excess at p ≤ .05 only in the release-cut panel. These qualifications reuse the same encounters and leave the contribution of slow change unresolved.

## Original result before these checks

**The original analysis gave positive adjacency before detrending.** In 13 nominal date groups, the mean adjacent-rank product was +0.0562. Randomly reordering the same dive ranks within each deployment averaged −0.1975; 21/4,999 shuffled scores were at least as large (p = .0044). After refitting the trend in every random order, the unit-SD residual product is −0.3378 versus −0.4018 (1,101/4,999; p = .2204). Plain-amplitude residuals give −0.1774 versus −0.3153 (92/4,999; p = .0186). The weighting choices give different inferences against exchangeable rank order.

## What was measured

Use the `p` and `fs` fields in the 22 staged S06 v2 pressure files. The repository manifest pins 27 S06 files; this subset excludes `sw15_061aprh10.mat`, `sw15_061cprh10.mat`, `sw15_090cprh10.mat`, `sw16_115aprh10.mat` and `sw16_133bprh13.mat`. A five-sample median smooths pressure-derived depth. A deep dive is a surface-to-surface excursion bracketed by at least five continuous seconds at or below 10 m, with a maximum of at least 200 m. We dropped the first qualifying excursion per deployment, then kept deployments with at least four complete scored dives. Outcomes are each dive's maximum filtered depth, ranked and standardized within deployment. All 22 inputs matched their pinned hashes; all pressure arrays were finite. In this 22-file panel, `sw16_134aprh13.mat` is the only 12.5 Hz file; excluded `sw16_133bprh13.mat` is also 12.5 Hz. The v2 files have no per-sample timestamp field, so the test cannot detect a time gap removed before release or certify clock continuity.

The predeclared gate passed on **13 of 14 date codes** and **19 deployments**, with **120 scored dives**. `sw15_078bprh10.mat`, `sw15_100aprh10.mat` and `sw16_115bprh10.mat` did not meet four scored dives after dropping the first. Tags sharing a date were averaged within date before the equal-date result; the 13 dates, not dives, are the highest-level groups here.

| Date code | Eligible deployments | Adjacent-rank score |
| --- | ---: | ---: |
| sw14_106 | 2 | +0.1667 |
| sw14_114 | 2 | +0.4300 |
| sw14_119 | 2 | +0.3648 |
| sw15_061 | 1 | −0.4629 |
| sw15_078 | 2 | +0.1892 |
| sw15_085 | 1 | −0.0857 |
| sw15_090 | 2 | +0.2914 |
| sw15_091 | 2 | +0.0849 |
| sw15_097 | 1 | −0.3600 |
| sw15_100 | 1 | −0.6667 |
| sw16_103 | 1 | +0.5000 |
| sw16_133 | 1 | +0.1543 |
| sw16_134 | 1 | +0.1250 |

Dropping one date at a time leaves the observed statistic positive, from +0.0193 to +0.1165. Omitting the sole 12.5 Hz date gives +0.0505. At lag two the score is −0.1787. Each eligible scored sequence has 5–8 dives; the random-permutation expectation for the adjacent product of zero-mean, population-SD-one ranks is exactly `−1/(n−1)`, or −0.25 to −0.1429 over these lengths. This explains the negative shuffled mean and means a positive excess over shuffle is not itself a positive raw correlation.

The trend sensitivity subtracts each deployment’s OLS linear trend over centered dive index. The unit-SD version standardizes each nonzero residual vector to population SD one. An exactly affine order gives a zero vector, including the five strictly descending ranks on `sw16_103aprh10.mat`. To handle arithmetic roundoff, treat a residual L2 norm at most `4 × machine epsilon × rank-vector L2 norm` as zero in both versions. Each shuffle permutes the original rank vector, fits a new line and repeats the same scaling or plain-amplitude calculation. The previous fixed-residual permutation dropped the residuals’ orthogonality to dive index. It understated the negative association imposed by fitting a line to short sequences. Its unit-SD p-values (.9788, .9394, .8834) and plain p-values (.8896, .8538, .6580) are invalid for the detrended comparison. The earlier original-panel plain refit value (.0186), previously withdrawn, is restored.

## Comparison and limits

The closest result is T-1376 / [#1376](https://github.com/DenisSergeevitch/whales2human/pull/1376), which found adjacent-dive depth similarity using S429C click-derived depths on 43 tag-days. This work uses different, pressure-defined outcomes from S06 v2 and a subset of heavily reused Dominica deployments. It is an exploratory measurement comparison, not an independent population result. [T-1567](dive-memory-again.md) measured pressure-defined depths on nine Gulf of California whales in 206 ten-dive stretches. It found similar neighbours after fitting a line in each observed and shuffled order (p ≤ .002 across its three outcomes). This S06 audit uses shorter sequences and date weighting, and the standardized residual excess at p ≤ .05 appears only after the post hoc release cutoff. The release sensitivity also removes the positive raw association.

Exact synthetic permutations of four to eight distinct ranks gave refit means from −0.630 to −0.287, below the fixed-residual expectations. A planted eight-rank trough `[7,5,3,1,2,4,6,8]` scored +0.537 (exact p = .0010), while alternating ranks scored −0.929 (p = .9901). Twelve planted perfectly linear eight-rank series each produced zero residuals and could still exceed the refit reference (p = .0012 with 4,999 shuffles and the study seed). The refit comparison tests exchangeable rank order and does not preserve a real trend in its null. Even the release-cut excess cannot establish residual dependence beyond a trend. File boundaries and explicit nonfinite pressure are excluded, but release-time dropouts and unobserved clock errors are not measurable in these arrays. Nothing here tests a call, a recipient or communication.

## Replay

With Python 3.11+, NumPy and SciPy, and the pinned S06 files in `$D/S06`:

```sh
python3 -I experiments/s06_depth_carryover.py "$D/S06" --details
python3 -I experiments/s06_depth_carryover_check.py "$D/S06" --details
```

Both programs verify all 22 hashes and recover 13 date codes, 19 eligible deployments, 120 scored dives, the same per-date scores and the primary null (21/4,999; p = .0044). The second program independently reconstructs boundaries with a direct rolling median and refits and scores residuals separately. Both reproduce −0.40178146 (p .2204) for the original unit-SD null and −0.31530094 (p .0186) for the plain null. No source traces or source rows are redistributed. S06 v2 is Jacobs et al. (2024), CC BY 4.0; see [SOURCES.md](../../SOURCES.md#s06-depth-and-posture).

For the pressure repair and release sensitivity, replay both extraction paths on the same pinned input directory. The corrected panel should contain 101 scored dives on 12 dates, with an adjacent product of −0.02101899 and a unit-SD residual score of −0.31840479 against −0.46216790 (p .0326). Both extraction and scoring paths reproduce all three panels.

```sh
python3 -I experiments/s06_carryover_audit.py "$D/S06"
python3 -I experiments/s06_carryover_audit.py "$D/S06" --check
```
