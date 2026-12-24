# S2645A · Do the three Adriatic recording periods contain tag pairs?

24 December 2026 · @loglapa with Codex · [T-2645](../theories/failed/paired-bend.md)

Following [#2610](https://github.com/DenisSergeevitch/whales2human/pull/2610),
I checked DataverseNO directly for simultaneous sperm whale deployments.
A usable release must let us follow two identified animals through multiple
dives, align continuous raw audio to each depth series, verify which wearer
produced each call and distinguish a direct arrival on the second tag from
echoes or competing clicks. No deposit in this search passed.

The three searches returned 2, 3 and 2 datasets respectively, five unique
DOIs. The only acoustic record was Alexandra Nathalie Constaratas, Draško
Holcer, Özlem Özgöbek and Ana Širović's [southern Adriatic data](https://doi.org/10.18710/38HOYX)
(v1.0, CC0). The release README describes one HARP site off Dubrovnik over
three periods. Each period has a ZIP of detection times, annotated times
in an annot MAT and detection products in a TPWS MAT. MSN waveform rows
are windows around individual detections. Even perfectly aligned clicks
in these products would give us no second animal's depth or local arrival.
The tenth file is the README. I checked the inventory and documentation,
without downloading the signal files.

The remaining records concern contaminants ([Andvik et al.](https://doi.org/10.18710/PSYBHO),
[second deposit](https://doi.org/10.18710/EHNPOW)) and microscopy
([Opstad et al.](https://doi.org/10.18710/PDCLAS),
[second deposit](https://doi.org/10.18710/11LLTW)). This screen can miss
unindexed deployments, other names and recordings held privately.

## Replay in an empty scratch directory

Live results can change. Check total_count before interpreting a first page.

```sh
set -e
for query in 'sperm whale' 'Physeter macrocephalus' 'DTAG'; do
  curl -fsSLG --max-time 45 'https://dataverse.no/api/search' --data-urlencode "q=\"$query\"" --data-urlencode 'type=dataset' --data-urlencode 'per_page=100' > "${query%% *}.json"
done
curl -fsSLG --max-time 60 'https://dataverse.no/api/datasets/:persistentId/' --data-urlencode 'persistentId=doi:10.18710/38HOYX' > adriatic.json
curl -fsSL https://dataverse.no/api/access/datafile/234037 > adriatic.txt
python3 - <<'PY'
import json
for term in ('sperm', 'Physeter', 'DTAG'):
    d = json.load(open(term+'.json'))['data']
    print(term, d['total_count'])
    for item in d['items']:
        print(item['global_id'], item['name'])
v = json.load(open('adriatic.json'))['data']['latestVersion']
print(v['versionNumber'], v['versionMinorNumber'], v['license']['name'])
for f in v['files']:
    print(f['label'], f['dataFile']['id'])
PY
grep -iE 'HARP|MSN|short description' adriatic.txt
```
