# The candidate threshold bounds May agreement at eight of 36 offers

[Plan](id-hydropool-plan.md) · [Clocks](id-hydropool-clocks.csv) · [Query traces](id-hydropool-trace.csv) · [Counts and shifted times](id-hydropool-summary.csv)

All **28 unlinked May offers** from [hydrocontext](id-hydrocontext.md)
had nearby absolute local maxima on recorder B, but none within
±3 ms above the original height threshold. The nearest retained B
candidate was 58–1,522 ms away (median 363 ms). Reordering the same
candidates can recover only one additional temporal match on these
same selected queries. This does not rule out changing which queries
receive an offer.

| Fixed reference | Queries | Linked winner | Linked rival | Below threshold | Suppressed |
|---|---:|---:|---:|---:|---:|
| May all | 420 | 22 | 52 | 334 | 12 |
| May offered | 36 | 7 | 1 | 28 | 0 |
| June all | 218 | 43 | 9 | 143 | 23 |
| June offered | 28 | 28 | 0 | 0 | 0 |

At 09:32 alone 23/30 offers lacked a qualifying peak. Suppression
means that at least one local maximum cleared the original threshold
but none survived the 50 ms peak-spacing rule within tolerance.
All target intervals were inside the candidate search region.

## Timing uncertainty

Early local offsets differed from the deployment constants by 1 ms.
Offsets estimated separately from seconds 3–10 and 10–17 agreed at
1 ms resolution in all six files, so the extrapolated clock duplicates
the local check. This cannot exclude finer or later drift. May links
were unchanged. June lost two of 52 links, including one issued at
13:04. The corrected offer count was 27 linked winners and one
below threshold. The ceiling remains conditional on clock assumptions.

Across shifts of −500, −250, +250 and +500 ms, fixed-clock links
on all queries numbered 2, 1, 2, 2 in May and 5, 0, 5, 2 in June.
At most one shifted link per date and shift survived on the offered
subset, with no shifted winner under any clock there. One unissued
June winner agreed at +500 ms. Shifted controls reuse the same
signals. Threshold failures do not establish absence of a sound
or identify the source. Real propagation, timing and receiver
differences remain possible.

## Replay

Follow hydrocontext preparation with Python 3.11, NumPy 2.3.5,
SciPy 1.17.1 and Jankauskaite et al. [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use its
temporary directory or the pinned #2154 manifest. Both original
reference assignments and all detector counts are verified. Direct
neighbor comparisons also check the threshold classifications at
the fixed and local references. Lag and delta fields are in samples
at 48 kHz, shift and clock offsets in the clocks table are in ms.

```bash
python3 -IB experiments/id_hydropool.py ../inputs/externalpanel/wav "$tmp/id-hydrohold-hashes.txt" experiments/id-hydrocontext-decisions.csv
git diff --exit-code -- experiments/id-hydropool-*.csv
```
