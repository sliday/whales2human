# A channel contrast survived level matching on 23 of 83 targets

Local [plan](id-weaklevel-plan.md) · [Code](id_weaklevel.py) · [Support](id-weaklevel-support.csv) · [Contrasts](id-weaklevel-contrasts.csv) · [Dates](id-weaklevel-summary.csv)

The mean channel 1, 3 and 4 contrast on the **same 23 targets**
was +0.1559 with the original shifts and +0.1509 after matching
on channel 2 peak count and level. The full 83-target value of
+0.2208 from [weakassign](id-weakassign.md) is not a matched
comparison. Most of the apparent reduction comes from losing
targets without comparable controls.

Neither comparison establishes assignment of a specific peak.
On the 23 queries, 11 alignments (47.8%) were within 1 ms of
a B peak versus 60.1% averaging matched controls per query.
The guarded subset gave 6/10 versus 43.3%. These small subsets
do not establish a stable timing advantage.

## Matching and support

Require one or two #1622 channel 2 peaks in the ±10 ms gate,
with no nearby SW track mark. Match counts exactly and require
the maximum peak envelope relative to its local two-second
median to differ by at most 3 dB. Keep every eligible shift.
Of 192 original comparisons 148 matched count and 31 also
matched level. The number of targets fell from 83 to 73 and
then 23, spanning 15 blocks in eight files on four dates.
The [11.02,13) guard left 14 comparisons for ten targets.

| Transfer date | Targets | Original shifts | Matched shifts | Matched after dropping date |
|---|---:|---:|---:|---:|
| Oct 30 |5|+0.0116|−0.0165|+0.2067|
| Oct 31 |10|+0.1353|+0.1040|+0.1665|
| Nov 2 |5|+0.1826|+0.1774|+0.1421|
| Nov 5 |3|+0.2940|+0.3387|+0.0883|

Average within query then equally within block, file and date.
The average remained positive after every date omission,
although one individual date reversed. November 5 contributes
only three observations from one file. Equal query weighting
gave +0.0972 after matching. Channel 2 itself gave +0.1074
under the hierarchical weights. With the time guard the three
other channels gave +0.1382 before and +0.1405 after matching.
The separate clock-screen files contributed seven matched
targets (+0.1526) and only one in the guarded comparison.
This sensitivity test cannot isolate a physical source from
recording context or other unmeasured differences.

## Replay

Run `python3 -IB experiments/id_weaklevel.py ../inputs` after
[weakassign](id-weakassign.md) with its #1622 peak tables and
environment. An optional second argument specifies the directory
containing the weakassign support and trace tables. No waveform
alignment is recomputed. The code checks both hashes and saves
support before opening the trace. All original per-target
contrasts agreed within 1e-14 and a separate nested mean
reproduced the primary difference.
