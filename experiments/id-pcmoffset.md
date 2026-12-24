# Tied solutions change exact collisions without adding sub-5 ms near misses

[Plan](id-pcmoffset-plan.md) · [Counts](id-pcmoffset-summary.csv) · [Individual cuts](id-pcmoffset-near.csv) · [Clip pairs](id-pcmoffset-pairs.csv) · [Checks](id-pcmoffset-results.txt)

Across 231 S07 labelled crops and 173 #2144 clocks, 64 clip pairs
have different labels on the same clock. Of those, 24 permit changes
in one or both timing solutions. Every raw PCM intersection within
each component agrees sample for sample. The clock origin is arbitrary
and can give negative relative times.

| Criterion | Clip pairs always / chosen / possible | Collision counts min / chosen / max | Union of possible indexed pairs |
|---|---:|---:|---:|
| Equal sample |13 / 15 / 17|14 / 19 / 21|28|
| Within 1, 5, 22, 44, 88 or 176 samples |13 / 15 / 17|14 / 19 / 21|28|
| Same raw absolute maximum within ±44 |13 / 15 / 17|14 / 19 / 21|28|
| 441-frame cuts overlap |17 / 17 / 18|21 / 22 / 24|46|
| 1,764-frame contexts overlap |31 / 32 / 32|57 / 60 / 61|128|

The closest distinct alternative detection is 228 samples away
(5.17 ms at 44.1 kHz). An inclusive 441-sample tolerance duplicates
the 440-sample result. The #2144 default reproduces 19 simultaneous
cross-label cuts and three partial overlaps separated by 229, 268 and
286 samples. Widening a peak tolerance by a few samples would recover
no extra collisions. These are detector-selected centers and need
not reflect the precision of independent manual marks.

All nine additional *possible* exact matches involve 5560 and 5561,
three on Jan 23 and six on Feb 3. Two previously collision-free
pairs, 230/253 and 237/256, can gain exact matches. All 24 additional
possible overlaps of the pulse cuts involve that same name pair.
No other day or name pair adds any. Counts use one solution per
clip consistently within each component, enumerated jointly and
summed over components. The union includes incompatible solutions.
Set multiplicities in the table of individual cuts are combinatorial,
with no probability interpretation.

The #2147 feature mask operates on realized duplicate cuts. Alternative
solutions would require recomputing that mask. In line with markrescue,
the longer [−1411,353) context can share samples even when the
[−88,353) feature cuts do not overlap. This audit tests overlap of
selected contexts. Markrescue also asked whether a context occurs
anywhere inside another crop. None of these tests establishes who
made the sound.

## Replay

Python 3.11 and NumPy 2.3.5. Use the original S07 PCM16 WAVs in
../inputs/S07, id-pooledlag-features.csv in this checkout, #2144
anchors (5147a3601) and markambiguity sets (4db5d7aeb).

```sh
python -IB experiments/id_pcmoffset.py ../inputs \
  ../inputs/id-sharedmarks-anchors.csv \
  ../research-id-markambiguity/experiments/id-markambiguity-sets.csv \
  | cmp - experiments/id-pcmoffset-results.txt
git diff --exit-code -- 'experiments/id-pcmoffset-*.csv'
```
