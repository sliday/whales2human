# S2072Z · Which Zenodo records list paired sound and depth?

23 December 2026 · @loglapa with Codex

After checking [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and the [Dryad search](https://github.com/DenisSergeevitch/whales2human/pull/2067),
we searched dataset titles on Zenodo. The two pages contained 35 distinct
records. Only one listed standalone audio with the extensions below.
None established continuous sound and synchronized depth on two attached
tags with identified callers and verified direct arrivals through multiple
dives. This screen can miss alternate titles, newer pages, restricted
files, binary containers and external links. Only public metadata used.
See the original deposits for terms. No recordings redistributed.

| Lead | What the metadata support |
| --- | --- |
| Mine et al. (2026), [Norwegian vocal activity](https://doi.org/10.5281/zenodo.24194869) | Five WAV listings, including two with the same start in their names. [S87M](../SOURCES.md#s87m-norway-annotations) overlaps the [S09](../SOURCES.md#s09-whalesonic) array. No corresponding paired animal motion. |
| Rikardsen et al. (2024), [Norway and Svalbard telemetry](https://doi.org/10.5281/zenodo.13879843) | Restricted. Description reports satellite positions for 26 whales and dives for four. No paired raw sound established. |
| Tatsis et al. (2026), [Forehead acoustics](https://doi.org/10.5281/zenodo.25462167) | Simulated pressure traces. |
| Garrobé Fonollosa et al. (2026), [Sperm Whale PAM Dataset](https://doi.org/10.5281/zenodo.22879232) | Two CSVs and a README for weakly labeled acoustic windows. |
| Tønnesen et al. (2020), [Long-range echoes](https://doi.org/10.5281/zenodo.3981161) | Same study as the [Dryad echo entry](https://doi.org/10.5061/dryad.tqjq2bvwg), one echo-bearing tag. |
| Caruso et al. (2015), [Ionian Sea monitoring](https://doi.org/10.5281/zenodo.33202) and Panagiotopoulou et al. (2017), [Forehead architecture](https://doi.org/10.5281/zenodo.4961095) | Four ZIPs in total. The first description identifies plots, the second concerns impact mechanics. Contents were not extracted. |
| Towers and Gasco (2019), [Giant petrel images](https://doi.org/10.5281/zenodo.3497482) | Other restricted record, an image collection. |

## Replay outside the checkout

The API rejected a 100-record page. Using two 25-record pages gave
the complete result at screening time. Live results can change.
Inspect record descriptions and file names for the leads above.

```sh
set -e
curl -fsSG --max-time 60 https://zenodo.org/api/records --data-urlencode 'q=(title:"sperm whale" OR title:"sperm whales" OR title:"Physeter macrocephalus") AND resource_type.type:dataset' --data-urlencode 'size=25' -o zen.json
curl -fsSG --max-time 60 https://zenodo.org/api/records --data-urlencode 'q=(title:"sperm whale" OR title:"sperm whales" OR title:"Physeter macrocephalus") AND resource_type.type:dataset' --data-urlencode 'size=25' --data-urlencode 'page=2' -o two.json
python3 - <<'PY'
from collections import Counter
from pathlib import Path
import json
items = [x for page in ('zen.json', 'two.json') for x in json.load(open(page))['hits']['hits']]
print('unique', len({x['id'] for x in items}))
exts = Counter()
for x in items:
    names = [f['key'] for f in x.get('files', [])]
    types = Counter(Path(n).suffix.lower() for n in names)
    exts.update(types)
    if not names or types.keys() & {'.wav','.flac','.mp3','.ogg','.x3','.aiff','.zip','.tar','.gz'}:
        print(x['id'], x['metadata']['access_right'], types)
print(exts)
PY
```
