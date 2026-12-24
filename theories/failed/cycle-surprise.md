# T02 · Does an unexpected interval signal a change?

**No reliable improvement.** When a tagged whale started a series earlier
or later than its previous two intervals suggested, the size of that
departure did not help forecast a type switch. A personal clock looked
promising on average. Removing one animal reversed the advantage.

[Plan and dated diagnostics](../../experiments/cycle-surprise/plan.md) ·
@Nafarion with OpenAI Codex · 2026-12-22 · exploratory.
[#1748](https://github.com/DenisSergeevitch/whales2human/pull/1748)
tested click pace inside a series. [#1749](https://github.com/DenisSergeevitch/whales2human/pull/1749)
and [return history](return-history.md) motivate the timing controls.
Here the cycle is time between starts by the same wearer.
All fourteen S19A development and spent date groups were screened. Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) provide starts, roles and intervals. Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) derived context screens wearer marks. Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) restore sections of sw061b00. These reuse Gero and DSWP encounters. Different tags can capture the same event. Previously examined data, no new holdout.

## 1 · After the fourth series

Given three recent log intervals and the current series, add the absolute
difference of the last log interval from the mean of the first two.
The baseline already allows signed linear effects. Each date receives
equal weight. Training excludes that date and its calendar neighbors.
Lower mean squared probability error (Brier) wins. Shift moves the cue
one opportunity within date, a diagnostic that can preserve serial dependence.

| Target | Events / cases | History | + departure | Shift | Training mean | Dates won / 13 |
|---|---:|---:|---:|---:|---:|---:|
| Next type changes | 104/637 | .097697 | .098426 | .098067 | .117199 | 5 |
| No new mark for 8 s | 17/625 | .017209 | .017140 | .017233 | .017123 | 4 |
| Depth changes ≥5 m | 108/637 | .118209 | .118511 | .120720 | .202490 | 10 |

Positive slopes occurred on 1, 0 and 0 folds respectively. The small
gap gain missed even the constant forecast. Depth improved often but lost
on average. At S19A CSV row 1340 the next type changed and the forecast
fell from .933 to .820. At 1238 a depth event fell from 1 to .853.

Type and movement require another eligible wearer series within 15 s.
Depth change includes the current series and spans a variable interval.
It cannot establish a new movement beginning after the forecast.
Gap analysis requires a later mark beyond 8 s in the block. A gap in
annotations cannot establish actual silence or the end of a conversation.

## 2 · Does a personal interval travel across dates?

Of 1,068 adjacent pairs, 54 of 97 date × ID × starting type cells had
three or more intervals. Only 22 had both same-ID and other-ID references
on distant dates. Mean absolute error in log seconds fell from .07546
to .05946 (21.2% relative), winning 6/10 dates. Only two IDs improved
against a required three. Gains below are averaged within animal.

| IDN | Cells | Group error minus personal error |
|---|---:|---:|
|5151|12|+.04383|
|5981|2|+.03710|
|5759|4|−.02426|
|5987|4|−.01006|

Equal-ID gain was .01165. Post-score, rebuilding references without
5151 left 10 cells on seven dates, with group .04919 and personal .05528.
Removing any other single ID kept the average advantage. Thus date
robustness does not establish transfer across individuals. A tag label
can mix callers, and context and unit composition can persist across dates.

## 3 · Does a second start predict a correction?

Two seconds after the fourth onset, 630 windows still qualified, with
202 containing a role 2 start since that onset. Adding presence and
relative timing predicted the log interval to the next wearer onset
with squared error .08393 against .08232 for history and counts, .08364
for shifted cues, .08393 for training mean and .08875 for the recent
three-period mean. Four date wins and three positive slopes in 13.
On row 1664 the observed log interval was 1.253 and prediction moved
from 1.500 to 1.547. The second label is anonymous. Its mark may overlap
the wearer's clicks. No evidence of hearing or a causal response follows.

The baseline already sees counts through the landmark. A post-score
check restricted second-role history to the fourth onset. Error rose
from .08271 to .08326 with presence alone and .08348 with both cues.
This also conditions on a subsequent marked return. Unobserved returns
and earlier departures from the risk set may behave differently.

