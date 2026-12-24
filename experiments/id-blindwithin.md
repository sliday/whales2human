# Acoustic and crop features both ordered all six date-level contrasts

[Plan](id-blindwithin-plan.md) · [Support](id-blindwithin-support.csv) · [Paired log contrasts](id-blindwithin-contrasts.csv) · [Averages and omissions](id-blindwithin-summary.csv)

The [frozen acoustic model](id-blindpadding.md) ordered both supplied
labels correctly on all six dates, ruling out a constant preference
for the more frequent name as the entire explanation. But **count,
duration and crop margins together also ordered all six correctly**.
Duration alone failed only on February 3. Omitting that day ties
the primary comparison, failing the planned robustness criterion.

| Forecast | Credit / 6 | Equal-pair credit | One random draw per label, equal days | Same, equal pairs |
|---|---:|---:|---:|---:|
| Frequency | 3 | 50% | 50% | 50% |
| Duration | 5 | 87.5% | 84.9% | 88.7% |
| Both margins | 3 | 50% | 66.6% | 67.5% |
| Count, duration and margins | 6 | 100% | 79.9% | 79.9% |
| Acoustic | 6 | 100% | 92.6% | 94.5% |

With one uniformly sampled clip per label, the acoustic advantage
over duration came entirely from 5560/5561. Conditional expected
credit was 73.8% versus 54.8% on February 3 and 81.8% versus
54.5% on February 17. On all other dates both methods ordered
every possible draw correctly. These are expectations for one
draw per date. Overlapping draws are never counted as new trials.

## Support and interpretation

The unfiltered February 3 candidate list had three returning
labels. Requiring a single original clip per PCM component
removed the sole 5727 query that day. This left one comparison
on each of six dates, covering four distinct pairs and 77 clips.
Three contrasts have a singleton side. February 1 and March 2
have only one returning label. The ten absent-name trials cannot
supply this comparison.

Keep the main historical training fits unchanged. For each of
the two query bundles, average log probabilities for its own
and rival labels, then sum both correct scores and subtract the
swapped sum. This cancels a date-wide class intercept. Ties
within 1e-10 earn half credit. Frequencies always tie. Distinct
PCM does not guarantee independent encounters. Known candidates
and bundle membership are supplied retrospectively, so the scores
do not establish identification or unknown-name rejection.

## Replay

Follow blindpadding's input preparation and Python environment.
Point the third argument at the folder containing its frozen
script, decision CSV and pooledlag features. The script checks
file hashes, replays all 2,332 original decisions and verifies
every paired mean and expectation with scalar swapped scores.

```bash
python3 -IB experiments/id_blindwithin.py "$tmp/clips.csv" "$tmp/anchors.csv" experiments
git diff --exit-code -- experiments/id-blindwithin-*.csv
```
