# All 39 false names survived every reference-day deletion as winners

[T-2130](https://github.com/DenisSergeevitch/whales2human/pull/2130) · [Plan 5b17613e8](id-blockreject-plan.md) · [Results](id-blockreject-results.txt) · [Decisions](id-blockreject-decisions.csv)

**Retire the whole-day veto.** Requiring the winning name and a score of
at least .90 after every single training-day deletion retained only
17 of 393 correct-name opportunities. At that workload, selecting by
the initial score alone retained 16. False assignments on missing labels
fell from 39 to 10, versus 11 at equal workload.

## Six held dates

Repeat [#1407](id-unknown.md) with its 231 S01/S07 clips, 142/190 intact
forced hits and 39/190 missing-label errors. Unlike the single-day
[#2128](https://github.com/DenisSergeevitch/whales2human/pull/2128)
test, fit a scaled logistic model combining catalogue rhythm and pulse
profiles. Omit the full test date and one name present that day, retaining
other dates including later ones. At clip end compare the original
threshold with a rule requiring the same accepted name after separately
dropping each remaining date and refitting. The offline control takes
the same number of highest original scores within each date and roster.

| Rule | Missing errors /190 | Known hits /393 | Known wrong | Known withheld |
|---|---:|---:|---:|---:|
| Original .90 |39|124|2|267|
| Every deletion passes .90 |10|17|0|376|
| Highest 27 original scores within matched quotas |11|16|0|377|
| Same winner regardless of refit score |39|94|2|297|
| Highest 135 original scores within matched quotas |38|95|2|296|

Each clip is missing once and serves as a known control under every other
omission on its date. January 23 supplies 234 known trials. Averaging
known outcomes within clip first gave 26.58% correct for the original
threshold, 4.39% after deletion and 4.12% at matched coverage. Even on
the trial measure, 17/393 fell well below the 25% floor. The 10 missing
errors all involved withholding 5560 from training. Clip 230, for
example, received 5561 at .942 and retained that name through every
deletion. Omitting February 3 erased the one-case advantage. Omitting
any other date left one fewer false name, below the required five.
Dropping both sides of shared audio flagged in [#1754](id-pooledlag.md)
left 111 missing and 193 known trials. Both rules then made two missing
errors and recovered 11 known names.

## What the veto actually measures

[Diagnostic plan 8dbc7edf6](id-blockreject-winner-plan.md) · [Results](id-blockreject-winner.txt) · [Decisions](id-blockreject-winner.csv)

After seeing low coverage, keep .90 on the original fit and require
only the same winner on refits. All 39 initial false names remained
winners. Every one of the 29 avoided false names in the primary analysis
therefore depended on the refit score threshold. The weaker rule lost
30 correct names, all on January 23. Even after excluding shared audio
it retained every initial missing error (14/14).

These reused folds share training recordings and test queries. Caller
labels can reflect acoustic evidence. No independent localization, new
animal detection or listener response follows. A useful next test needs
verified callers absent from enrollment across independent dates.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use the committed [#1754 features](id-pooledlag.md#replay) and
[locator map](s07-join-audit/clip-rows.csv) with ../inputs/S01/DominicaCodas.csv.
Hashes are checked before scoring. The six held dates are listed in the
plan. The 41 other labelled rows outside the 190 held clips can enter
training. Tested with Python 3.11, NumPy 2.4.6 and scikit-learn 1.7.2.
The [separate recount](id-blockreject-check.txt) uses the standard
library on both decision logs.

~~~sh
python3 -IB experiments/id_blockreject.py ../inputs | cmp - experiments/id-blockreject-results.txt
python3 -IB experiments/id_blockreject.py ../inputs --winner | cmp - experiments/id-blockreject-winner.txt
git diff --exit-code -- experiments/id-blockreject-decisions.csv experiments/id-blockreject-winner.csv
python3 -IB experiments/id_blockreject_check.py | cmp - experiments/id-blockreject-check.txt
~~~
