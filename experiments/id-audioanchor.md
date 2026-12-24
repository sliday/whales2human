# The mixed flag reaches 5703 through two crop margins

Clip 97, the only January 23 five-click 5703 reference, shares
**zero recorded samples with clip 145 (5561)**. The #2141 mixed
component connects them through clip 126, also labelled 5703.
The #2144 clock and direct PCM comparisons give the following
intersections in samples at 44.1 kHz.

| Clips | Shared PCM | Samples from either marked cut inside other crop | Nearest centers apart |
|---|---:|---:|---:|
|97 and 126|5,036|0|39,067|
|126 and 145|2,500|0|41,515|
|97 and 145|0|0|89,161|

Neither edge reaches the marked coda spans. The shared margins
can contain unmarked sounds. All 55 cuts from the eleven focal
clips are unique across clips, even allowing every tied optimum
in the 231-clip gallery. The ten later hits each occupy a separate
component under both definitions. Only two dates contribute,
January 26 (161) and February 18 (323–328 and 330–332). The tenth
February 18 hit in the full ledger belongs to 5727, clip 329.

## Replacing interval values with detected gaps

All ten 5703 agreements persist for **every** optimal peak set.
Each focal clip has 10–37 tied grid positions yielding just one
distinct five-mark set. Of 52 five-click references, 28 have one
set, 17 have two and seven have three. The 286,654,464 possible
joint reference configurations reuse the same 52 clips. The
smallest possible lead of the 5703 median Euclidean distance
over its nearest competitor is 0.19189 on clip 161. All ten
original detected choices have 5561 as closest rival.

For each query set, lower-bound the rival distance by taking
each rival reference's minimum distance over its alternatives
before computing each name's median. Use the maximum per 5703
reference. This gives the exact worst lead because the median
and minimum are monotone and choices can vary by reference.
Reverse the extrema to obtain the best lead. The same query
choice applies to all candidates. Positive worst leads establish
simultaneous robustness even with shared references.

**This is conditional reproducibility.** All eleven focal clips
carry the catalogue category 5-NOISE. Only 5561 also has that
category among the other three candidates. The original timing
vote pools all five-click types. S01 intervals guide the #1399
peak search, so remeasuring from S07 cannot independently validate
a label. The ten calls were selected for agreement. They share
a single reference and nine share a date. Acoustic selection was
held fixed. No inference about unmarked pulses or caller identity.

## Replay

[Plan f918fb27c](id-audioanchor-plan.md) · [Code](id_audioanchor.py)
· [Overlap](id-audioanchor-overlap.csv) · [Center sets](id-audioanchor-sets.csv)
· [Leads](id-audioanchor-leads.csv)

Run `python3 -IB experiments/id_audioanchor.py ../inputs`.
Use S01/S07 (Sharma et al., Paradise et al. and DSWP, CC BY 4.0),
local #2141 id-pcmfolds-edges.csv and #2144 id-sharedmarks-anchors.csv,
and the included audiosingle votes. Install NumPy and SciPy. Place [anchors](https://github.com/alitsvin/whales2human/blob/2d8a79419b34b7d70a5e73af81bf245856e270d6/experiments/id-sharedmarks-anchors.csv) and [center sets](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markambiguity-sets.csv) in `../inputs/` under their original filenames and S07 mono WAV files 1–362 in `../inputs/S07/`. The script re-detects all
231 clips, verifies every optimal center set and every published
chosen center, then tests original 441-sample cuts and timing votes.
