# T-1896 · What can be verified from the paired deployments?

We checked [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and public catalogues on 23 December 2026. We sought continuous audio
and pressure on both animals, with enough timing and attribution
evidence to link a caller to direct arrivals on a second tag over
multiple dives. These checks inform eligibility only.

## Two Atlantic dates new to our series

The [Delaware cruise report](../../SOURCES.md#s300c-which-tags-overlapped)
by Palka and Johnson (eds.), Tables 2 and 3 and §4.1, documents
96 kHz audio, 50 Hz sensors including depth, and a separate audit
of sounds. The report describes raw media at WHOI and an archival
copy at NEFSC. We checked the report against the source ledger digest.
Both dates used instruments 202 and 209. That reuse cannot establish
whether the same whales were involved.

| July 2003 | Ordered tags | Complete dives per deployment | Nominal overlap (s) | First to last listed mark overlap (s) |
| --- | --- | --- | ---: | ---: |
| 16 | 197a, 197b | 2, 2 | 2,916 | 1,932 |
| 25 | 206a, 206c | 4, 3 | 9,257 | 8,190 |

For nominal overlap take the lesser of the first duration minus
the start difference and the second duration. Use 2.1 and 2.4 hours
with 4,644 seconds between starts, then 3.8 and 2.6 hours with 4,423
seconds. Durations are rounded. For the last column intersect the
two ranges of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
timestamps under the same offsets, rounded here to seconds. Gaps
remain inside these ranges. Neither column guarantees concurrent
recording or places all reported dives inside the intersection.
The third instrument on 25 July, 206b, recorded zero hours.

## Other public leads and replication

The [Virginia deployment report](../../SOURCES.md#s300e-virginia-pair)
documents overlapping tags on 7 May 2025. In the searches below, the
identifier query returned zero records and the broader query two.
The [VACAPES record](https://doi.org/10.82144/a2e917eb) from Engelhaupt
and colleagues, HDR and the US Navy, describes survey observations.
NOAA NEFSC's [DE0306 record](https://doi.org/10.7289/V5833Q0F) is
shipboard water-column sonar. Neither supplies linked tag streams.
We also rechecked the [NEFSC file index](../../SOURCES.md#s300d-atlantic-archives-and-azores-tags).
All 92,465 rows have platform Mooring, spanning 789 start dates
from 2007-12-18 to 2010-05-24. The index cannot establish what
remains on the original media or elsewhere. Metadata searches can
miss files indexed under different names.

In an external directory with the verified clall.txt, run the following
with Python 3 and curl. The catalogue results may change.

```sh
first='"sw03_197a" OR "sw03_197b" OR "sw03_206a" OR "sw03_206c" OR "pm25_127a" OR "pm250507" OR "HDRVAPm156" OR "HDRVAPm155"'
second='("DE0306" OR "DEL-03-06" OR "DE-03-06" OR "DE 03 06" OR "Delaware II" OR "VACAPES") AND ("sperm whale" OR "sperm whales" OR "Physeter macrocephalus" OR "DTAG" OR "DTAGs" OR "DE0306") AND types.resourceTypeGeneral:Dataset'
set -e
for q in "$first" "$second"; do
  curl -fsSG https://api.datacite.org/dois --data-urlencode "query=$q" \
    --data-urlencode 'page[size]=200' -o results.json
  python3 -c 'import json
r=json.load(open("results.json"))
print(r["meta"]["total"], [x["id"] for x in r["data"]])'
done
curl -fsSL https://storage.googleapis.com/noaa-passive-bioacoustic/big_query_metadata/NCEI_NEFSC_PAD_metadata.csv -o index.csv
python3 - <<'PY'
import csv, datetime, hashlib
from pathlib import Path
assert hashlib.sha256(Path('index.csv').read_bytes()).hexdigest() == '2590357cf0f46212bce84255fd2e89e6aae1926172f770a1d4e4b9f08525afc3'
with open('index.csv') as f:
    rows = list(csv.DictReader(f))
days = {datetime.datetime.strptime(r['START_DATE'], '%d-%b-%y').date() for r in rows}
print({r['PLATFORM_NAME'] for r in rows}, len(rows), len(days), min(days), max(days))
times = {k: [] for k in ['197a','197b','206a','206c']}
with open('clall.txt') as f:
    for line in f:
        if '"sw03_' in line:
            _, t, tag, _ = line.split()
            if tag[-5:-1] in times:
                times[tag[-5:-1]].append(float(t))
for a,b,d in [('197a','197b',4644), ('206a','206c',4423)]:
    x,y = times[a],times[b]
    print(a,b,round(min(max(x),max(y)+d)-max(min(x),min(y)+d)))
PY
```
