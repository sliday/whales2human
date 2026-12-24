# S2610A · What does depth mean in an acoustic dataset?

24 December 2026 · After [#2123](https://github.com/DenisSergeevitch/whales2human/pull/2123)
we checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and searched DataCite for dataset records mentioning the species, sound
and a depth or movement term anywhere in indexed metadata. We required
two simultaneous on-animal tags with continuous raw audio, synchronized
depth and acceleration, verified source identity and direct arrivals
on the second recorder through multiple dives. No new pair verified.

The search returned 22 records including versions. For example, the
Dominica record does describe a receiver 20 m down. That depth belongs
to a hydrophone suspended from a drifting buoy. It does not measure a
whale's vertical movement. Similar distinctions matter for the other hits.

| Original record | What the description establishes |
| --- | --- |
| Gubnitsky, [Dominica](https://doi.org/10.21227/078x-0h20) | Seven hours of detector examples from a buoy system in September 2023. |
| Martinez et al., [Gordon Gunter](https://doi.org/10.25921/mr72-de05) | Ship survey with visual records and prey acoustics in its objectives. |
| Suzuki et al., [Bering Sea](https://doi.org/10.25921/3s2e-8t55) and Murase et al., [North Pacific](https://doi.org/10.25921/mtpt-aa04) | Survey vessels and sonobuoys. Multiple receivers do not identify two tag wearers. |
| Constaratas et al., [southern Adriatic](https://doi.org/10.18710/38hoyx) | Offshore passive acoustic monitoring for species occurrence. |
| Pérez-Jorge et al., [Azores](https://doi.org/10.1594/PANGAEA.964726) and Silva et al., [foraging](https://doi.org/10.1594/PANGAEA.968456) | Segment metrics and buzz rates. See the [earlier review](https://github.com/DenisSergeevitch/whales2human/pull/2088) for these and the Dryad tag leads. |

This metadata screen cannot rule out unlisted channels, restricted
files, other vocabulary or unindexed deployments. See the original
records for full credits and terms. No recordings fetched for this
screen. Multiple listings do not count as separate encounters.

## Repeat in an empty directory

Live results can change. Inspect descriptions for receiver placement,
clock information, deployment overlap and available channels.

```sh
set -e
curl -fsSLG --max-time 100 'https://api.datacite.org/dois' --data-urlencode 'query=("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (audio OR waveform* OR sound* OR acoustic* OR click*) AND (pressure OR depth OR acceleromet* OR kinematic* OR "dive profile" OR DTAG*)' --data-urlencode 'resource-type-id=dataset' --data-urlencode 'page[size]=500' > hits.json
python3 - <<'PY'
import json
d=json.load(open('hits.json'))
print('records',d['meta']['total'],len(d['data']))
for x in sorted(d['data'],key=lambda x:x['id']):
    a=x['attributes']
    print(x['id'],a['creators'][0]['name'],a['titles'][0]['title'])
    for desc in a['descriptions']:
        print(desc['description'])
PY
```
