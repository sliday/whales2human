# Late cuts do not reliably recover their own peak among nearby alternatives

[T-2191](https://github.com/DenisSergeevitch/whales2human/pull/2191) · [Support plan ffa93cbe1](id-delaytail-support-plan.md) · [Comparison plan 43111dc59](id-delaytail-plan.md) · [Results](id-delaytail-results.txt) · [Decisions](id-delaytail-decisions.csv)

**Negative.** On 29 nonreused pairs, matching waveform shape across
channels at +10 ms gives 48.50% correct with equal date weights.
The level control reaches 54.25%. The prespecified 70% threshold
and ten-point advantage fail. Waveform performance remains below
level after every single-date omission. The July 4 delay finding in
[#2189](https://github.com/DenisSergeevitch/whales2human/pull/2189)
does not establish which individual peak a later waveform belongs to.

## Selection before scoring

Reuse 366 marks on five BLE dates from
[#2187](https://github.com/DenisSergeevitch/whales2human/pull/2187).
An earlier local check found 46 late cuts, including 19 on July 4,
with timing consistency at peak and +10 ms and no shift exceeding
one sample across six pairwise lags. This informed selection before
waveform assignment. The replay now rebuilds that check directly
from the same five excerpts and verifies the [fixed pairs](id-delaytail-support.csv).

On [#1060](adeon_listener.py) PHAT estimates, require triangle
closure <=30 µs, absolute lags <=550 µs, waveform agreement within
80 µs and waveform correlation >=.45 across all pairs. Both peaks
must pass and match within 62.5 µs per lag, with at least one
qualifying late cut. Require the same first-pair group, peak channel 3
level within 3 dB and separation 30 ms to 1 s. The [screen](id-delaytail-support.txt)
gives 80 candidate edges. Take shortest first without reusing peaks.
A group is a local delay bin. It need not represent a single series.

## Held comparison

For each peak on channel 1 compare both late channel 4 cuts.
Repeat with channels reversed. Use 128 demeaned filtered samples,
maximum absolute normalized correlation over ±16 samples, and choose
the assignment maximizing summed similarity. Both late cuts participate
even if only one qualified. Ties split credit. Repeat 10 ms before
the mark and with negative absolute log RMS difference at nominal
late centers. Average both channel directions within a pair.

| UTC date | Pairs | After | Before | Level |
|---|---:|---:|---:|---:|
| 2018-12-09 | 1 | 50% | 0% | 50% |
| 2019-04-15 | 8 | 31.25% | 56.25% | 50% |
| 2020-06-20 | 8 | 56.25% | 43.75% | 56.25% |
| 2020-07-03 | 2 | 50% | 25% | 62.5% |
| 2020-07-04 | 10 | 55% | 50% | 52.5% |
| Equal dates | 29 | 48.5% | 35% | 54.25% |
| Equal pairs | 29 | 48.28% | 46.55% | 53.45% |

The early-cut difference is sensitive to the first date's only
pair. Treating the two nearby July dates as one block gives 47.50%
after and 53.44% by level. On July 4 the two directions give 40%
and 70% after, compared with 30% and 70% before.

Scoring each late cut alone against two peaks, qualifying cuts
favor their own peak 25/66 times across directions. The remaining
cuts do so 27/50 times. Both directions reuse the same recordings.
Requiring two qualifying cuts before rematching leaves eight pairs
on three dates, with 23.33% equal-date credit. Rematching with a
1 dB level limit gives 26 pairs on four dates and 43.75%.
All panels are dependent. Geometry, directivity, filtering,
reverberation and competing impulses can affect similarity.
A failed match neither excludes an echo nor establishes a second
event, species or identity.

## Replay

Credit University of New Hampshire, JASCO Applied Sciences, ADEON and
NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Use the five qualifying 1 MiB prefixes in [#2187](https://github.com/alitsvin/whales2human/blob/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments/id-channelcheck.md)
under ../inputs/channelcheck. Put its pinned
[marks.csv](https://github.com/alitsvin/whales2human/blob/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments/id-channelcheck-marks.csv)
and [prefixes.sha256](https://github.com/alitsvin/whales2human/blob/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments/id-channelcheck-prefixes.sha256)
there too, using the displayed short names. The local #1060 implementation
and inputs are digest checked. Python 3.11, NumPy 2.3.5,
SciPy 1.17.1 and soundfile 0.13.1. No pilot or local history required.

```bash
set -eo pipefail
python3 -IB experiments/id_delaytail_support.py ../inputs/channelcheck | cmp - experiments/id-delaytail-support.txt
python3 -IB experiments/id_delaytail.py ../inputs/channelcheck | cmp - experiments/id-delaytail-results.txt
git diff --exit-code -- experiments/id-delaytail-decisions.csv
```
