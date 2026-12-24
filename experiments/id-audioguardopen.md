# The historical gallery substitutes 5561 in all three missing-name cases

Without the two supplied names, the full historical gallery gives
eight correct rosters, three wrong and two withheld. Every error
is on February 1, when 5130 has no earlier template. All three
decisions select 5560 and 5561. The planned open identification
criterion fails, including with unmixed history.

[Plan](id-audioguardopen-plan.md) · [Galleries](id-audioguardopen-galleries.csv) · [Decisions](id-audioguardopen-pairs.csv) · [Summary](id-audioguardopen-summary.csv)

| History or control | Correct sets | Wrong sets | Held | Assigned marks | Complete series | Both complete |
|---|---:|---:|---:|---:|---:|---:|
| Supplied names |10|0|3|47|5|1|
| All earlier |8|3|2|40|3|0|
| Remove conflicting marks' clips |8|3|2|40|3|0|
| Unmixed earlier |10|3|0|59|6|1|

The 12 matches in the three wrong rosters all come from the
available name. They explain the unmixed gain over the supplied
control, which abstains when a name is absent. Among the ten
supported pairs, full history retains 28 of 47 matches. On the
eight issued it reproduces the supplied orientation's 28 exactly.
Unmixed history retains all 47.

## One roster per date

| February date | Actual names | All earlier | Unmixed earlier | Assigned marks all / unmixed |
|---|---|---|---|---:|
| 1 |5130, 5560|3 wrong|3 wrong|12 / 12|
| 2 |5130, 5561|1 correct|1 correct|7 / 7|
| 3 |5560, 5561|7 correct|7 correct|21 / 21|
| 7 |5560, 5727|2 ties|2 correct|0 / 19|

February 1 offers 5560, 5561 and 5727. All later galleries also
include 5130. On February 7 both first groups peak at 149, exactly
between 5561 at 148 and 5560 at 150. The unmixed 5561 template
moves to 147.5 and resolves the ties toward 5560. Excluding that
day leaves identical primary totals across screens, 8 correct and
3 wrong rosters with 40 matches and no complete pair.

## Third-name controls

Adding one distractor at a time to supported true pairs gives
18/20 correct sets plus two ties under full history and 20/20
under unmixed history. Replacing either true name by that distractor
produces 24/40 false issues under full history and 25/40 unmixed.
Removing one true name from the full candidate list gives 10/20
and 13/20 false issues respectively. These repeated challenges
reuse ten partitions. The rule knows that two distinct names are
required and lacks a distance cutoff. A useful next test would
evaluate rejection on independently recorded missing-name cases.
These are catalogue comparisons without physical speaker verification.

## Replay

[Code](id_audioguardopen.py) checks every supplied orientation
against audioguardorient a317be2ab and independently verifies
cost ties using exact fractions. Other local inputs are
audioguardpartition b80deac60, audioguardassign 92351bd77,
audioguarddual fc5950989, audioguardduplicate f278ebda7 and
audiopeakcut e169736df. Credit to the Dominica Sperm Whale
Project via Paradise et al. [S07](../SOURCES.md#s07-wham-clips)
and Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardopen.py ../inputs
```
