# Removing each label's positive pairs left 3 of 59 correct assignments

T-2210 · @alitsvin with Codex · [Plan 72abaccd1](id-positivehold-plan.md) · [Support](id-positivehold-support.txt) · [Code](id_positivehold.py) · [Decisions](id-positivehold-decisions.csv) · [Date omissions and errors](id-positivehold-results.txt)

**With references still available, the verifier depended strongly on
same-label cross-date pairs.** On 302 enrolled trials for 5560, 5561
and 5727 the intact verifier gave 59 correct and four wrong names.
Removing the query label's positive pairs left three correct, one wrong
and 298 withheld. All three correct answers came from 5727 on January
26. Removing another label's positive pairs on the same trials gave
64.5 correct on average. With total issue counts matched within each
fold, the contrast was 19 versus 65.17. This passes the planned
dependence screen. A follow-up below shows why the failure cannot
be attributed solely to insufficient positive examples.

## Paired comparisons

For each query average the controls over the other remaining targets
except 5703. Each query receives one vote. Fractional counts reflect
these averages. The quota applies to the whole date and omitted-label
fold, mixing enrolled and missing statuses. It does not fix the count
issued to a particular label.

| Query label | Trials / clips | Intact hits | Own pairs removed / other, .80 | Own / other, matched |
|---|---:|---:|---:|---:|
| 5560 |133 / 66|5|0 / 6.50|2 / 8.50|
| 5561 |105 / 45|17|0 / 19.50|8 / 19.33|
| 5727 |64 / 30|37|3 / 38.50|9 / 37.33|
| Primary |302 / 141|59|3 / 64.50|19 / 65.17|

At .80 the deficit was 20.36 percentage points and ranged from 14.76
to 22.60 after dropping each evaluation date. At matched volume it was
15.29 points, ranging from 11.07 to 17.15. Matching lost 42 original
hits and gained two, with nine wrong and 274 withheld. Individual
dates are uneven. January 26 favored own removal by one hit at .80
and February 18 contributed one primary trial. These repeated masks
share recordings, models and candidate labels.

Separately 5703 went from 80 of 91 correct to 20 at .80 or 48 matched.
[#2207](https://github.com/DenisSergeevitch/whales2human/pull/2207)
and [#1729](id-coloration.md) had already implicated 5703. Its own
queries and its pair deletion are outside the primary contrast.
5130 remains a candidate and contributes a deletion control, but no
5130 queries qualify in these original folds.

## Other names and false issues

Each row here pools all applicable trials of one fitted deletion.
Other enrolled queries include 5703 where available. Rows reuse
queries and must not be added.

| Removed positive cell | Other known hits intact → .80 → matched | Missing issues intact → .80 → matched | Newly issued / withdrawn on missing at .80 |
|---|---:|---:|---:|
| 5130 |139 → 147 → 138 / 393|18 → 35 → 19 / 190|20 / 3|
| 5560 |85 → 92 → 88 / 173|10 → 0 → 8 / 124|0 / 10|
| 5561 |83 → 80 → 86 / 192|10 → 9 → 14 / 145|8 / 9|
| 5703 |56 → 65 → 65 / 236|17 → 33 → 30 / 141|19 / 3|
| 5727 |54 → 57 → 67 / 185|17 → 17 → 32 / 160|6 / 6|

The zero missing errors after removing 5560 positives coincide with
withholding all 133 enrolled 5560 queries. Dropping 5727 positives
left the total missing issues unchanged at .80 while six new ones
replaced six withdrawals and one wrong name changed to another.

## Post hoc control for negative pairs

[Control plan f91688344](id-positivehold-control-plan.md) followed
the original outcomes. [Code](id_positivehold_control.py) ·
[Decisions](id-positivehold-control.csv) · [Breakdown](id-positivehold-control.txt).
All 60 fits retained support when every training pair containing the
target was removed. Its reference recordings remained available.

| Training evidence removed for the query label | Correct / 302 | Wrong | Withheld |
|---|---:|---:|---:|
| None, .80 |59|4|239|
| Positive only, .80 |3|1|298|
| All pairs, .80 |66|83|153|
| Positive only, matched |19|9|274|
| All pairs, matched |41|36|225|

Removing negatives too recovered 39 of 56 lost hits at .80 but lost
two of the three retained hits. It also gained 26 previously missed
hits. Of 83 wrong names, 47 were on 5560 and 33 on 5561. At matched
volume it recovered 27 of 42 lost hits, losing eleven prior hits.
The own-versus-other deficit for removing all pairs was 7.84 points
at .80 and reversed to a 3.15-point advantage at matched volume.
That reversal disappeared without January 23. The post hoc comparison
therefore gives no stable evidence for the same deficit once negative
pairs are removed. Reweighting, feature normalization and error rates
also change. These results do not demonstrate a transferable voice
signature or an improvement suitable for deployment.

## Protocol and replay

Reproduced [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
component-weighted original calls. Keep the 15 single-label exclusions
and hold out whole dates. Future gallery dates are allowed. Refit with
the same total weight and class balance, redistributing mass equally
among remaining label cells, recomputing moments. Four candidates
remain available. The matched ranking uses intact issue counts with
no boundary ties or shortages. Unlike [#1754](id-pooledlag.md), which
removed both candidates and both dates from training and tested
independent acceptance, this test modifies one candidate's training
pairs while preserving the original four-way gallery. No independent
source attribution is available.

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11 with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use the committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [reference](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_positivehold_support.py | cmp - experiments/id-positivehold-support.txt
python3 -IB experiments/id_positivehold.py ../inputs | cmp - experiments/id-positivehold-results.txt
python3 -IB experiments/id_positivehold_control.py ../inputs | cmp - experiments/id-positivehold-control.txt
git diff --exit-code -- 'experiments/id-positivehold-*.csv'
```
