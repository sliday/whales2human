# Prior-only date stability keeps one purged hit in 150 known trials

On the four dates where every historical deletion is possible, #2130's .90 rule accepts 23 of 103 hidden labels in error. Requiring the same accepted name after every deletion reduces this to one, at the cost of 17 of 20 known hits. Removing historical components touching the hidden label leaves zero stable hidden errors and **one known hit**. The highest original scores at matched workload give identical counts in both histories. Neither reaches the planned five-error advantage or 25% recovery.

## Lost support

* January 23 has no earlier training data. Its four masks account for 78 hidden trials and 234 controls that were known only with future enrollment. None can be scored chronologically.
* January 26 has one prior date. Both masks can fit, but deleting January 23 empties the roster. Both histories give seven false names on nine hidden clips and withhold all nine known controls. Offline training additionally enrolls 5130. Counting unsupported deletions as successful rejection would conceal those seven errors.
* February 3, 7, 17 and 18 give nine masks, 103 hidden trials and 150 known controls. Every deletion retains every class, including after component removal. Allowing loss of rivals therefore adds no support. The same test clip can be a known control under several masks.

Across all five dates with earlier training, the original threshold gives 30 false names on 112 hidden clips, 20 hits, three wrong and 136 withheld on 159 known controls. Component removal gives 26 false, 14 hits, three wrong and 142 withheld.

## Matched deletion support

| Training | Gate | Hidden false /103 | Known right /150 | Known wrong | Known withheld |
|---|---|---:|---:|---:|---:|
| Earlier | .90 |23|20|3|127|
| Earlier | Stable |1|3|0|147|
| Earlier, purged | .90 |19|14|3|133|
| Earlier, purged | Stable |0|1|0|149|
| Other dates including later | .90 |26|30|2|118|
| Other dates including later | Stable |9|7|0|143|
| Other dates including later, purged | .90 |25|29|2|119|
| Other dates including later, purged | Stable |7|7|0|143|

The only unpurged stable error is 5560 clip 283 assigned 5561 on February 7. All three stable hits are 5560 clips 314, 319 and 320 on February 17 while hiding 5561. Score matching keeps 316 in place of 320. Purging leaves only 314 under either method. This concentration and the very small accepted set rule out useful evidence for a reliable newcomer detector.

Even February 18 has one future training clip in the offline replay. No scheduled held date has identical prior-only and all-other-day history. Training size, calendar composition, score calibration and number of deletion checks change together. The contrast cannot isolate the effect of extrapolating in time. Roster matching within February controls membership alone. Earlier labels are assumed available. The six held days exclude first-day 5130 as a query, and intentional masks are distinct from natural arrivals.

## Reproduction and overlap

Verified the original #2130 scores and matched control on all 583 slots and both all-date histories against audioindependence 6f8401570. Reused PCM components never cross dates. Adaptday used median distances. Pcmpast, forwardaudit, galleryjack and refitconsensus studied pair scores or gallery effects. This chronological replay refits #2130's direct scaled classifier including each training-day deletion. There is no independent source verification or prospective deployment test.

[Plan](id-audiopast-plan.md) · [Code](id_audiopast.py) · [Folds](id-audiopast-folds.csv) · [Decisions](id-audiopast-queries.csv) · [Dates, masks and availability](id-audiopast-summary.csv) · [Checks](id-audiopast.txt)

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiopast.py ../inputs experiments | diff - experiments/id-audiopast.txt
git diff --exit-code -- 'experiments/id-audiopast-*.csv'
```
