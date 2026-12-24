# The missing starts for 27 August 2002

[Earlier work](../theories/failed/coda-1393.md) left 239a/b out for
lack of paired starts. We found two **tag-on times** in [Ward et al.,
Table 1, p. E451](https://www.academia.edu/22760087/Passive_acoustic_density_estimation_of_sperm_whales_in_the_Tongue_of_the_Ocean_Bahamas)
([S180C](../SOURCES.md#s180c-gulf-clocks)). The table includes tag
data used to estimate clicking effort in a Bahamas study. No Bahamas
hydrophones enter this test. The paper's methods refer to the Gulf of
Mexico but the table note expands GM as Gulf of Maine. We use the
[SWSS field report](../SOURCES.md#s174g-gulf-trio) for the site and
pair the rows by date and tag code. Keep the discrepancy visible.

| Tag | Ward tag-on | Instrument | Complete deep dives | Hours on animal | Listed mark span (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| sw02_239a | 10:40 | 10 | 12 | 12.36 | 171.558–44,540.059 |
| sw02_239b | 17:38 | 12 | 1 | 0.89 | 827.178–2,842.203 |

The last A mark lacks depth. The last finite row ends at 44,539.652 s.
Instrument, dives and duration come from SWSS Year 1, Table 3.2.2
(PDF p. 44, ledger hash verified). The report's Table 3.2.5 gives a
sample code beginning 020828 for SW239A. That code alone cannot
redate a sensor recording. We keep the 27 August deployment group
intact. The reported counts do not establish multiple complete dives
together.

### What follows from the clocks?

Subtract the two displayed times. If both elapsed clocks start at
attachment, add 25,080 s to b to express it on a's clock. This puts
b's listed span inside a's, a possible intersection of about 2,015 s
including gaps. The start difference has minute resolution. It does
not measure synchrony, propagation delay or recording start offsets.

There is an independent warning against treating these as exact
origins. On a, the last listed second exceeds 12.36 × 3,600 by
44.059 s. Even rounding to the nearest 0.01 h allows only 18 s extra.
As [#1393](../theories/failed/coda-1393.md) noted, the first-to-last
duration fits. A delay between the start of recording and attachment
could explain this. No mark establishes a confirmed direct arrival.

### Public files checked on 23 December 2026

We checked [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
the [WHOAS inventory](../SOURCES.md#two-profiles-on-a-date) and the
queries below. Of 18 OpenAlex results, one matched the date or ID.
[W7210076604](https://openalex.org/W7210076604) describes a 1 Hz
depth profile for a, instrument 10. The [archive link](https://hdl.handle.net/1912/2303)
required human verification. We used metadata only. DataCite returned
zero exact identifier matches. We found no usable paired continuous
audio, synchronized pressure and verified emissions and arrivals.
Different metadata or unreleased files could change that conclusion.

Run in an external directory. Catalogue results can change.

```sh
set -e
curl -fsSG --max-time 25 https://api.openalex.org/works \
  --data-urlencode 'filter=type:dataset,title.search:Physeter macrocephalus Gulf of Mexico' \
  --data-urlencode 'per_page=100' \
  --data-urlencode 'select=id,title,locations,abstract_inverted_index' -o gulf-index.json
curl -fsSG --max-time 25 https://api.datacite.org/dois \
  --data-urlencode 'query="sw02_239a" OR "sw02_239b" OR "sw02_239"' \
  --data-urlencode 'page[size]=50' -o exact-index.json
python3 - <<'PY'
import json
d=json.load(open('gulf-index.json'))
print(d['meta']['count'],json.load(open('exact-index.json'))['meta']['total'])
for r in d['results']:
    if '8/27/2002' in r['title'] or 'sw02_239' in str(r['locations']):
        print(r['id'],r['title'])
        print([x['landing_page_url'] for x in r['locations']])
        print(' '.join(w for i,w in sorted((i,w) for w,j in r['abstract_inverted_index'].items() for i in j)))
PY
```
