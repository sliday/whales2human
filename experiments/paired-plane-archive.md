# S2067D · Does Dryad list continuous sound and depth from two tags?

On 23 December 2026 we checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and searched Dryad after the [DSWP duplicate check](https://github.com/DenisSergeevitch/whales2human/pull/2052).
Among 32 search results we selected eight leads on tracking, acoustics,
dives or movement for file inventory checks. We found no new pair with
continuous raw audio and synchronized depth on two wearers, independent
caller attribution and direct arrivals across multiple dives.

These eight versions list **46 files**. None has a standalone audio
extension. File names alone cannot rule out embedded recordings.
The two ZIP deposits describe tracking materials and sampled movement
blocks. We did not open the archives. Other names, repositories or
unpublished files can escape this search. Public metadata only. Link
to the deposits for original credits and terms. No source data copied
or used in the forecasts.

| Lead | Dryad version ID | Relevant inventory |
| --- | ---: | --- |
| Bhattacharya et al. (2024), [Reinforcement learning-based framework for whale rendezvous via autonomous sensing robots](https://doi.org/10.5061/dryad.05qfttfc9) | 325730 | ZIP and README. See [S987A](../SOURCES.md#s987a-dominica-bearings-and-fluke-positions) for bearings and tracking. |
| Tønnesen et al. (2020), [The long-range echo scene of the sperm whale biosonar](https://doi.org/10.5061/dryad.tqjq2bvwg) | 72320 | 13 MATLAB scripts and four MAT files. Usage notes describe sw17_196a, one tag. |
| Gero et al. (2015), [Individual, unit, and vocal clan level identity cues in sperm whale codas](https://doi.org/10.5061/dryad.ck4h0) | 5453 | One inter-click interval workbook. |
| Isojunno et al. (2015), [Sperm whales reduce foraging effort during exposure to 1-2 kHz sonar and killer whale sounds](https://doi.org/10.5061/dryad.241m4) | 25758 | One state series CSV. See [S23](../SOURCES.md#s23-norway-sonar-states). |
| Gero et al. (2016), [Socially segregated, sympatric sperm whale clans in the Atlantic Ocean](https://doi.org/10.5061/dryad.53g73) | 3913 | One inter-click interval workbook. |
| Cantor et al. (2016), [Cultural turnover among Galápagos sperm whales](https://doi.org/10.5061/dryad.8jj26) | 12029 | Four CSV files and four text files. |
| Joyce et al. (2018), [Physiological, morphological, and ecological tradeoffs influence vertical habitat use of deep-diving toothed-whales in the Bahamas](https://doi.org/10.5061/dryad.14v89) | 21827 | Satellite tag logs, tables, documentation and R code. |
| Martín López et al. (2021), [Overall dynamic body acceleration measures activity differently on large vs small aquatic animals](https://doi.org/10.5061/dryad.ns1rn8prc) | 144413 | One ZIP. Usage notes specify ten sampled blocks per animal, ten strokes each, with pressure, acceleration and magnetic data. |

## Replay outside the checkout

The search can change. Inspect descriptions and usage notes for links
to other recordings. The version IDs fix the inventory independently.

```sh
set -e
curl -fsSG --max-time 60 'https://datadryad.org/api/v2/search' --data-urlencode 'q="sperm whale" OR "sperm whales" OR "Physeter macrocephalus"' --data-urlencode 'per_page=100' -o search.json
python3 - <<'PY'
import json
data = json.load(open('search.json'))
print(data['total'])
for item in data['_embedded']['stash:datasets']:
    print(item['identifier'], item['title'], item['_links']['stash:version']['href'])
PY
set -- 325730 72320 5453 25758 3913 12029 21827 144413
for v in "$@"; do
  curl -fsSL --max-time 45 "https://datadryad.org/api/v2/versions/$v/files?per_page=100" -o "$v.files"
done
python3 - "$@" <<'PY'
import sys, json
from pathlib import Path
from collections import Counter
total = 0
for version in sys.argv[1:]:
    d = json.load(open(version+'.files'))
    names = [x['path'] for x in d['_embedded']['stash:files']]
    assert len(names) == d['total']
    print(version, Counter(Path(n).suffix.lower() for n in names), names)
    total += len(names)
print(total)
PY
```
