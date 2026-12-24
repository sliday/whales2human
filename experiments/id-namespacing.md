# Earlier blockers recur, but the individual pulse lag did not explain spacing

Local [plan](id-namespacing-plan.md) · [Code](id_namespacing.py) · [Marks](id-namespacing-marks.csv) · [Dates and omissions](id-namespacing-summary.csv)

**The planned agreement test failed.** Of 25 losses among 80 supplied
anchors, one had a later match at rank 15 and 24 were fully suppressed.
In 18 of those 24 the blocking peak preceded the mark. On the other
155 components this occurred for 145 of 196 suppressions. No blocker
lay within 88 frames of another catalogue mark. This does not exclude
an unannotated signal. Isolation of the target itself already limits
the chance of finding another nearby annotation.

| Panel | Marks | Matched through 13 | Lower rank | Fully suppressed | Earlier / later | Median absolute offset |
|---|---:|---:|---:|---:|---:|---:|
| Supplied |80|55|1|24|18 / 6|235.5 frames, 5.34 ms|
| Other components |960|748|16|196|145 / 51|242 frames, 5.49 ms|

The panels exclude 76 other clean marks in the 18 supplied components.
No tolerance interval lacked a local maximum. The sign counts refer
to suppression events, with 23 and 196 distinct blocking admissions.
Among full suppressions, 9/24 and 63/196 absolute offsets fell inside
the #1399 search interval of 89–220 frames.

## Does the spacing follow a specific mark?

Use the first earlier greedy admission within 441 frames of the
strongest raw candidate inside the mark's ±88-frame range. Measure
absolute distance from the original anchor to that blocker. Compare
it to the lag on the original raw cut and separately the lag obtained
from the average curves of other isolated, unique marks in that clip.
All suppressed marks had support for both. The statistic is absolute
error in frames averaged within component then equally over components.

| Panel and lag | Variable marks | Observed error | Within-date shuffle mean | Lower tail |
|---|---:|---:|---:|---:|
| Supplied, mark |23 / 24|87.68|88.08|.0887|
| Supplied, other marks |23 / 24|87.62|88.12|.0112|
| Other components, mark |196 / 196|104.43|104.83|.3827|
| Other components, other marks |192 / 196|108.50|105.73|1.0000|

The supplied other-mark contrast is half a frame, and all 23
variable cases were on February 3. Dropping that day leaves one
suppression. On the other components the sign of that contrast
reversed. Every day omission there left an earlier-blocker majority,
but neither lag check passed. The 9999 shuffles keep dates fixed and
can break within-clip dependence, so the tails are descriptive.
Signal selection and autocorrelation can share waveform content.
No assignment of an echo, source or physical mechanism follows.

## Replay

Python 3.11+, NumPy 2.3.5, SciPy 1.17.1 and S07 mono WAV 1–362.
Input hashes are checked. Iterative maximum removal reproduced both
tables and direct all-pairs date averages checked the null means.
Use the [#2144 anchors](https://github.com/DenisSergeevitch/whales2human/pull/2144),
[#2296 grid](https://github.com/DenisSergeevitch/whales2human/pull/2296)
and [#2301 mark trace](https://github.com/DenisSergeevitch/whales2human/pull/2301).

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-namedaypool-peaks.csv" -o "$tmp/id-namedaypool-peaks.csv"
curl -fsSL "$base/f2ca077273316398d77b6bdc8ea0d627ca8a263d/experiments/id-nameattrition-marks.csv" -o "$tmp/marks.csv"
python3 -IB experiments/id_namespacing.py ../inputs "$tmp/anchors.csv" "$tmp" "$tmp/marks.csv"
git diff --exit-code -- experiments/id-namespacing-*.csv
```

## What changes with a shorter exclusion interval?

These follow-ups were planned after the spacing result. The
shorter interval is twice the matching tolerance. Reference
isolation stayed fixed. Run the first replay before the third.

- [Catalogue detection](id-nameguard.md). With 13 peaks per
  second the number of matched isolated marks rose from 861
  to 959 of 1,116. Of the 20 preselected quartets, 14 survived
  instead of ten.
- [Other recordings](id-rowguard.md). At 13 peaks per second,
  clean matches rose by 44 on Remote and fell by 11 on S04.
  With just four peaks they fell by 53 and 29 respectively.
- [Catalogue assignment](id-guardgroup.md). Selecting peaks with
  annotation assistance added one correct pair. Without that
  assistance, both radii gave zero exact assignments across the
  257 seconds. The extra detected marks do not demonstrate
  improved identification.
