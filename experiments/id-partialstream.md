# A fixed prefix often recovers unequal tracks but overextends missing ones

T-2165 · @alitsvin with Codex · [Plan 377faa9b7](id-partialstream-plan.md) · [Code](id_partialstream.py) · [Decisions](id-partialstream-decisions.csv) · [Results by group](id-partialstream-results.txt)

**The planned test failed.** In 42 Remote windows only one supplied row
had further marks. The spectral rule assigned at least one mark to the
missing row in 5/42 (11.9%), above the 10% limit. Level alone did this
6/42 times. Exact recovery in this subset averaged 83.48% and 83.04%
respectively across seven recording groups. Removing one group could
erase that advantage.

Unlike [#2162](https://github.com/DenisSergeevitch/whales2human/pull/2162),
this task supplies no future counts. Given two correctly grouped pairs
in ABAB or ABBA order, assign **every** subsequent worksheet mark in
600 ms to the closest frozen two-click mean spectrum. Each mark uses
channel one from 2 ms before to 8 ms after its timestamp. A third row
(X) or abstention (-) breaks exact recovery. A and B denote local
worksheet rows. They establish neither individual identity nor silence.

| Remote subset | Spectral exact | Level exact | Spectral mean over groups | Level mean |
|---|---:|---:|---:|---:|
| All |143/172|121/172|77.25%|51.83%|
| Only one returns |36/42|35/42|83.48%|83.04%|
| Both return, unequal |66/80|57/80|71.97%|59.39%|
| Both return, equal |41/50|29/50|81.67%|47.36%|
| Exactly two each without X |19/22|14/22|75.93%|57.41%|
| B first, both return |36/40|27/40|83.93%|53.66%|
| First trial per file |19/26|14/26|77.08%|55.21%|
| Strict |139/167|118/167|74.50%|54.61%|

The 12 Remote groups follow [#1472](id-bootstrap.md). Spectra recovered
667/718 marks. The 30 ms earlier cut, repeated prefix, elapsed-time and
periodic controls averaged 15.43%, 26.33%, 29.02% and 8.98% exact.
The smallest overall spectral lead after any group deletion was 18.64
percentage points. Unequal trials spanned ten groups. Four trials in
one group contained five third-row marks, all forcibly attributed to A
or B. No trial was empty. Five trials had close marks, including one
with repeated cuts. No full channel, prefix or signal cut repeated
across trials within panel. Excluding close, clipped or repeated cuts
still left 5/41 false continuations. The checks cannot rule out partial
recording overlap or dependence across files.

S04 had 115/127 nonempty recoveries versus 98/127 by level, 478/500
individual hits, 60/68 unequal recoveries and 0/44 false continuations.
One horizon was empty. All seven third-row marks in three trials were
assigned. Results depend on two days, 96/107 versus 79/107 on May 20
and 19/20 for both on May 23. The strict subset retained one day and
45/47 spectral recoveries after excluding 78 clipped and four close
trials with overlapping exclusions.

## Extra peaks expose the coverage tradeoff

[Follow-up plan cba2d452e](id-partialstream-control-plan.md) · [Code](id_partialstream_control.py) · [Decisions](id-partialstream-control.csv) · [Counts](id-partialstream-control.txt)

Insert offline high-amplitude bandpassed peaks over 10 ms from every
worksheet mark. Compare forced choice with withholding a label when
distance to the winning mean exceeds that pair's internal distance.

| Panel and rule | Correct A/B | Wrong A/B | A/B withheld | X assigned | Extra peaks assigned | Missing row called before → after insertion |
|---|---:|---:|---:|---:|---:|---:|
| Remote forced |667|46|0|5/5|357/357|5 → 25 of 42|
| Remote gated |360|10|343|0/5|24/357|2 → 4 of 42|
| S04 forced |478|15|0|7/7|358/358|0 → 20 of 44|
| S04 gated |258|9|226|1/7|28/358|0 → 1 of 44|

Extra peaks appeared in 127 Remote and 112 S04 windows. The empty S04
horizon drew six assignments under forced choice and zero with the gate.
Origins are unknown. Neither these assignments nor the gate's rejections
have verified error labels. The gate withheld almost half of known A/B
marks. Its reduced assignment count cannot rescue the original test.
These are repeatedly studied recordings with supplied prefix membership,
retrospective timing-row deduplication and no independently confirmed
caller labels.

## Replay

Use Project CETI, DSWP and University of Haifa [Remote](../SOURCES.md#s62r-remote-codas)
and Gubnitsky et al., CETI and DSWP [S04](../SOURCES.md#s04-may-recordings)
files laid out as in [#1472](id-bootstrap.md). Its loader verifies the
input manifests. The first command writes the main decisions and the
second writes the control CSV. Both print summaries.

```sh
python3 -IB experiments/id_partialstream.py ../inputs
python3 -IB experiments/id_partialstream_control.py ../inputs
```
