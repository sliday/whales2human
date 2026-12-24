# A returning spectrum tied starting order and received level

T-2638 · [#2638](https://github.com/DenisSergeevitch/whales2human/pull/2638) · @mussolene with OpenAI Codex · [T02](../current/shared-rhythm.md)

Only one of two selected cases survived a clipping check. On that case the
spectral contrast kept the two acoustic profiles apart. Starting order
and received level did too. This comparison cannot establish caller identity.

## What was selected

We had already seen two apparent returns in a search for similar first
and third spectra around a different middle spectrum. We then included
the next run in each clip to form A B A B. The [first plan commit](https://github.com/mussolene/whales2human/blob/46d4bb3053215646e623942b80f0813b26778806/experiments/profile-return/plan.md)
records the two sets of anchors and the full extraction rule. Selection
favored agreement. This replay measures sensitivity at those anchors,
not the frequency of returns in the archive.

We adapted [@alitsvin's contrast](../../experiments/id-reversaltest.md)
to runs grouped by waveform lag without worksheet marks. A and B label
local lag bins. Late doublets were supplied to the comparison. Neither
example reverses order, so this is closer to [#2159](id-trackcontrast.md)
than to the reversal test. It does not settle [spectral imitation](spectral-mirror.md)
or assign a caller, listener, intention or response.

## Replay

Supply the two original [S04 files](../../SOURCES.md#s04-may-recordings)
in one directory. Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025),
DSWP and Project CETI. The article license does not establish a separate
audio license. No audio or annotations are redistributed. May 20 and 23,
2018 are reused dates with uncertain overlap with other analyses.

From the repository root with Python 3, NumPy, SciPy and ffmpeg, run
`python3 -I experiments/profile-return/replay.py AUDIO` where AUDIO is
the directory. The [script](../../experiments/profile-return/replay.py)
checks both SHA-256 digests and derives the runs from complete FLACs.
See the [plan](../../experiments/profile-return/plan.md) for all thresholds.

| File | Peaks in four runs | Below clipping threshold | Decision |
|---|---|---|---|
| sw140a_Coda_3.flac | 5, 6, 5, 6 | 4, 6, 3, 6 | Keep, tied with both simple rules |
| sw143a_Coda_8.flac | 5, 3, 3, 5 | 2, 3, 0, 4 | Abstain |

In the first clip the spectral dot product was +0.550992, cosine +0.830177.
Moving the windows 1 ms earlier and later gave cosines +0.763918 and
+0.807027. The 30 ms earlier comparison also kept the assignment
(+0.135994). Log RMS alone gave a positive product (+6.865356).
All 4,050 ways of choosing two unclipped peaks per run kept the assignment.
Those choices reuse 19 peaks in a single case. They are not independent
trials. In the second clip the inclusive cosine was +0.384542 but all
three peaks in the third run reached the clipping threshold.

The recorder path, orientation and reflections can all preserve a
contrast. No verified concurrent trajectory resolves them here. The next
test needs independently localized tracks that reverse order with matched
received levels. No progress check changes.

Codex implemented the replay and checked all ten dot products and cosines
against the earlier local computation to six decimal places. Both used the
same audio and analyst. Independent reproduction remains open.
