# Reciprocity removed five of six wrong-minute offers and lost one time match

Post hoc [plan](id-hydromutual-plan.md) · [Code](id_hydromutual.py) · [Decisions](id-hydromutual-decisions.csv) · [Files and clocks](id-hydromutual-summary.csv)

**The planned descriptive screen passed.** Requiring the winning
B peak to prefer its A query reduced wrong-minute offers in each
stage and date. On intact recordings it retained at least as many
time agreements as a forward gap ranking at equal volume per file.
The only advantage over matched volume was one event in June.
Only six replacement offers existed to reject. No independent
replication or source identification follows.

Keep the [hydrocontext](id-hydrocontext.md) prior-peak normalization
and forward relative gap above 0.20457400070136805. Every original
A peak competes for the reverse nearest neighbor, including forward
abstentions. The secondary rule requires the same gap cutoff both
ways. Use the same [wrong minutes](id-hydrodecoy.md) and reduced
B pools as before. No clock information enters reciprocal ranking.

## Intact time agreements / offers

| Stage and date | Queries | Forward | Reciprocal | Gap at same volume | Both gaps | Gap at both volume |
|---|---:|---:|---:|---:|---:|---:|
| Later May 12 |420|5 / 9|4 / 5|4 / 5|2 / 2|2 / 2|
| Later June 13 |218|34 / 35|34 / 34|34 / 34|34 / 34|34 / 34|
| Next May 12 |222|0 / 3|0 / 1|0 / 1|0 / 0|0 / 0|
| Next June 13 |89|26 / 27|26 / 26|25 / 26|26 / 26|25 / 26|

Reciprocity rejected one May time agreement and preserved both
June sets. It rejected the sole wrong linked offer in next May.
Two remaining reciprocal offers in May lacked timing references.
The secondary reverse cutoff lost two more May agreements.
The local and fixed clock references gave identical counts here.

## Wrong-minute false offers / refusals

| Stage and date | Forward | Reciprocal | Both gaps |
|---|---:|---:|---:|
| Later May 12 |2 / 418|1 / 419|0 / 420|
| Later June 13 |1 / 217|0 / 218|0 / 218|
| Next May 12 |1 / 221|0 / 222|0 / 222|
| Next June 13 |2 / 87|0 / 89|0 / 89|

The surviving reciprocal offer paired 09:57 with 10:05 on May 12.
Its forward gap was 0.2282 and reverse gap 0.0533. Every answer
on a substituted minute is incorrect for exact event retrieval.
Equal-volume controls necessarily have the same false counts there.
The comparison reflects rejection at a fixed threshold. Reused
instruments, minutes and repeated candidates limit extrapolation.

## Replay

Use [hydrocontext](id-hydrocontext.md) WAVs, versions and temporary
directory with the two manifests. Jankauskaite et al.,
[HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

```bash
python3 -IB experiments/id_hydromutual.py ../inputs/externalpanel/wav \
  "$tmp/id-hydroblind-hashes.txt" "$tmp/id-hydrohold-hashes.txt"
git diff --exit-code -- experiments/id-hydromutual-*.csv
```

Optional final arguments specify the hydrocontext and hydrodecoy
decisions CSVs in that order. The script verifies forward gaps,
winners and decisions for all 1898 cases and checks reverse
uniqueness against the forward distance matrix. A second run
produced byte-identical tables.
