# S2670A · Do the Azores dive records overlap?

24 December 2026 · @loglapa with Codex · [T-2670](../theories/failed/paired-context.md)

**None of the 66 event pairs overlap in the published timestamps.**
The closest gap between a last and next first timestamp is 22 hours
29 minutes, far beyond the longest 300-second segment. The check
retains dates across midnight. It only bounds coverage of the released
summaries. Full instrument deployments could extend beyond them.

Credit Sergi Pérez-Jorge, Cláudia Oliveira, Rui Prieto, Irma Cascão,
Patrick J. O. Miller and Mónica A. Silva (2024), [Dive metrics of sperm
whales collected between 2017 and 2019 off the Azores, Portugal](https://doi.org/10.1594/PANGAEA.964726),
PANGAEA, CC BY 4.0. From 17,089 rows I grouped by Event, taking
first and last Date/Time. Each of the 12 events has multiple dive
numbers (2–29). Repeated summaries at different segment lengths
cannot count as new dives. The released depth and buzz summaries
cannot establish which animal produced a click or whether it reached
the other tag. No coordinates used or redistributed.

## Other leads

A DataCite search returned 106 distinct DOIs including versions.
Of these, 93 were occurrence downloads. Among the remaining 13,
the relevant movement leads besides the table above were
[Mariana P. Silva et al.](https://doi.org/10.1594/PANGAEA.968456)
with hourly prey capture estimates, [Cláudia Oliveira et al.](https://doi.org/10.6084/m9.figshare.21355338.v2)
with a single 10,865-byte CSV in v2 despite 24 original DTAGs,
and [Martín López et al.](https://doi.org/10.5061/dryad.ns1rn8prc)
with selected stroke blocks. The remaining records concern genetics,
isotopes, strandings and [soundscapes](https://doi.org/10.5061/dryad.3bk3j9kn8).
Versions and overlapping studies do not establish additional encounters.

Separately I checked the file inventory of [Redaelli et al.](https://doi.org/10.5281/zenodo.17952229),
[Madeira S2432M](../SOURCES.md#s2432m-madeira-recordings), CC BY 4.0.
The two ZIPs and workbook belong to survey recordings with visual
identification. No paired animal depth series identified. I did not
inspect ZIP contents. No new release in this screen met the continuous
audio, synchronized depth, identity and arrival requirements across
multiple dives. Unindexed or private material remains possible.

## Replay in an empty directory

Check totals against both live pages and extend pagination if necessary.

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND (Azores OR Madeira OR Portugal OR Macaronesia) AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' > pt.json
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND (Azores OR Madeira OR Portugal OR Macaronesia) AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' --data-urlencode "page[number]=2" > pt2.json
curl -fsSL --max-time 55 'https://doi.pangaea.de/10.1594/PANGAEA.964726?format=textfile' > metrics
curl -fsSL --max-time 55 'https://zenodo.org/api/records/17952229' > madeira
curl -fsSL --max-time 50 'https://api.figshare.com/v2/articles/21355338/versions/2' > fig.json
shasum -a 256 metrics
python3 - <<'PY'
import json
records={}
for page in ('pt.json','pt2.json'):
    d=json.load(open(page))
    print(d['meta']['total'])
    for r in d['data']:
        records[r['id']]=r['attributes']['titles'][0]['title']
print(len(records),list(records.values()).count('Occurrence Download'))
for doi,title in records.items():
    if title!='Occurrence Download':
        print(doi,title)
for f in json.load(open('fig.json'))['files']:
    print(f['name'],f['size'])
for f in json.load(open('madeira'))['files']:
    print(f['key'],f['size'])
import csv,collections,datetime,itertools
f=open("metrics")
for line in f:
    if line.strip()=="*/":break
groups=collections.defaultdict(list)
for r in csv.DictReader(f,delimiter="\t"):
    groups[r["Event"]].append((datetime.datetime.fromisoformat(r["Date/Time"]),r["Dive no"],float(r["DDU [s]"])))
print(len(groups),sum(map(len,groups.values())))
for k,v in groups.items():
    print(k,min(v)[0],max(v)[0],len(set(i for _,i,_ in v)),len(set(t for t,_,_ in v)))
for (k,x),(j,y) in itertools.combinations(groups.items(),2):
    if max(min(x)[0],min(y)[0])<=min(max(x)[0],max(y)[0]):print("shared span",k,j)
spans=sorted((min(x[0] for x in v),max(x[0] for x in v),len(set(x[1] for x in v))) for v in groups.values())
print('dive IDs per event', [x[2] for x in spans])
print('minimum gap',min(y[0]-x[1] for x,y in zip(spans,spans[1:])))
print('durations',sorted(set(x[2] for v in groups.values() for x in v))[-6:])
PY
```

Metrics SHA-256 `48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54`.
Expect no shared span lines.
