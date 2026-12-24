# A retrospective photo veto keeps all 164 hits but misses most open errors

The day-end veto removes 28 of 247 wrong #2333 offers and no hits on 2,676 named S01 calls across 56 dates. Uniform thinning of the same size removes 27.9 errors in expectation. Photo lists stand out for preserving hits. They leave 171 of 180 false offers on calls whose recorded name was absent from the historical gallery.

| Rule | Hits | Wrong | Of which open | Equal-date hits / calls | Equal-date wrong / calls |
|---|---:|---:|---:|---:|---:|
| Full |164|247|180|7.46%|6.04%|
| Veto |164|219|171|7.46%|4.88%|
| Uniform veto |130.62|219.10|163.77|6.44%|4.88%|
| Fixed, ≥2 survivors |117|205|157|6.03%|4.36%|
| Uniform fixed |107.12|203.02|154.27|5.72%|4.28%|

Among 230 named calls on 14 dates where a competitive gallery shrinks to one, full gives 47 hits and 33 errors. Veto keeps 47 and 14. All 14 extra errors versus fixed are open. Unit F accounts for 28 recovered hits and 11 errors, U for 19 and two, J for zero and one. Of 1,066 open calls on 39 dates the mean daily error rates are 9.00% full, 8.07% veto, 6.40% uniform veto and 5.79% fixed. Unit A alone contributes 138 unchanged open errors. On another 5,169 unresolved calls, full, veto and fixed offer 390, 343 and 318 names respectively. Accuracy there is unknown.

Through 2010 veto keeps 141 hits and removes 23 errors. Later it keeps 23 hits and removes five, leaving 151 errors. Dropping each evaluation date in turn with history fixed, veto recovers 34–47 hits at 7–14 extra errors versus fixed. Dropping each unit gives 19–47 and 3–14. Versus uniform veto the hit advantage remains positive by counts and daily means, while total error differences cross zero under both omission schemes. Excess open errors persist in both. Calls share histories and photo lists. These are descriptive contrasts.

## Selection and equivalence

Replay sightfilter ffcb988c9 with identical input hashes and screens. No eligible 9999 occurs. For each supplied unit, type and click count, average normalized intervals first within ID and date then across earlier dates. Require two or more historical IDs and a unique Euclidean nearest template within its strict half-distance to the closest historical rival. Veto only checks whether this offer appears on the full S1663B date list of positive IDs excluding class M. No replacement is allowed. The predictor receives no query ID. Labels enter scoring and subsequent history only.

By triangle inequality, a point strictly within any such ball is closer to its center than to every other historical center. Removing competitors cannot create a hit inside a different fixed ball. With at least two survivors, applying fixed balls after filtering thus equals vetoing the original offer. At one survivor only veto can keep it. Neither issues on a historical singleton. No exception arose with squared-distance tie tolerance 1e-12 across observed lists and 20,890 call-subset checks. As in sightfilter, enumerate every size-k subset of m historical IDs where k is the photo intersection size. Each original offer survives uniform veto with probability k/m. These expectations preserve roster size, without conditioning on truth or matching issued counts.

Whole-day sightings may follow calls and share evidence with recorded identities. Supplied unit and type are assumed available. Presence does not establish caller identity. Results cannot establish prospective performance.

## Local replay

From the repository root with the inputs listed in [the inventory](id-sightfilter.md), run

```sh
python3 -IB experiments/id_sightveto.py ../inputs experiments/id_sightfilter.py | diff - experiments/id-sightveto.txt
git diff --exit-code -- experiments/id-sightveto-summary.csv
```

See [plan](id-sightveto-plan.md), [script](id_sightveto.py), [counts and daily means](id-sightveto-summary.csv) and [omission ranges](id-sightveto.txt). Each rate uses the corresponding panel's calls as denominator within each date.
