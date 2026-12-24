# Historical interval ranges recover seven complete sets from sixteen possible

The [planned](id-audiorhythmguard-plan.md) four-gap guard improves mark recovery on the frozen 43 queries. **Seven complete sets versus four by height alone** pass the original 88-sample matching check. Duration alone adds only one mark and no complete set. Neither guard removes any of the 16 complete sets available among the 15 candidates. Even with all interval guards, nine complete sets lose the rank comparison, placing second through 21st.

| Selection | Feasible subsets | Matched / 215 | Complete / 43 | Refused clips | Lag credit | Profile credit |
|---|---:|---:|---:|---:|---:|---:|
| Height |129129|85|4|0|85.17%|85.54%|
| Prior normalized shape |129129|61|0|0|77.58%|81.94%|
| Duration and height |80016|86|4|0|83.86%|86.70%|
| Duration, intervals and height |1676|94|7|1|87.29%|83.13%|

Only four of the original 43 shape selections fall outside historical duration limits. Eight fail at least one combined limit, leaving 35 admissible choices without a single complete recovery. Historical tempo therefore explains only part of the shape rule's failure. The rank-based rule still loses profile credit against height, so higher mark recovery does not guarantee better catalogue choices.

Clip 172 selects sample 36 near the left edge, preventing the required 88 preceding samples. Its two matched marks count in selection, leaving **92** matched marks on usable clips. The 85 affected recognition trials receive zero credit in the common denominator. Every clip had a feasible timing subset. Selection never uses file duration as a target.

| February 2005 | Clips | Available marks / complete sets | Height marks / complete | Duration marks / complete | All limits marks / complete |
|---|---:|---:|---:|---:|---:|
| 1 |9|30 / 3|22 / 1|22 / 1|23 / 1|
| 2 |9|35 / 5|19 / 1|20 / 1|23 / 1|
| 3 |19|37 / 2|26 / 1|26 / 1|28 / 2|
| 7 |5|25 / 5|14 / 1|14 / 1|15 / 2|
| 18 |1|5 / 1|4 / 0|4 / 0|5 / 1|

On 12 unmixed queries the ceiling is 33 marks and four complete sets. Combined limits yield 29 marks and three sets against 28 and two for both height and duration, and 19 and zero for normalized shape. No unmixed query is refused. Lag and profile credit with combined limits are 100% and 99.29% on 109 reused triples.

Original eligibility, five clicks, the crop, rhythm class and supplied candidates remain privileged. Mark recovery measures alignment with prior annotations. It cannot verify the caller or performance on continuous recordings. A useful next test would evaluate a frozen interval guard on unseen dates with independent timing annotations.

## Replay

[Code](id_audiorhythmguard.py) · [Historical bounds](id-audiorhythmguard-limits.csv) · [Clip choices and ranks](id-audiorhythmguard-clips.csv) · [Daily and pooled results](id-audiorhythmguard-summary.csv). The replay verifies both old choices and scores against audiorhythmsearch 8bb22d9fc and the blind baseline against audioblindpulse 55cb16dfe. Method 1234 denotes normalized shape. Historical bounds use all eligible earlier S01 records, with inclusive extrema converted to integer sample limits. Recognition keeps the original audiolink 10b8baa60 weights.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmguard.py ../inputs ../inputs ../inputs/id-audiolink-triples.csv experiments
```
