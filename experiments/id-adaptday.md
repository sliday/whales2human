# Can yesterday's predictions improve tomorrow's caller profile?

**No gain in forced identification.** The cautious update rule left all 137 known forced choices unchanged. With abstention, correct names rose from 97 to 99 at the same 116 names issued. After removing the true identity from enrollment, both rules still issued 57 false names. No discovery changes.

[Plan 1c5404b2d](id-adaptday-plan.md) · [Daily and individual results](id-adaptday.txt) · [Each decision](id-adaptday-decisions.csv) · [Independent replay](id-adaptday-check.txt)

## Chronological replay

Exploratory reuse of [#1754](id-pooledlag.md) and [#1802](id-tailgate.md). Unlike [#1570](id-adeonline.md) on short tracks, a name can acquire new references only at day end. Use 78 clips from 23 January 2005 for four names. Predict at clip end from median enrollment distance using peak lag and two pulse profiles. A selective name needs a 0.25 lead and a cost within that name's fixed 90th percentile leave-one-out radius. Neither score is a calibrated probability. This is a new rejection rule, so compare only matched rows here.

For feedback require a selective name and agreement within 4.41 samples between the dominant autocorrelation lags on odd and even clicks ([#1399](id-pulse.md)). Stability measures repeatability, which can include a stable reflection. For each updated name weight the previous distance function 75% and the mean distance to the day's accepted clips 25%. A name without additions keeps its previous function. Hold out each whole date and allow January 26 as the first update. In masked tests omit one name throughout and allow the missing animal's clips to receive and reinforce other names.

| Feedback | Known forced /137 | Correct / wrong selective | Masked /137 | Wrong updates / all |
|---|---:|---:|---:|---:|
|Frozen|109|97 / 19|57|—|
|Confidence and stability|109|99 / 17|57|12 / 98|
|Confidence only|110|100 / 18|57|18 / 118|
|Stability only|100|85 / 16|48|45 / 130|
|All unique winners|103|86 / 17|48|50 / 153|
|True labels on stable known clips|109|95 / 17|53|0 / 114|

The planned mean of forced accuracy over seven dates from February 1 through March 2 stayed at 68.59%, below the required three-point gain. Every date omission gave zero gain for the primary rule. Confidence alone gained 14.29 points on that mean, entirely from the only March 2 clip. Removing March 2 from evaluation leaves 109/136 forced hits for frozen, confidence alone and the primary rule. Dates share histories. These are descriptive sensitivities.

| 2005 date | Known | Forced both methods | Frozen correct / wrong | Updated correct / wrong | Wrong updates / all |
|---|---:|---:|---:|---:|---:|
|Jan 26|9|9|9 / 0|9 / 0|0 / 8|
|Feb 1|17|13|12 / 3|12 / 3|3 / 14|
|Feb 2|7|7|7 / 0|7 / 0|0 / 6|
|Feb 3|47|35|25 / 4|28 / 4|2 / 26|
|Feb 7|12|11|11 / 1|10 / 0|0 / 10|
|Feb 17|16|6|5 / 10|5 / 10|7 / 12|
|Feb 18|28|28|28 / 0|28 / 0|0 / 22|
|Mar 2|1|0|0 / 1|0 / 0|0 / 0|

IDs 5560 and 5561 accounted for all 12 incorrect updates and all forced misses (43/62 and 24/33 correct). IDs 5703 and 5727 had 28/28 and 14/14. Excluding both sides of shared audio using #1754 flags left 82 known queries. Forced hits were 67 for each rule. Selective outcomes changed from 62 correct and 12 wrong to 63 and 13. Omitting March 2 reversed the apparent clean-panel mean gain to −1.28 points.

Neither primary nor frozen issued on any of 16 clips from 5130. Only four came after its first day. Unrestricted and stability-only feedback each put all 16 into known profiles. Both primary and frozen issued on 8/13 absent clips per channel on 15 February 2007. The channels repeat the same events and 11 clips share one label. Treat these as stress tests. Labels can reflect acoustic evidence, and no caller is independently localized. No inference about recipients or learning follows.

## Checks and limitations

For each non-oracle method, withholding all later labels and reversing within-day order at every date prefix reproduced decisions. The [standard-library check](id_adaptday_check.py) independently recomputes distances, enrollment radii and geometric weights for 179 full-panel views and 137 masked trials. It shares the derived inputs. After seeing contamination we [specified](id-adaptday-audit-plan.md) deletion of just the 12 wrong additions while keeping the rest fixed. Clip 211 lost a correct name and 362 gained a wrong one. Forced hits stayed at 109. This privileged intervention cannot establish that wrong updates help. Test independent evidence distinguishing 5560 and 5561 before automating persistence.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0. Use the committed #1754 profiles and [split-click gaps](id-adaptday-quality.csv). Tested with Python 3.11 and NumPy 2.3.5 and 2.4.6. Run from repository root.

~~~sh
python3 -IB experiments/id_adaptday.py > ../scores.txt
cmp ../scores.txt experiments/id-adaptday.txt
python3 -IB experiments/id_adaptday_check.py > ../checks.txt
cmp ../checks.txt experiments/id-adaptday-check.txt
git diff --exit-code -- experiments/id-adaptday-decisions.csv
~~~

For raw inputs follow [#1754 replay](id-pooledlag.md#replay). To rebuild gaps from S01 and S07 clips 1–362 use NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. The historical scripts also run unrelated classifiers. Only split-click gaps enter this study, with clip and peak equality checked.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -IB -W ignore::FutureWarning experiments/id_adaptday_quality.py ../inputs
git diff --exit-code -- experiments/id-adaptday-quality.csv
~~~
