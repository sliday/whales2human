# S2661A · Do the Norwegian tag deposits contain continuous paired sound?

24 December 2026 · @loglapa with Codex · [T-2661](../theories/failed/paired-anchor.md)

I checked for additional releases linked to the Norwegian team or
the 2005 trio by name or tag stem. The DataCite dataset search below
returned two DOIs, both previously used. The original question requires
continuous audio aligned to depth on both tags, attribution to a wearer
and direct arrivals on the other tag across multiple dives. Neither
record supplied that evidence.

- [Dryad](https://doi.org/10.5061/dryad.241m4) version 25758, file
  91598 and the [Zenodo copy](https://zenodo.org/records/5014421)
  each list one file, spermwhale_sonar_state_series.csv, 1,890,232 bytes
  with the same published MD5 a1373c1f66e75b8287e298f1e1e8eb6a.
  Treat these as one release. The file description gives one-minute
  depth and activity records. A buzz indicator cannot resolve individual
  arrivals. Credit Saana Isojunno et al. and the field teams,
  [S23](../SOURCES.md#s23-norway-sonar-states), CC0.
- [St Andrews](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b)
  lists exposure and behavior summaries in DataCite. The portal page
  returned HTTP 403. The direct README was accessible and matched
  [S148M](../SOURCES.md#s148m-norwegian-minute-records). It describes
  two tables, exposure sessions and minute summaries including initial
  and mean depth. This checks the documentation only. Credit Saana
  Isojunno and the 2005 and 3S field teams, CC BY 4.0.

No independent deployment added. Unindexed files, private archives and
deposits under other identifiers remain possible. No sensor data scored
from these sources.

## Replay in an empty directory

Check the total before relying on the first page of live results.

```sh
set -e
curl -fsSL 'https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.241m4' > dryad
ver=$(python3 -c "import json;print(json.load(open('dryad'))['_links']['stash:version']['href'])")
curl -fsSL "https://datadryad.org$ver/files" > files
curl -fsSL 'https://zenodo.org/api/records/5014421' > zen
curl -fsSLG --max-time 60 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "Physeter") AND (Isojunno OR "sw05_199") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' > catalog.json
curl -fsSL --max-time 40 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt > notes
python3 - <<'PY'
import json, hashlib
d=json.load(open('catalog.json'))
print(d['meta']['total'])
for r in d['data']:
    print(r['id'],r['attributes']['titles'][0]['title'])
f=json.load(open('files'))
print(f['total'], f['_links']['self'])
for r in f['_embedded']['stash:files']:
    print(r['path'],r['size'],r['digest'],r['description'])
for r in json.load(open('zen'))['files']:
    print(r['key'],r['size'],r['checksum'])
print(hashlib.sha256(open('notes','rb').read()).hexdigest())
PY
grep -E '^etab|^mtab|^depth' notes
```

Expected README SHA-256
`8606fbf638d88f5d49b99e3ed9c5ddeda60530c1aabe3a26ef2734bbcf49b1bd`.
