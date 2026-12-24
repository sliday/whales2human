# A two-second lag gave a small Brier gain on both panels

[Plan b1c55261f](id-activitymemory-plan.md) · [Code](id_activitymemory.py) · [Decisions](id-activitymemory-decisions.csv) · [Files, date groups, omissions and strata](id-activitymemory-summary.csv)

**The planned comparison passed.** Given the current second's largest
peak-height gap, adding the same feature two seconds earlier reduced
mean squared error for worksheet presence. The improvement compared
to permuting that earlier feature within each file was .00192 on
Remote and .00194 on S04. The fitted coefficient for the earlier gap
was **negative** in both transfers. This does not establish a behavioral
response or memory.

| Test | Source prevalence | Current | Current plus lag | Permuted lag |
|---|---:|---:|---:|---:|
| Remote, 3636 seconds |.25213|.23080|.22736|.22928|
| S04, 3658 seconds |.22549|.14428|.14222|.14417|

Lower Brier error is better. The model trained on S04 had standardized
slopes 1.846 for the current gap and −.229 for the lag. Training on
Remote gave 1.116 and −.243. Conditional on the current feature a
larger earlier gap lowered the predicted chance of a mark. Nearby
conditions, detection and annotation patterns remain alternatives.

## A small score improvement need not recover more marks

At the fixed 0.5 threshold, Remote marked hits rose from 410 to 419
of 1,503 and unmarked alerts rose from 117 to 124 of 2,133. On S04,
hits fell from 1,000 to 975 of 1,153 while unmarked alerts fell
from 430 to 415 of 2,505. The dense seconds with over twelve entries
remained difficult, with no change in hits on either panel.

| Marked seconds only | Current hits | With lag |
|---|---:|---:|
| Remote following unmarked |165/639|170/639|
| Remote following marked |245/864|249/864|
| Remote dense |0/12|0/12|
| S04 following unmarked |419/474|412/474|
| S04 following marked |581/679|563/679|
| S04 dense |2/15|2/15|

These post-prediction strata use the immediately previous worksheet
second or current count. No model sees previous labels. Unmarked
seconds can contain real clicks.

## Dependence and control

Omitting each of 23 Remote date groups left a Brier advantage of
.00163–.00229 over the strongest competitor. Omitting either S04
date left .00131–.00276. With equal file weight the corresponding
gains were .00248 and .00306. In isolation, only 19/33 Remote and
14/27 S04 files beat all controls. Remote groups include filename
proxies. These are familiar recordings with dependent observations.

Reuse [#2266](https://github.com/alitsvin/whales2human/blob/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty.md)
with the first two seconds of each file removed from the target
set. The current and lagged filtering contexts have 960 ms between
them. Prediction requires the current audio through 20 ms beyond
the second. The target is any entry in that second. The earlier
observation supplies acoustic data only. Train on all eligible
seconds of the opposite panel.

For the diagnostic each lag value from the same file is equally
likely at the target second. Average the individual squared errors
over these assignments, not the probabilities before squaring.
The same applies to thresholded decisions. The CSV stores the
expected probability, loss and alert separately. The permutation
can include overlapping or future audio. A second fit by BFGS
followed by averaging every cyclic shift within each file reproduced
the expected losses within 1e-6.

## Replay

Python 3, NumPy 2.3.5 and SciPy 1.17.1. The input digest is checked.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty-decisions.csv" -o "$tmp/seconds.csv"
python3 -IB experiments/id_activitymemory.py "$tmp/seconds.csv"
git diff --exit-code -- experiments/id-activitymemory-*.csv
```

## Post hoc mirror and longer interval

[Plan 03b4a6e92](id-activitymemory-direction-plan.md) · [Code](id_activitymemory_direction.py) · [Decisions](id-activitymemory-direction-decisions.csv) · [Groups and omissions](id-activitymemory-direction-summary.csv)

**The temporal specificity test failed.** Restrict both panels
to common support by dropping the first four and last two complete
seconds per file and refit on the other panel. The diagnostic using
audio two seconds later performed slightly better than the earlier
one in pooled Brier error and after every date-group omission.
It cannot be used at the original prediction time. The primary
test and its permutation control are unchanged.

| Target | Current | Plus t−2 | Plus t+2 | Plus t−4 |
|---|---:|---:|---:|---:|
| Remote, 3504 seconds |.23141|.22778|.22713|.23205|
| S04, 3550 seconds |.14573|.14345|.14150|.14628|

The additional standardized slopes for t−2, t+2 and t−4 respectively
were −.237, −.334 and +.109 when trained on S04, and −.247, −.227
and +.083 when trained on Remote. Equal file and date weighting
slightly favored t−2 over t+2 on Remote (by .00009 and .00013),
with the opposite order on S04. No model recovered more than 0/12
and 2/15 dense seconds at .5. A Newton check confirmed all eight
BFGS fits within 1e-6 on predicted probabilities. This pattern is
consistent with nearby structure in audio or worksheet coverage and
does not identify a directional interaction.

Use the same shell after the primary replay.

```bash
python3 -IB experiments/id_activitymemory_direction.py "$tmp/seconds.csv"
git diff --exit-code -- experiments/id-activitymemory-direction-*.csv
```

## Post hoc accounting by worksheet row

[Row audit](id-rowbridge.md) · [Plan](id-rowbridge-plan.md) originally
committed as `af821b450` before scoring in the local audit branch.

Only 35/3636 Remote and 104/3658 S04 observations contained marks
on the same worksheet row at both t−2 and t. The lag increased error
in this subset. The net benefit came from cases marked at only one
of the two times. Both comparisons stayed favorable after removing
shared rows and omitting each date group. These outcome-defined
contributions provide no evidence for directionality or alternating
sources. The linked report includes the exact replay command.
