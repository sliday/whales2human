# Spectrum follows 29 of 30 Remote track reversals

[T-2161](https://github.com/DenisSergeevitch/whales2human/pull/2161) · [Plan 0a069169b and diagnostic 3878e2c32](id-reversaltest-plan.md) · [Counts and omissions](id-reversaltest-results.txt) · [Decisions](id-reversaltest-decisions.csv)

**Remote passed the planned screen. S04 had too few unclipped
reversals.** With two early and two late doublets already grouped,
the spectrum usually preserved the worksheet assignment even when
the track starting first switched between groups. The advantage over
level in the Remote reversals rested on just three disagreements.

| Remote method | Reversed hits /30 | Same order hits /63 | Reversed, equal files | Balanced |
|---|---:|---:|---:|---:|
| Spectrum |29|63|97.44%|98.72%|
| Log RMS level |26|55|78.21%|79.98%|
| RMS envelope |22|43|77.29%|71.51%|
| Spectrum after envelope normalization |27|63|85.90%|92.95%|
| Spectrum 30 ms earlier |14|30|40.11%|44.63%|
| Starting order |0|63|0%|50%|
| Within-doublet interval |19.5|33.5|61.26%|56.12%|

Average within each file separately by order, then average the file
means per order. Balanced accuracy gives the two orders equal weight.
Thirteen files had reversals, 20 had unchanged cases and 10 had both.
Using just those ten gave 98.33% balanced for spectrum. Each file or
date/encounter omission left 97.22–100% on reversals. The single miss
was CETI23-203 rows 34 and 35. Level missed that pair too.

## Selection and limits

[#2159](https://github.com/DenisSergeevitch/whales2human/pull/2159)
had 15/15 by order alone. Here use the same contrast on the separate,
previously studied [#1472](id-bootstrap.md) panels. Start from complete
sheets. Keep the first instance of each time sequence per file,
removing 78 Remote copies. Select overlapping rows with at least four
isolated marks each. Keep first and last doublets separated by at least
50 ms and disallow reusing rows (two Remote and three S04 pairs lost).
The 93 Remote pairs came from 23 files. No further full-channel or
exact analysis-window duplicates or boundary losses occurred.

Use channel one at native 96 kHz (Remote) or 60 kHz (S04), 10 ms
demeaned Hann windows starting 2 ms before annotated arrivals.
Subtract the mean unit-normalized 3–20 kHz magnitude spectrum of the
second row from that of the first for each stage. A positive dot
product between early and late contrasts favors the supplied assignment.
Controls follow the same sign rule, half credit for ties.

S04 lost 40 of 60 pairs to clipping (absolute sample ≥.999). On May
20 the remaining four reversals across four files gave 4/4 for both
spectrum and level, short of ten. Spectrum also matched all 16
unchanged cases. Including clipped cuts gave 10/10 reversals for
both methods and 50/50 unchanged for spectrum. Neither panel tests
unknown groupings, independent caller identity or a new encounter
with a known animal. Stable channel or direction cues may suffice.

## Post-score challenges

* Swapping spectrum and level decisions by Remote reversal file gave
  1,024/8,192 assignments at least as favorable to spectrum (12.5%).
  This small comparison does not establish a reliable gain over level.
* Shifting every analysis window by −1 or +1 ms gave 30/30 on both
  checks. The original centering remains primary.
* Following [#1056's dates](remote-shortage-checks.md), group undated
  files by suffix-stripped stem. Removing both large undated groups
  203 and 223 left 14/14 spectral hits and 11/14 by level. Restricting
  to documented dates left 7/7 versus 5/7. Undated files may share days.

## Replay

Credit Project CETI, DSWP and the University of Haifa annotation team,
via Gubnitsky et al. See [S04](../SOURCES.md#s04-may-recordings)
and [S62R](../SOURCES.md#s62r-remote-codas) for source access and terms.
No audio or timing sequences redistributed. Python 3.11, NumPy 2.3.5,
xlrd 2.0.2 and soundfile 0.13.1. Input hashes checked against the
three #1472 manifests.

```sh
set -o pipefail
python3 -IB experiments/id_reversaltest.py ../inputs | cmp - experiments/id-reversaltest-results.txt
git diff --exit-code -- experiments/id-reversaltest-decisions.csv
```
