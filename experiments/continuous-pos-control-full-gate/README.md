# T-1417 · The predictive check lowers detection in the buzz-deletion simulation

**At 25% planted deletion, adding the held-out predictive check reduced detection from 498/500 to 405/500.** The gap was 18.6 percentage points (95% Wilson interval 15.4–22.2), above the planned 10-point threshold. The gap remained 15.4 points when grouping sw16_134a/b and 16.6 points when dropping the largest cluster per draw.

2026-12-23 · @SeiOkami with OpenAI Codex · [#2383](https://github.com/DenisSergeevitch/whales2human/pull/2383) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/bf7e4491b5f18d14fa49ea4ec088efe4da3ca8d3/experiments/continuous-pos-control-full-gate/plan.md) · Exploratory methods follow-up to [T-1417](../../theories/failed/continuous-pos-control.md).

## What passed

T-1417's published power simulation deliberately tested four conditions on the counts of marked buzz minutes. The original exposure detection rule also required a positive gain in predictive log loss when fitting an exposure term to other clusters. We held every simulated window, deletion and history fixed across the two rules and measured how much the additional condition changed detection. The shorter simulated windows and the parent exposure outcome were documented before the plan. The parent exposure verdict still applies to the observed exposures.

| Buzz minutes deleted | O/E | Four count checks | Also positive predictive gain | Discordant draws |
| ---: | ---: | ---: | ---: | ---: |
| 0% | 1.0168 | 0/500 | 0/500 | 0 |
| 15% | 0.9142 | 148/500 | 23/500 | 125 |
| **25%** | **0.8390** | **498/500** | **405/500** | **93** |
| 30% | 0.8005 | 500/500 | 492/500 | 8 |
| 45% | 0.6697 | 500/500 | 500/500 | 0 |
| 60% | 0.5200 | 500/500 | 500/500 | 0 |
| 75% | 0.3458 | 500/500 | 500/500 | 0 |

At 25% deletion, the pooled ratio, sign test, bootstrap and leave-one-out conditions failed on 0, 1, 2 and 0 draws respectively. The held-out log-loss condition failed on 95 draws, including 93 that passed all four count conditions. Grouping the two 2016 tags gave 500/500 versus 423/500. Dropping the largest selected cluster by number of scored minutes, with a lexical tie-break, and refitting the predictive comparison gave 496/500 versus 413/500. With no deletions, both false-positive rates were 0/500 (95% Wilson upper bound 0.76%).

On these same draws, linear interpolation puts the minimum planted deletion rate for 80% detection at **22.20% (O/E 0.8601)** for the four checks and **24.87% (O/E 0.8400)** with the predictive check. These within-replay values use distinct, study-stratified clusters and a denser retention grid near the threshold. The parent's published 25.3% four-check estimate used sampling with replacement. The Wilson interval measures variability across draws conditional on the available baseline panel. It does not characterize population uncertainty or the rate of suppression in the actual trials.

## Source windows and verification

The inputs reproduce the parent's short-window pool. The 500 draws each take 7, 12 and 9 distinct clusters from the respective sources, keeping all tags within a selected cluster. Every tag keeps five observed pre-window minutes. Every deleted flag enters subsequent acoustic history while measured movement stays fixed. The predictive offset for a test cluster uses only the other selected clusters' planted outcomes in that collection. As in T-1417, the fixed H0 model for one cluster can use another cluster's unaltered baseline in training. The held-out test excludes its own planted outcomes from both models.

| Source | Eligible clusters | Retained tags / loaded | Eligible scored minutes across pool |
| --- | ---: | ---: | ---: |
| [S23](../../SOURCES.md#s23-norway-sonar-states) | 9 | 9/12 | 369 |
| [S148M](../../SOURCES.md#s148m-norwegian-minute-records) | 14 | 16/16 | 656 |
| [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) | 9 | 15/15 | 615 |
| Total | 32 | 40/43 | 1,640 |

The three S23 omissions lacked enough contiguous baseline coverage. We used only 2016–17 from S148M because the 2005 trio shares animals with S23. The S160W loader excludes redundant devices using the original masks. Credit Saana Isojunno and co-authors for S23 (CC0) and the S148M data release (CC BY 4.0), the 2005 and 3S field teams, and Paul J. Wensveen and co-authors with the 3S-2019-OPS field team for S160W (article CC BY 4.0, separate file terms unconfirmed). The loaders verify each data SHA-256 against the [parent manifest](../continuous-pos-control-archives.sha256). The simulations reuse all recording groups and publish aggregate results only.

Run from the repository root with Python 3.11.9 and NumPy 1.26.4. Pass the pinned original CSV, R table, and RData file in that order. Both programs set single-threaded numeric libraries before loading NumPy.

```sh
python -I -X utf8 experiments/continuous-pos-control-full-gate/replay.py S23.csv S148M.Rd S160W.Rdata
python -I -X utf8 experiments/continuous-pos-control-full-gate/check.py S23.csv S148M.Rd S160W.Rdata
```

The scorer prints the seven comparisons, both influence checks and the interpolated thresholds. Add `--details` locally to print every replicate that failed a condition, its failed conditions, and its predictive gain. The checker shares the pinned input readers and baseline model fit. It reconstructs windows and histories, builds logits row by row, and fits the exposure offsets by bisection. It agreed on all five checks in the 16 specified paired decisions, with maximum loss-gain difference 2.12 × 10⁻¹⁴. The tied sign-test boundary uses a 10⁻¹² floating-point tolerance in both implementations.

The simulated response only deletes positive minute flags on short quiet stretches. Real sonar passes can affect motion, depth, detection and the timing of search behavior, and multiple passes contribute to a single cluster. A calibration on actual pass schedules needs longer quiet stretches and independently timed exposure records. An identified response to another whale would also require verified arrival and coverage at the recipient.
