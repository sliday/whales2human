# T-2155. Waveform matching agrees with all 40 June issues but issues none in May

[Plan 8c2dc3248](id-phasebank-plan.md) · [Results and dates](id-phasebank-results.txt) · [Decisions](id-phasebank-decisions.csv)

**Transfer failed.** On the six later
[#2154](https://github.com/DenisSergeevitch/whales2human/pull/2154)
windows, waveform matching recovered 19 of 52 June temporal links
without issuing on any of 166 unlinked queries. In May it withheld
all 420 queries. At the spectrum method's issue volume the two
methods tied in June. A timing match cannot establish what made
a sound or whether a particular animal was present.

## Frozen decisions on the six later windows

Use all 638 first-device peaks. The 3 ms temporal check uses fixed
offsets. Masked issues follow removal of the time-linked candidate.
Unlinked means no detected candidate within tolerance. Neither is
an independent label of an event's presence.

| Date, method | Linked top one | Issues | Agree | Unlinked issues | Masked issues | Agree at spectrum volume |
|---|---:|---:|---:|---:|---:|---:|
| May spectrum |19/74|36|1|34/346|3/74|1/36|
| May waveform |15/74|0|0|0/346|0/74|5/36|
| May scrambled |7/74|17|0|11/346|6/74|0/36|
| June spectrum |42/52|28|26|1/166|8/52|26/28|
| June waveform |43/52|19|19|0/166|2/52|26/28|
| June scrambled |9/52|6|3|1/166|4/52|4/28|

Recomputing offsets on disjoint first blocks leaves issued agreement
counts unchanged and reduces June link support to 50. June waveform
recovered 38% on this reading versus 36.54% fixed. At equal issue
count the June waveform gains one agreement at 13:04 and loses one
at 12:58. The May gain reflects two extra agreements each at 09:32
and 10:05, still only 5/36 overall. Matching ranks all queries by
relative gap within file. This is a retrospective comparison.

## Preceding three windows

On [#2151](https://github.com/DenisSergeevitch/whales2human/pull/2151)
next files, waveform retrieved 6/63 linked May targets first and
spectrum 10/63. Both withheld all 222 queries. In June, among 89
queries with 30 fixed links, spectrum ranked 30/30 first and
issued 37 times with 28 agreements and nine unlinked issues.
Waveform ranked 29/30 first and issued 21 times with 21 agreements.
At 37 answers waveform also agreed 28 times. Scrambling reduced
linked top one to 3/63 in May and 12/30 in June. This single phase
control preserves magnitude and redistributes energy within the cut.

## What was ranked

Unlike the [#2153](https://github.com/DenisSergeevitch/whales2human/pull/2153)
diagnostic, no estimated offset or query time selects B neighborhoods.
Take every detected A peak in seconds 23–52, every B peak in 22–53.
Each A waveform uses 480 samples starting 96 before its peak. For each
B candidate optimize absolute correlation over 289 starts displaced
by −144 through +144 samples from its own corresponding cut.
Subtract means and normalize each cut separately. Inverting polarity
has no effect. Rank by one minus the largest absolute correlation.
The spectral comparator uses 3–20 kHz Hann magnitudes. Score before
applying the timing audit. The replay checks prior spectrum winners
on #2151 fixed links and #2154 all queries, and #2154 timing labels.

Require three candidates and a relative gap (second minus first
distance divided by second distance) strictly above the higher 95th
percentile from the same 32 masked calibration queries in seconds
3–17 of the first files. Cutoffs were .204574001 for spectrum,
.276903759 for waveform and .066220699 after phase scrambling.
Equal best scores abstain. No tuning on later windows. All windows
have been examined before. These dates share one recorder and
successive minutes can contain dependent transients.

## Secondary checks after observing June precision

[Control plan 0eabc5aff](id-phasebank-control-plan.md) · [Output](id-phasebank-control.txt).
At the smaller waveform volume, spectrum gave 19/21 and 17/19
June agreements, versus waveform 21/21 and 19/19. All earlier
waveform answers were also frozen spectrum answers. Of the 19 later
ones, 16 overlapped and three were additional. Under a 1 ms check
the first 21 waveform agreements dropped to 11 with fixed offsets
but remained 21 with local offsets. Later, 18/19 survived under
either offset. All ±500 and ±1000 ms shifted controls gave zero.
A single June deployment cannot validate precision on another
device pair. New paired recordings with independent timing markers
would help separate clock uncertainty from retrieval errors.

## Replay

Jankauskaite et al., [HydroMoth recordings](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Use the verified WAVs and experiment directories from
[#2149](https://github.com/alitsvin/whales2human/tree/dd95d5d452fa42b3dd4f39400c8e26cd03fb70ec/experiments),
[#2151](https://github.com/alitsvin/whales2human/tree/a32f07df579fe7fe44603336532a3ae067b3dcb4/experiments)
and [#2154](https://github.com/alitsvin/whales2human/tree/9fe8588db42801b5faae60fa9ac592edab2cd248/experiments).
The reader runs in a temporary directory. Calibration rows leave
issue and matched fields blank. All positions are samples at 48 kHz.
Python 3.11, NumPy 2.3.5 and SciPy 1.17.1.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=../research-id-externalpanel/experiments
q=../research-id-hydroblind/experiments
r=../research-id-hydrohold/experiments
python3 -IB experiments/id_phasebank.py "$p" "$q" "$r" ../inputs/externalpanel/wav > ../phase.txt
cmp ../phase.txt experiments/id-phasebank-results.txt
python3 -IB experiments/id_phasebank_control.py > ../phase-control.txt
cmp ../phase-control.txt experiments/id-phasebank-control.txt
git diff --exit-code -- experiments/id-phasebank-decisions.csv
```
