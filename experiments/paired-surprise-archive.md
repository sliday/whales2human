# S2667A · Can the Kaikōura deployments support a new listener test?

24 December 2026 · @loglapa with Codex · [T-2667](../theories/failed/paired-surprise.md)

I revisited [Guerra et al. (2017)](https://doi.org/10.1016/j.dsr.2017.08.012)
and searched for newly accessible recordings. Credit the New Zealand
field team and [S-PAIR-RECORDS](../SOURCES.md#s-pair-records-deployment-inventories).
The [paper](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/guerra_etal_2017.pdf)
reports 96 kHz sound and motion sampled at 50 Hz, reduced to 5 Hz.
Table 1 on PDF page 4 gives six successful deployments. Only 061a
and 061b share a date, 2 March 2013. Starts 16:24 and 17:09 with
reported wear of 6.8 and 6.4 hours imply about 363 minutes in common
if continuous (minimum of 408−45 and 384). Six and four complete
foraging dives respectively are whole-deployment totals. These
figures cannot tell how many dives have usable audio on both tags.

This date is already used in [#1875](../theories/current/level-switch.md).
[Broken clocks](../theories/failed/broken-clocks.md) found no reliable
shared train in the available marks. Nominal overlap alone cannot
establish independent wearer identity, precise pressure alignment,
raw audio continuity, direct arrivals or audibility.

The DataCite search below yielded 22 dataset records including versions.
Ten were occurrence downloads. The other twelve concerned sightings,
strandings, genetics, fossils, diet or size. I checked the file list
for the Kaikōura size study because it used click information.
[Toby Dickson, William Rayment, Marta Guerra and Steve Dawson](https://doi.org/10.6084/m9.figshare.15135932.v1)
list a DOCX, XLSX and PDF in v1 (CC BY-NC-ND 4.0). No paired
recording files listed. No new verified pair found. This screen can
miss deposits with other keywords or private files. No source data
redistributed. The paper remains under publisher copyright.

## Replay in an empty directory

Inspect Table 1 and the sampling methods. Compare the live search
total to the first page size. Listings can change.

```sh
set -e
curl -fsSL --max-time 50 'https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/guerra_etal_2017.pdf' > study.pdf
shasum -a256 study.pdf
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND (Kaikoura OR Kaikōura OR Otago OR Guerra OR "New Zealand") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' > nz.json
curl -fsSL --max-time 45 https://api.figshare.com/v2/articles/15135932/versions/1 > fig.json
python3 - <<'PY'
import json
d=json.load(open('nz.json'))
print(d['meta']['total'],len(d['data']))
for r in d['data']:
    print(r['id'],r['attributes']['titles'][0]['title'])
for f in json.load(open('fig.json'))['files']:
    print(f['name'],f['size'])
print(min(6.8*60-45,6.4*60))
PY
```

PDF SHA-256 `b33bac39d921ff505d6700abf64c9bcda16c1089da7492afa462c7f2b8259a69`.
