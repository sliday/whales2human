# S2658A · Following the Gulf deployments into the public catalog

24 December 2026 · @loglapa with Codex · [T-2658](../theories/failed/paired-minimum.md)

The [SWSS Year 1 report, Table 3.2.2](https://espis.boem.gov/final%20reports/3041.pdf#page=44)
lists 19 placements. I screened for dates with at least two tags
recording two or more complete deep dives each. Only two dates
survive. Credit the SWSS field team and Peter Tyack, Mark Johnson
and Patrick Miller at WHOI. Public report, cite only.

| 2002 | Tag codes and complete deep dives | Check against [S300C](../SOURCES.md#s300c-which-tags-overlapped) |
| --- | --- | --- |
| Aug 26 | 238a 3, 238b 3 | Ward starts 09:22 and 16:23. Even projecting 4.44 hours of continuous wear from the first start leaves about 155 minutes between them. |
| Sep 11 | 254a 11, 254b 10, 254c 10 | Miller's b/c intervals intersect for 738 minutes. Already [S174G](../SOURCES.md#s174g-gulf-trio). Count once. |

The [report discussion](https://espis.boem.gov/final%20reports/3041.pdf#page=114)
describes simultaneous tagging. To check for a new release I searched
DataCite by project name, acronym and September tag stem. The first
two project queries returned the same 25 DOIs, the stem zero.
Eleven were GBIF occurrence downloads. The remaining 14 were seven
titles each under two prefixes, credited to Deborah Epperson and
BOEM. These cover sightings, tracking, [photo identification](https://doi.org/10.82144/1ff88c37)
and [Argos telemetry](https://doi.org/10.82144/e7ae4779). No record
identified continuous D-tag sound and aligned depth with caller and
direct arrival evidence. These catalog hits do not exclude differently
indexed or privately held material. No recordings or individual
locations used.

## Replay

Use a fresh directory with curl and Python. Inspect Table 3.2.2 on
PDF page 44, printed page 33. Group by printed date and count distinct
deployments with at least two complete dives. Check catalog totals
against the first page size before interpreting live results.

```sh
set -e
curl -fsSL --max-time 65 https://espis.boem.gov/final%20reports/3041.pdf -o swss.pdf
shasum -a 256 swss.pdf
for term in 'SWSS' 'sw02_254' 'sperm whale seismic study'; do
 curl -fsSLG --max-time 30 https://api.datacite.org/dois --data-urlencode "query=\"$term\" AND (whale OR Physeter)" --data-urlencode 'page[size]=100' > "${term%% *}.json"
done
python3 - <<'PY'
import json,collections
for f in ['SWSS','sw02_254','sperm']:
 d=json.load(open(f+'.json'))
 items=d['data']
 print(f,d['meta']['total'],collections.Counter(r['id'].split('/')[0] for r in items),sum(r['id'].startswith('10.15468/dl.') for r in items))
 for r in items:
    a=r['attributes']
    if not r['id'].startswith('10.15468/dl.'):
        print(r['id'],a['titles'][0]['title'],a['creators'][0]['name'])
print(len({r['id'] for f in ['SWSS','sw02_254','sperm']
           for r in json.load(open(f+'.json'))['data']}))
PY
```

Report SHA-256 `d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3`.
