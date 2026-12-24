# S2088A · Is the recording actually on two animals?

On 23 December 2026 I checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062),
extended [#2027](https://github.com/DenisSergeevitch/whales2human/pull/2027)
to include hydrophones and alternative species names and refreshed Dryad.
I looked for continuous raw audio from simultaneous tags on different sperm
whales, synchronized depth, independent caller assignments and identifiable
direct arrivals on the other tag across multiple dives. No new pair verified.

The broad DataCite query returned 34 records. It includes all 11 from
the narrower singular-name tag search below. Dryad returned 32 records.
These counts overlap and include versions, component files and other
species. Screening titles and descriptions led to these checks.

| Lead | Why it does not establish a new pair |
| --- | --- |
| Whalesafari, [Bleik Canyon v4](https://doi.org/10.17632/98j23jpzfn.4) | Two channels on the same vessel, recorded by hull hydrophones. |
| Garrison, [Gulf of Mexico survey](https://doi.org/10.15468/3u6f5p) and [second listing](https://doi.org/10.82144/a75a0355) | Tagging in the survey methods, visual sightings in this deposit. |
| Tønnesen et al., [long-range echoes](https://doi.org/10.5061/dryad.tqjq2bvwg) | Dryad 72320 lists 13 MATLAB scripts and four MAT files with one tag stem, sw17_196a. |
| Bhattacharya et al., [rendezvous](https://doi.org/10.5061/dryad.05qfttfc9) | Dryad 325730 lists a code ZIP and README. No verified tag pair in the listing. |
| Martín López et al., [body acceleration](https://doi.org/10.5061/dryad.ns1rn8prc) | Six sperm whales in the methods, one ZIP in Dryad 144413. Simultaneous raw audio and direct paths unresolved. |
| Isojunno et al., [foraging](https://doi.org/10.5061/dryad.241m4) and [pulsed sonar](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b) | Dryad 25758 lists a single state CSV. The second metadata record describes tables and plots. Its institutional page returned HTTP 403 here. |
| Silva et al., [foraging](https://doi.org/10.1594/PANGAEA.968456) and Pérez-Jorge et al., [dive metrics](https://doi.org/10.1594/PANGAEA.964726) | Hourly buzz rates and segment summaries, respectively. |
| Jacobs et al., [active space v2](https://doi.org/10.17632/msvscjgtfp.2) | Existing S06 movement files. Same encounters as earlier work. |

Metadata only. No archive contents inferred from ZIP names. Descriptions
can omit sensors and the search misses other vocabulary and private holdings.
See each deposit for full authors and terms. No recordings redistributed.

## Replay outside the checkout

Run in an empty directory. Live catalogues may change. The four Dryad
version IDs fix the selected file lists.

```sh
set -e
curl -fsSLG 'https://api.datacite.org/dois' --data-urlencode 'query=(titles.title:"sperm whale" OR titles.title:"Physeter macrocephalus") AND (descriptions.description:tag* OR descriptions.description:DTAG* OR descriptions.description:acceleromet*)' --data-urlencode 'resource-type-id=dataset' --data-urlencode 'page[size]=500' > records.json
curl -fsSLG 'https://api.datacite.org/dois' --data-urlencode 'query=(titles.title:"sperm whales" OR titles.title:"sperm whale" OR titles.title:"Physeter macrocephalus") AND (descriptions.description:tag* OR descriptions.description:DTAG* OR descriptions.description:acceleromet* OR descriptions.description:hydrophone* OR descriptions.description:bio-log* OR descriptions.description:multisensor*)' --data-urlencode 'resource-type-id=dataset' --data-urlencode 'page[size]=500' > broad.json
curl -fsSL 'https://datadryad.org/api/v2/search?q=%22sperm%20whale%22&per_page=100' > dry
for version in 325730 72320 25758 144413; do
  curl -fsSL "https://datadryad.org/api/v2/versions/$version/files?per_page=100" > "$version.json"
done
python3 - <<'PY'
import json
def read(name):
    with open(name) as f:
        return json.load(f)
def records(name):
    page = read(name)
    print(name, page['meta']['total'], len(page['data']))
    return {x['id']: x['attributes'] for x in page['data']}
narrow, broad = records('records.json'), records('broad.json')
print('narrow only', sorted(narrow.keys() - broad.keys()))
for doi, a in sorted(broad.items()):
    print(doi, a['titles'][0]['title'], a['descriptions'])
dry = read('dry')
print('Dryad', dry['total'])
for x in dry['_embedded']['stash:datasets']:
    print(x['identifier'], x['title'], x['_links']['stash:version']['href'])
for v in (325730, 72320, 25758, 144413):
    page = read(str(v)+'.json')
    print(v, page['total'], [f['path'] for f in page['_embedded']['stash:files']])
PY
```
