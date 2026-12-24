# Timing changes confidence ordering, with the sign set by February 18

Adding click count and catalogue intervals to the pulse profile reduces the equal-date known-over-hidden ranking from **48.03% to 42.70%** with the original history and **45.09% to 36.90%** after excluding components touching the hidden label. Omitting February 18 reverses both differences. The planned robust advantage fails. A change in the ordering within masks rules out a purely monotone rescaling of the original scores.

## Matched trials before the deletion veto

Each row uses the same 112 hidden clips and 159 repeated known trials on five dates. Rank is the fraction of known versus hidden comparisons where the known clip has the higher maximum normalized score, giving ties half credit. Average within mask, then over masks within date, then over dates. Matching additionally requires the same click count in a pair. The threshold columns give counts at .90.

| History | Features | Rank | Matched | Forced known hits | Hidden false | Known right / wrong / withheld |
|---|---|---:|---:|---:|---:|---:|
| Original | Full |42.70%|31.03%|130|30|20 / 3 / 136|
| Original | Profile |48.03%|41.59%|130|35|21 / 1 / 137|
| Original | Timing |36.26%|28.46%|80|20|0 / 1 / 158|
| Original | Count |51.25%|50.00%|70|8|0 / 0 / 159|
| Purged | Full |36.90%|27.78%|127|26|14 / 3 / 142|
| Purged | Profile |45.09%|38.23%|123|29|17 / 1 / 141|
| Purged | Timing |39.76%|33.65%|63|20|0 / 1 / 158|
| Purged | Count |51.25%|50.00%|41|8|0 / 0 / 159|

The full model withdraws 13 hidden issues and adds eight relative to profile alone. With component exclusion it withdraws eleven and adds eight. Equal-date hidden error rates fall from 38.21% to 32.61% and 35.65% to 30.33%, while known hit rates fall from 10.69% to 9.44% and 9.84% to 7.13%. Few issues alone are uninformative. Count alone produces no known hits at .90 and all count-matched comparisons tie.

## Date contributions

| 2005 | Full minus profile, points | After purge, points |
|---|---:|---:|
| Jan 26 |0.00|−6.25|
| Feb 3 |+11.06|+14.63|
| Feb 7 |+16.67|+18.52|
| Feb 17 |+10.42|+6.25|
| Feb 18 |−64.81|−74.07|

On February 18 clip 329 is the only 5727 example alongside 27 labelled 5703. It serves as the sole known clip in one mask and sole hidden clip in the other. Every comparison that day depends on it. Omitting this date changes the full-minus-profile difference to +9.54 points and +8.29 after purge. Omitting any other date leaves it negative. Count matching gives the same reversal. Mask and date balance do not make those comparisons independent.

January 23 has no previous history, leaving four masks without fitted scores or known comparators. All eleven remaining masks include both categories even after count matching. The full model reproduces every supported score and threshold decision in audiopast 1eea36a4a. No deletion veto or later date enters training. Unlike #1407's all-other-day comparison, the profile arm here contains only x9–38. Timing contains count and nine padded raw gaps. Full uses both, so its contrast does not isolate a particular interval. The target is simulated catalogue exclusion. The scores do not establish physical identity.

[Plan](id-audioablate-plan.md) · [Code](id_audioablate.py) · [Per-clip scores](id-audioablate-scores.csv) · [Masks](id-audioablate-folds.csv) · [Daily rates and omissions](id-audioablate-summary.csv) · [Rank differences](id-audioablate.txt)

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioablate.py ../inputs experiments/id-audioindependence-components.csv experiments/id-audiopast-queries.csv | diff - experiments/id-audioablate.txt
git diff --exit-code -- 'experiments/id-audioablate-*.csv'
```
