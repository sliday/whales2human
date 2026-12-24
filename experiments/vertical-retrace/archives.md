# T-1774 · Can the paired tags verify an arrival?

For the [vertical retracing test](plan.md) we sought overlapping
attachments on distinct whales with continuous raw waveforms and
pressure on both, enough clock information to bound drift and delay,
and more than one listener dive. A match in a list of click times
cannot rule out a copied sound, an echo or a third whale.

## Recheck the archive screen

We searched [DataCite](https://api.datacite.org/dois) metadata on
23 December 2026 (local date). Run the two searches below with curl
and Python 3. Results can change. The first search includes versions
and components. The second searches the four prefixes and all ten
full tag names across resource types.

```sh
survey='("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (dtag OR dtags OR "acoustic tag" OR "acoustic tags" OR "multi-sensor" OR "biologging" OR "sound recording tags" OR "suction cup" OR "tagged whales") AND types.resourceTypeGeneral:Dataset'
tags='"sw02_254" OR "sw03_253" OR "pm10_222" OR "pm10_228" OR "sw02_254a" OR "sw02_254b" OR "sw02_254c" OR "sw03_253a" OR "sw03_253b" OR "sw03_253c" OR "pm10_222a" OR "pm10_222b" OR "pm10_228a" OR "pm10_228b"'
for q in "$survey" "$tags"; do
  curl -fsSG https://api.datacite.org/dois --data-urlencode "query=$q" \
    --data-urlencode 'page[size]=500' |
    python3 -c 'import sys,json
r=json.load(sys.stdin)
print(r["meta"]["total"])
for d in sorted(r["data"],key=lambda d:d["id"]):
    print(d["id"], d["attributes"]["titles"][0]["title"])'
done
```

The searches returned **14 and 0 records**. We checked the release
descriptions against the [source ledger](../../SOURCES.md). Grouped
below by field study or release family, these are metadata leads only.
No measurements from these releases enter the score.

| Lead | Records | Reason to exclude |
| --- | ---: | --- |
| Silva et al. [PANGAEA 968456](https://doi.org/10.1594/PANGAEA.968456) and Pérez-Jorge et al. [964726](https://doi.org/10.1594/PANGAEA.964726) | 2 | Dive and segment metrics, [identifier conflicts](../../theories/current/paired-records.md) |
| Martín López et al. [Dryad](https://doi.org/10.5061/dryad.ns1rn8prc) | 1 | Stroke blocks |
| Tønnesen [Dryad](https://doi.org/10.5061/dryad.tqjq2bvwg) | 1 | One instrument, sw17_196a |
| Isojunno et al. [Dryad](https://doi.org/10.5061/dryad.241m4) | 1 | Sonar state series CSV |
| Garrison and NOAA SEFSC [GBIF](https://doi.org/10.15468/3u6f5p) and [OBIS-SEAMAP](https://doi.org/10.82144/a75a0355) | 2 | Both describe visual sightings despite mention of acoustic tags in the methods |
| Irvine et al. [Movebank](https://doi.org/10.5441/001/1.rj857167) and components /1–3 | 4 | Gulf of California depth and tracking study, no paired waveforms identified |
| Oliveira et al. [Figshare](https://doi.org/10.6084/m9.figshare.21355338) including v1 and v2 | 3 | Dive summaries in v2, no continuous pair established from any listing |

Separately, the [Dominica and CETI foraging release](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e)
excludes raw audio and sensor streams. [WhAM](../../SOURCES.md#s07-wham-clips)
contains excerpts. Even the simultaneous [Gulf deployments](../../SOURCES.md#s344j-simultaneous-tags)
require a release linking the waveforms to the depth clock. These
searches can miss unindexed or differently named data. No paired
recording in this screen established direct arrivals across dives.
