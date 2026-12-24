# Shape never keeps just the correct offer in 31 paired trials

A useful veto would accept the correct intact offer and refuse
the wrong one on the same clip when its name disappears. Of
137 returning clips, [#1802](id-tailgate.md) correctly names 72.
Hiding their label produces 35 wrong replacements and 37 refusals.
Another 11 masked errors follow intact errors and 20 follow intact
refusals. Thus only 35 of the 66 masked errors address this question.

## Which acoustic step enables replacement?

All 35 are exchanges between 5560 and 5561. Keeping the backup
candidate fixed, with its original member check, gives these counts
passing the negative rank test.

| Calibration negatives for backup | .10 / 4 | .10 / 3 |
|---|---:|---:|
| Original |1|1|
| Hidden label removed |0|35|

For 34 clips both changes are necessary. The exception, clip 292,
already passes with the original negatives. After removal the
only remaining negatives for either backup are 21 examples of
5703 plus 16 of 5727. Every accepted replacement beats all 37,
giving 1/38, strictly above .025. With that roster the stricter
cutoff is unattainable. The old-list calculation is diagnostic
only. No hidden name enters the masked prediction.

## Timing support and decisions

Four 8i clips, including 292, lack complete count support on both
sides. All 31 remaining pairs have five clicks. No pair has every
candidate in the same manual category. Twenty-four have a genuine
same-category competitor for each acoustic winner under both
rosters. The other seven comprise five 5R1 and two 5-NOISE.

| Selection | Right only | Both | Neither | Masked only |
|---|---:|---:|---:|---:|
| Shape |0|5|21|5|
| Acoustic at shape quotas |1|6|21|3|
| Duration |2|3|26|0|
| Acoustic at duration quotas |7|0|23|1|
| Shape, unmixed tests |0|3|7|5|
| Acoustic at unmixed shape quotas |1|3|7|4|
| Duration, unmixed tests |1|2|12|0|
| Acoustic at unmixed duration quotas |4|0|11|0|

Shape favors 5727 in both rosters for 21 clips. For five catalogue
5561 labels it switches to 5560, exactly the wrong acoustic
replacement. For five 5560 labels it already favors 5561 before
masking, retaining only the false name. On the 24 comparable
1+1+3 trials it accepts both three times and neither 21 times.
The ten 5703 agreements studied in audioanchor never enter this
paired sample. Duration also fails to improve on matched acoustic
selection.

| Shape by February date or hidden name | Pairs | Both | Neither | Masked only |
|---|---:|---:|---:|---:|
| 1 |4|0|4|0|
| 2 |4|2|2|0|
| 3 |15|1|14|0|
| 7 |3|0|1|2|
| 17 |5|2|0|3|
| 5560 |14|0|9|5|
| 5561 |17|5|12|0|

## Replay and scope

[Plan 96e0c41a3](id-audiopaired-plan.md) · [Code](id_audiopaired.py)
· [Acoustic decomposition](id-audiopaired-audit.csv)
· [Paired decisions](id-audiopaired-pairs.csv) · [Summaries](id-audiopaired-summary.csv)

Run `python3 -IB experiments/id_audiopaired.py ../inputs`
with S01, local #2141 edges and the included vote ledger from
488e5c9cb. The script rechecks its timing decisions for paired
clips and all daily acoustic quotas against the pinned ledger.
Each control keeps the cheapest acoustic offers within date,
channel and roster at its veto's total volume **before** selecting
paired clips. Volumes within the selected subset may differ.
Training remains January 23 throughout. The S01/S07 recordings
(Sharma et al., Paradise et al. and DSWP, CC BY 4.0) reuse audio
and catalogue evidence. This retrospective paired check conditions
on two issuance outcomes and known labels. It cannot estimate a
field error rate or independently confirm identity.
