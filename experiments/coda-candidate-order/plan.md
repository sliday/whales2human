# T-1090 · Which later group could have responded first?

Exploratory retrospective audit by @SeiOkami with OpenAI Codex.

## Question

A coda from one located group is heard at the Hawaiian towed array. Both
other groups subsequently have a marked coda. Can their order at the array
give the wrong first candidate for a response to A because the path
A → candidate → array takes longer than the path A → array?

The rival is recorder order under shared calling activity. It treats both
later marks as possible and nominates the first. We ask whether a travel-time
screen can rule out that first mark while retaining the second. This differs
from the pairwise rates in [T-1090](../../theories/failed/distant-groups.md),
the depth-only choice in [#1506](../../theories/failed/triad-buzz-choice.md),
and [#1672](https://github.com/DenisSergeevitch/whales2human/pull/1672),
which asks about holding back after a coda in Hawaii. We compare two
**observed** starts after the same cue. We do not score silence.

## Inputs and assignments

One spent encounter, HICEAS 1706 aboard *Oscar Elton Sette* off Hawaii,
18 July 22:05 to 19 July 04:44 UTC in 2017. It crosses midnight. All
audio views, alternative readings and ship minutes belong together.
Reuse the checked-in [S08 coda table](../far-groups-codas.csv) and
[S1090S ship minute table](../far-groups-ship.csv) from #1090. Use the
published [array clock, coda criteria, source windows and geometry](../far-groups-plan.md).
Canonical Git blobs at 8559312d0a02492f1733a0d3c259676b7ffd4aa3:
17ff4f44cd8c8b35b8658518b303a68088a6cb06 (codas),
4c4f791254a95010fef3ad84296abe133c69b0db (ship),
146ac7d6cc905bb41beb6661221122e0005fc44e (geometry code).
No new recordings or unseen groups. The published report already shows
that some directed pairs permit subsecond responses and others do not.
No candidate triplets have been scored.

Use only straight-array marks assigned to exactly one of A, C and D
by the published bearings on three-group legs 1, 2, 4 and 5a. A is the
temporary sender role for each cue. Keep the first certain mark for each
other group strictly after the cue within 10 s, on the same leg. Require
a full horizon before the leg's end. Record cues with zero or one marked
candidate separately. Ties or marks within 0.15 s of the cue or each
other are timing abstentions. Measure from first click to first click.
Codas and short candidate runs use the same published filter. As a
descriptive check of prior activity, repeat the two-candidate selection
in the preceding 10 seconds, using the last mark of each group and
absolute recorder lags as a timing placebo. The reversed ordering
cannot support a response to the cue.

## Decision and verification

Use the existing two #1090 geometry fits (3° heading error and
0.7 m/s velocity scale, then 5° and 1.2 m/s). Evaluate the horizontal
path excess at the cue time and on each candidate's arrival time at
the moving array. For candidate B, subtract the sender-to-array leg
from the sum of sender-to-B and B-to-array legs. In the shared
approximation take group positions at cue recorder time and move the
array to its actual arrival position for each mark. Convert to seconds at
1.538 km/s. This gives the predicted minimum recorder lag under each
sampled geometry, assuming a direct path and zero response latency.
Compare that distribution with the recorded lag. Both models use
whole-encounter bearings, so the screen is retrospective and its
quantiles are model summaries.

Exclude a mark only when its lag is at least 0.25 s below the 2.5th
percentile in both fits. Call it compatible only when its lag exceeds
the 97.5th percentile by at least 0.25 s in both fits. Otherwise
report unresolved. Use 0.50 s as a sensitivity margin. The margin probes
timing and fixed-group approximations. It is not a calibrated clock or
localization error. Individual whale depth, exact source, missed direct
peaks, assignment errors and acoustic receipt at a candidate remain
unverified. A compatible mark is a possible candidate under this
screen. A presumed target or actual reaction cannot be identified.

The primary count is recorder-first excluded and recorder-second
compatible, divided by eligible two-candidate cues. List all such
cases and both lags with their margins. Also report both classification
counts, coverage and exclusions, earlier-mark placebo, and leave out
each leg in turn. The prediction fails on this replay if eligible
triplets exist and no case clears both baseline fits at the wider margin.
Zero eligible triplets is a coverage gap. A case may depend on one
leg. All decisions share one physical encounter, so do not estimate a
population effect or treat the marks or legs as independent trials.
No rule adjustment after seeing scores.

Replay from the worktree root with Python 3.11 and NumPy 1.26:
`python -IB experiments/coda-candidate-order/score.py`.
Independently enumerate triplets and recount the result from the
published source rows and geometry bounds using a second implementation.
