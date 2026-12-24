# Spectral similarity to a different transient falls to chance in May

[T-2156](https://github.com/DenisSergeevitch/whales2human/pull/2156) · [Plan bf421cf21](id-hydroseries-plan.md) · [Window results](id-hydroseries-results.txt) · [Triples](id-hydroseries-triples.csv)

**Reject the cross-date claim.** Compare an impulse on one recorder
to the next and second-next distinct marks on the other recorder.
The closer mark won 50.13% in May and 62.68% in June. The June
ordering did not clear the planned .05 permutation screen. Timing
alone defined runs. The simultaneous copy was never a candidate.

| Date | Windows | Runs | Triples | Spectrum | Level | Background | Order tail |
|---|---:|---:|---:|---:|---:|---:|---:|
| May 12 |7/8|24|94|50.13%|50.82%|46.90%|.4888|
| June 13 |4/4|16|69|62.68%|39.31%|51.85%|.0714|

Use all 12 previously studied windows, ignoring earlier retrieval
scores. Take #2149's timing matches within 3 ms after fixed offsets.
Split on gaps over one second. The May 09:57 window had 11 isolated
matches. For every consecutive triple in each remaining run, use
cosine similarity of #2151's 3–20 kHz FFT magnitudes. Compare with
absolute log RMS differences and with spectral windows shifted 30 ms
earlier. Average triples within run, then runs within window and
windows within date. Positive values in the last four columns of
the triple table favor the next mark. Times are zero-based samples
on a common 48 kHz grid.

Mean cosine advantage was +.00155 in May and +.01034 in June.
Shuffle the paired marks jointly within each run 4,999 times.
The reported upper tails include the observed arrangement. This
checks order conditional on the runs. It cannot remove a changing
recording path, shared background or errors in timing links.

## Sensitivity

| Date | Omit one window | Disjoint triples | Reverse devices | Level favors farther or ties |
|---|---:|---:|---:|---:|
| May 12 |47.93–53.49%|49.52%|56.97%|41.88% (45 triples)|
| June 13 |56.94–71.08%|69.93%|57.15%|56.81% (36 triples)|

Disjoint triples start at the first mark of each run. The subset
with no level advantage retained 19 May and 14 June runs. Only
two dates contributed and both used the same 48 kHz device. Gain
and the other recorder differed. These temporal groups cannot
identify a common animal or establish that a mark is a whale click.

## Replay

Jankauskaite et al., [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use the
original WAVs in [S2149H](https://github.com/alitsvin/whales2human/blob/dd95d5d45/SOURCES.md#s2149h-hydromoth-paired-deployments),
[S2151H](https://github.com/alitsvin/whales2human/blob/a32f07df5/SOURCES.md#s2151h-hydromoth-next-minute-pairs)
and [S2154H](https://github.com/alitsvin/whales2human/blob/62e4d7da3/SOURCES.md#s2154h-hydromoth-later-windows).
The script checks [all 24 hashes](id-hydroseries-hashes.txt).
Python 3.11, NumPy 2.4.6 and SciPy 1.17.1.

```sh
set -o pipefail
python3 -IB experiments/id_hydroseries.py ../inputs/externalpanel/wav | cmp - experiments/id-hydroseries-results.txt
git diff --exit-code -- experiments/id-hydroseries-triples.csv
```
