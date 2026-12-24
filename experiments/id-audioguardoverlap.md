# All 18 false agreements duplicate the input to a hit

Each outsider issue for 256 (13) and 257 (5) has a correct issue on
237 and 238 respectively **using the identical two reference clips
and exactly the same five query windows** under each blind search.
This post-score pairing check follows the [planned audit](id-audioguardoverlap-plan.md).
In these slots the two decisions have identical acoustic inputs
but different catalogue roles. They cannot provide independent
evidence for distinguishing those roles.

| Hit and outsider | Shared PCM samples | Identical height cuts | Identical guard cuts | Height vs guard | #2144 marked vs marked |
|---|---:|---:|---:|---:|---|
|237 and 256|94,511|5|5|5|2 partial, 367 samples|
|238 and 257|97,042|5|5|4|2 exact, 882 samples|

The [intersections](id-audioguardoverlap-overlap.csv) use the
#2144 clock and direct equality of overlapping PCM. All five windows
of either clip lie inside the other crop. Clips 239 and 240 have no
clock connection to either outsider in this audit. No speaker can
be assigned from the shared signal.

## Fixed cut, fewer query windows

The [replay](id-audioguardoverlap-summary.csv) covers all 348
calibrated broad slots for these six clips on 3 February 2005
and the 5130 / 5560 roster from 1 February. Slots with unavailable
reference searches remain refusals. Counts are issues / hits.
No deletion introduced a new issue or changed an issued name.

| Query windows removed by opposite clip | Height | Guard | Agreement | Marked |
|---|---|---|---|---|
| None |160/103|213/161|85/67|245/245|
| Either blind search |61/51|83/79|33/33|183/183|
| Marked cuts only |160/103|213/161|85/67|245/245|
| Whole crop |61/51|83/79|33/33|121/121|

Removing shared blind windows leaves **zero** blind cuts in each of
the four paired clips. The equal-count control also has zero.
All 18 errors and 34 hits disappear by construction. The remaining
33 hits are on 239 and 240 alone. At two winning components the
four hits and two errors become two hits and no testable outsider.

Removing only intersections with opposite #2144 windows retains
two blind windows for 256 and four height / three guard windows for
257. Both still peak at lag 150. Every matched subset retains all
85 agreement issues and the same six confirmations. Marked processing
instead peaks at 148 on both outsiders and issues nothing there.
Marked-on-marked removal keeps 245 hits against 195.4 expected under
matched thinning. All other table entries equal their matched means.
The apparent benefit of deleting shared blind cuts is entirely lost
coverage. Testing residual discrimination requires disjoint query
recordings with separate labels and usable windows.

## Reproduce

[Code](id_audioguardoverlap.py) uses the local tables and the [guard selections](https://github.com/alitsvin/whales2human/blob/5a833b671ca2eef5c6fc4c523a1ed34c20884b20/experiments/id-audiorhythmguard-clips.csv) saved in `../inputs/` from
audiopeakcut e169736df, audiorhythmguard 120984b4a and audioguardreject
0d75c01c7. It checks hashes, original decisions and direct waveform
identity. Credit to the Dominica Sperm Whale Project via Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardoverlap.py ../inputs
```
