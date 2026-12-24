# T-2162. Spectra assigned all four later marks to the right prefix in 85 of 93 Remote pairs

[Plan eff8fc378](id-interleaveaudit-plan.md) · [Results and omissions](id-interleaveaudit-results.txt) · [Decisions](id-interleaveaudit-decisions.csv)

**The six-choice test passed on Remote.** Given two early two-mark
prefixes and four later marks in chronological order, choose which
two later marks belong to the prefix starting first. We supplied
the fact that both tracks contributed exactly two. Each complete
assignment receives one credit, with ties split. The primary rate
was 92.64% averaging 12 file groups equally. This measures continuity
within a recording. It cannot verify a whale's identity.

## What was hidden

[#2159](https://github.com/DenisSergeevitch/whales2human/pull/2159)
supplied grouped late doublets. [#1472](id-bootstrap.md) grouped
four marks without supplied early tracks. Here each prediction must
both partition and orient the four marks. For each of six assignments,
maximize the dot product between early and proposed late A-minus-B
mean spectra. Each mark supplies a demeaned 10 ms cut starting
2 ms before the mark, Hann taper, 3–20 kHz Fourier magnitudes and
unit normalization. No order, level or identity input enters this
rule. The decisions table records A's two one-based positions. For
example, 13 means the first and third marks continue A.

| Remote method | Exact / 93 | Equal groups | Unordered grouping / 93 | Exact on reversals / 30 |
|---|---:|---:|---:|---:|
| Spectrum |85|92.64%|85|25|
| Log RMS |75|60.95%|83|25|
| Spectrum 30 ms earlier |17|10.77%|34|5|
| Match within-pair gaps |28|24.28%|47|13.5|
| Project next two times |51|43.18%|62|10|
| Copy early ordering |40|39.05%|52|0|

Only the first method surpassed every comparator after each group
deletion. Its smallest margin over level was 25.48 percentage points.
Taking only the first pair per file left 20/23 versus 16/23 for
level. Thirty reversals in eight groups had B starting first in the
late set. Spectrum and level tied by count on those trials. The
equal-group contrast there was 85.53% versus 73.68%, but dropping
one group reversed it by 0.75 points. The advantage over level on
reversals alone is unresolved.

## What the selection supplies

Use positively overlapping rows, removing marks within 10 ms of
other annotated rows. Keep the first two and last two surviving
marks per row with at least 50 ms separating the early and late sets.
This can skip intervening clicks. The timing projections assume no
skipped beat. Every trial is selected retrospectively with known
memberships. An actual unknown stream may have unequal counts,
third sources or missing detections. No track starts or stops were
predicted. No fitting used the Remote outcomes.

Remote supplied 93 pairs from 23 files. S04 supplied 60, reduced to
20 in eight files from one day by the .999 amplitude screen. Spectrum
got 18/20 versus 12/20 by level and 58/60 versus 48/60 including
clipped cases. S07 had 13/13 versus 8/13, and 15/15 versus 9/15
including clipped cases. S07 had no order reversals and S04 only
four after screening. Both fail the support requirement for transfer.
We retained at most one use per row and checked exact repeated
channel and cut content. No extra cut reuse losses occurred. The
S04 and Remote file, row, reversal and clipping keys matched the
parallel grouped test in all 153 cases. File groups proxy dependence,
with possible shared animals or acoustic conditions across groups.

## Could the same recording explain the success?

After seeing 85/93, we [specified](id-interleaveaudit-control-plan.md)
a same-file substitution and envelope checks. [Control output](id-interleaveaudit-control.txt)
and [pair scores](id-interleaveaudit-control.csv). For 78 Remote trials
in seven groups, another pair in the same file had the same sign of
the early level difference. Using those alternative early spectral
contrasts, still oriented by the early start order, gave 52.03%
versus 86.29% using the actual prefix. Average all eligible donors
per target. The minimum gain dropping one group was 23.31 points.
Donor success itself exceeds the uniform six-choice baseline,
consistent with persistent context.

Equalizing RMS separately in ten 1 ms bins before the transform
gave 89/93 (93.39% by group), versus 35/93 (33.44%) with just the
normalized envelope. Choosing the most frequent S04 answer given
the early order gave 35 credits (26.71%). These checks support a
contribution specific to the current pair. The apparent improvement
from normalization is exploratory. A stronger test should remove the
two-marks-per-track constraint and retain silent-track errors.

## Replay

Credit Project CETI, DSWP and the University of Haifa annotation team
for [S62R](../SOURCES.md#s62r-remote-codas), Gubnitsky et al. for
[S04](../SOURCES.md#s04-may-recordings), Paradise et al. and DSWP for
[S07](../SOURCES.md#s07-wham-clips), and Sharma et al. for
[S01](../SOURCES.md#s01-dominica-dialogues). Use #1472 input manifests
and S07 crops 1–362 with the pinned [#2144 anchors](https://github.com/alitsvin/whales2human/blob/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments/id-sharedmarks-anchors.csv).
Python 3.11, NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1 and xlrd 2.0.2.

```sh
a=../research-id-sharedmarks/experiments/id-sharedmarks-anchors.csv
python3 -IB experiments/id_interleaveaudit.py ../inputs "$a" > ../six.txt
cmp ../six.txt experiments/id-interleaveaudit-results.txt
python3 -IB experiments/id_interleaveaudit_control.py ../inputs "$a" > ../six-check.txt
cmp ../six-check.txt experiments/id-interleaveaudit-control.txt
git diff --exit-code -- 'experiments/id-interleaveaudit*.csv'
```
