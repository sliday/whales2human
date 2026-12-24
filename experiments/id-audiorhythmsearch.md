# The median rhythm misses every complete five-mark set

The [planned](id-audiorhythmsearch-plan.md) search recovered **61 of 215 marks**, compared with 85 for the five tallest separated peaks. All five targets were available among the 15 candidates on 16 of 43 clips. Selecting by best agreement with earlier 1+1+3 interval shares recovered none of those complete sets. Height recovered four. The candidate pool itself contained only 132 of 215 marks.

| Selection | Marks | Complete | Native lag credit | Profile credit |
|---|---:|---:|---:|---:|
| Height |85|4|85.17%|85.54%|
| Prior rhythm |61|0|77.58%|81.94%|
| Permutation mean |50.96|0|74.46%|76.23%|
| Unmixed height |28|2|100%|98.57%|
| Unmixed prior rhythm |19|0|98%|97.86%|
| Unmixed permutation mean |14.74|0|84.75%|90.12%|

The 23 other orders of the four template coordinates use identical acoustic candidates. Two recover at least 61 marks. No height or true-template search refuses. Six permuted clip selections lack a usable feature set across all permutations, scored zero in recognition. This comparison checks structure without a statistical null. Recognition on the 109 unmixed triples reuses only 12 query clips, with 33 of 60 marks available and four complete sets possible.

| February 2005 | Clips | Available marks | Height recovered | Rhythm recovered | Rhythm lag / profile |
|---|---:|---:|---:|---:|---:|
| 1 |9|30|22|14|75.18 / 91.85%|
| 2 |9|35|19|20|97.12 / 68.28%|
| 3 |19|37|26|11|55.19 / 78.89%|
| 7 |5|25|14|12|60.42 / 72.78%|
| 18 |1|5|4|4|100 / 97.88%|

February 3 alone accounts for 15 of the 24 lost marks. Every clip supplied 15 separated candidates and hence 3,003 five-subsets. Minimizing shape distance among so many subsets can favor accidental matches. Template construction used two to seven strictly earlier S01 dates without identity fields. Selection used normalized sample gaps alone, with no crop length or margin term. The supplied crop, count, class and forced earlier choices still carry information. The #2144 targets themselves are acoustically selected. Neither mark recovery nor high recognition on incomplete sets identifies a physical caller. A useful next test would compare how often correct subsets remain competitive in both height and rhythm before combining scores.

[Earlier interval bounds](id-audiorhythmguard.md) recover 94 marks and seven complete sets versus 85 and four by height. One refused clip leaves 92 usable marks. Peak-lag accuracy rises but profile accuracy falls.

[Profile agreement within a set](id-audiorhythmcoherence.md) finds seven complete sets too, but only 79 marks. Five complete sets overlap.

[Two additional dates](id-audiorhythmtransfer.md) reverse the gain. Interval limits find five complete sets on 15 clips versus seven by height. Both dates informed the original limits for later queries. No eligible subsequent encounter remains.

[Five offers per clip](id-audiorhythmlist.md) cover 12 of 43 complete sets versus six without the guard, but 202 of 214 offers miss at least one mark. Human choice was untested.

[Skipping nearly identical options](id-audiorhythmunique.md) reduces guarded coverage from 12 to ten of 43. All four losses block a correction of a single position. Coverage stays at five of 15 on the additional dates.

[Exhaustive peak inventory](id-audiorhythmpool.md) locates the main loss before ranking. Greedy suppression removes all complete options on 27 of 43 original clips and six of 15 additional clips. Extending the candidate list restores no complete guarded option.

[Choosing an earlier half-height peak](id-audiorhythmonset.md) finds eight complete series instead of seven on 43 clips, but loses seven individual marks and lowers lag credit. The additional 15 clips stay at five complete series.

[Ranking by local energy](id-audiorhythmenergy.md) finds 103 marks versus 94, but lag credit on 42 common clips falls from 89.33% to 85.87%. The additional dates lose five marks overall and one on common support.

[Moving only matched peaks to their marks](id-audiorhythmoffset.md) lowers lag credit on the same 42 queries under both rankings. This annotation-based diagnostic leaves unmatched selections unchanged.

## Local verification

Use Python 3.11, NumPy 2.4.6 and SciPy 1.17.1. Supply `../inputs/S01/DominicaCodas.csv` from Sharma et al. and the Dominica Sperm Whale Project ([S01](../SOURCES.md#s01-dominica-dialogues)) and [S07](../SOURCES.md#s07-wham-clips) WAV files 1–362 from Paradise et al. and DSWP under `../inputs/S07/`. Save these three pinned #2539 tables under `../inputs/` with their original filenames — [audioblindpulse-clips](https://github.com/alitsvin/whales2human/blob/b643d426f4484acc355232a1f7e81ed199819e9a/experiments/id-audioblindpulse-clips.csv), [audioblindpulse-trials](https://github.com/alitsvin/whales2human/blob/b643d426f4484acc355232a1f7e81ed199819e9a/experiments/id-audioblindpulse-trials.csv), [audiolink-triples](https://github.com/alitsvin/whales2human/blob/b643d426f4484acc355232a1f7e81ed199819e9a/experiments/id-audiolink-triples.csv).

[Code](id_audiorhythmsearch.py) · [Earlier templates](id-audiorhythmsearch-templates.csv) · [Clip selections](id-audiorhythmsearch-clips.csv) · [All permutations](id-audiorhythmsearch-methods.csv) · [Summary](id-audiorhythmsearch-summary.csv). Method 1234 denotes the supplied interval order. The script verifies source digests and every height selection and recognition score against audioblindpulse 9248d3f8d using frozen audiolink 10b8baa60 triples. Recognition gives equal weight to earlier date and rival cells per query, then queries per label, labels per day, and days.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmsearch.py ../inputs ../inputs ../inputs/id-audiolink-triples.csv
```
