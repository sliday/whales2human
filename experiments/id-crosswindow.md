# T-2137. Both halves can agree on the wrong catalog name

**Failed.** With the true name removed, early and late votes left
49 false assignments in 137 masked queries versus 45 for confidence
at equal coverage per date and roster. The excess stayed at two to
four after dropping any one test day. Removing both sides of exact
PCM overlaps and rebuilding references left 32 versus 30 in 82.
This is a stress test of [#1802](id-tailgate.md) under the
[#2111](https://github.com/DenisSergeevitch/whales2human/pull/2111)
gate. These 2005 clips have been studied repeatedly.

## What changes when the name is present?

| Panel and rule | Correct | Wrong among known | Masked false |
|---|---:|---:|---:|
| All, original |97|19|57|
| Early and late |81|7|49|
| Matched confidence |74|14|45|
| Alternating |83|14|54|
| Matched to alternating |82|15|53|
| Exclude shared PCM, original |62|12|38|
| Early and late |55|4|32|
| Matched confidence |52|7|30|
| Alternating |55|10|34|
| Matched to alternating |55|10|34|

The original rule already rejected all 16 genuinely absent 5130
clips (three after exclusions). Masked errors are the subset of
issued answers whose true name was withheld. Matching on total
issues within date and roster allows these errors to differ. For
5560 the count was 30 versus 28, for 5561 it was 19 versus 17,
and for the other two names both counts were zero.

Four of the seven extra correct answers with the complete bank came
on February 17. After seeing this, we [specified](id-crosswindow-control-plan.md)
a second comparison matching the number of each issued name within
date and roster. The gain disappeared. Confidence got 82 of 88 right
versus 81, with two versus three 5560↔5561 swaps. Masked errors tied
at 49. After PCM exclusions both got 55 of 59 right, with 31 versus
32 masked errors. No day deletion favored the split on full-roster
hits under this control. The change in which names get issued can
account for the apparent benefit. This retrospective diagnostic
uses quotas derived from the split itself.

## Test and limits

[Plan](id-crosswindow-plan.md) in 05d5baa68 with extraction details
in 169a8d8cf. Use 78 Jan 23 clips for four reference names and 153
later clips for testing. Exclusion leaves 41 and 85. The original
decision uses the median cost per name based on lag and two profiles.
Require a lead of .25 and a distance inside the winning name's 90th
percentile radius. The first and last equal halves each have to
choose that same name against the full references. The middle click
is dropped for odd lengths. Clip 342 has a two-sample overlap
between clicks three and four of seven. Click four was already
dropped, so all retained windows are disjoint. Both votes still
share the channel and clip. Alternating the same clicks gives a
second division with different temporal coverage.

Each mask removes a different name from the bank. Related queries
and masks share recordings. Catalog matches may depend on acoustics,
and scores provide no independent confirmation of the emitting whale.
Matched confidence ranks the smaller slack to the two thresholds
after the day's decisions are available. It is an offline comparison.
A useful next test would fix per-name acceptance thresholds on
separate calibration days before evaluating entirely new encounters.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use [#1754 features](id-pooledlag-features.csv) and [view costs](id-crosswindow-costs.csv)
for scoring with Python 3.11 and NumPy 2.3.5.

```sh
python3 -IB experiments/id_crosswindow.py > ../split.txt
cmp ../split.txt experiments/id-crosswindow-results.txt
python3 -IB experiments/id_crosswindow_control.py > ../mix.txt
cmp ../mix.txt experiments/id-crosswindow-control.txt
git diff --exit-code -- experiments/id-crosswindow-decisions.csv
```

[Decisions](id-crosswindow-decisions.csv), [dates and masks](id-crosswindow-results.txt)
and [output-name control](id-crosswindow-control.txt). To regenerate
view costs from [#1399 inputs](id-pulse.md#replay) use clips 1–362,
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
The extractor checks all whole-clip profiles and lags against #1754
at absolute tolerance 1e-12. Low-order digits can depend on platform.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB -W ignore::FutureWarning experiments/id_crosswindow_raw.py ../inputs
```
