# T-1090 · Opening resemblance before a distant response could arrive

2026-12-22 · @SeiOkami with Codex · [#1722](https://github.com/DenisSergeevitch/whales2human/pull/1722) · [Frozen plan](far-groups-opening-plan.md), commit a15dcd0ea44458565b67920476370f3e24ff251a

**No stable excess.** In 24 matched triples on five legs, first-gap error averaged 66.667 ms against 67.750 ms for the same source group's earlier coda. The apparent cue was closer in 12 cases and farther in 12. The median gain was −0.450 ms. Leaving out the largest leg reversed the mean gain from +1.083 to −7.893 ms.

Individual gains ranged from −128.5 to +148.8 ms (sample SD 75.0 ms).
Treating the 24 triples as independent would give a standard error
of 15.3 ms. Shared calls and legs within the same encounter limit
that calculation to a scale for comparison. This sample could miss
a mean advantage of 10–20 ms.

The [parent study](../theories/failed/distant-groups.md) measured when groups start codas. Here each later coda's second click precedes the parent model's response limit. Its first gap is compared with the earlier cross-group coda's first gap and with the first gap of the predecessor from the same sending direction. No new encounter was scored. NOAA/PIFSC HICEAS 2017 [S08](../SOURCES.md#s08-hawaiian-array) and COAPS/NCEI [S1090S](../SOURCES.md#s1090s-samos-ship-track) supplied the recorded encounter and ship data. The replay uses the two committed tables derived and documented in [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090).

| Leg | Triples | Wins | Mean gain, ms | Mean without leg, ms |
| --- | ---: | ---: | ---: | ---: |
| 1 | 9 | 5 | +16.044 | −7.893 |
| 2 | 3 | 2 | +49.267 | −5.800 |
| 3 | 1 | 1 | +6.500 | +0.848 |
| 4 | 5 | 2 | −17.020 | +5.847 |
| 5a | 6 | 2 | −31.267 | +11.867 |

Of 1,642 detector rows, 747 fail the parent coda/stray/endfire screen and 409 fail the straight-leg group screen. No assigned row has invalid marks, leaving 486 codas. There are 48 near pairs across the assigned groups. The corrected travel screen excludes 14, reproducing the parent's 34. Nine fail the second-click cutoff and one has no predecessor. No matched triple meets the copy-like prefix criterion, so including flagged cases yields the same result. Restricting the predecessor to within 60 s retains 23 triples on five legs, with mean gain +2.330 ms and 12 wins. Each role uses 24 distinct calls, but a call may occur in multiple roles.

For example, table lines 512 and 514 give a real-pair error of 44.9 ms versus 189.7 ms for predecessor 509. Lines 1255 and 1256 give 146.6 ms versus 18.1 ms for predecessor 1253. The replay prints all matched triples, including the 12 losses, with line numbers that count the CSV header as line 1. A separate calculation reconstructed all 24 triples from the tables using pair enumeration and decimal onsets, sharing the parent array-path helper. It agreed on the individual errors, wins and leg reversals.

Travel depends on the parent's modeled ranges and approximate moving-array geometry. The lower percentiles assume direct paths and cannot resolve a reflected or missed arrival. A direction group can contain several whales, and the copy screen can miss reflections. The prior coda comparison preserves group repertoire but can differ in bout context. Five legs in one encounter give a sensitivity check and provide no encounter-level uncertainty estimate. Test further only where direct arrivals and source tracks are measured on separate encounters.

From the repository root with Python 3.11 and NumPy 1.26.4, set OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS to 1 and run:

```sh
python -IB experiments/far_groups_opening.py
```
