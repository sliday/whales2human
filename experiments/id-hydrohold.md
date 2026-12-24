# Spectrum agrees with timing on 26 of 28 June answers and one of 36 in May

[T-2154](https://github.com/DenisSergeevitch/whales2human/pull/2154)

**Reject transfer across dates.** June passed the planned tests even
when every first-device peak entered the search. May did not. The
calibration and test windows are different minutes of the same
sessions. The 48 kHz device recurs in June, while the other recorder,
gain and conditions change together.

| UTC window | Queries | Linked | Issued | Agree | Issued without link |
|---|---:|---:|---:|---:|---:|
| May 12 09:28 |127|17|1|0|1|
| May 12 09:32 |142|25|30|0|30|
| May 12 09:57 |47|11|1|0|1|
| May 12 10:05 |104|21|4|1|2|
| June 13 12:58 |76|28|19|18|1|
| June 13 13:04 |142|24|9|8|0|

May issued 36/420 (8.57%). One agreed with timing, one chose a
different peak from the temporal match and 34 had no link (34/346
unlinked). Recovery was 1/74. A post-score check found that 26 of
30 issues at 09:32 selected one candidate and four selected another.

June issued 28/218 (12.84%). Of those 26 agreed (92.86%), one chose
a different peak and one had no link (1/166 unlinked). Recovery was
26/52. The 13:04 window alone reached 8/9 agreement, below 90%.

Each local offset differed from its fixed offset by 1 ms. This
removed two June links at 13:04 and changed no agreement, leaving
26/50 recovery. Under both offsets all six windows had more links
than any shifted control (at least 11 actual versus at most four
shifted per window). None of the four shifts agreed with any issued
answer. A temporal mismatch remains an observation about alignment,
without an independent error label.

## After seeing repeated selections

[Diagnostic 6f33bbb08](id-hydrohold-plan.md) withheld all answers
pointing to the same candidate more than once in a window. The
largest multiplicities in time order were 1, 26, 1, 2, 2 and 2.
In May just two answers remained, neither time-linked, versus the
same result keeping the two highest gaps within their windows.
The single original May agreement was lost. In June all 24 remaining
answers agreed, compared with 23 of 24 keeping the same number per
window by gap. June recovery fell to 24/52. Both offset conventions
gave the same retained agreement counts. This retrospective batch
check reuses the data that prompted it and needs separate validation.

## Methods

[Plan 24d291eea](id-hydrohold-plan.md) · [Manifest](id-hydrohold-manifest.csv) · [Unlabeled scores](id-hydrohold-scores.csv) · [Timing audit](id-hydrohold-timing.csv) · [Results](id-hydrohold-results.txt)

Take the first later full minute and the final full minute before the
end minute of each annotated interval. All six windows come from the
same three deployments as [#2151](https://github.com/DenisSergeevitch/whales2human/pull/2151).
For every 48 kHz peak at seconds 23–52, score all second-device peaks
at seconds 22–53. Use cosine distance between Hann-windowed 3–20 kHz
spectral magnitudes on 10 ms demeaned windows. Issue only with three
or more candidates and relative gap above 0.20457400070136805, as
calibrated in #2151. No clock inputs or threshold changes.

Save all decisions before applying the 3 ms temporal tolerance.
Use [#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149)
offsets first. Separately estimate a local offset on the disjoint
initial 20 s block. Shift each offset by ±0.5 and ±1 s for controls.
A timing disagreement can reflect a clock, propagation or detection
difference. Neither agreement nor disagreement establishes the source
of a transient.

## Replay

Jankauskaite et al., [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Credits and transformations](../SOURCES.md#s2154h-hydromoth-later-windows).
Use [pinned #2149 code](https://github.com/alitsvin/whales2human/tree/19e35f1bd028abb04efc87cebe3a25f4a70236d4/experiments)
in a separate folder. Its replay uses a temporary working directory.
The new members alone require 53,206,324 bytes in bounded requests.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and curl.

```sh
set -o pipefail
p=../research-id-externalpanel/experiments
data=../inputs/externalpanel/wav
python3 -IB "$p/id_externalpanel_fetch.py" "$data" | cmp - "$p/id-externalpanel-hashes.txt"
python3 -IB experiments/id_hydrohold_fetch.py "$p" "$data" | cmp - experiments/id-hydrohold-hashes.txt
python3 -IB experiments/id_hydrohold.py "$p" "$data" | cmp - experiments/id-hydrohold-results.txt
git diff --exit-code -- experiments/id-hydrohold-scores.csv experiments/id-hydrohold-timing.csv
```
