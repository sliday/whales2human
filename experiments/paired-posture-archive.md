# Which tag records contain both sides of an exchange?

On 23 December 2026 we checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and searched worldwide beyond [the Dominica inventory in #2017](https://github.com/DenisSergeevitch/whales2human/pull/2017).
Require simultaneous attachments on different sperm whales, continuous raw
sound on both, depth synchronized to audio, independent source identity
and direct clicks verified at B across multiple dives. No new public
pair was established. This screen of descriptions misses unindexed files,
other terminology, restricted archives and deposits without relevant metadata.

## S2027A · DataCite tag search

Nine dataset records collapse to seven studies after grouping the three
Figshare identifiers. The survey is an instructive false lead. Tagging
in a project's methods need not describe the files deposited.

| Researchers, deposit and year | What the description supports |
| --- | --- |
| Silva et al., [Foraging data to model energy acquisition and requirements](https://doi.org/10.1594/PANGAEA.968456), 2024 | Buzz rates and deployment information |
| Pérez-Jorge et al., [Azores dive metrics](https://doi.org/10.1594/PANGAEA.964726), 2024 | Dive segment summaries |
| Martín López et al., [Overall dynamic body acceleration](https://doi.org/10.5061/dryad.ns1rn8prc), 2021 | Movement records with sampled stroke blocks |
| Tønnesen et al., [The long-range echo scene](https://doi.org/10.5061/dryad.tqjq2bvwg), 2020 | Dives, detections and echoes for sw17_196a. No second verified wearer in this description |
| Isojunno et al., [Sperm whales reduce foraging effort](https://doi.org/10.5061/dryad.241m4), 2015 deposit | Minute bins with state and exposure variables |
| Garrison and NOAA SEFSC, [Gomex Sperm Whale Survey 2000](https://doi.org/10.82144/a75a0355), 2025 deposit | Visual sightings despite the mention of acoustic tags |
| Oliveira et al., [Whale watching and dive ascents](https://doi.org/10.6084/m9.figshare.21355338), 2022 including v1 and v2 | Dive and vessel observations |

DataCite public metadata only, no source files copied or permissions
assumed for the underlying recordings. Response SHA-256 on that date
`3c6e7a7b0dd59bd6887e1482f2ed4da0af93dc618def6adc32b5029691aefd5d`.
Run outside the checkout and inspect each description for both tags.
The live index and response bytes can change.

```sh
curl -fsSG --compressed --max-time 100 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (DTAG* OR "acoustic tag" OR "acoustic tags" OR "multi-sensor tag" OR "multi-sensor tags" OR "animal-borne" OR "sound recording tag" OR "digital tag" OR "digital tags") AND NOT prefix:10.15468 AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=500' --data-urlencode 'fields[dois]=doi,creators,titles,publicationYear,descriptions' -o audit
python3 - <<'PY'
import json
d = json.load(open('audit'))
print(len(d['data']), d['meta']['total'])
for hit in d['data']:
    a = hit['attributes']
    print(hit['id'], a['titles'][0]['title'])
    for item in a['descriptions']:
        print(item['description'])
PY
```
