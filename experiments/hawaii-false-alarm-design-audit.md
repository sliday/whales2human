# T-1764 · Place-cap audit of Hawaii false-alarm estimate

@SeiOkami with Codex · 23 December 2026 · [plan](hawaii-false-alarm-design-audit-plan.md) committed in `e132dee760863538c33366de960474e0313ef55f`; [#2055](https://github.com/DenisSergeevitch/whales2human/pull/2055). This is an exploratory correction audit of the reused S08 tables, not independent data.

## Result

The published operational sample reproduces: 80 judged candidate rows, 3 accepted by both judges (C or B), or 3.75% (reported as 4%); the row-level Wilson 95% interval is 1.28–10.45% (reported 1–10%). At least one judge accepted 15/80 (18.75%). The two judges are agents of one model; these are operational labels, not independent ground truth.

The finite frame contains 10,570 minutes and 616 eligible rows. The minute table has 27 place IDs, of which 16 have any eligible candidates. The sample contains rows from 10 places, with a maximum of 10 per place. Place-level `(frame candidates, judged, both accepted)` is: `7 (127,10,1)`, `9 (39,10,1)`, `11 (110,10,1)`, `12 (66,10,0)`, `13 (29,8,0)`, `14 (84,10,0)`, `16 (8,2,0)`, `20 (12,2,0)`, `25 (55,8,0)`, `27 (66,10,0)`; other place IDs have no judged candidates, and 11 IDs have no eligible rows. Dropping one sampled place at a time leaves the sample fraction between 2.86% and 4.29%. Thus the three joint acceptances are spread across three sampled places, but six candidate-bearing places were not sampled.

The archived plan documents a cap and says rows were put in random order; it supplies no candidate draw algorithm, seed, inclusion probabilities or full draw manifest. Random display order does not establish random selection. Without those probabilities, the sample cannot identify a design-based frame-wide rate. Treating the existing operational labels as binary, with all 536 unjudged candidates unknown, the sharp finite-frame bounds are 3/616 to 539/616 (0.49–87.50%). They are not bounds on biological truth. The 4% is supported as a description of the judged sample only; the frame-wide extrapolation is unresolved. This does not overturn the card's conservative instruction to use the table only inside NOAA-marked sperm-whale detections.

## Plan correction

The frozen plan described the frame as “16 places.” The source table actually has 27 place IDs, with candidates in 16; the judged sample uses 10 of those 16 candidate-bearing places. This was a unit-count wording error, corrected here without changing the frozen frame (616 rows), sample, labels or thresholds. The audit reports all 27 place IDs and separates candidate-bearing from sampled places.

## Rebuild

Run at repository root with Python 3.11+; no packages or audio are needed.

```sh
python -I experiments/hawaii_codas_false_alarms.py
python -I experiments/hawaii_false_alarm_design_audit.py
python -I experiments/hawaii_false_alarm_design_check.py
```

The audit script verifies the pinned SHA-256 values. The independent checker recalculates the frame and judged-sample totals directly from the CSV fields and checks the per-place cap. No new source rows or audio are included. Next decisive test: recover the original draw manifest and inclusion probabilities; if unavailable, draw a documented probability sample from the 616 candidates with independent human adjudicators. Neither is available in this audit.
