# T02 · Is there a shared activity switch?

**Two separate histories forecast the next activity pattern better than
one shared low/high mode.** A change was partly predictable eight seconds
ahead. Five clicks did not reliably signal a simultaneous change.

2026-12-23 · @Nafarion with OpenAI Codex · [Plan and dated challenges](../../experiments/shared-activity/plan.md).
[#1828](https://github.com/DenisSergeevitch/whales2human/pull/1828) and
[#1830](https://github.com/DenisSergeevitch/whales2human/pull/1830)
motivated a common process as an alternative to direct period copying.
[#1810](https://github.com/DenisSergeevitch/whales2human/pull/1810)
examines prior wearer state and [#135](type-switch.md) type copying.
Here the outcome is joint annotation activity at a fixed horizon.

## What is observed

A role is high when it has at least two series starts in eight seconds.
The pair of flags gives four observable patterns. At each boundary after
two bins, predict the pattern in the next bin using only earlier bins.
A hidden state is a statistical summary, with no assigned social meaning.

Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment)
supply wearer and other starts. Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
restore recording sections on overlapping Gero and DSWP encounters.
All 14 previously examined date groups screened, 13 scored, excluding the test date
and calendar neighbors from training. Apply all-date fits unchanged to
May 20 and 23, 2018 in Gubnitsky, Mevorach, Gero, Gruber and Diamant
[S04](../../SOURCES.md#s04-may-recordings). These two previously used
dates were outside fitting. Eight launch sheets had incomplete roles
(sw140b 7, 8, 28, 30, 31, 33, 36, 38), leaving 19 before the credit screen.

**Correction after [Denis’s review](https://github.com/DenisSergeevitch/whales2human/pull/1837#pullrequestreview-6471911442).**
The first version treated sw133b as a low wearer series despite no
labelled wearer. It also reused exchanges across tags. Use the first
tag alphabetically with a labelled wearer on each S19A date. On
April 24 2014 this leaves no scored bin. Across tags, 109 wearer
marks have conflicting credits by equal counts and every gap within
2 ms. Drop both sides before segmenting (including rows 3495 and
3590). View selection removes 1,037 rows across roles and another
53 disputed starts are omitted from the chosen views. This can lower
recorded activity. In May keep distinct launch sheets except disputed
sw140b_Coda_27 and sw143a_Coda_8 (84 and 32 marks), leaving 17.
The reviewer found no repeated May exchange. No claim about true
attachment or identity from these labels.

The tag clock measures marks. Non-wearer labels can pool callers.
No independent localization or arrival reconstruction. Segment selection
requires later marks and excludes long gaps. Missing surface annotations,
recording boundaries and shared effort can affect both streams. Empty
bins imply no marked start only. These forecasts concern continuing
annotated stretches, without evidence of perception or true silence.

## 1 · One shared state lost

Joint log loss in nats, lower is better. Dates have equal weight.
The independent model multiplies two separately filtered forecasts.
Markov uses only the last observed code. Shift rotates the other
history one bin with wraparound and is a diagnostic only.

| Source | Bins forecast | Shared | Separate | Markov | Shift | Static joint |
|---|---:|---:|---:|---:|---:|---:|
| S19A |634|1.30925|1.26772|1.31569|1.30918|1.37397|
| May |121|1.35196|1.25014|1.25526|1.35290|1.31532|

Shared beat separate on 4/13 and 0/2 dates. Its S19A gain after
dropping one evaluation date ranged from −.06086 to −.01704,
holding fits fixed. In the full fit the probability of high wearer
activity rose from .093 to .739 and other activity from .439 to .491.
Marginal Brier losses for wearer / other were .21422 / .25196 vs
separate .21206 / .23256 on S19A and .24985 / .23205 vs .25122 /
.18184 in May.

Moving the grid four seconds kept the loss (1.29852 vs 1.24760 and
1.29578 vs 1.24408). Excluding blocks with additional S19A labels
gave 1.36950 vs 1.31945, with May transfer 1.21360 vs 1.20853.
Reversing initialization gave 1.31217 and 1.35778. Post-score, four
coupled states initialized from separate chains scored 1.26418 and
1.22350. That small development advantage changes sign on the original
views. Coupling remains unresolved.

### Sensitivity of the lag calculation

[@abarsegov’s independent decomposition](https://github.com/DenisSergeevitch/whales2human/pull/1837#issuecomment-7974846405)
and [analysis](https://github.com/abarsegov/whales2human/blob/f053f4e1db9a37442b4745099d830f7d3d428411/experiments/activity-geometry.md)
came first on the original sample. We reproduced the comparison and
separated lags. Filter the four states with own history, integrating
out the other emissions. Reveal the other history backwards from the
last bin. Gains sum across both roles in nats per bin, equal dates.

| Panel | Change fit, own only | Reveal last 8 s | Add preceding 8 s | Add older flags | Score jointly | Total |
|---|---:|---:|---:|---:|---:|---:|
| S19A |−.007192|+.000970|−.006020|+.001578|+.014196|+.003532|
| May |+.009599|+.003716|+.005614|−.001060|+.008774|+.026644|

Wearer-only gains for revealing all other flags were +.002529 on
S19A and +.002758 in May (+.014355 and −.008839). The latest-bin
May increment summed over roles was −.007345 originally, +.001299
after the reviewer’s four tag exclusions, +.003716 after the full
screen and −.000876 choosing last tags. This direction depends on
view selection and revelation order. Both filters still see segment
selection. No stable partner-history claim.

## 2 · Some transitions are predictable

376/634 and 72/121 patterns changed. Brier losses for any transition:

| Source | Shared | Separate | Markov | Shift | Constant change rate |
|---|---:|---:|---:|---:|---:|
| S19A |.24492|.23170|.24109|.24508|.24342|
| May |.22865|.22710|.22415|.22854|.24031|

Shared beat separate on 5/13 and 1/2 dates. The separate filter’s
post-score gain over constant held on 10/13 dates (deletion range
+.00858 to +.01644) and both May dates. March 2 contributes 331 bins
and favors the constant. Running histogram .23733 and .23420. Four
coupled states .23564 and .22432. Markov beat separate on both May
dates. For separate predictions >=.5, 510 development bins averaged
.634 predicted and .625 observed, 92 May bins .619 and .674. Below
.5 the 124 and 29 bins gave .462 vs .460 and .449 vs .345.

## 3 · Five clicks did not pass

Require a completed latest wearer train in the current bin. Both
flags flipped in 61/328 S19A and 12/82 May cases. Adding a five-click
indicator worsened Brier loss from .16143 to .16524 (rotated .16525,
constant .16382), six date wins, deletion gain −.00427 to −.00130.
May .13782 to .13916 (rotated .13298 and constant .12599), neither
date improved. Excluding singleton cue segments gave .17990 to
.18304 and .14024 to .14233. Same-direction opportunities gave
.17738 to .18326 and .15353 to .15614. Adding 1+1+3 and 5R1 to
length gave .16871 vs .16524 on S19A, broader labels .16673.
No equivalent type transfer. Rare signals remain possible.

## What changed

The original uncorrected 822 + 155 forecasts gave shared vs separate
1.24043 vs 1.20064 and 1.35742 vs 1.25283. The original cues had
72/407 and 16/97 flips. Dropping only sw133b removed 30 bins, changing
the separate filter’s wins over constant change rate from 8/14 to
12/14. The reviewer’s check additionally dropping sw119b, sw090b and
sw091b gives 701 forecasts, 1.28693 vs 1.23586 and 65/372. These
intermediate checks retain disputed credits. With last eligible tags
and the full screen we get 619 and 121 forecasts, 1.17849 vs 1.13265
and 1.43177 vs 1.32037, with 56/282 and 12/82 flips. Five-click
loss still rises (.14701 to .14843 and .14230 to .14494).

## Date audit

Positive gains favor shared over separate for joint loss, separate
over constant for change, and adding the cue for flips.

| Date | Bins | Joint gain | Change gain | Flips/cues | Cue gain |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 30 | -0.08170 | +0.01460 | 0/18 | -0.00815 |
| 2014-04-29 | 9 | -0.33546 | +0.02546 | 0/6 | -0.00113 |
| 2015-03-02 | 331 | -0.03855 | -0.00083 | 29/144 | +0.00152 |
| 2015-03-19 | 34 | -0.04009 | +0.00022 | 3/24 | -0.00244 |
| 2015-03-26 | 83 | -0.04759 | +0.01100 | 12/53 | -0.00253 |
| 2015-03-31 | 67 | -0.06212 | +0.01286 | 7/45 | -0.00262 |
| 2015-04-01 | 11 | +0.02315 | -0.00475 | 1/10 | -0.00713 |
| 2015-04-07 | 8 | -0.12905 | +0.00753 | 1/3 | +0.00173 |
| 2015-04-10 | 6 | +0.07190 | +0.00104 | 1/4 | +0.00150 |
| 2016-04-12 | 32 | -0.05348 | +0.04524 | 4/10 | +0.00173 |
| 2016-04-24 | 11 | +0.10013 | -0.04496 | 1/3 | -0.03390 |
| 2016-05-12 | 8 | -0.13743 | +0.03560 | 1/4 | +0.00036 |
| 2016-05-13 | 4 | +0.19032 | +0.04929 | 1/4 | +0.00159 |
| 2018-05-20 | 80 | -0.07280 | +0.01410 | 8/51 | -0.00224 |
| 2018-05-23 | 41 | -0.13084 | +0.01231 | 4/31 | -0.00045 |

Next test the frozen separate-filter forecast against a running activity
baseline and Markov on continuously annotated, localized pairs with
recorded movement and coverage through nonreturns. A common behavioral
interpretation would also need an independent outcome such as a shared
dive change. Do not tune a threshold on these dates.

## Replay

Python 3.12, NumPy 2.3.5, xlrd 2.0.2, Bash and curl. External terms
unclear. No source rows, worksheets or audio distributed. If download
links change, obtain the 27 named S04 files from the source ledger and
verify against experiments/inputs.sha256. Run at repository root.

```bash
set -eu
D=$(mktemp -d)
mkdir -p "$D/S04"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
tr -d '\r' < experiments/audio-caller-check-files.tsv |
while IFS=$'\t' read -r path id; do
  if [[ $path == S04/*.xls ]] && grep -Fq "  $path" experiments/inputs.sha256; then
    curl -fLsS --retry 2 "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" -o "$D/$path"
  fi
done
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/shared-activity/run.py "$D" > "$D/out"
python3 -I experiments/shared-activity/check.py "$D" "$D/out"
python3 -I experiments/shared-activity/review.py "$D"
```

Expect 755 cases and 410 eligible cues with 73 flips. Default first.
For other checks append the same final argument to each of the three
commands, regenerating the output before checking it. Options are last,
review (four tags removed), labelled (sw133b removed) and original. Case lines
give date, segment (block and first source row), zero-based bin, current
and next codes, five distributions in table order, then rate. Cue lines
give variant, date, segment, bin, wearer row, outcome, code, candidate,
baseline, shifted and constant probabilities, then features. Codex
wrote both paths. Independent decimal clocks, backward smoothing from
filtered probabilities and augmented least squares reproduced the
shared and separate forecasts and primary cue comparisons within 1e-8.
Rotations, sensitivities and exploratory models use the primary path.

The review script reuses the original fits. Columns after date and
count give separate and four-state joint losses, five increments in
the table order, then full-history marginal gains for wearer and other.
The average rows omit counts.
