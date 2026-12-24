# S2123A · Do tracking records give a second clock?

On 23 December 2026 we checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062),
DataONE and the Delaware deployment report. Require simultaneous tags
on different sperm whales, continuous raw sound on both, synchronized
depth and independent verification of caller and direct arrivals on
the receiving tag through multiple dives. No new pair verified.

## Gulf of Mexico

The DataONE search returned 152 metadata records with 90 distinct
title strings. Repeated titles need not mean duplicate recordings.
A separate Sperm Whale Seismic Study title search returned eight
records including three particularly relevant tracking leads.

* The [2004–05 MPS](https://www.gbif.org/dataset/79193302-bfe6-410d-91ab-94734bf5f7f8)
  and [2002–04 S-Tag](https://www.gbif.org/dataset/aa0272db-f7cc-401f-8573-25cc4fc8ac65)
  tracking descriptions on GBIF specify visual observations.
  Repeated sightings may follow one animal.
* [Argos telemetry](https://doi.org/10.82144/e7ae4779) names a tracking
  system. Its indexed description did not establish paired sound.
  The original Duke dataset paths 912, 904 and 810 returned HTTP 404
  here. We make no claim about unlisted contents.

Credit Deborah Epperson and the Bureau of Ocean Energy Management,
Texas A&M and Texas A&M Galveston, Oregon State, Scripps, Colorado,
Durham, St Andrews, South Florida and Woods Hole Oceanographic Institution.
See the linked records for terms. Other hits included the Azores dive
metrics, hourly buzz rates and single-tag echo data already reviewed in
[#2088](https://github.com/DenisSergeevitch/whales2human/pull/2088).
Metadata can miss attachments or archives with other vocabulary.

## North Atlantic

Table 2 of Palka and Johnson (eds.), [MMS 2007-033](https://www.govinfo.gov/content/pkg/GOVPUB-I-a6b92aba1d3237ca937264ce7c4cc6b5/pdf/GOVPUB-I-a6b92aba1d3237ca937264ce7c4cc6b5.pdf),
lists four July 2003 dates with two successfully recording tags.
For each date project each reported duration from its start time.
Intersect the two intervals on that table clock, assuming no gaps.

| July | Tags | Approximate overlap | Full deep dives on each whole record |
| --- | --- | ---: | ---: |
| 16 | 197a/b | 48 min 36 s | 2, 2 |
| 20 | 201a/b | 8 min 57 s | 0, 2 |
| 21 | 202a/b | 15 min 16 s | 1, 0 |
| 25 | 206a/c | 154 min 17 s | 4, 3 |

Durations rounded to tenths of hours do not support second-level
precision. The arithmetic is shown to aid checking. July 21
has no tag with multiple full dives. July 20 has two on 201b
and none on 201a. The only two pairs with at least two dives
on both records already appear in [S300C](../SOURCES.md#s300c-which-tags-overlapped)
and [#1896](../theories/failed/delaware-braking.md). Counts need not
fall inside the overlap. The report describes archived audio, which
does not by itself establish publicly accessible aligned raw files.

## Replay outside the checkout

Live catalogues may change. Read the tracking descriptions linked above
and compare Table 2 to the start times and record hours below. No raw
audio or movement data copied.

```sh
set -e
curl -fsSLG --max-time 60 'https://cn.dataone.org/cn/v2/query/solr/' --data-urlencode 'q=formatType:METADATA AND (title:"sperm whale" OR title:"sperm whales" OR title:"Physeter macrocephalus" OR (text:"sperm whale" AND (text:DTAG OR text:biologging)))' --data-urlencode 'fl=id,title,origin,datasource,datePublished' --data-urlencode 'rows=500' --data-urlencode 'wt=json' > one.json
curl -fsSLG --max-time 60 'https://cn.dataone.org/cn/v2/query/solr/' --data-urlencode 'q=formatType:METADATA AND title:"Sperm Whale Seismic Study"' --data-urlencode 'fl=id,title,origin,datasource,datePublished,abstract,resourceMap,identifier,seriesId,webUrl' --data-urlencode 'rows=100' --data-urlencode 'wt=json' > swss.json
python3 - <<'PY'
import json,re
from collections import Counter
r=json.load(open('one.json'))['response']
titles=Counter(x['title'] for x in r['docs'])
print(r['numFound'],len(r['docs']),len(titles))
for t,n in sorted(titles.items()):
    if re.search('tag|echoloc|sound|dive|diving|bio.?log|sonar|acoust|click|depth|acceler|forag|movem|record|behavi|track|telemetr|codas?',t,re.I):
        print(n,t)
extra=json.load(open('swss.json'))['response']
print(extra['numFound'])
for x in extra['docs']:
    print(x.get('seriesId'),x['title'],x.get('abstract'))
from datetime import datetime, timedelta
for day,a,x,b,y in [
    (16,'10:44:17',2.1,'12:01:41',2.4),
    (20,'11:42:10',3.7,'15:15:13',3.2),
    (21,'12:10:59',1.0,'12:55:43',2.0),
    (25,'11:59:02',3.8,'13:12:45',2.6)]:
    s,t=[datetime.strptime(k,'%H:%M:%S') for k in (a,b)]
    print(day,min(s+timedelta(hours=x),t+timedelta(hours=y))-max(s,t))
PY
```
