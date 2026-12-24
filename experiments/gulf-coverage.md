# T-1951 · Could a clock correction rescue this pair?

**At most ten matches, even with arbitrary whole-second starts.**
This is a post hoc limit on the [frozen test](gulf-layer-plan.md)
for this release of [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
The test needs 30. The calculation uses no future movement or outcome
to select a clock.

## Count the available histories

Keep only the three required consecutive 30-second history bins on each
tag. Ignore the wear limits, airgun exclusion, distance, pace, run,
matching and follow-up checks. This can only add candidate times.
Slide each tag independently through all 30 whole-second placements
of the grid. There are 1,582 eligible endpoints on a and 1,570 on b
across placements. These alternatives overlap.

Within each pair of placements, count pairs of endpoints by their
elapsed time difference. A fixed relative clock offset can use only
one difference. The largest count across all placements and differences
is ten. Each match consumes two distinct times in one direction, so at
most five matches per direction can survive. This covers any fixed
whole-second origins on the frozen grid. Fractional shifts, drift and
different observation rules are outside this bound. A second calculation
using binary searches at each elapsed second reproduced the counts.

Run from the root with the same external input as the forecast.

```sh
python3 -I experiments/gulf_capacity.py "$DATA/clall.txt"
```

## Are there independently usable pressure files?

On 23 December 2026 we checked [the request tracker](https://github.com/DenisSergeevitch/whales2human/issues/1062),
the [Woods Hole profile leads](../SOURCES.md#two-profiles-on-a-date)
and public metadata for the two 14 June 2003 deployments. The
[animal a](https://hdl.handle.net/1912/2310) and
[animal b](https://hdl.handle.net/1912/2306) archive handles required
human verification. We inspected the public OpenAlex records instead.
Both describe a single depth channel at 1 Hz. Each also lists a file
location whose name conflicts with the title date.

| OpenAlex record | Expected from title | Filename in location metadata |
| --- | --- | --- |
| [W2601445244](https://openalex.org/W2601445244) | sw03_165a | sw02_248adepth.txt |
| [W2096525913](https://openalex.org/W2096525913) | sw03_165b | sw02_238bdepth.txt |

These are metadata conflicts. We did not inspect the files and cannot
tell whether the catalogue grouped distinct records or a filename is
misleading. Neither link can certify the time origin. No profile was
joined to the click lists. A broad DataCite search returned a server
error. The narrower identifier search below returned zero records.
No public pair checked here supplied calibrated continuous raw audio
and pressure with both source and arrival verified across dives. The
search cannot exclude holdings under other identifiers.

Repeat in an external directory. The APIs can change. The first query
returned 30 records. Filter by title date and inspect every location.

```sh
set -e
curl -fsSG https://api.openalex.org/works \
  --data-urlencode 'filter=type:dataset,title.search:Physeter macrocephalus Depth Profile' \
  --data-urlencode 'per_page=100' \
  --data-urlencode 'select=id,title,locations,abstract_inverted_index' -o all.json
curl -fsSG https://api.datacite.org/dois \
  --data-urlencode 'query="sw03_165a" OR "sw03_165b"' \
  --data-urlencode 'page[size]=50' -o exact.json
python3 - <<'PY'
import json
records = json.load(open('all.json'))
print(records['meta']['count'], json.load(open('exact.json'))['meta']['total'])
for r in records['results']:
    if '6/14/2003' in r['title']:
        print(r['id'], r['title'])
        for location in r['locations']:
            print(location['landing_page_url'])
PY
```
