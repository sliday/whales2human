# The same day's photo count did not beat a substitute date

[T-2133](https://github.com/DenisSergeevitch/whales2human/pull/2133) · [Plan c6a82c7c8 and amendments](id-labelselection-plan.md) · [Results](id-labelselection-results.txt) · [Daily losses](id-labelselection-days.csv)

**Retire the proposed date-specific feature.** Among 72 held dates
with alternative rosters, the number of photographed members of the
listed unit reduced squared loss by 2.25%, below the required 5%.
Replacing it with counts from other dates of the same unit and year
performed slightly better. This measures selection into a catalogue
field. It does not identify a caller or show that an animal was absent.

## Date-level test

[PR #2131](https://github.com/DenisSergeevitch/whales2human/pull/2131)
tested names conditional on being labeled. [#764](../theories/current/anonymous-rhythm.md)
found clustering of IDN assignments in archive order. Here the target
is whether each historical entry has a positive integer IDN. Of 4,930
entries, 426 lacked an eligible unit and another 25 had no eligible
photo that day. Of 4,479 included entries on 80 dates, 1,623 have
unambiguous names. We retain repeated entries because the prediction
concerns annotation. No inference treats them as independent sounds.

At day end, supply calendar year, unit, coda type, click count, two
photo-effort and two catalogue-volume measures. Fit a ridge linear
probability model holding out the entire date. Compare adding the
number of distinct photographed animals assigned to the listed unit.
The current-day count is never used in fitting that day's model.
The alternative uses every other eligible date of that unit and year,
averaging losses over substitutions. Average rows within each date
then dates equally. Lower is better.

| Panel | Dates | Rows | Base | Add count | Substitute |
|---|---:|---:|---:|---:|---:|
| Eligible |80|4479|0.09895|0.09873|—|
| Matched, ten units |72|4060|0.09211|0.09004|0.08903|
| Matched, ambiguous strings excluded |72|4044|0.09370|0.09148|0.09051|

Substitution can change the count for 3,880 matched rows. Removing
2009 or 2010 from the average reverses the small all-date gain.
Evaluating through 2010 gives 0.10003 versus 0.09975. The date split
shares units, years and animals across training and evaluation. Records
with photographs are selected observations and do not establish which
animals were available when a coda was recorded.

## Later membership information

The unit supplement lists 55 individuals but no annual membership
table. Of the 1,623 positives, 57 lack a unit lookup and zero have
contradictory unit codes. The main rule uses only IDs photographed
on each day but assumes the later table's assignments apply then.

After scoring, we [specified](id-labelselection-plan.md) a full-year
holdout at 12f3d895c. Fit on 1,814 earlier entries and test on 2,549
entries from 36 dates in 2010. Restricting the roster mapping to the
16 individuals with prior named support in that unit improved loss.
A further control at a4a6097ba again favored substituted dates.

| 2010 mapping | Base | Add count | Substitute |
|---|---:|---:|---:|
| Published units |0.14221|0.13792|0.13867|
| Prior support only |0.14221|0.12795|0.12359|

The substitute retained its advantage for prior support after every
date omission. That count can encode unit context or historical label
availability without measuring a same-day effect. No independent
localization or recipient prediction follows.

## Replay

Credit DSWP and Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues)
(CC BY 4.0), Konrad, Frasier, Whitehead and Gero
[S1663B](../SOURCES.md#s1663b-dominica-photographs) (CC0), and Konrad,
Gero, Frasier and Whitehead [S1054K](../SOURCES.md#s1054k-unit-association-history)
(CC BY 4.0). Use S01/DominicaCodas.csv, the [photo workbook](https://zenodo.org/records/4937636)
as independentset/photo.xlsx and [rsos180914_si_002.xlsx](https://ndownloader.figshare.com/files/12856721)
as independentset/units.xlsx under ../inputs. Maps use the same hashes
as [#1645](../theories/current/unit-drift.md). Tested on Python 3.11,
NumPy 2.3.5 and openpyxl 3.1.5.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_labelselection.py ../inputs | cmp - experiments/id-labelselection-results.txt
git diff --exit-code -- experiments/id-labelselection-days.csv
~~~

[Separate aggregation](id-labelselection-check.txt) uses the daily loss
table to recompute the primary and unambiguous panels, the counts of
movable controls and the sensitivities to omitting each year. It does
not independently fit the models.

~~~sh
python3 -IB experiments/id_labelselection_check.py | cmp - experiments/id-labelselection-check.txt
~~~
