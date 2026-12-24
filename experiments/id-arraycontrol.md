# The selected peak carries more group information, but a July tail also separates groups

[T-2189](https://github.com/DenisSergeevitch/whales2human/pull/2189) · [Plan 1e9d1561c](id-arraycontrol-plan.md) · [Summary](id-arraycontrol-results.txt) · [Group counts](id-arraycontrol-groups.csv) · [Windows](id-arraycontrol-windows.csv) · [Channels](id-arraycontrol-channels.csv)

**The planned peak advantage survives.** On five reused BLE dates,
balanced delay accuracy was 80.375% at the selected mark, 50.389%
10 ms earlier and 60.653% 10 ms later. The two nearby July dates give
98.438%, 43.290% and 67.739%. Neither side reaches the planned
alternative criterion of at least 70% and within ten points of the
peak on either panel. But the July 4 post-peak score alone reaches
82.353%. Side windows can contain another impulse, a reflection or a
decaying tail. They cannot establish a clean background or direct path.

## Fixed controls

Reuse all 366 marks and 183 late targets in
[#2187](https://github.com/DenisSergeevitch/whales2human/pull/2187).
Freeze channel 1/2 peak-delay groups. For each offset separately
fit early channel 3/4 lag medians for the groups, then classify later
cuts by the nearest median, giving ties half credit. Average recall
over groups and then dates. The earlier analysis changed late times
by at least 250 ms, keeping the early peak reference. Here move both
early and late cuts by only 160 samples. The 144-sample spans are
disjoint. The zero-phase filter uses the whole 15 s record.

| Date or device | Before | Peak | After |
|---|---:|---:|---:|
| 2018-12-09 | 53.47% | 100% | 63.19% |
| 2019-04-15 | 65% | 50% | 50% |
| 2020-06-20 | 46.89% | 55% | 54.59% |
| 2020-07-03 | 46.88% | 96.88% | 53.13% |
| 2020-07-04 | 39.71% | 100% | 82.35% |
| AMAR384, first two dates | 59.24% | 75% | 56.60% |
| AMAR705, last three dates | 44.49% | 83.96% | 63.36% |

Omitting any date leaves a positive advantage of at least 13.71
points against both sides. Without both July dates the three scores
are 55.121%, 68.333% and 55.930%. Giving those July dates one combined
vote yields 52.164%, 75.859% and 58.882%. Dates and recorder differ
together. These results leave #2187's comparison against level intact.

## Remaining July signal

On July 4, 35/87 post-peak windows have channel 3/4 correlation
>=.60, versus 6/87 before. Using early peak references instead of
early side cuts also yields 82.35% after the mark. The post-peak
channel 1/2 delay rule reaches 91.18%, while channel 3 level gives
50%. The first pair defined the original labels and is a diagnostic.

Remove any side cut reaching the original 12 dB channel 1 envelope
threshold anywhere in its span, before refractory suppression.
Recompute references and peak scores on exactly the retained marks.
Both July dates still favor the peak. July 4 has only 18 surviving
late post-peak cuts, nine per group.

| Date and side | Early + late | Side delay | Paired peak |
|---|---:|---:|---:|
| July 3 before | 22 + 29 | 50% | 96.43% |
| July 3 after | 24 + 23 | 58.33% | 100% |
| July 4 before | 47 + 26 | 40.38% | 100% |
| July 4 after | 34 + 18 | 72.22% | 100% |

Outside July, Dec 9 and Apr 15 lack quiet post-peak support and
Jun 20 lacks quiet pre-peak support. Quiet on channel 1 does not
guarantee quiet elsewhere.

No raw channels are identical. July 3 has raw zero-lag correlations
of .990–.994 among channels 2, 3 and 4 and comparable values below
1 kHz. In the 2–7.5 kHz working band, maximum absolute correlation
across all six pairs and ±8 sample shifts is .462 that day and .525
on July 4. The overall maximum is .784 on Jun 20. This does not rule
out dependence or common noise. No animal or species is identified.

## Replay

Credit University of New Hampshire, JASCO Applied Sciences, ADEON and
NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Use the five qualifying prefixes already obtained under
[#2187](https://github.com/alitsvin/whales2human/blob/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments/id-channelcheck.md).
In that same folder save the [mark table](https://github.com/alitsvin/whales2human/blob/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments/id-channelcheck-marks.csv)
as marks.csv and [prefix list](https://github.com/alitsvin/whales2human/blob/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments/id-channelcheck-prefixes.sha256)
as prefixes.sha256. The script verifies their digests, the five
prefixes, all peak lags and original delay and level credits. Python
3.11, NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1.

```bash
set -eo pipefail
python3 -IB experiments/id_arraycontrol.py ../inputs/channelcheck | cmp - experiments/id-arraycontrol-results.txt
git diff --exit-code -- experiments/id-arraycontrol-*.csv
```
