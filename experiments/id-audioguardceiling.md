# Two blind searches still force 13 catalogue errors in 80 clips

On the 80 clips with all inputs, height and interval searches
produce the same 13 conflicting pairs. Giving a classifier both
ordered sets of waveforms leaves **at most 67/80 correct**. An
oracle insisting on zero catalogue errors could answer at most
54/80. This counts contradictions in the observed labels. It
measures neither biological truth nor accuracy on a new recording.

[Plan](id-audioguardceiling-plan.md) · [Date counts](id-audioguardceiling-summary.csv) · [Conflicting classes](id-audioguardceiling-classes.csv)

## All 125 screened 1+1+3 clips

| Input | Missing | Usable unnamed | Scored | Forced errors ≥ | Correct ≤ | Abstentions needed for zero errors | Remaining |
|---|---:|---:|---:|---:|---:|---:|---:|
| Height |1|10|114|18|96 (84.2%)|36|78|
| Intervals |44|0|81|13|68 (84.0%)|26|55|
| Both |45|0|80|13|67 (83.8%)|26|54|
| Marked |0|10|115|0|115 (100%)|0|115|

January 23 has no prior history for 43 clips, including all ten
unnamed clips. Each blind method also loses one invalid profile
on a different clip. No search failed feasibility given history.
The marked method reproduces #2144 on named clips and uses the
same alignment on unnamed ones. Its lack of full duplicates places
no useful ceiling on accuracy. Individual windows can still overlap.

Every repeated class contains two different labels. None spans
dates or contains an unnamed clip. Preserving order and using
multisets give identical results. Height conflicts occur on January
23 (5), February 1 (3), 2 (1), 3 (7) and 7 (2). The first five
extend the narrower batch in audioguardduplicate. All remaining
13 occur under both searches. Omitting February 3 still leaves six
joint conflicts. These reused inputs do not supply independent trials.

## Why these are limits

A deterministic classifier given only the PCM cuts must return the
same label for identical inputs. Its minimum forced error count per
class equals the class size minus the largest label count. Refusal
also applies to the whole class, so avoiding every error requires
withholding both members of every conflicting pair. Removing all
repeated classes has the same cost here. These are optimistic
in-sample limits even with complete knowledge of the catalogue.
Timing, candidate lists, filename and window locations are excluded.
A next test could check whether disjoint series can be recovered
within the same crops.

## Reproduce

[Code](id_audioguardceiling.py) reconstructs the timing joins,
checks every date against the [support table](https://github.com/alitsvin/whales2human/blob/5a833b671ca2eef5c6fc4c523a1ed34c20884b20/experiments/id-audiorhythmtransfer-support.csv) saved as `../inputs/id-audiorhythmtransfer-support.csv` from audiorhythmtransfer 5a6339e82 and
verifies byte comparisons by a second pairwise pass. Input credit
to the Dominica Sperm Whale Project via Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardceiling.py ../inputs
```
