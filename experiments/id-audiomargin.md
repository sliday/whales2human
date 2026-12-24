# The top-two gap misses one extra channel change in each full-model direction

The gap fails the planned comparison. On 172 paired March 2, 2015
clips the top name changes six times for the full model and 18
times for profile. Flagging the 35 lowest scores from one side
alone, maximum probability captures one more change in each full
direction. Profile counts tie. AUC credits a lower score on a
changed clip than on a stable one. The first channel shown supplies
the risk score.

| Model | Direction | Gap AUC | Maximum AUC | Gap captured / false flags | Maximum captured / false flags |
|---|---|---:|---:|---:|---:|
| Full | A to B |.647|.653|3 / 32|4 / 31|
| Full | B to A |.844|.881|4 / 31|5 / 30|
| Profile | A to B |.730|.774|8 / 27|8 / 27|
| Profile | B to A |.710|.780|8 / 27|8 / 27|

## Episode dependence

Six sw061b episodes contain 38, 25, 35, 16, 1 and 57 scored
clips. Restricting comparisons to each episode and averaging
informative episodes equally reverses the profile ordering.
This changes which pairs enter and their weights. The single-clip
episode has a profile change and no stable comparator.

| Model and side | Informative | Gap / maximum within episodes | Gap minus maximum AUC dropping one episode | Capture difference dropping one |
|---|---:|---:|---:|---:|
| Full A |4|.711 / .724|−.047 to +.028|−1 to +1|
| Full B |4|.889 / .905|−.056 to −.016|−1 to 0|
| Profile A |5|.766 / .719|−.082 to −.025|−3 to +1|
| Profile B |5|.744 / .699|−.118 to −.050|−2 to +1|

No changes occur on 13 near-copy February 2007 pairs. All AUCs
there are undefined. Only one date can test the ranking. The two
directions reuse the same changes. Agreement provides no independent
evidence of identity.

## Replay and scope

[Plan 9bc6d8ee8](id-audiomargin-plan.md) · [Code](id_audiomargin.py)
· [Eligibility](id-audiomargin-inventory.csv) · [View scores](id-audiomargin-scores.csv)
· [AUC, quotas, episodes and omissions](id-audiomargin-summary.csv)

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiomargin.py ../inputs`
with S01/S07, S19A and the included [center inventory](id-audiocenter-inventory.csv). Use the same S19A file as in [the episode audit](id-audiopauses.md), here named `../inputs/S19A/dswp-2014-2016-retagged-maor-2025.csv`.
Credit Sharma et al., Paradise et al., Assayag et al. and DSWP.
Use [#2130](id-blockreject.md) on the 231 earlier 2005 clips.
Unlike the prior crossed analysis, each waveform uses its own
detected positions without requiring a match on the other view.
The paired eligibility check still requires both channels and
the existing timing annotation. Of 200 mapped 2015 clips, 14
fail timing and 14 lack four detections on both sides. The same
172 remain, so the two support panels coincide. The quota uses
a full batch. No online availability is assumed. The 30-second
groups come directly from [S19A clustering](stereo_caller_label.py).
