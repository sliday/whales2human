# Can the Dominica movement files be paired with new raw audio?

We checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062) and the catalogues below on 23 December 2026. A usable pair needs simultaneous wear on different whales over multiple dives, continuous audio and pressure on both, bounded clock error, independent caller identity and a direct arrival on the other tag after checking competing sources and echoes. We found no new public pair meeting those conditions.

**A date mismatch within one deposit.** [Jacobs et al. S06](../SOURCES.md#s06-depth-and-posture) still listed version 2. Of 57 files, 27 were sensor MAT files, including all six used here. All 30 WAV filenames carry 20180413. None matches the 2015 tag dates. The [stereo excerpts](../theories/current/wrong-labels.md) linked elsewhere to 218 codas come from 061b, outside these pairs. The current [Assayag et al.](../SOURCES.md#s19a-retagged-deployment) and [Zaffina et al.](../SOURCES.md#s590z-dominica-feeding-buzzes) repository revisions matched the ledger, with annotations or derived data. No standalone paired waveforms were identified there.

**Catalogue search.** The ten tag IDs in the broader paired-swing sample returned no exact DataCite hits. The regional query excluding the GBIF prefix returned six records including three listings of S06. The others cover [bearings and positions](../SOURCES.md#s987a-dominica-bearings-and-fluke-positions), [sightings](../SOURCES.md#s1645b-dominica-sighting-records) and a [hydrophone at 20 m](../SOURCES.md#s300v-what-can-be-verified). A broader search including GBIF had inconsistent page totals. Its three pages yielded 1,163 distinct DOIs, including 1,157 titled “Occurrence Download”. We use the narrower, single-page query for replay. This search can miss alternate names, unindexed repositories and data available by request.

## Replay metadata checks outside the repository

Use curl, Python 3 and GitHub CLI. Search results and default branches can change. No recordings are downloaded by this screen.

```sh
set -e
curl -fsSG --max-time 120 --compressed https://api.datacite.org/dois --data-urlencode 'query=("Dominica Sperm Whale Project" OR ("Dominica" AND ("sperm whale" OR "sperm whales" OR "Physeter macrocephalus"))) AND NOT prefix:10.15468 AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=500' --data-urlencode 'fields[dois]=doi,titles,url,publisher' -o clean
curl -fsSG --max-time 40 https://api.datacite.org/dois --data-urlencode 'query="sw14_119a" OR "sw14_119b" OR "sw15_078a" OR "sw15_078c" OR "sw15_090a" OR "sw15_090b" OR "sw15_091a" OR "sw15_091b" OR "sw16_133a" OR "sw16_133b"' -o exact
curl -fsSL --max-time 40 'https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2' -o s06
curl -fsSL --max-time 40 'https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp' -o current
for project in MaorAssayag/coda-sequences-relations-and-prediction nplresearch/sperm-whale-foraging-tactics; do
  gh api "repos/$project/git/trees/HEAD?recursive=1" > "${project##*/}.json"
done
python3 - <<'PY'
from collections import Counter
import json
from pathlib import Path
for name in ('clean', 'exact'):
    data = json.load(open(name))
    print(name, data['meta']['total'])
    for row in data['data']:
        print(row['id'], row['attributes']['titles'][0]['title'])
print('S06 version', json.load(open('current'))['version'])
names = [x['filename'] for x in json.load(open('s06'))]
print(Counter(Path(f).suffix for f in names))
print(Counter(f.split('__')[1][:8] for f in names if f.endswith('.wav')))
print([f for f in names if f.startswith(('sw15_078', 'sw15_090', 'sw15_091'))])
for repo in ('coda-sequences-relations-and-prediction', 'sperm-whale-foraging-tactics'):
    data = json.load(open(repo+'.json'))
    assert not data['truncated']
    print(data['sha'], Counter(Path(f['path']).suffix for f in data['tree'] if f['type']=='blob'))
PY
```
