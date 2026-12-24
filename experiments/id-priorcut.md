# Prior calibration removed 11 false issues at the cost of nine correct names

T-2198 · @alitsvin with Codex · [Plan d8c3006df](id-priorcut-plan.md) · [Support](id-priorcut-support.txt) · [Code](id_priorcut.py) · [Historical scores](id-priorcut-history.csv) · [Decisions](id-priorcut-decisions.csv) · [All results](id-priorcut-results.txt)

**The earlier-day rule failed the coverage screen.** All eleven
prevented errors involved hidden 5561. On those folds the rule stopped
issuing names entirely, also losing all eight correct assignments to
enrolled labels. A ninth correct assignment was lost with 5727 hidden.
The two wrong names on enrolled queries persisted. On unmasked 2005 data
all twelve natural absences occurred before calibration was possible.

## Chronological test

Nine supported hidden-name folds span five dates. Correct coverage
fell by 7.14 percentage points, beyond the five-point limit, and ended
below 25%. Known precision was 37/39 then 28/30. The 126 enrolled
controls repeat queries across different masks. Scores describe
catalogue agreement only.

| Test date, 2005 | Hidden false .80 → prior | Enrolled hits .80 → prior | Enrolled wrong, both |
|---|---:|---:|---:|
| Feb 3 |9 → 0 / 24|10 → 2 / 70|1|
| Feb 7 |0 → 0 / 12|0 → 0 / 12|0|
| Feb 17 |2 → 0 / 16|0 → 0 / 16|1|
| Feb 18 |0 → 0 / 28|27 → 26 / 28|0|
| Mar 2 |0 → 0 / 1|No controls|0|
| All |11 → 0 / 81|37 → 28 / 126|2|

Omitting any test date left at least two prevented errors. Credit each
distinct PCM component equally within status across repetitions and the
hidden false rate falls from 13.33% to zero over 75 components. Known
coverage falls from 37.14% to 32.66% over 80 components. That weighting
passes the numerical coverage screen. The plan required both weightings.
The only affected hidden name occurred on two dates. Neither clips nor
blocks justify treating the result as independent replications across
names. February 18 supplies 26 of the remaining 28 hits.

## Before and after calibration becomes possible

The complete masked schedule includes fallback to .80 in four
unsupported folds. False issues on deliberately hidden clips fall
from 14 to 3 of 132. An additional six of twelve naturally missing
queries receive a name under both gates in those masked galleries.
Enrolled hits fall from 38 to 29 of 161 with two errors both times.
Total issues fall from 60 to 40.

With **no name removed**, 5130 first appears on February 1. Both
gates falsely name eight of its twelve clips. No calibration examples
exist then. Later no new names arrive. Known hits fall from 32 to 31
of 132 with three wrong under both gates. Total issues fall from 43
to 42. The ability to reduce errors on natural newcomers remains
untested after calibration starts in 2005.

## Later natural absences

In the [2007 follow-up](id-prioroutside.md), historical calibration retained .80 and all three errors among 13 clips on each channel. Both channels cover the same clips. A fixed .90 abstained throughout. This date has no returning labels to measure the cost in lost correct answers.

## Method and controls

Use 231 labelled clips from the 2005 S01/S07 gallery. Each day starts
with labelled earlier dates. The first trainable day follows January
23 and 26. Use [#1538](id-verifier.md) pair features with
[#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141)
component weighting as in [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144).
For each simulated omission exclude entire earlier PCM components
touching the hidden label, also from all calibration steps. Within
the remaining history, simulate a missing returning name on each
past date by removing its components from all still earlier data and
refitting. A tied maximum scores zero. The [support code](id_priorcut_support.py)
checks trainability and records the available history.

Require ten historical components, two dates and two pseudo-absent
names. Raise .80 just enough to limit weighted historical false
issues to 10%, with unit mass per historical component. The threshold
on supported masked folds ranged from .80 to .91123. No current
scores set a threshold. A score this high need not be a calibrated
probability of identity. Component removal protects against detectable
shared PCM. It cannot certify who made a sound.

### Post hoc controls

[Plan 650df8271](id-priorcut-control-plan.md) followed the primary
outcome. [Audit code](id_priorcut_control.py) independently reconstructs
thresholds from historical CSV rows. [Results](id-priorcut-control.txt)
include every omitted name. A fixed .90 also eliminated all 11 errors
but issued fewer names. A global confidence ranking matched to the
prior gate's volume used future scores. It yielded one fewer correct
name and one fewer wrong enrolled name while accepting two hidden
queries. These controls do not establish an advantage on new data.

| Supported folds | Issues | Hidden false | Known right | Known wrong |
|---|---:|---:|---:|---:|
| Fixed .80 |50|11|37|2|
| Prior rule |30|0|28|2|
| Fixed .90 |22|0|21|1|
| Global top 30 |30|2|27|1|

On the natural schedule .90 reduced eight false issues to two but
kept just 22 known hits with no wrong enrolled names. The global top
42 retained 32 correct, eight false and two wrong enrolled names.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use Python 3.11 with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Save the [pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
under ../inputs. The code checks SHA-256 for the edges and
[features](id-pooledlag-features.csv).

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
edges=../inputs/id-pcmfolds-edges.csv
python3 -IB experiments/id_priorcut_support.py "$edges" | cmp - experiments/id-priorcut-support.txt
python3 -IB experiments/id_priorcut.py "$edges" | cmp - experiments/id-priorcut-results.txt
python3 -IB experiments/id_priorcut_control.py | cmp - experiments/id-priorcut-control.txt
git diff --exit-code -- 'experiments/id-priorcut-*.csv'
```
