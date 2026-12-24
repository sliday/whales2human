# Spectrum and starting order both match 15 of 15 continuations

[T-2159](https://github.com/DenisSergeevitch/whales2human/pull/2159) · [Plan 2250018c3 and diagnostic f16d319df](id-trackcontrast-plan.md) · [Counts and swaps](id-trackcontrast-results.txt) · [Decisions](id-trackcontrast-decisions.csv)

**No gain over order.** On every component the track that began its
early doublet first also began its late doublet first. Spectral shape
recovered the same assignments. Even a perfect spectral result could
not clear the five-point margin over order on this panel. The next
useful test is an independent set with actual reversals.

| Rule | Hits /15 | Equal dates | Omitting one date |
|---|---:|---:|---:|
| Spectrum |15|100%|100%|
| Start order |15|100%|100%|
| Within-doublet interval |13|90%|86.67–93.33%|
| Level |10|60.83%|54.44–70%|
| Envelope |9|70%|60–86.67%|
| Spectrum after envelope normalization |14|95%|93.33–100%|
| Spectrum 30 ms earlier |6|45%|26.67–60%|

Spectrum won every disagreement with level. Removing entire crops
containing any repeated analysis window anywhere left 13 components.
Order and spectrum still tied at 13/13. Only five comparisons on
Jan 23, three on Feb 1, five on Feb 3 and two on Feb 7 contributed
before this removal.

## What was supplied

Unlike [#1472](id-bootstrap.md) and [#1519](id-joint.md), groups are
given. Unlike [#1465](id-overlap.md), the endings are doublets. Of
40 overlapping distinct-label pairs on the same waveform, 26 shared
type. Twenty retained four marks per side after common PCM margins,
10 ms cross-row isolation and exact duplicate exclusion. Fifteen had
50 ms or more between the end of both early groups and the start of
both late groups. Use each component once. No label features enter
the decision.

Use the first two and last two retained marks per row. Average the
two unit-normalized 3–20 kHz magnitude spectra of demeaned Hann
windows per doublet. Subtract the second row's vector from the first
at each stage. A positive dot product favors the supplied assignment.
Controls use the same sign rule. CSV times are relative to the common
PCM start in 44.1 kHz samples, early A and B then late A and B.

## Why the random assignment check is insufficient

Only one of 32,768 independent late swaps scored 100% by spectrum.
With all assignments on a date swapping together this was 1/16.
The two methods never disagreed, so the spectrum versus order
advantage had an upper tail of 1 in both enumerations.

After seeing this tie, orient both contrasts by starting order and
permute the late vectors within each date. Of 172,800 permutations
including fixed points, 4,032 also scored 100% (2.33%). Using only
other components gave 14/20, 6/6, 11/20 and 2/2 positive contrasts
in date order, averaging 81.25%. Thus unrelated pairings with the
same order often aligned. The check cannot separate order from
track, direction, channel or repeated label combinations. Neither
animal identity nor a common physical source was independently known.

## Replay

Python 3.11 and NumPy 2.4.6. Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0,
and the [pinned #2144 anchor CSV](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv).
Only the labels, types and dates are read from the pooled-lag table.

```sh
set -o pipefail
anchors=../research-id-sharedmarks/experiments/id-sharedmarks-anchors.csv
python3 -IB experiments/id_trackcontrast.py ../inputs "$anchors" | cmp - experiments/id-trackcontrast-results.txt
git diff --exit-code -- experiments/id-trackcontrast-decisions.csv
```
