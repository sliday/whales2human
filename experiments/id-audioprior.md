# The prior median trades fewer false names for unstable retention

Exploratory local replay for @alitsvin. The [frozen test](id-audioprior-plan.md) fails. The distance gate kept more hits only with full features and unpurged history. On February 18 alone it removed 24 of the net 34 hidden errors in that comparison. Removing that evaluation date reverses the hit advantage (63 versus 64). Removing February 2 from calibration alone leaves 206 eligible slots and raises accepted known mistakes to 15 versus 11 for probability.

Of 271 slots per history and feature set, January 26 lacked two earlier forecast days (9 known and 9 hidden slots). All rules withhold these 18. The four remaining 2005 dates cover 103 distinct clips, repeated across nine masked trials with 150 known slots and 103 hidden. The table counts accepted correct, accepted wrong known, accepted hidden and total refused including unavailable, in that order. Forced applies on available slots only.

|History and features|Forced|Probability ≥ .90|Probability median|Nearest score median|
|---|---|---|---|---|
|Raw full|122 / 28 / 103 / 18|20 / 3 / 23 / 225|83 / 15 / 74 / 99|88 / 9 / 40 / 134|
|Purged full|120 / 30 / 103 / 18|14 / 3 / 19 / 235|83 / 14 / 69 / 105|78 / 10 / 36 / 147|
|Raw profile|122 / 28 / 103 / 18|21 / 1 / 28 / 221|89 / 20 / 64 / 98|71 / 7 / 54 / 139|
|Purged profile|118 / 32 / 103 / 18|17 / 1 / 22 / 213|88 / 20 / 64 / 99|74 / 11 / 56 / 130|

Even the direction of hidden errors depends on dates for profile alone. Without February 3 the distance rule accepts seven more hidden slots in raw and nine more in purge. The .90 gate retains few correct answers. Equal calibration availability does not imply equal acceptance rates. Distances depend on a changing reference bank and historically fitted scaling. This simulation assumes historical annotations become available after each day. Real label delays, ambiguous callers and shared PCM preclude a deployment claim. A useful next test would freeze the reference bank through calibration and evaluation on independent dates to isolate gallery drift.

## Replay

The [script](id_audioprior.py) checks all 1,084 winners, roles and scores against audiosupport 373c99240 within 1e-10 and checks that components from audioindependence 6f8401570 stay within dates. See [rolling predictions](id-audioprior-forecasts.csv), [thresholds and decisions](id-audioprior-slots.csv) and [totals, days and exclusions](id-audioprior-summary.csv). The omit_cal rows change only the median pool. The omit_eval rows change only evaluation membership. Both keep fits fixed.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioprior.py ../inputs experiments/id-audioindependence-components.csv experiments/id-audiosupport-scores.csv
```
