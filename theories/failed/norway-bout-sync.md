# T-1981 · Norwegian dive onsets do not align above a rotation null

@SeiOkami with Codex · [#1981](https://github.com/DenisSergeevitch/whales2human/pull/1981) · 2026-12-23 · exploratory reanalysis

**The planned minute-resolution synchrony criterion failed.** Across seven reused Norway deployment dates, same-time overlap of interval-censored dive onsets was **0.02235**, below a within-pair state-rotation null mean of **0.03928** (difference **−0.01693**, one-sided `p = 0.6521`, 100,000 rotations). Only one date had an excess over its own null; every leave-one-date-out effect remained negative. This does not show that minute quantization caused a previously reported synchrony. It shows no excess at the rule and resolution tested.

**Monte Carlo draw order.** The reported `p = 0.6521` depends on the draw order. Use a single Python `random.Random(35)` stream. For each of 100,000 draws, visit groups in listed order, then pairs within each group and blocks within each pair. Draw one shift per block. We reproduced [YevgeniyMovsesov’s check](https://github.com/DenisSergeevitch/whales2human/pull/1981#pullrequestreview-6479927030) by drawing all replicates for each pair before moving to the next. The null mean changed from 0.039276 to 0.039528 and the one-sided p-value from 0.6521 to 0.6541. The conclusion was unchanged.

## What the comparison asked

T-339 ([#339](buzz-copy.md)) compared another tag's next-minute buzz flag and could not establish who led. T-373 ([#373](../current/dive-phase.md)) tested whether another whale's dive-cycle phase improved the next cycle-length forecast and was inconclusive. The question also differs from the buzz lead-lag test in [#1914](https://github.com/DenisSergeevitch/whales2human/pull/1914) and dive-cycle phase test in [#1957](https://github.com/DenisSergeevitch/whales2human/pull/1957). Here the outcome was symmetric onset-interval overlap, not a sound or a directional response.

Use minute `depth_first` records to mark a dive onset when a finite sample below 20 m is followed by a sample at or above 20 m and ten consecutive deep samples in all. Each onset is bracketed by the last shallow and first deep sample; no point time is interpolated. Compare one-to-one positive-duration interval overlaps against 100,000 seeded rotations of one tag's state sequence within each continuous common-baseline block. Give each deployment date equal weight. In 2005, average the three pair scores as one group: the three records share one date and are not three independent encounters.

| Deployment group | Same-time match fraction | Rotation null mean | Pairs' onset counts and matches |
| --- | ---: | ---: | --- |
| 2005-07-18 · 199a/b/c | .01852 | .03755 | 199a/b: 1/36; 199a/c: 0/28; 199b/c: 0/20 |
| 2017-07-01 · 182a/b | .00000 | .05773 | 0/15 |
| 2017-07-05 · 186a/b | .00000 | .03317 | 0/8 |
| 2019-08-29 · 241a/b | .13793 | .03415 | 2/29 |
| 2019-09-02 · 244a/245a | .00000 | .04980 | 0/8 |
| 2019-09-12 · 255b/c | .00000 | .03507 | 0/14 |
| 2019-09-16 · 259a/b | .00000 | .02747 | 0/8 |

Only the 2019-08-29 241a/b group had positive excess. It is also the only one of these groups with documented sustained proximity. The -60-second control averaged .07447, above the observed .02235; the +60-second control averaged .00265. The planned criterion required at least +0.10 mean excess, positive effects on at least 5/7 dates, positive leave-one-date-out effects and `p < .05`, with zero lag exceeding both adjacent-minute controls. It failed each requirement except that the +60-second control was lower.

## Clock and limits

The pinned S148M and S160W tables use 60-second within-tag steps but different second-level grid phases. Exact timestamp intersections are zero. The test therefore compares brackets from each tag's own timestamp grid, aligned by common UTC-minute buckets; it cannot identify a within-minute event order or establish physical clock accuracy below the minute. Most paired deployments are not known to be close, so this is not a sample of neighbors. Shared context, local depth measurement, unknown distance and clock error remain possible explanations for any apparent overlap. No acoustic cue, receiver, causal effect or biological replication is shown.

## Replay

The [frozen plan and dated alignment clarification](../../experiments/norway-bout-sync-plan.md), [scorer](../../experiments/norway_bout_sync.py), [independent recount](../../experiments/norway_bout_sync_check.py) and aggregate [result JSON](../../experiments/norway-bout-sync-results.json) are committed. Source files remain outside the checkout. With Python 3.11.9, `rdata==1.0.0`, NumPy and pandas, and source copies at the relative names below:

```sh
python -I experiments/norway_bout_sync.py --s148m S148M/Manuscript_mtab_etab.Rd --s160w S160W/Supplementary_data.Rdata
python -I experiments/norway_bout_sync_check.py --s148m S148M/Manuscript_mtab_etab.Rd --s160w S160W/Supplementary_data.Rdata --result experiments/norway-bout-sync-results.json
```

Both programs verify SHA-256 before parsing, execute no R code, and publish no source rows. The independent check matched the overall observed score, null mean, difference, p-value and all seven group scores to `1e-12`.
