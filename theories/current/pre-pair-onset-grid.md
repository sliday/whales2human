# W03 · Nearby starts against pre-pair recurrence

2026-12-23 · Exploratory timing audit · [PR #1946](https://github.com/DenisSergeevitch/whales2human/pull/1946) · @SeiOkami with OpenAI Codex

On the seven S01 dates previously examined for W03, adjacent starts within 250 ms were more common than pseudo-pairs formed from the same two annotation roles' prior starts. The comparison measures how current pairs differ from their earlier neighbors in these annotations. Coordination and a shared rhythm can both contribute to this contrast.

## Date-wide result

The frozen plan named seven dates and grouped all views by date. Its literal date-wide reading includes every mapped S01 tag view on those dates: `sw106a/b`, `sw114a/b`, `sw119a/b`, `sw061b`, `sw078a/b/c`, `sw085a`, and `sw090a/b`. This is the primary date-wide result. The original run used just one named tag per date (`sw106a`, `sw114b`, `sw119b`, `sw061b`, `sw078a`, `sw085a`, `sw090a`); that subset is shown below as the canonical-tag sensitivity.

| Date | Candidates | Eligible | Excluded: history | Excluded: pool | Excluded: tied starts | Observed near | Pseudo near |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 52 | 23 | 29 | 0 | 0 | 30.43% | 42.39% |
| 2014-04-24 | 10 | 6 | 3 | 1 | 0 | 0.00% | 0.00% |
| 2014-04-29 | 16 | 9 | 7 | 0 | 0 | 44.44% | 22.22% |
| 2015-03-02 | 438 | 256 | 164 | 15 | 3 | 32.03% | 29.43% |
| 2015-03-19 | 70 | 30 | 36 | 4 | 0 | 30.00% | 13.33% |
| 2015-03-26 | 144 | 92 | 50 | 2 | 0 | 34.78% | 28.15% |
| 2015-03-31 | 158 | 76 | 79 | 1 | 2 | 52.63% | 41.89% |
| **Total** | **888** | **492** | **368** | **23** | **5** | — | — |

The equal-date mean was **32.05% observed versus 25.34% pseudo** (+6.70 percentage points); the pseudo-draw 95th percentile was 27.50%. Leave-one-date-out excesses ranged from +4.12 to +9.81 points. The 2014-04-16 date reverses direction (30.43% observed versus 42.39% pseudo), so the positive mean is not a uniform date-level pattern. Pooled across pairs, observed minus pseudo was +5.12 points. The planned strict-between adjacency sensitivity retained **484** pairs and gave **31.84% observed versus 25.71% pseudo** (+6.13 points, pseudo-draw 95th percentile 27.91%).

## Repeated views and the canonical-tag sensitivity

The all-view analysis counts views and can count the same exchange twice. On March 31, 2015, the first coda of 18 of 38 eligible pairs on `sw090a` matches the first coda of an eligible pair on `sw090b` in click count and every gap within 2 ms. The same screen found 2 of 5 pairs on `sw119a` with a first-coda match among the 4 eligible pairs on `sw119b`. These are directional candidate-to-any-match counts, without assigning a shared clock or claiming that both calls in every matched pair are duplicates. [#1002](../failed/sync-buildup.md) and [#1032](../../experiments/co-onset-limits.md#one-view-of-each-repeated-exchange) independently report shared exchange sections on those tags.

Following [review](https://github.com/DenisSergeevitch/whales2human/pull/1946#pullrequestreview-6488398506), the replay now applies `--canonical` during load. Previously the main script accepted the flag but ran all 13 views in both modes. The independent checker already selected the seven tags, and the rates below are reproduced by both scripts.

The original implementation selected one named tag per date. It yielded 436 eligible of 768 candidate pairs: **32.03% observed versus 21.63% pseudo** (+10.39 points by equal-date weighting; pseudo-draw 95th percentile 23.31%). Every date-deletion difference was positive (+7.96 to +12.12 points). Pooling pairs instead gave +5.56 points; the 2015-03-02 date supplied 256 of 436 eligible pairs.

The Cartesian historical pool can pair starts that were not adjacent in the original onset sequence. The pre-score adjacency-matched sensitivity keeps a pseudo-pair only if no other finite S01 start has a timestamp strictly between the historical starts; tied endpoints do not count as intervening. After applying that rule literally, the canonical sensitivity retains **428** pairs and gives **31.82% observed versus 22.00% pseudo** (+9.82 points; pseudo-draw 95th percentile 23.73%). The rule is based on no intervening timestamp, rather than consecutive row-index distance; this resolves the 427 versus 428 recount discrepancy. All leave-one-date-out differences remain positive. In `sw061b001_124`, source CSV rows 25/26 and 27/28 are adjacent opposite-role starts at 185.827/186.5992 s and 190.133/190.8496 s; the timestamp rule matters when historical pairs are screened, so consecutive row-index distance is not the definition.

## What the historical comparison can distinguish

Of the **1,253** entries in the all-view primary pseudo-pools, **1,204** (96.1%) are real same-exchange neighbors under the strict-between timestamp rule. Each entry is counted in every target pool containing it. The independent checker counts them with a binary search over the recorded starts. The comparison mainly reuses previous observed neighbors and can carry forward the same coordination or shared rhythm that shaped the current pair. The resulting excess measures a difference from recent local history. The procedure leaves both mechanisms compatible with that difference.

[#902](../failed/arrival-order.md) shifted whole voice trains in S19A and found excess co-onsets without the predicted wearer-specific direction. [#1002](../failed/sync-buildup.md) shifted whole trains in S01 and found an excess in both exchange halves. [#1032](../../experiments/co-onset-limits.md) examined how alternative label assignments affect those shifted-train comparisons. Those controls deliberately disturb fine alignment between voices while retaining within-train timing. Here, the comparator retains the original fine alignment of the recorded historical pairs, so the estimand is different. The overlapping dates and exchanges give no new biological replication.

## Limits and next check

Pseudo draws keep the observed candidate set fixed and sample with replacement from overlapping prehistories. They do not simulate the full onset process or provide encounter-level randomization; the same calls recur in many target and pseudo-pairs. All included recordings and the W03 cases were examined before this audit. `Whale` is a local retrospective annotation label. The analysis does not establish stable individual identity, direct sound paths, hearing, intent or a recipient response. Shared context, missed calls and annotation boundaries remain alternatives.

The result is limited to an excess over this particular recurrence control, with a reversal on one date under the literal all-view reading. The next decisive test needs continuous synchronized recordings, independently assigned sources and pre-pair recipient histories. The existing W03 [joint-change finding](../../discoveries/paired-starts.md) is unchanged.

Reproduce with the [frozen plan](../../experiments/w03-onset-grid-plan.md), [primary script](../../experiments/w03_onset_grid.py) and [independent checker](../../experiments/w03_onset_grid_check.py), using the SHA-matched S01 CSV outside the repository. Default mode includes all mapped date views; add `--canonical` for the seven-tag sensitivity.