# Historical waveform review misses most singleton opportunities

[Plan](id-weaksingle-plan.md) · [calls and refusals](id-weaksingle-calls.csv) · [files, dates and omissions](id-weaksingle-counts.txt)

The earlier-date median retained **77/327 represented queries (23.5%)**
on transfer and **70/501 (14.0%)** on interior. Each accepted one
outsider. Both failed the 30% recall requirement. The protocol does
not justify changing the prototype's refusal when only one early
link is available.

| Rule | Transfer hits / calls | Interior hits / calls |
|---|---:|---:|
| Unreviewed pooled timing |272/308|422/447|
| #1631 spectrum radius |150/154|311/324|
| File half by correlation |150/151|213/217|
| File half by spectral distance |141/151|209/217|
| File half by timing residual |137/151|207/217|
| Historical correlation |77/78|70/71|
| Spectrum at historical volume |77/78|67/71|
| Residual at historical volume |71/78|67/71|

Every error is an outsider acceptance, among 380 transfer and 460
interior outsiders. There is no alternative label for a represented
query. A simulated removal of the only seed would force abstention.
Unreviewed timing refused 399/707 and 514/961. Of 14 and 46 file pairs,
11 and 21 supplied queries in 44 and 75 blocks respectively. Three of
the 78 interior single-link blocks had no qualifying late marks.

## Chronology and dependence

No original multi-link date preceded Oct 28, 29 or 30, 2019. This
excluded 309 queries including 130 represented and 113 initial hits.
On dates with history, transfer recovered 77/197 (39.1%). The Oct 31
threshold was 0.614160 from 42 calls. Later thresholds were 0.735243
from 134 or 244 calls, never including the current day or interior
files. The table shows correct over retained. A dash means no history.

| Day | Historical | File half |
|---|---:|---:|
| Oct 28 | — |10/10|
| Oct 29 | — |8/8|
| Oct 30 | — |48/48|
| Oct 31 |54/55|42/42|
| Nov 2 |21/21|38/39|
| Nov 5 |2/2|4/4|
| Interior Nov 1 |37/38|82/86|
| Interior Nov 4 |7/7|51/51|
| Interior Nov 6 |1/1|35/35|
| Interior Nov 11 |25/25|45/45|

Historical review tied the matched spectral rank on transfer. Its
three-hit advantage over both matched controls on interior disappeared
after dropping Nov 1 (33/33 each). Half quotas require the complete file
and substantial review. The higher hit count of the interior spectral
radius uses 107 more calls than the half quota. These are descriptive
operating points on repeated, automatically tracked events. Different
query windows may share files with the original multi-link work. Only
the historical threshold is chronological. No source identity follows.

## Follow-up with a different calibration pool

[Strictly earlier single-link scores](id-singlehistory.md) recovered
166/327 and 186/501. This post hoc alternative admitted five and two
outsiders respectively. Each panel gained an extra false acceptance
on dates where both histories existed. The single-link pool includes
earlier dates from either panel. It is a chronological comparison,
not independent validation on an unseen deployment.

## Replay

Follow [#1631](id-lagtag.md) and its extension for the dual-audio and
dual-interior recordings and twoarrays and twoarrays-interior caches.
Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
Supply the [#2327](https://github.com/alitsvin/whales2human/tree/537886ee910fc738dd843eb84191b1713b7e6a40/experiments)
experiments directory containing id_weakmask.py and id-weakrecover-calls.csv
as the second argument. Omit it if both are in this experiments folder.
Use NumPy 2.3.5, SciPy 1.17.1 and SoundFile 0.13.1.

```sh
set -eo pipefail
python3 -IB experiments/id_weaksingle.py ../inputs ../review2327/experiments | cmp - experiments/id-weaksingle-counts.txt
git diff --exit-code -- experiments/id-weaksingle-calls.csv
```

The script also regenerates the calls CSV. Ranking scores increase
with preference, so residual in samples and spectral distance are
negated. Natural timing and spectral counts checked separately against
[transfer](id-lagtag-single.txt) and [interior](id-lagtag-interior.txt)
match on all ten dates. No audio or cache is redistributed.

[Reversing receiver roles](id-singlereverse.md) with the earlier
forward single-link cutoff gave 149/158 and 236/238 correct. Nearly
all queries were from file pairs already used in the forward analysis.
