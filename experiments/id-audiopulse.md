# The strongest equal-volume pulse advantage disappears without February 3

**The veto fails the planned robustness check.** Remove each
matched pulse separately from the query autocorrelation only.
Keep the original suggestion if every deletion preserves its
winner. Against the top-two probability gap, purged full gains
three hits and prevents two hidden errors. Omitting February 3
leaves both differences at zero. Purged profile ties the gap on
hits and allows one extra hidden error.

## Common slots

On 253 slots per arm (103 clips on four dates, 150 known trials,
103 hidden), entries give retained hits / wrong known / hidden
errors. All controls match the veto count separately inside each
date and mask. All remaining slots are withheld.

| History and inputs | Forced | Stable | Highest probability | Largest gap | Veto refusals |
|---|---:|---:|---:|---:|---:|
| Original full |122 / 28 / 103|116 / 19 / 93|114 / 21 / 93|115 / 20 / 93|25|
| Original profile |122 / 28 / 103|111 / 23 / 88|110 / 23 / 89|109 / 24 / 89|31|
| Purged full |120 / 30 / 103|114 / 22 / 90|111 / 22 / 93|111 / 23 / 92|27|
| Purged profile |118 / 32 / 103|108 / 22 / 86|106 / 24 / 86|108 / 23 / 85|37|

Original full loses its one-hit edge over gap without February
17 or without mask 5727. Original profile loses both advantages
without February 3. Purged full gains one to three hits and
prevents one to two hidden errors when dropping each mask.
Removing test label 5561 with decisions fixed eliminates every
hit advantage over gap. This last diagnostic can change volumes,
including one fewer accepted slot for purged full. Adding January
26 back yields 271 slots, with stable minus gap hit differences
of +1, +2, +2 and 0 respectively.

## Starting from offers at .90

Require the same winner above or at .90 on every deletion.
The hit advantage vanishes in all four fits. Matching controls
draw only from original .90 offers.

| History and inputs | Original .90 | Stable .90 | Probability | Gap |
|---|---:|---:|---:|---:|
| Original full |20 / 3 / 23|14 / 2 / 16|15 / 2 / 15|15 / 2 / 15|
| Original profile |21 / 1 / 28|15 / 1 / 17|16 / 0 / 17|16 / 0 / 17|
| Purged full |14 / 3 / 19|8 / 2 / 12|8 / 2 / 12|8 / 2 / 12|
| Purged profile |17 / 1 / 22|10 / 1 / 14|12 / 0 / 13|13 / 0 / 12|

## Method and replay

[Plan 551a728a4](id-audiopulse-plan.md) · [Code](id_audiopulse.py)
· [Every pulse](id-audiopulse-trace.csv) · [Slots](id-audiopulse-slots.csv)
· [Decisions](id-audiopulse-decisions.csv) · [Omissions](id-audiopulse-summary.csv)

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiopulse.py ../inputs`
with S01/S07, [#2144 anchors](https://github.com/DenisSergeevitch/whales2human/blob/8bd0d92fd00838201f765672404c3e37e4e1ff49/experiments/id-sharedmarks-anchors.csv) saved as `../inputs/id-sharedmarks-anchors.csv`, the included component table and audioprior slots.
Credit Sharma et al., Paradise et al. and DSWP (CC BY 4.0).
All 231 original 30-bin profiles reproduce within 1e−12 and all
1,084 chronological winners and probabilities within 1e−10.
Use only previous dates, remove the hidden name, and for purge
also remove earlier components touching that name. Keep the
[model](id-blockreject.md), training scaling, count and nine
padded intervals fixed. Omit a 441-sample window contribution
before averaging the remaining curves and finding bin maxima.
A deletion probes dependence on an extracted feature. Shared
audio, ambiguous peaks and repeated masks preclude independent
source conclusions. Equal-volume controls need retrospective batches.
