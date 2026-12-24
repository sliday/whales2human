# Removing a third name changes agreement decisions for 19 of 144 requests

[Plan](id-markdistractor-plan.md) · [Single-name edits](id-markdistractor-edits.csv) · [Schedules and exclusions](id-markdistractor-summary.csv)

Freeze #2221's original two finalists on each natural query solely for defining eligible historical exclusions. Then remove each earlier label outside that pair and replay both fitted models on the remaining data. The original 449 decisions reproduce. Of 403 eligible edits, 124 were included among #2221 mask decisions and 279 remove names absent on the query date. #2320 removed dates with fixed weights. Callerblind restricted both sides to isolated crops. Here every natural query remains in place.

## Other names only

Fifteen edits remove the actual name, which was already outside the original pair. All 15 still receive a wrong forced choice and abstain under .80. The main table excludes them. The 388 remaining edits cover 144 requests including 24 edits for 12 first-time 5130 queries. Each original decision is repeated once per eligible other name. These are sensitivity counts rather than performance on independent trials.

| Decision | Changes | Affected queries | Equal-query change rate | Hits before → after | Errors before → after | Refusals before → after |
|---|---:|---:|---:|---:|---:|---:|
| Leader | 63 | 50 | 16.9% | 219 → 227 | 169 → 161 | 0 → 0 |
| Direct | 15 | 13 | 4.5% | 262 → 263 | 126 → 125 | 0 → 0 |
| .80 | 45 | 40 | 12.2% | 96 → 102 | 24 → 31 | 268 → 255 |
| Agreement | 21 | 19 | 5.4% | 93 → 98 | 6 → 10 | 289 → 280 |

Equal-query rates average over eligible edits for each query, then across queries. Agreement loses five hits and gains ten. Four changes on newcomers all involve 5130 on 1 February. One error disappears and three appear. For 5560 five abstentions become three hits and two errors. The two errors arise on 7 and 17 February after removing 5130. Agreement changes occur on five dates with 5, 7, 4, 4 and 1 events on February 1, 3, 7, 17 and 18. No single date or true label eliminates the sensitivity.

## Component and model dependence

All 403 removals also remove clips carrying other labels through the original PCM component purge. In 387, at least one finalist loses clips. Eighteen lose a whole finalist date, only one of which changes the gate. Neither finalist disappears entirely. No other enrolled query label loses its entire history. A clean stratum with zero collateral removal does not exist.

Deleting only the nonfinalist's own clips while refitting and keeping co-recorded material is a diagnostic control. At fixed verifier weights this change would leave both finalists and the direct comparison untouched because surviving scores are independent per label. In the 388 other-name edits, this refit alone changes 50 leaders, nine direct decisions and 34 agreement choices relative to the original. Adding the shared-component purge changes 32 leaders, 15 direct decisions and 23 gate choices relative to that control. Changes overlap and can reverse. This control cannot serve as a clean missing-name test. It demonstrates sensitivity to refitting even with the two surviving histories held intact. The catalogue labels do not establish physical sources.

## Mechanism and attempted safeguards

[Separating model and gallery changes](id-markgallery.md) reproduced 19 of 21 transitions by refitting the verifier alone. It also introduced ten transitions absent after the full purge. [Restricting the verifier to the finalists](id-marklocal.md) lost four correct decisions on the 106 supported queries. [Requiring robust historical support](id-markcoverage.md) lost 27 correct natural calls to prevent one error. These are retrospective diagnostics on the same small catalogue. The proposed labels do not independently establish who clicked.

[Two daily confirmations](id-markdays.md) retained 27 hits and one error on the original queries. None survived all component refits. One historical component supplied the second date for 24 of those hits. This diagnostic reuses the same dates as #2336.

[Matched support for 5560 and 5561](id-marktwins.md) falls to one potential same-day, same-type contrast after excluding shared crops and ambiguous marks. None remains within the supported finalist queries.

[All ten label pairs](id-markatlas.md) lack a repeated shared type across dates after the full crop screens. [Taking one representative per unmixed block](id-markblocks.md) does not restore any pair. [Historical coverage bounds](id-markpotential.md) count the missing sessions under separate support requirements. They cannot establish future accuracy.

[Allowing a type change between dates](id-marktypes.md) leaves no eligible comparisons after shared windows are removed. [Observed waiting times](id-markfuture.md) show that only three labels had queries after their reference history became robust to any one block loss. All three first usable returns occurred on February 3.

[Removing the common pulse](id-markrescue.md) still leaves 61,331 shared waveform samples between clips 227 and 251. Each remaining pulse context appears in the other clip.

[Transitive overlap audit](id-pcmleak.md) extends the graph to all 362 crops. The 131 additional clips leave all 172 original labelled components unchanged at the 1,102-sample threshold.

[Lowering the threshold to 64 samples](id-pcmshort.md) finds no further nonconstant exact copies. This does not exclude processed copies.

[Signed gain screening](id-pcmgain.md) recovers all 109 long exact overlaps and adds no new pairs. Searches can miss transformed copies without a matching sign pattern.

[All tied placements](id-pcmoffset.md) still leave [13 disjoint cross-label conflicts](id-pcmexclusive.md) requiring at least one clip withdrawal each. The 8,192 minimum withdrawal sets preserve [all 20 occupied label-date cells](id-pcmroster.md) and the historical coverage status of every original query. This does not resolve source identity.

[Scoring each minimum exclusion set](id-pcmoffers.md) keeps the same three false agreement calls on label 5130. Correct calls range from 30 to 34 among 144 original queries. This comparison fixes the trained models and timing choices.

[Refitting after excluding both endpoints](id-pcmpurge.md) retains all three newcomer errors and adds two incorrect calls on 5561. On the common 114 queries correct suggestions increase from 31 to 34. That gain disappears when February 3 is omitted.

[Matched removals](id-pcmplacebo.md) reproduce at least two enrolled errors in 58 of 199 label-day draws. [Four February 2 clips](id-pcmfour.md) reproduce both observed errors when removed together. The other 22 exclusions alone reproduce neither.

[Clip 207](id-pcm207.md) affects the two previously selected queries through shared verifier training on reduced histories. Transferring its pulse features to another same-day example prevents both errors by withholding the answer. Transferring normalized rhythm alone does not.

[Separating autocorrelation bins from peak lag](id-pcm207signal.md) localizes the two withdrawals to the bins. The exchanges also lose one to three correct suggestions on the same day.

## Replay

Place #2221 at commit 72e6cb5dc in ../research-id-runoff and its input tables in ../inputs. Use Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.

Follow [the pinned #2221 replay](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) for dependencies, and include its id-runoffmask-decisions.csv under ../inputs. The script checks natural and available masked outcomes before reporting.

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -IB experiments/id_markdistractor.py ../inputs ../research-id-runoff/experiments
git diff --exit-code -- 'experiments/id-markdistractor-*.csv'
```
