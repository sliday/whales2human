# A short-lag shape lead depends on how calls are weighted

[Plan 170e5c6df](id-pairearly-plan.md) · [Code](id_pairearly.py) · [Dates and names](id-pairearly-days.csv) · [Summary](id-pairearly-summary.csv) · [Post hoc plan 5a9863ab1](id-pairearly-null-plan.md) · [Reassignments](id-pairearly-null.csv)

**Only three dates support the 365-day comparison.** Among 282
historical J 1+1+3 calls from [S01](../SOURCES.md#s01-dominica-dialogues),
118 lack a recent matching name and 23 have their name alone.
On the other 141 calls the planned equal-name-within-day then
equal-day score favors shape 60.19% to 36.28% (uniform 30.56%).
The lead ranges from 20.34 to 30.90 points after deleting each test
date with predictions fixed. Giving each ID equal weight after
averaging its dates yields 54.57% vs 39.47%. **By call count the
ordering reverses**, 77 vs 79 hits. The #2333 gate keeps 31 right
and 15 wrong shape offers versus 65 right and 46 wrong by duration.

| Test date | Known names with rivals | Shape hits | Duration hits |
|---|---|---:|---:|
| 2008-05-04 | 5978, 5979, 5981 | 36/51 | 35/51 |
| 2009-01-31 | 5978, 5979, 5981 | 32/77 | 39/77 |
| 2010-04-13 | 5981 | 9/13 | 5/13 |

For 5981 shape gets 3/3 then 7/12 on shared dates where duration
gets zero. For 5979 shape goes from 27/29 to 0/16. Supplying
two candidates alone gives 50.24% shape vs 52.79% duration for
5978/5979. Shape leads in both supplied pairs involving 5981.

## Two shared dates

Shape scores 55.67% and duration 35.20% against expected 32.07%
under within-day reassignment of known name blocks. A post hoc
enumeration reaches or exceeds observed shape on 3/36 assignments
and its advantage on 5/36. The second date reuses training calls
from the first. These are descriptive ranks conditional on fixed
predictions. They cannot establish independence or caller identity.
The 5981/5987 late pair has no shared competitive early test day.

## Change reference history

On the same 141 calls, cumulative templates restricted to recent
names yield 37.75% vs 26.49%. Restoring older names leaves both
scores unchanged. Seven of the net six additional rolling shape hits
come from 5981 on April 13 (2 to 9). The other two dates combined
lose one hit. Using all cumulative competitive queries gives 34.97%
vs 22.75% on 232 calls across seven dates. Uniform guessing there
gives 33.33%. The short-lag result meets the planned descriptive
screen but is too dependent on a few name-days to generalize from
these reused Dominica Sperm Whale Project recordings.

Run `python3 -IB experiments/id_pairearly.py ../inputs`.
