# A one-sample historical change admits ten false outsider offers

The zero-error result depends on the frozen calibration. Moving the native lag of February 1 clip **170 from 150 to 151** changes the historical cutoff in 1,104 of 1,753 broad slots. It adds 32 hits and 10 errors to the original 595 hits and zero errors. All ten new errors are February 3 outsiders on clips 244 (four) and 245 (six). A permitted distance of half a sample becomes one sample in each case. Each false issue lies exactly one sample from the winner. Changing evaluation alone for this clip changes no decision.

## Separate substitutions and joint bounds

The [planned comparison](id-audioguardrecal-plan.md) tests all 81 nonchosen center sets in [markambiguity b5058e110](https://github.com/alitsvin/whales2human/blob/b5058e110ffde82155a208275bdce4dc98db8bb9/experiments/id-markambiguity-sets.csv) (save in `../inputs/`) one at a time, including unchanged lags and irrelevant clips. The largest single loss comes from query 235 or 236, each costing 82 correct issues. The largest single gain in issues is 42 from clip 170. The table gives separate extrema per column.

| Broad perturbation | Issues | Hits | Member errors | Outsider errors | Total errors | Most changed decisions |
|---|---:|---:|---:|---:|---:|---:|
| Single, evaluation |513–598|513–598|0|0|0|82|
| Single, calibration |595–637|595–627|0|0–10|0–10|42|
| Single, both |513–637|513–627|0|0–10|0–10|82|
| Joint, evaluation |372–598|372–598|0|0|0|234|
| Joint, calibration |595–684|595–658|0–3|0–23|0–26|89|
| Joint, both |394–679|379–656|0–3|0–28|0–31|278|

Nine clips have alternative lag values across all broad roles. Exhausting 512 assignments, one maximum-error example uses 170 at 151, 236 at 154 and 243 at 149. It gives **546 hits and 31 errors**. Sixteen outsider errors involve clips 243–245 on February 3. February 7 adds 12 outsider errors and three wrong member names on clip 283 alone. For this assignment, evaluation alone gives 476 hits without errors and calibration alone gives 633 hits with 25 errors. The two effects interact.

All 348 overlapping roster comparisons retain their original 245 hits and 103 refusals, even though up to 316 slot thresholds move. On 34 unmixed slots all 64 joint lag assignments retain 11 hits and allow four to seven outsider errors. Recalibration alone leaves all decisions unchanged there. These are counts of reused comparisons. The joint ranges allow each clip any of its stored alternatives consistently across roles. They do not measure probabilities, validate source labels or bound alternative data selection.

## Replay

[Code](id_audioguardrecal.py) · [Single substitutions](id-audioguardrecal-single.csv) · [Changed calibration groups](id-audioguardrecal-cuts.csv) · [All joint assignments](id-audioguardrecal-joint.csv) · [Maximum-error examples](id-audioguardrecal-errors.csv). The duration panel is broad. Moved counts slots with changed permitted distances. Set rows are one-based excluding the header. Each scenario reuses the same dates, screened history and reference component exclusions. Compute within-day medians of nearest absolute distances, then the median across at least two strictly earlier dates. Retain the inclusive threshold and refuse equal winner distances. Verify all original cuts, dates, history counts and offers, and replay the maximum-error examples independently with scalar medians.

Use the [main replay inputs](id-audioabsent.md#local-verification) with audiopeakcut e169736df, audiolink 10b8baa60, audioscreen d85428cce, audioindependence and markambiguity inputs. Audioguardties bb42491ca verified the alternative lags against raw PCM.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardrecal.py ../inputs
```
