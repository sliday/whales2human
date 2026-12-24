# The raw median removes two errors and one hit on calibrated calls

**Post-score correction for #2529.** Rebuild templates and rolling
thresholds after [excluding both sides of every 2 ms match](id-newcaller.md#which-recordings-count),
including conflicting names. The [fixed median](id-newreject-plan.md)
fails to maintain hits while reducing errors. The higher raw AUC
in [newglobal](id-newglobal.md) concerned within-date ranking.
The rolling cutoff also has to transfer between dates.

| Rule on 2,422 calls | Offers | Coverage | Hits | Errors | Enrolled errors | First date | Other missing | Precision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| #2333 |224|9.2%|61|163|96|41|26|27.2%|
| Raw median |1087|44.9%|129|958|616|253|89|11.9%|
| Relative median |835|34.5%|108|727|461|187|79|12.9%|
| #2333 and raw |169|7.0%|41|128|92|21|15|24.3%|
| #2333 and relative |170|7.0%|41|129|92|22|15|24.1%|

The sample contains 1,470 enrolled, 685 first-date and 267 other
missing calls. Of these, 341 lack two candidates and a further
194 lack two past scored return dates. Those 194 account for
19 hits and 33 errors under #2333. On 1,887 calibrated calls
#2333 yields 42 hits and 130 errors. Adding the raw condition
loses one hit on 5703 and prevents errors on 5722 and 6035.
Adding the relative condition loses a hit and prevents one
error. The standalone raw median gives 21 more hits and 231
more errors than the relative median at different offer volumes.

Across 56 equally weighted query dates, coverage / errors per
query are 15.1% / 10.0% for #2333, 36.8% / 30.7% raw and
30.0% / 25.5% relative. Precision averaged on issuing dates
only is 24.9%, 18.2% and 17.2% respectively (43, 44 and 43 dates).

## 2014–16

Across 957 calls on 13 dates, #2333 has 4 hits and 58 errors,
raw 17 and 534, relative 10 and 404. Raw misnames 186/386 first
appearances and 60/119 other missing calls. Label 5586 alone
supplies 163 raw errors and 106 relative on one date. Both
intersections retain all ten #2333 errors for 5586. Each yields
4 hits and 53 errors overall in this period. All five avoided
errors lack calibration. Neither extra cutoff removes any #2333
offer on 897 calibrated late calls.

## Reproduction and limits

Run `python3 -IB experiments/id_newreject.py ../inputs`.
The [script](id_newreject.py) uses the Dominica Sperm Whale Project
[S01](../SOURCES.md#s01-dominica-dialogues) catalogue. It fixes a
supplied type and count and scores all units together before updating
any history that day. Earlier enrolled scores include incorrect
nearest names. The median weights calls equally so a prolific
return can dominate. The current ID enters evaluation and subsequent
days' updates. Whole-day duplicate screening and historical label
availability limit prospective interpretation. No source verification
or independent replication. See [past thresholds per query](id-newreject-queries.csv)
and [summary by support, period, date, name and type](id-newreject-summary.csv).