## Dependence and counterexamples

Fixed-fit gain ranges after dropping a date were [−.000857,−.000142]
for type, [−.000013,+.000142] for gap, [−.001559,+.003675] for depth,
[+.00878,+.02326] for ID and [−.001844,−.000495] for return.
Dropping the largest date per task gave −.000784, +.000122, −.000200,
+.01865 and −.001741 respectively. These are influence ranges.
Greedy disjoint wearer windows retained history vs augmented errors
.09823 vs .09961 for type (173), .00858 vs .00855 for gap (197),
.11122 vs .11255 for depth (173) and .05793 vs .05814 for return (173).
Context windows can still overlap. No independent replication.

| Date | Type n / gain | Gap n / gain | Depth n / gain | ID n / gain | Return n / gain |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 30 / -0.00777 | 29 / +0.00105 | 30 / +0.00297 | — | 30 / -0.00051 |
| 2014-04-24 | 13 / -0.00083 | 12 / +0.00000 | 13 / +0.00435 | 2 / +0.00168 | 13 / -0.00141 |
| 2014-04-29 | 22 / -0.00167 | 21 / -0.00081 | 22 / -0.00858 | 1 / -0.01209 | 22 / -0.00072 |
| 2015-03-02 | 234 / -0.00007 | 249 / -0.00056 | 234 / -0.00152 | — | 232 / -0.00005 |
| 2015-03-19 | 50 / +0.00081 | 46 / +0.00098 | 50 / +0.01479 | 4 / +0.08045 | 48 / -0.00276 |
| 2015-03-26 | 106 / +0.00016 | 101 / -0.00005 | 106 / +0.00065 | 5 / -0.00777 | 103 / -0.00122 |
| 2015-03-31 | 74 / -0.00019 | 69 / +0.00060 | 74 / +0.00181 | 3 / +0.08100 | 74 / +0.00113 |
| 2015-04-01 | 33 / +0.00063 | 29 / -0.00003 | 33 / +0.00354 | 2 / -0.04933 | 33 / -0.00244 |
| 2015-04-07 | 4 / -0.00136 | 3 / -0.00040 | 4 / -0.04803 | 1 / +0.01371 | 4 / +0.00119 |
| 2015-04-10 | 48 / +0.00037 | 45 / -0.00011 | 48 / +0.00025 | 1 / +0.02382 | 48 / -0.00070 |
| 2016-04-24 | 3 / -0.00013 | 4 / +0.00041 | 3 / +0.01468 | — | 3 / -0.01500 |
| 2016-05-12 | 11 / +0.00061 | 8 / -0.00005 | 11 / +0.01064 | 2 / -0.02180 | 11 / +0.00070 |
| 2016-05-13 | 9 / -0.00004 | 9 / -0.00012 | 9 / +0.00053 | 1 / +0.05039 | 9 / +0.00084 |

Next collect equal numbers of independent dates per verified wearer,
match type, dive phase and social context, and freeze personal clocks
before a new deployment. Compare personal and group timing equally
across animals, with continuous coverage and localized partners.

## Replay

Python 3.12.14, NumPy 2.3.5 and curl. Pinned originals and repository context. Separate redistribution terms unclear. No raw files included or manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/cycle-surprise/run.py "$D" > "$D/out"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/cycle-surprise/check.py "$D" "$D/out"
```

Case lines give task, header-inclusive S19A row, date, outcome, baseline,
augmented, shifted, constant, optional recent forecast, final slope and
features in plan order. ID lines give date, ID, type, target, group and
personal predictions. Diagnostic lines use prior, full and presence.
Codex wrote both scripts. The checker independently reconstructs windows
and outcomes with decimal clocks and refits primary baseline and augmented
models by augmented least squares using the emitted features. It rebuilds
the personal comparison from the original rows including the 5151 deletion.
Shift, thinning and post-onset count sensitivity use the primary path.

The independent checker now verifies and prints all three SHA-256 digests before parsing. Missing or changed inputs stop the check.
