# The interval guard increases false outsider offers on common support

With both queries and references searched, the frozen #2540 peak
cutoffs issue **78 false outsider names by height versus 44 with
interval constraints**. But 42 of the height errors involve January
23 references with no earlier rhythm history. On 1,021 slots where
both searches work, the guard raises false offers from **36 to 44**.
It removes 15 and adds 23. Correct member choices rise from 103 to
161 and wrong ones fall from 16 to eight. All common slots are from
February 3. The [planned](id-audioguardreject-plan.md) test fails.

| Broad search | Slots | Hits, height to guard | Wrong members | False outsiders |
|---|---:|---:|---:|---:|
| Query only |1,753|328 to 328|0 to 0|77 to 77|
| References only, all |1,753|229 to 294|61 to 15|57 to 0|
| References only, common |1,021|193 to 294|28 to 15|0 to 0|
| Both, all |1,753|124 to 161|37 to 8|78 to 44|
| Both, common |1,021|103 to 161|16 to 8|36 to 44|

The 732 guard search failures comprise 640 slots with no earlier
history and 92 with an incomplete cut on clip 172. All 70 February 7
slots fail, 62 without history and eight with that incomplete cut.
Searching both sides, the guard withholds 813 members and 727
outsiders across all calibrated slots, including these failures.
On common support it withholds 441 members and 367 outsiders.
Dropping 5560 from every role leaves only 41 common slots, with
zero issues for either search.

## Reused queries

With only queries searched, both methods make the same 77 outsider
errors on clips 241, 256 and 257 (6, 52 and 19). With both sides
searched, all common false offers involve just 256 and 257. Their
counts change from 26 to 34 and 10 to 10 respectively. The other
seven clips with height errors lose those errors through missing
history. Each slot is a query against one candidate pair.

In the 34 unmixed slots, searching both sides yields five hits
under either rule, one versus zero member errors and 15 versus
eight false outsiders. Fourteen slots lack prior reference history.
On the remaining 20 both rules give five hits and the same eight
outsider errors on clips 241–244. The seven avoided errors all
involve one clip, 216. No identity or field rejection claim follows.
A stronger test needs multiple evaluation dates with adequate
history for every reference.

## Replay

[Code](id_audioguardreject.py) · [Search support](id-audioguardreject-inventory.csv) · [Decisions](id-audioguardreject-trials.csv) · [Counts by date, role and clip](id-audioguardreject-summary.csv)

The 1,874 broad and 35 unmixed uncalibrated slots stay outside
refusal counts. The script reproduces original marked and height
actions in audioblindcut 57dbfd5a9, verifies limits before and after
screening 8,719 rows and checks overlapping interval selections
against [audiorhythmguard clips](https://github.com/alitsvin/whales2human/blob/5a833b671ca2eef5c6fc4c523a1ed34c20884b20/experiments/id-audiorhythmguard-clips.csv) (save in `../inputs/` as supplied by #2542) 120984b4a. Cutoffs come from audiopeakcut
e169736df. Credit to the Dominica Sperm Whale Project via Paradise
et al. [S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardreject.py ../inputs
```
