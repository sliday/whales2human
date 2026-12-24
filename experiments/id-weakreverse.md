# Reverse BLE review keeps 150 correct calls but admits outsiders on another date

[Plan 98f99762b](id-weakreverse-plan.md) · [Coverage c004fbcd1](id-weakreverse-support.txt) · [Frozen windows](id-weakreverse-windows.jsonl) · [Decisions](id-weakreverse-decisions.csv) · [Counts and omissions](id-weakreverse-results.txt)

**Waveform ranking beats both timing rules on all three supported
transfer dates.** In the reverse direction it retains 150 correct calls,
50.85% of 295 represented AMAR705 queries, and zero of 329 outsiders.
After hiding each represented query's seed it admits 2/295. Both are
on Oct 30. These numbers meet the 90% precision, 30% represented
recall and 5% outsider and mask limits on this transfer panel.

Only Nov 1 supplies competing links on the interior panel, below the
planned two-date minimum. Descriptively, 55/59 retained calls are
correct (93.2% precision, 43.0% represented recall). **Four of 67
outsiders pass (5.97%)**, all in AMAR705.20191101T205956Z.flac.
The single-date result cannot support a comparison across dates.

| Panel and rule | Hits / calls | Wrong represented | Outsiders | Masked accepted / available timing calls | Hits lost |
|---|---:|---:|---:|---:|---:|
| Transfer timing gate | 225/302 | 8 | 69 | 30/30 | 0 |
| Waveform winner | 150/150 | 0 | 0 | 2/30 | 75 |
| Waveform margin | 148/150 | 0 | 2 | 0/9 | 77 |
| Timing gap | 118/150 | 3 | 29 | 5/9 | 107 |
| Small residual | 123/150 | 2 | 25 | 11/30 | 102 |
| Interior timing gate | 105/120 | 0 | 15 | 10/10 | 0 |
| Waveform winner | 55/59 | 0 | 4 | 1/10 | 50 |
| Waveform margin | 57/59 | 0 | 2 | — | 48 |
| Timing gap | 50/59 | 0 | 9 | — | 55 |
| Small residual | 54/59 | 0 | 5 | 6/10 | 51 |

Of 295 and 128 masks, the timing gate already refuses 265 and 118.
Margin and gap are undefined on 21 transfer and all ten interior
masked calls because only one seed remains. Missing comparisons do
not count as successful rejection. Natural and masked queries reuse
events. The cutoffs use the complete natural file's scores.

| Transfer date | Competing blocks | Known / outside | Winner hits / calls | Gap hits | Residual hits |
|---|---:|---:|---:|---:|---:|
| Oct 30 | 8 | 98 / 177 | 53/53 | 37 | 36 |
| Oct 31 | 6 | 74 / 84 | 41/41 | 34 | 34 |
| Nov 5 | 8 | 123 / 68 | 56/56 | 47 | 53 |

Dropping any supported date leaves 16–25 more hits than gap and
10–24 more than residual, with fewer outsider calls than either.
Oct 28, Oct 29 and Nov 2 provide no competing blocks on transfer.

## Full-grid reconstruction

Use the [#1600 main marks](id-twoarrays-main-marks.tsv) for all 40
recordings. The published extra table lacks all 92 interior files.
Use all 92 local track caches from the [#1631 extension](id-lagtag-extension.md)
instead. [File counts and hashes](id-weakreverse-hashes.txt) cover
each sorted list of track IDs and sample times, including empty files.
The forward replay reproduces all 19 transfer and eight interior
competing blocks, early links, query lists and receiver marks.
The screen's six pairs have no reverse multi-link block.

Rebuild links from scratch across 594 blocks using the same clock
correction with AMAR705 as anchor. Of 22 reverse transfer blocks,
15 were also forward multi-link blocks. On interior four of ten were.
In a descriptive check after scoring, the seven transfer blocks absent
from the forward table contribute 43/43 retained hits. The six other
interior blocks contribute 33/35. Neither subset determined inclusion.
The two directions share files, instruments, detections and timing
assumptions. They cannot be treated as independent replication.

Search channel 2 over ±160 samples at the timing winner's predicted
384 time, using the [#2327](https://github.com/DenisSergeevitch/whales2human/pull/2327)
absolute Pearson maximum. Keep floor(half) timing calls per file,
breaking ties by earlier query then index. Apply each lowest retained
key to the same file's masks. Labels are automatic directional tracks.
The analysis does not verify physical sources or identities.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90),
Martin and Miksis-Olds, #1060 and #1152 via [#1600](id-twoarrays-replay.md)
and [#1631](id-lagtag.md). Follow those instructions for dual-audio,
dual-interior and twoarrays-interior under ../inputs. The frozen
windows also permit score replay without regenerating caches. The
first command reconstructs support. The second program checks the
frozen window SHA-256 and FLAC hashes before waveform scoring.
Use Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1.
Floating-point last digits can vary across platforms.

```bash
set -eo pipefail
python3 -IB experiments/id_weakreverse.py ../inputs/twoarrays-interior | cmp - experiments/id-weakreverse-support.txt
git diff --exit-code -- experiments/id-weakreverse-hashes.txt experiments/id-weakreverse-windows.jsonl
python3 -IB experiments/id_weakreverse_score.py ../inputs | cmp - experiments/id-weakreverse-results.txt
git diff --exit-code -- experiments/id-weakreverse-decisions.csv
```

[Historical cutoffs](id-reversehistory.md) admitted the same five
outsiders and one masked case with either calibration direction.
Only three dates supported both histories. These earlier-date scores
give a different operating point from reviewing half of each file.

## Do reciprocal calls confirm a track?

[Exact event returns](id-mutualerrors.md) retained 75 natural waveform
pairs on transfer and 20 on interior. On interior, one of the 20 had an
outsider call in reverse. [Checking the inverse early link](id-linkcycle.md)
removed none of the 194 return scenarios, including timing and mask trials.

[Whole-file removal](id-maskpolicy.md) clarifies the difference between
the published stress test and the prototype. The stress test allows one
remaining link at a fixed cutoff. All four masked acceptances across
both directions had one link left. The prototype requires at least two,
so 649/808 masked queries were automatically ineligible. Of the 159
remaining, 23 received timing offers and none passed review. Recomputing
the quota changed decisions in other blocks and admitted two distinct
outsiders there. The four original natural outsider errors remain.

[Waveform alignment](id-pulsecycle.md) returned to the starting
sample for all 95 unmasked reciprocal pairs, including the outsider.
[Separate quotas per block](id-blockquota.md) cost three correct
transfer assignments and one interior assignment in the reverse
direction at equal volume. The file quota remains the baseline.
