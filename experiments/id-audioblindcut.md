# The zero outsider count disappears when the query times are withheld

The [planned](id-audioblindcut-plan.md) frozen-cutoff check fails. Searching only the query gives **77 false accepts on three clips** and reduces native peak hits from 595 to 328. All these false accepts occur on February 3. Clips 256 and 257 account for 52 and 19. Neither search recovers any original mark within 88 samples, and both strongest lags move from 148 to 150 samples. Clip 241 accounts for six more, with three recovered marks and a shift from 150 to 148.

Each cell gives the number of decisions followed by distinct query clips in parentheses. One clip can enter several columns under different candidate pairs. The broad panel has 982 member and 771 outsider slots from 21 queries and 48 reference clips on two evaluation dates.

| Feature and search | Hits | Wrong member | Member held | False outsider | Outsider held |
|---|---:|---:|---:|---:|---:|
| Peak, supplied times |595 (14)|0|387 (19)|0|771 (21)|
| Peak, query |328 (6)|0|654 (21)|77 (3)|694 (19)|
| Peak, references |229 (11)|61 (9)|692 (21)|57 (8)|714 (21)|
| Peak, both |124 (6)|37 (9)|821 (21)|78 (9)|693 (21)|
| Profile, supplied times |794 (19)|10 (3)|178 (16)|300 (16)|471 (21)|
| Profile, query |663 (17)|5 (2)|314 (16)|333 (16)|438 (19)|
| Profile, references |441 (18)|212 (14)|329 (19)|331 (18)|440 (19)|
| Profile, both |376 (15)|114 (11)|492 (19)|287 (16)|484 (21)|

For peak query search, 291 hits disappear and 24 appear. Searching both sides increases peak winner ties from 28 to 176. The fully searched profile accepts 13 fewer outsiders than marked profile while losing 418 net hits and adding 104 net wrong member assignments. On February 7, only two clips are queried. Searching all roles yields nine peak hits, four wrong member names and four false outsider offers on that day.

## Unmixed panel

Only six query clips on February 3 and 13 reference clips supply 34 eligible decisions. The following entries are counts.

| Search | Peak hits / wrong / member holds | Peak false / outsider holds | Profile hits / wrong / member holds | Profile false / outsider holds |
|---|---|---|---|---|
| Supplied |11 / 0 / 2|6 / 15|11 / 0 / 2|19 / 2|
| Query |12 / 0 / 1|15 / 6|11 / 0 / 2|18 / 3|
| References |13 / 0 / 0|7 / 14|10 / 1 / 2|19 / 2|
| Both |5 / 1 / 7|15 / 6|10 / 1 / 2|11 / 10|

Searching all roles produces false accepts on five distinct outsider clips for peak and two for profile. There are no technical search failures in either panel. Another 1,874 broad and 35 unmixed slots lack historical calibration. They are excluded from refusal counts.

This isolates applying existing medians to changed features. A separate historical calibration using only blind peaks would test how much reflects score distribution shift. Clip boundaries, count and the two candidates are supplied. Original timing still defines cohort eligibility. Outcomes cannot validate detection or physical source attribution.

## Replay

[Code](id_audioblindcut.py) · [Peak changes](id-audioblindcut-clips.csv) · [Individual decisions](id-audioblindcut-trials.csv) · [Totals and date, name and clip breakdown](id-audioblindcut-summary.csv). The replay verifies the selected five peaks against audioblindpulse 55cb16dfe for all 76 files in the original slot inventory, checks marked #1754 features and reproduces all calibrated decisions from audiopeakcut e169736df before replacement. Use the [main inputs](id-audioabsent.md#local-verification) and save [the #2539 peak table](https://github.com/alitsvin/whales2human/blob/b643d426f4484acc355232a1f7e81ed199819e9a/experiments/id-audioblindpulse-clips.csv) as `../inputs/id-audioblindpulse-clips.csv`.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioblindcut.py ../inputs experiments/id-audiopeakcut-slots.csv ../inputs/id-audioblindpulse-clips.csv ../inputs/id-audioindependence-components.csv
```
