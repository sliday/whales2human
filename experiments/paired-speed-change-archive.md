# S2096A · Which clocks and recordings are public?

23 December 2026 · [Issue #1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and wider DataCite search after [#2088](https://github.com/DenisSergeevitch/whales2human/pull/2088).
We looked for two different sperm whales carrying simultaneous tags with
continuous raw sound, synchronized depth, independently verified caller
and direct arrivals on the other tag across dives. No new pair verified.

## A synchronized study and its released files

[Zaffina et al.](https://doi.org/10.64898/2026.07.29.741536) recorded
movement and sound. We rechecked the public [analysis release](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data)
at v1.0.0. Credit the Dominica Sperm Whale Project, Project CETI and
the analysis team listed in [S600Z](../SOURCES.md#s600z-dominica-movement).
The derived data licence does not cover the source recordings.

* The DSWP notes exclude raw sound and pressure. Elapsed deployment
  times cannot establish a common clock across tags.
* CETI 2024 includes 336 buzz records. Of these, 231 have movement
  across 19 dives. The release omits absolute clocks and raw sensors.
  Multiple dives here do not establish a second receiver.
* The Azores notes point back to Tønnesen's [Dryad release](https://doi.org/10.5061/dryad.tqjq2bvwg)
  with one tag stem in the four MAT files reviewed in #2088.

## Search without requiring the species in the title

Thirteen dataset records include versions and multiple listings.
The [glider study](https://doi.org/10.5281/zenodo.24695393) by Jankauskaite
et al. appears three times. Its acoustic instrument travelled on a glider.
A glider's depth cannot substitute for the movement of a tagged whale.

Other leads revisited from #2088 were Silva and Pérez-Jorge et al.
(buzz rates and dive segments), Garrison (sightings), Isojunno et al.
(state series), Tønnesen (above), and Martín López et al.
([body acceleration](https://doi.org/10.5061/dryad.ns1rn8prc)).
The last ZIP remains unresolved here. Its API and website downloads
returned HTTP 401 and 403 respectively. Oliveira et al.'s [vessel study](https://doi.org/10.6084/m9.figshare.21355338.v2)
lists a CSV as checked in [#2079](https://github.com/DenisSergeevitch/whales2human/pull/2079).

This is a metadata and release documentation screen. Other terminology,
embedded files, private data or future releases can change the result.
No source data redistributed. Original records provide credits and terms.

## Replay in an empty directory

Use curl, Python 3 and GitHub CLI. The search is live. Compare the
release documentation against the pinned revision.

```sh
set -e
curl -fsSLG 'https://api.datacite.org/dois' --data-urlencode 'query=("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (DTAG* OR "digital acoustic" OR "suction cup" OR "multi-sensor" OR biologging OR "animal-borne" OR "acoustic tag" OR "acoustic tags" OR "sound recording tag")' --data-urlencode 'resource-type-id=dataset' --data-urlencode 'page[size]=500' > wide.json
rev=8ae26d84773c1748a65d23e0a3a6799161f6f79e
repo=nplresearch/sperm-whale-foraging-tactics
gh api "repos/$repo/git/trees/$rev?recursive=1" >tree.json
for name in dswp ceti2024 azores; do
  curl -fsSL "https://raw.githubusercontent.com/$repo/$rev/data/$name/README.md" > "$name.md"
done
grep -Ei 'audio|waveform|raw |identit|clock|anonym|Dryad' *.md
python3 - <<'PY'
import json
from collections import Counter
from pathlib import Path
tree=json.loads(Path('tree.json').read_text())
assert not tree['truncated']
print(tree['sha'],Counter(Path(f['path']).suffix for f in tree['tree'] if f['type']=='blob'))
hits=json.loads(Path('wide.json').read_text())
print(hits['meta']['total'],len(hits['data']))
for hit in hits['data']:
    a=hit['attributes']
    print(hit['id'],a['creators'][0]['name'],a['titles'][0]['title'],a['descriptions'])
PY
```
