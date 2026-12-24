# Which public recordings could supply new arrivals?

We looked for overlapping wear on different whales over multiple dives, continuous audio and pressure, measured clock alignment, and independent evidence of the emitter and of direct arrival at the second tag. We found no new qualifying pair in the sources below on 23 December 2026. Other terms or unpublished files could change that result.

## Two Dominica listings, one set of clips

A Hugging Face dataset search for DSWP returned three records. Two described the Dominica collection. We compared [Orr Paradise’s release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) with [the MoralityEQ listing](https://huggingface.co/datasets/MoralityEQ/DSWP/tree/67e6eca484cf7a56518506e293f75bc1aafdba08). **All 1,501 WAV paths matched on size and object identifier**, totalling 585,486,352 bytes per listing. We used the LFS object ID when available and the Git blob ID otherwise. This checks catalogue metadata without downloading or decoding audio. Count these as one set of [S07](../SOURCES.md#s07-wham-clips) clips. The additional listing supplies no extra dive or synchronized pressure series.

[Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) also reports short Woods Hole DTAG excerpts. We found no documentation there of multi-dive paired waveforms underlying those excerpts.

## Acoustic and tag metadata

A DataCite search prioritizing acoustics returned 41 records including versions. Eleven contained tag terms in the title or descriptions. They comprised [Azores metrics and vessel work](../SOURCES.md#s300r-receiver-search) (3), [Gulf sightings](../SOURCES.md#s300p-paired-recording-search) (2), [Dominica posture and coda products](../SOURCES.md#s06-depth-and-posture) (3), [one echo-bearing tag](../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces), [Norwegian state summaries](../SOURCES.md#s23-norway-sonar-states) and [Eclipse Sound monitoring](https://doi.org/10.5061/dryad.c2fqz619z). The last used two recording sites. None documents the required pair of continuous channels with identified arrivals. The metadata filter can miss studies described in other terms.

## Replay outside the checkout

The live search returned 38 records on replay, including nine tag matches. The missing records were two versions or listings of the same Dominica deposit and a Bleik Canyon recording outside the tag filter. This did not change the qualifying pair count. The two file inventories use pinned revisions. See [credits](../SOURCES.md#s-next-dives-catalogues).

```sh
set -e
curl -fsSG --retry 2 --max-time 90 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (hydrophone OR "raw audio" OR "acoustic recordings" OR "animal-borne" OR "acoustic recording" OR "DTAG") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=500' -o catalogue
curl -fsSG https://huggingface.co/api/datasets --data-urlencode 'search=DSWP' --data-urlencode 'limit=100' -o DSWP.json
python3 - <<'PY'
import json,re
d=json.load(open('catalogue'))
print(d['meta']['total'],len(d['data']))
for r in d['data']:
 a=r['attributes']
 s=a['titles'][0]['title']+' '+' '.join(x['description'] for x in a['descriptions'])
 if re.search(r'dtag|d-tag|\btag(s|ging|ged)?\b|animal.borne|biologg|bio-logg',s,re.I):
  print(r['id'],a['titles'][0]['title'][:78])
print([r['id'] for r in json.load(open('DSWP.json'))])
import json, urllib.request as web
def inventory(team,rev):
    url=f'https://huggingface.co/api/datasets/{team}/DSWP/tree/{rev}?limit=1000'
    clips={}
    while url:
        with web.urlopen(url,timeout=40) as f:
            data=json.load(f)
            link=f.headers.get("Link","")
        for r in data:
            if r["path"].endswith(".wav"):
                clips[r['path']]=(r['size'],r.get('lfs',{}).get('oid') or r['oid'])
        url=link.split('>')[0].strip('<') if 'rel="next"' in link else None
    return clips
a=inventory('orrp','a2e5d6dd02fc60343e1288c33314e14e8b7aa5be')
b=inventory('MoralityEQ','67e6eca484cf7a56518506e293f75bc1aafdba08')
print(len(a),len(b),sum(a[k]==b.get(k) for k in a),sum(v[0] for v in b.values()))
PY
```
