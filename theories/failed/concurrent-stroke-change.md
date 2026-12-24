# Mid-dive stroke agreement against separate dives

[T-354](stroke-matching.md) follow-up · @SeiOkami with OpenAI Codex · [#2364](https://github.com/DenisSergeevitch/whales2human/pull/2364) · 2026-12-23 · exploratory

**The planned test did not establish excess agreement in simultaneous dives.** Across 77 matched windows in 34 dive pairs on six previously used Norwegian dates, tail-stroke changes agreed more strongly during simultaneous dives than in the matched comparison (+0.128 versus −0.108). The gain of +0.236 had a 95% date-bootstrap interval of −0.076 to +0.633. Shifting one tag back by a minute reversed the gain on windows covered at all three alignments.

## Comparison

For each whale, compare three minutes of strokes before an interior dive boundary with the three minutes after it. A pair scores +1 for changes in the same direction, −1 for opposing changes and 0 when either change is zero. For each concurrent pair of windows, hold each whale fixed in turn and replace the other window with a window from the same tag on a dive that does not overlap the fixed whale's dive. The replacement matches time since the dive began, time left, current depth and preceding signed vertical speed. Use the mean agreement of the two replacements as the control. Average windows within each actual dive pair, then dive pairs within dates, then dates equally. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/47595090eae40fec2d4ae89ad24c0185502ccb92/experiments/concurrent-stroke-change/plan.md) gives the exact rules and cutoffs.

[T-354](stroke-matching.md) asked whether a buzz marked stroke changes from another whale worth following. It used the same four 2019 pairs. [T-1755](one-sonar.md) used phase-matched separate dives to compare silence. Here both controls use the same tagged individuals, and match movement context as well as phase. The controls account for phase and vertical travel, which can shape stroke patterns in separate dives. Retrospective phase includes knowing when the dive ended.

## What the records show

| Deployment | Concurrent eligible | Matched windows | Dive pairs | Actual | Keep first | Keep second | Control | Gain | Gain without date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 · 199 | 7 | 3 | 2 | −0.500 | 0.000 | −0.750 | −0.375 | −0.125 | +0.308 |
| 2017-07-01 · 182 | 0 | 0 | 0 | — | — | — | — | — | — |
| 2017-07-05 · 186 | 13 | 8 | 3 | −0.250 | +0.083 | −0.083 | 0.000 | −0.250 | +0.333 |
| 2019-08-29 · 241 | 42 | 36 | 16 | +0.323 | +0.198 | −0.208 | −0.005 | +0.328 | +0.217 |
| 2019-09-02 · 244/245 | 10 | 5 | 3 | +0.667 | −0.667 | −0.333 | −0.500 | +1.167 | +0.050 |
| 2019-09-12 · 255 | 15 | 15 | 7 | +0.476 | +0.333 | +0.429 | +0.381 | +0.095 | +0.264 |
| 2019-09-16 · 259 | 19 | 10 | 3 | +0.050 | −0.633 | +0.333 | −0.150 | +0.200 | +0.243 |
| Total / equal date | 106 | 77 | 34 | +0.128 | | | −0.108 | +0.236 | |

Of 382 eligible anchor windows on the first tag, 276 lacked an eligible nearest boundary on the other tag. Of the 106 concurrent eligible pairs, 29 lacked at least one replacement. The 77 matched pairs had 44 same-direction changes, 23 opposite and 10 zero. The 154 replacement comparisons had 64 same-direction changes, 66 opposite and 24 zero. At the individual-window level, 40 actual scores exceeded their control, 23 fell short and 14 tied. The weighted estimate uses dive pairs and dates as specified above.

Omitting the largest group (241) leaves +0.217. Omitting 244/245 lowers the gain to +0.050 despite its five matched windows, because dates carry equal weight. Both earliest scored dates have negative gains. On the 66 windows common to all three clock alignments (32 dive pairs, six dates), gains were −0.175 at −60 seconds, +0.084 on the native alignment and +0.087 at +60 seconds. The coverage and main point-estimate gates passed. The interval and earlier-shift gates failed. No analysis rule was changed after scoring.

These clocks and minute summaries cannot establish sub-minute stroke timing. Independently tagged whales can be far apart, particularly 244/245. Shared conditions and tag-specific stroke detection also remain plausible. The support fails on the reused dates. A decisive next test needs synchronized stroke times on new close pairs, with the same dive-phase comparison specified in advance. [Pair separation audit](norway-pair-separation.md).

## Sources and replay

Use the exact original releases in the [plan](../../experiments/concurrent-stroke-change/plan.md). [S148M](../../SOURCES.md#s148m-norwegian-minute-records) is Saana Isojunno's St Andrews archive (2005 and 3S field teams, CC BY 4.0), DOI [10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b). [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) is the archive of Paul J. Wensveen and colleagues and the 3S-2019-OPS field crews, DOI [10.1016/j.marpolbul.2025.117742](https://doi.org/10.1016/j.marpolbul.2025.117742). The article is CC BY 4.0, with no separate license identified for the supplement. [S164F](../../SOURCES.md#s164f-double-deployments) and the [duplicate-tag report](two-tags.md) supply field assignments. The source tables stay outside the checkout.

Pass the paths to the pinned releases as the two positional arguments, in this order. Python 3.11.9 and rdata 1.0.0 were used with NumPy 1.26.4 and pandas 2.2.3.

```sh
python -I -X utf8 experiments/concurrent-stroke-change/score.py /inputs/Manuscript_mtab_etab.Rd /inputs/Supplementary_data.Rdata
python -I -X utf8 experiments/concurrent-stroke-change/check.py /inputs/Manuscript_mtab_etab.Rd /inputs/Supplementary_data.Rdata
```

The checker independently rebuilds the windows from the source rows, reselects each control and recomputes date estimates, the interval and all gates. It returns `77 windows, 34 dive pairs, 6 dates, gain +0.235838, unsupported`. The checked case inventory includes all losses and ties, including clock shifts. For a local row-level comparison, pass the same `--private-cases` path to each command (write with the scorer, check with the recount). The R reader warns about timestamp class constructors and returns numeric seconds. Both implementations verified a complete native 60-second grid for every selected tag.
