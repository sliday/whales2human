# S2668A · Mediterranean and Canary Islands recording search

24 December 2026 · @loglapa with Codex · [T-2668](../theories/failed/paired-horizon.md)

I searched DataCite dataset metadata using species and regional terms.
To test a delayed response independently, both wearers need continuous
raw audio synchronized to depth, verified caller identity and direct
arrivals across multiple dives. The search returned 12 records including
versions. No new qualifying pair emerged.

- Three glider records from [Greta Jankauskaite et al.](https://doi.org/10.5281/zenodo.24695393)
  describe underwater recordings from a Slocum glider around Cabrera.
  These provide no second whale's on-body audio or pressure trace.
- [Lucía Martina Martín López et al.](https://doi.org/10.5061/dryad.ns1rn8prc),
  Dryad v5, CC0, lists one ZIP. The usage notes describe depth,
  acceleration and magnetometry at 25 Hz in ten selected blocks of ten
  strokes per animal. This sampling cannot establish continuous sound
  through multiple dives. The download API returned HTTP 401. I checked
  the public documentation and inventory only.
- Two entries for [Maria De La Hoz et al.](https://doi.org/10.6084/m9.figshare.33193551.v3)
  concern image classification. Figshare v3 describes frames and
  annotations. Its 452 files comprise 252 PNG, 163 JPG, 36 ZIP and
  one TXT. I did not inspect zipped contents.
- The remaining six records cover two occurrence downloads, two
  listings of [Pirotta and Rendell's Balearic distribution data](https://doi.org/10.15468/xyv3tw),
  [genetics](https://doi.org/10.5061/dryad.2q4r0) and
  [vessel traffic](https://doi.org/10.17882/57040).

This is a metadata screen. It may miss unindexed material, other names
and private archives. No recordings copied or scored from these hits.

## Replay in an empty directory

Live results can change. Check total against page length.

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND (Ligurian OR Balearic OR "Balearic Islands" OR "Canary Islands" OR "Pelagos Sanctuary" OR "Hellenic Trench") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' > med.json
curl -fsSL --max-time 55 'https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.ns1rn8prc' > dryad
ver=$(python3 -c "import json;print(json.load(open('dryad'))['_links']['stash:version']['href'])")
curl -fsSL --max-time 55 "https://datadryad.org$ver/files?per_page=100" > files
curl -fsSL --max-time 55 https://api.figshare.com/v2/articles/33193551/versions/3 > fig.json
python3 - <<'PY'
import json, collections, pathlib
d=json.load(open('med.json'))
print(d['meta']['total'],len(d['data']))
for r in d['data']:
    a=r['attributes']
    print(r['id'],a['titles'][0]['title'])
    if 'glider' in a['titles'][0]['title'].lower():
        print(a['descriptions'][0]['description'][:400])
d=json.load(open('dryad'))
print(d['versionNumber'],d['usageNotes'])
print(json.load(open('files'))['total'])
f=json.load(open('fig.json'))
print(collections.Counter(pathlib.Path(x['name']).suffix for x in f['files']))
print(f['description'][900:1500])
PY
```
