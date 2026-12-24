# T-2063 · Were sonar exposure starts at a selected dive phase?

2026-12-23 · `@SeiOkami` with Codex · [PR #2063](https://github.com/DenisSergeevitch/whales2human/pull/2063) · Exploratory reanalysis of previously used S23 tags · [Frozen plan](../../experiments/onset-selection-plan.md) · [Scorer](../../experiments/onset_selection.py) · [Independent checker](../../experiments/onset_selection_check.py)

## Question

A change after a scheduled sonar or playback period can reflect the point in a dive when the period began. This check asks whether exposure starts already differed in depth or recent vertical phase from eligible same-tag Baseline pseudo-starts. It does not score any post-onset behavior or dose-response.

For each exposure start with five contiguous, finite-depth prior minutes that all share one experiment label, depth is the median of those five rows and phase is the first-to-last depth change per minute. Each feature is ranked against eligible same-tag Baseline pseudo-starts. The tag-level median percentile minus 0.5 is the unit; equal-tag means, exact two-sided sign-flips and 10,000-draw tag-cluster bootstrap intervals are reported. The five prior rows must be consecutive at 60 s ±1 ms. Missing minutes are not filled. Rules and a coding correction are recorded in the plan.

## Result

The 12-tag series contains 33 exposure episode starts: 31 transitions are observable and two begin at record start. Two further observable starts have a mixed-label five-minute prior and are ineligible. The remaining 29 have complete pre-onset windows; only 15 have an eligible same-tag Baseline pseudo-time distribution, on six tag clusters. Fourteen eligible starts cannot be matched because the `sw05_199a/b/c` records contain no Baseline rows. SON 05 accounts for 18 starts: two begin at record start, two fail the prior-label rule, and the remaining 14 lack Baseline references. The other 15 exposures match: LFAS 4, LFAS-DS 2, MFAS 4 and killer-whale playback 5. All four control starts have eligible pre-onset windows and same-tag Baseline references on four tags (two Control approach, two Noise control PB). There are 4,380 eligible Baseline pseudo-starts across the series. Time gaps on `sw10_149a` and `sw10_150a` are excluded by the exact consecutive-row rule.

| Pre-onset feature | Matched starts / tag clusters | Mean percentile shift | Exact p | Holm p | Cluster bootstrap 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: |
| Depth | 15 / 6 | −0.2263 | 0.09375 | 0.1875 | −0.3713 to −0.0366 |
| Vertical phase | 15 / 6 | −0.1179 | 0.09375 | 0.1875 | −0.2332 to −0.0271 |

Tag-level exposure shifts (median onset percentile minus 0.5) were: sw08_152a, 2 starts, depth +0.181 / phase −0.134; sw09_141a, 3, −0.097 / −0.381; sw09_142a, 4, −0.347 / −0.122; sw09_160a, 4, −0.318 / +0.032; sw10_149a, 1, −0.328 / −0.013; sw10_150a, 1, −0.449 / −0.089. The four control-tag shifts were mixed: sw09_141a +0.335 / +0.233, sw09_142a −0.225 / +0.2875, sw10_149a −0.327 / −0.002, and sw10_150a −0.487 / −0.078 (depth / phase).

Both point estimates are below the Baseline median, consistent with onsets occurring at shallower and less-deepening pre-onset states in the matched sample. Neither passes the adjusted .05 rule. With six matched tags the smallest exact two-sided p-value is 2/64 = .03125 because opposite sign assignments have the same absolute statistic. With two endpoints, Holm makes the smallest attainable adjusted p-value .0625. A selection signal under the original rule requires at least seven matched independent tag clusters. The intervals are not contained in the prespecified ±0.10 equivalence band, so the strong-null rule also fails. Control tag ranks vary in direction and are descriptive only. Verdict: **inconclusive**. This small, selectively matchable subset suggests a pre-onset difference but does not establish a selection artifact or rule one out.

## Post hoc split by preceding label

The [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2063#pullrequestreview-6489065162) identified that only three of the 15 matched exposure starts immediately followed a Baseline window. Their depth percentiles were .995, .858 and .634. The other 12 followed post-exposure windows (eight) or post-control windows (four). All 15 were ranked against same-tag Baseline pseudo-starts. Among the 12 post-period starts, the mean of the six tag median depth percentiles minus .5 was −.299. Carryover from the preceding protocol or differences in time within the recording could therefore account for the pooled shallow-depth shift. Three Baseline-prior starts provide limited evidence about scheduling before an intervention.

## Scope and verification

The source is Isojunno et al. 2016 S23, CC0, ledger-pinned SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`; no source rows are included. The series has no calendar dates. Grouping is by tag/deployment, with `sw05_199a/b/c` recognized as one encounter; that cluster cannot enter same-tag Baseline matching. Results are exploratory because S23 was previously used by #89, #449 and #1417, and this is not an independent biological replication. Treatment protocols differ (SON 05, MFAS, LFAS, LFAS-DS, killer-whale playback); the pooled rank is descriptive across these protocols. No claim of causal exposure effect follows.

Replay from the worktree root (set `S23` to the pinned local input):

```sh
python -I experiments/onset_selection.py --input "$S23" --details > score.json
python -I experiments/onset_selection_check.py --input "$S23" --score score.json
```

The independent implementation agreed on episode counts, eligibility, tag ranks, exact p-values, Holm adjustment and bootstrap limits. It also reproduced the preceding-label split. The scorer computes the digest from the input bytes before parsing and rejects a mismatch. The first scorer execution was discarded after the independent check identified a missing unchanged-label guard. A later audit also required the final prior minute to be adjacent to the onset minute; otherwise a window could reach across a gap. Both corrections and the deterministic bootstrap ordering were documented in the plan before the final matched score.
