# Can any new pair supply verified arrivals?

On 23 December 2026 we checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062) and searched beyond the title-only DataCite screen in [#1975](https://github.com/DenisSergeevitch/whales2human/pull/1975). We sought continuous audio and pressure for two different attached whales over multiple overlapping dives. A usable arrival also needs bounded relative time, a caller assignment independent of the tested response and a direct match on the other tag after checking other callers and echoes.

* OpenAlex reproduced the [Johnson profile inventory](../SOURCES.md#two-profiles-on-a-date). Of 52 results, 51 were depth profiles and 30 had sperm whale titles. Seven of 23 site-dates had two profiles. These 1 Hz records cannot establish an arrival. The remaining result was the vessel study below.
* DataCite returned 16 records including components and versions. The [Azores metrics and vessel study](../SOURCES.md#s300r-receiver-search), [Norway states](../SOURCES.md#s23-norway-sonar-states), [acceleration data](../SOURCES.md#s300a-buzz-arrival-audit), [single echo record](../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces) and [Gulf sightings](../SOURCES.md#s300p-paired-recording-search) did not identify a usable pair. Exact searches for the 241 and 248 deployment codes returned zero records.
* We checked the articles under the two Figshare collections because tag studies may describe raw data in the abstract. All three listed files were Word documents. The NOAA hit was a cruise report. No audio from these sources entered the test.

This is a catalogue screen. Search terms, incomplete indexing and restricted archives can hide recordings. No inference about the existence of unpublished data follows.

## Recheck in a scratch directory

Counts can change. Check page totals before using the lists.

```sh
set -e
curl -fsSG --max-time 60 https://api.datacite.org/dois \
  --data-urlencode 'query=("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (DTAG OR "D-tag" OR DTAGs OR "animal-borne" OR "bio-logger" OR "acoustic tag" OR "sound and movement" OR "multi-sensor tag" OR "suction cup tags" OR "acoustic tags")' \
  --data-urlencode 'page[size]=500' -o tags
curl -fsSG --max-time 60 https://api.openalex.org/works \
  --data-urlencode 'filter=type:dataset' \
  --data-urlencode 'search=("sperm whale" OR "Physeter macrocephalus") AND (DTAG OR "acoustic tag" OR "acoustic tags" OR "bio-logger")' \
  --data-urlencode 'per_page=100' --data-urlencode 'select=id,title,doi' -o oa
curl -fsSG --max-time 40 https://api.datacite.org/dois --data-urlencode 'query="sw19_241a" OR "sw19_241b" OR "sw19_248a" OR "sw19_248b" OR "sw19_241" OR "sw19_248"' -o exact
for n in 6687990 5069688; do
  curl -fsSL --max-time 25 "https://api.figshare.com/v2/collections/$n/articles" -o "$n"
done
for i in 23435097 12686919 12686916; do
  curl -fsSL --max-time 25 "https://api.figshare.com/v2/articles/$i" -o "$i"
done
python3 - <<'PY'
import json, collections
o=json.load(open('oa'))['results']
print(len(o))
profiles=[x['title'] for x in o if 'Depth Profile' in x['title']]
s=[t for t in profiles if t.startswith('Physeter macrocephalus')]
dates=collections.Counter(t.split(' Animal')[0] for t in s)
print(len(profiles),len(s),len(dates),[(t,k) for t,k in dates.items() if k>1])
for r in json.load(open('tags'))['data']:
 print(r['id'])
print('exact', json.load(open('exact'))['meta']['total'])
for n in ('6687990', '5069688'):
    for item in json.load(open(n)):
        print(item['id'], [f['name'] for f in json.load(open(str(item['id'])))['files']])
PY
```
