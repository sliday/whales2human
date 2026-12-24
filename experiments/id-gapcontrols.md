# A completeness score retains nine more exact Remote groups at the cost of 1.5 more inexact groups

[Plan e4625392e](id-gapcontrols-plan.md) · [Decisions](id-gapcontrols-decisions.csv) ·
[File, day and omission tables](id-gapcontrols-summary.csv).

**The primary joint criterion failed.** At half the daily proposal
weight, multiplying grouping score by predicted completeness from
seventh-peak contrast and the seventh-to-eighth height gap retained
65 exact Remote groups versus 56 by grouping score alone. It also
kept 74 inexact originals versus 72.5. The separate gap-only product
kept 65 exact and 70 inexact. That diagnostic met the comparison
against score and uniform selection on Remote. Both products kept
more inexact originals than grouping score on S04.

## Same daily budgets

Pool original and control proposals before ranking. Split cutoff ties
fractionally. Uniform is the expected result of keeping half at random.
The last column uses only original proposals retained. A mark outside
the 2 ms allowance makes a seven incomplete. Other errors are complete
seven-mark sets missing the worksheet grouping target.

| Panel | Rule | Kept | Unmarked | Exact | Incomplete | Other errors | Exact among originals |
|---|---|---:|---:|---:|---:|---:|---:|
| Remote | Before |396|162|84|144|6|35.9%|
| | Uniform |198|81|42|72|3|35.9%|
| | Seventh contrast |198|22|63.5|107.5|5|36.1%|
| | Grouping score |198|69.5|56|70.5|2|43.6%|
| | Primary product |198|59|65|69|5|46.8%|
| | Gap-only product |198|63|65|65|5|48.1%|
| S04 | Before |79|22|21|36|0|36.8%|
| | Uniform |39.5|11|10.5|18|0|36.8%|
| | Seventh contrast |39.5|1|15|23.5|0|39.0%|
| | Grouping score |39.5|11|17|11.5|0|59.6%|
| | Primary product |39.5|2|20|17.5|0|53.3%|
| | Gap-only product |39.5|4|20|15.5|0|56.3%|

On Remote the primary product dropped 103 unmarked, 19 exact and
76 inexact issues. Gap-only dropped 99, 19 and 80. On S04 the losses
were 20, 1 and 18.5 for primary and 18, 1 and 20.5 for gap-only.
Neither product retained as few unmarked proposals as seventh contrast.
The unmarked category may include genuine activity without worksheet
labels. It supplies no accuracy or identity ground truth.

## Dependence and checks

Across 23 Remote date-group omissions both products gained 7 to 10
exact groups against grouping score. The primary product kept 3.5
to 11.5 fewer unmarked proposals but more inexact originals in 22
omissions. Gap-only kept 0.5 to 7.5 fewer unmarked proposals and
0.5 to 6.5 fewer inexact originals in every omission. Some groups are
filename proxies. With budgets set within files, primary and gap-only
retain 66 Remote exact groups each, with 73 and 69.5 inexact respectively,
against 55.5 exact and 72 inexact by grouping score. On S04 these
file budgets give 19.5, 18.5 and 17.5 exact with 16, 13.5 and 11
inexact. Only May 20 permits a daily comparison on S04.

All 388 Remote and 146 S04 pairs retained their original seven picks,
with a positive median and eighth height on both sides. Remote had
154 original and 226 control holds before ranking, S04 had 89 and 124.
No hold became a proposal. Search bounds, the target count and repeated
use of the same files limit inference. The completeness models trained
on annotated windows in the opposite corpus, with no control labels
or control inputs. Their products are ranking heuristics. Apparent
discrimination may reflect activity, channel or incomplete annotation.
A deployment test needs fresh continuous recordings and independent
review of groups with no worksheet counterpart.

## Replay

Credit Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Save the pinned audio,
[#2250 pairs](https://github.com/alitsvin/whales2human/blob/e2c82a3e93ff47d822f1b5714f639b2a309c0853/experiments/id-emptysearch-decisions.csv),
[#2253 outcomes](https://github.com/alitsvin/whales2human/blob/6f91b418e3bdadd6a792acf57229809f32e6e477/experiments/id-controlgate-decisions.csv)
and [#2255 forecasts](https://github.com/alitsvin/whales2human/blob/e27c5ebb8f8d894d0cd27815c696104ea2f4a4f7/experiments/id-eighthpeak-controls-decisions.csv)
under ../inputs with original filenames. Python 3.11, NumPy 2.3.5,
SciPy 1.17.1 and SoundFile 0.13.1. The check refits by BFGS within
1e-7 and independently recounts rankings and totals. Column suffixes
product and simple denote primary and gap-only products respectively.

```sh
set -eo pipefail
pairs=../inputs/id-emptysearch-decisions.csv
baseline=../inputs/id-controlgate-decisions.csv
training=../inputs/id-eighthpeak-controls-decisions.csv
python3 -IB experiments/id_gapcontrols.py ../inputs "$pairs" "$baseline" "$training" | cmp - experiments/id-gapcontrols-results.txt
python3 -IB experiments/id_gapcontrols_check.py "$baseline" "$training"
git diff --exit-code -- 'experiments/id-gapcontrols-*.csv'
```
