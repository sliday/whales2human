# A different local peak moves 1,028 marks but changes 12 decisions

The [planned comparison](id-localpeak-plan.md) fails. On 190 held
S07 clips, recentering query cuts on absolute waveform peaks changed
12 of 583 decisions on nine clips. Nine issued names became refusals
and three refusals became names. No issued name switched directly to
another name. Missing-name errors fell by two and enrolled errors by
one, at the cost of three net correct decisions. The primary total
of **19 wrong issues** falls inside the control range of 16–22.

## What moved?

Use the #1399 matched marks selected from a smoothed Hilbert envelope
using a fitted S01 timing pattern. Locate the earliest highest absolute
waveform sample within ±44 samples using the same zero-phase fourth-order
Butterworth passband (2,000–19,845 Hz). Shift only the 441-sample cuts
of the original unfiltered waveform. Hold timing features, the #2144
block_base fit and gallery, and the .80 unique-winner rule fixed.
[The earlier test](https://github.com/DenisSergeevitch/whales2human/pull/2203)
applied common offsets. Here every held clip has at least two distinct
displacements.

* Of 1,275 marks across 231 clips, 1,219 moved. Of 1,070 held marks,
  1,028 moved (96.1%). The median signed offset was −5 samples. The
  median absolute offset was 5 samples (0.113 ms), the 90th percentile
  9 samples (0.204 ms). A separate direct-form filter implementation
  reproduced all 1,275 placements.
* Among held marks one winner was at the boundary, none tied and 36
  had another local maximum at least 11 samples away reaching 95% of
  the winning amplitude. Keeping the original centres for these 37
  marks left every recentered decision unchanged.

## Error and stability controls

| Queries and rule | Missing named | Correct enrolled | Wrong enrolled | Changed decisions |
|---|---:|---:|---:|---:|
| Original | 18/190 | 139/393 | 4/393 | 0 |
| Peak | 16/190 | 136/393 | 3/393 | 12 |
| Isolated original | 15/164 | 133/337 | 4/337 | 0 |
| Isolated peak | 15/164 | 130/337 | 3/337 | 10 |

The peak rule lost six correct answers and gained three. Within-clip
permutations of observed offsets averaged 19.525 total errors. Of 99
draws, 46 did as well or better. Without February 17, 13 errors exceed
the control mean of 12.758. On isolated clips 58 draws matched or beat
18 errors. Isolation excludes possible cross-clip intersections on
#2144 clocks and exact repeated cuts across clips at any of the 89
placements. Training remains unchanged throughout.

Descriptively, 12 changes from baseline were fewer than any shuffled
draw (13–23). This comparison was noticed after scoring. It measures
agreement with the previous decision, which itself can be wrong.
The masks reuse clips, dates were examined earlier and training can
use future dates. Neither peak rule is an independent annotator.
This cannot measure manual timing error, caller truth or emission
time. Offsets are conditional on previously detected marks.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Prepare [#1399 audio](id-pulse.md#replay) in ../inputs/S07. Place
id-pcmfolds-edges.csv from [#2141](https://github.com/alitsvin/whales2human/tree/a0a91d012083103887596795f7a09ffbc7f5049f/experiments)
and id-sharedmarks-anchors.csv and id-sharedmarks-decisions.csv from
[#2144](https://github.com/alitsvin/whales2human/tree/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments)
directly in ../inputs. The [script](id_localpeak.py) adapts #2203
support and #2141 fitting, checking the original features and all 583
decisions. The [placements](id-localpeak-placements.csv) give sample
offsets. The [decisions](id-localpeak-decisions.csv) use blank for
refusal, guard for the ambiguity control and p0–p98 for the draws.
[Results](id-localpeak-results.txt) include dates and omissions.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_localpeak.py ../inputs > ../localpeak.txt
cmp ../localpeak.txt experiments/id-localpeak-results.txt
git diff --exit-code -- experiments/id-localpeak-*.csv
```
