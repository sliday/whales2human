# Shared worksheet rows reduced the lag benefit

Post hoc accounting · [Original plan af821b450](id-rowbridge-plan.md) · [Code](id_rowbridge.py) · [Per second](id-rowbridge-seconds.csv) · [Losses, counts and omissions](id-rowbridge-summary.csv)

**One long row cannot explain the aggregate improvement.** The same
worksheet row contributed at least one mark at both t−2 and t in
35/3636 Remote and 104/3658 S04 cases. In both groups the lagged
prediction was worse than current alone and worse than the
within-file permutation expectation. The same was true when both
seconds had marks but no row was shared.

| Test and annotation at t−2 and t | Seconds | Support | Mean gain | Net gain share | Net share vs permutation |
|---|---:|---:|---:|---:|---:|
| Remote, shared row |35|1.0%|−.00981|−2.7%|−8.0%|
| Remote, disjoint rows |513|14.1%|−.00497|−20.4%|−85.5%|
| Remote, earlier only |956|26.3%|+.00111|+8.5%|+42.5%|
| Remote, current only |955|26.3%|+.01988|+151.6%|+167.5%|
| Remote, neither |1177|32.4%|−.00394|−37.0%|−16.6%|
| S04, shared row |104|2.8%|−.03160|−43.8%|−34.8%|
| S04, disjoint rows |286|7.8%|−.04034|−153.6%|−99.1%|
| S04, earlier only |767|21.0%|+.03628|+370.5%|+303.8%|
| S04, current only |763|20.9%|+.00760|+77.2%|+182.4%|
| S04, neither |1738|47.5%|−.00649|−150.3%|−252.2%|

Mean gain is current-only Brier error minus lagged error within the
group. Divide the sum of differences by the corresponding whole-panel
sum for each share. The last column uses the original permutation
loss instead of current-only. Negative contributions offset positive
ones, so a group can contribute more than 100% of the net gain.

Excluding all shared rows left improvements of .00357 on Remote
and .00304 on S04 over current alone, and .00210 and .00270 over
permutation. Both remained positive in each of 23 Remote and two
S04 group omissions. Some Remote groups are filename proxies.
These are conditional slices of fixed predictions on reused data.
The largest positive contribution came from current-only marks on
Remote and earlier-only marks on S04. There is no condition on t−1.
These contributions do not establish directionality, alternating
sources or biological memory. A row is an annotation unit, and
missing entries do not establish absence of sound.

## Reproduce

After [the primary replay](id-activitymemory.md), use the same S04
and Remote worksheets as #2262 and Python 3 with xlrd 2.0.2.
Both the table and worksheet hashes are checked. The code counts
marks falling inside each second, not every second between first
and last marks. An independent row-by-row intersection of second
indices shifted by two, without deduplication, produced identical
shared-row flags. All presence flags at both times matched #2266.

```sh
python3 -IB experiments/id_rowbridge.py ../inputs experiments/id-activitymemory-decisions.csv
git diff --exit-code -- experiments/id-rowbridge-*.csv
```
