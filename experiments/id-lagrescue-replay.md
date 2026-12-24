# Replay and column guide

From the repository root use Python 3.11, NumPy 2.3.5, SciPy 1.17.1
and soundfile 0.13.1. Recompute the method choices and summaries from
[candidates](id-lagrescue-candidates.csv) without audio.

```sh
python3 -IB experiments/id_lagrescue.py --replay
git diff --exit-code -- experiments/id-lagrescue-results.csv
```

For extraction credit University of New Hampshire and JASCO via
[NOAA ADEON](https://doi.org/10.25921/0ysj-0c90), Martin and
Miksis-Olds [hour ledger](https://doi.org/10.6084/m9.figshare.16595684.v2),
the #1060 listener, [#1600](id-twoarrays-replay.md), #1615, #1622
and [#1631 extension](id-lagtag-extension.md). Supply the recordings
from the following manifests.

| Manifest | Folder | FLACs |
|---|---|---:|
| [#1600](id-twoarrays.csv) | ../inputs/dual-audio | 40 |
| [#1631 interior](id-lagtag-interior.csv) | ../inputs/dual-interior | 92 |

To locate a file use `bucket + path(name)` in
[id_twoarrays_fetch.py](id_twoarrays_fetch.py) for the corresponding
first or second filename. Use a fresh cache directory. Each uncached
recording is checked against the manifest SHA-256 before extraction.
Repeated runs reuse cached sparse peaks keyed by recording digest.

```sh
python3 -IB experiments/id_lagrescue.py ../inputs ../cache2219
```

Stamp identifies the AMAR384 file. Blocks and candidate options
are zero-based. Gap 0 means at least two separated maxima. Gap 1
means a runner up one vote below the best. Gap 2 denotes a single
eligible option. Option 0 is the timing baseline. Lag is in ms after
the coarse correction. Level and spectrum are mean fractional win
scores on early matches. Queries counts later A peaks. Hit columns
give matches before and after each signed displacement in ms.

Summary scope is all dates, one date or omission (minus prefix).
The supported panel includes unambiguous calls. Changed, wins and
losses count blocks relative to timing on the adjusted outcome.
For uniform, changed is the expected number of nonbaseline choices,
wins and losses compare the mean candidate outcome with baseline.
Other columns from raw onward are balanced fractions. Adjusted
subtracts the mean of ±500 ms rates, short uses ±100 ms instead.
These scores can be negative.
