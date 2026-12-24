# S2665A · Search for Japanese tag releases

24 December 2026 · @loglapa with Codex · [T-2665](../theories/failed/paired-delay.md)

I searched DataCite dataset metadata for sperm whale terms combined
with Japanese place names or researchers' surnames. These are search
terms, so a hit need not be a deployment in Japan. A qualifying release
would let us check continuous sound on both animals against synchronized
depth, verify the wearer producing each call and identify direct arrivals
on the second tag across multiple dives.

There were 23 records. Eighteen were GBIF occurrence downloads. Two
concerned biochemistry or gene copy numbers. Three were IWC-POWER
surveys archived by NOAA NCEI. The metadata describes PDF reports for
all three.

- Shinichi Suzuki, [2016 visual observations](https://doi.org/10.25921/6fw9-1p47)
  and [2017 visual and sonobuoy observations](https://doi.org/10.25921/3s2e-8t55).
  The latter was the acoustic lead. The short NOAA accession link
  returned HTTP 503. The [NOAA catalog entry](https://www.ncei.noaa.gov/archive/archive-management-system/OAS/bin/prd/jquery/accession/details/220472)
  and DataCite description identify a ship survey in the Bering Sea.
  Sonobuoy observations offer no verified second wearer or on-animal
  depth trace in this record.
- Hiroto Murase, [2023 visual survey](https://doi.org/10.25921/mtpt-aa04).

No qualifying new pair identified. This metadata screen cannot exclude
other spellings, repositories, supplementary files or private recordings.
No raw data downloaded from these hits.

## Replay in an empty directory

Live results can change. Check total before relying on the first page.

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND (Ogasawara OR Kumano OR Nemuro OR Bonin OR Amano OR Aoki OR "Japan") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' > japan.json
python3 - <<'PY'
import json
d = json.load(open('japan.json'))
print(d['meta']['total'], len(d['data']))
for r in d['data']:
    a = r['attributes']
    print(r['id'], a['titles'][0]['title'])
    if r['id'].startswith('10.25921/'):
        print(a['creators'][0]['name'], a['descriptions'][0]['description'])
PY
```
