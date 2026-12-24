# Spectrum retrieves 30 of 30 June links but issues no May answers

[T-2151](https://github.com/DenisSergeevitch/whales2human/pull/2151) · [Plan 2f539391d and control d2f61dc11](id-hydroblind-plan.md) · [Output](id-hydroblind-results.txt) · [Decisions](id-hydroblind-decisions.csv) · [S2151H](../SOURCES.md#s2151h-hydromoth-next-minute-pairs)

**Reject profile superiority.** The 30-bin lag profile lost to a simple
magnitude spectrum in every held-out window. The spectral lead did
not produce reliable retrieval on both dates. In May the rejection
rule withheld every spectral answer. In June it returned 28 of 30
links correctly with one issue in 30 artificial removals.

## Next minute, no timestamps in ranking

Use the next nonoverlapping WAV in each deployment from
[#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149).
Keep its offsets (+5, +6 and −304 ms). A reference link is the peak
on the second recorder within 3 ms after correction. Use **only**
linked 48 kHz marks from seconds 23–52 as queries. Rank all detected
second peaks from seconds 22–53. This conditions on a candidate
existing. Natural unlinked marks remain untested.

| Pair | Linked / anchors | Candidates | Profile | Peak | Level | Spectrum |
|---|---:|---:|---:|---:|---:|---:|
| May 09/10 |44/173|55|6.82%|8.23%|2.27%|15.91%|
| May 11/12 |19/49|23|0%|12.28%|5.26%|15.79%|
| June 15/16 |30/89|51|60%|15%|3.33%|100%|

Percentages give first-place retrieval, splitting ties. Use the same
demeaned 10 ms block for cosine distance of the lag profile and
Hann-windowed 3–20 kHz FFT magnitudes, or absolute distance in peak
delay or log RMS. No time, sequence or adjacent mark in ranking.

On the first files, use 32 calibration queries (seconds 3–17) with
the linked option removed. Require the best-to-second distance gap
divided by the second distance to exceed the higher 95th percentile
of masked gaps per method. Peak threshold reached 1 and forced total
abstention. Zero answers have undefined precision. Profile issued
five answers on 93 queries, only one correct, and five masked answers.
Spectrum's threshold was 0.204574. On the earlier replay windows it
returned one correct link per May window and 28/33 in June.

After observing the June result, move both windows 30 ms earlier with
unchanged links. Spectrum placed 1/44, 1/19 and 3/30 first and issued
nothing. This supports a role for transient sound in June. The dates
share the 48 kHz recorder. The other recorder, gain and conditions
changed. The links use timing, without independent event or caller
identification. Multiple peaks can share a source or recording path.

## Replay

Jankauskaite et al., [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use the
[pinned #2149 code](https://github.com/alitsvin/whales2human/tree/19e35f1bd028abb04efc87cebe3a25f4a70236d4/experiments)
in a separate folder. Its analysis runs in a temporary directory.
Range fetches reuse validated files. Python 3.11, NumPy 2.4.6,
SciPy 1.17.1 and curl.

```sh
set -o pipefail
p=../research-id-externalpanel/experiments
data=../inputs/externalpanel/wav
python3 -IB "$p/id_externalpanel_fetch.py" "$data" | cmp - "$p/id-externalpanel-hashes.txt"
python3 -IB experiments/id_hydroblind_fetch.py "$p" "$data" | cmp - experiments/id-hydroblind-hashes.txt
python3 -IB experiments/id_hydroblind.py "$p" "$data" | cmp - experiments/id-hydroblind-results.txt
git diff --exit-code -- experiments/id-hydroblind-decisions.csv
```
