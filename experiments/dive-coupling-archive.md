# T-1975 · Search for multi-dive arrivals

On 23 December 2026 we checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062) and screened public metadata. We sought distinct attached whales, continuous audio and pressure on both across multiple shared dives, bounded synchronization and drift, independently attributed emissions and matching direct arrivals. A dataset can document acoustic tagging while releasing only sightings.

Of 376 DataCite records the title and description filter below returned seven, covering four studies. An initial filter using a trailing space or s after “tag” missed the two Gulf records. The word boundary below includes both.

| Records | What prevented verification |
| --- | --- |
| [S300P](../SOURCES.md#s300p-paired-recording-search), [GBIF](https://doi.org/10.15468/3u6f5p) and [OBIS-SEAMAP](https://doi.org/10.82144/a75a0355) | Garrison and NOAA mention acoustic recording tags but both descriptions specify the same visual survey of 30 sightings. |
| [S06](../SOURCES.md#s06-depth-and-posture), Jacobs et al., concept and v1/v2 | Posture, pressure and coda products lack the continuous two-tag audio needed here. Versions do not add encounters. |
| [S-AZORES-ECHO](../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces), Tønnesen et al. | 27 dives from one tag. |
| [S148M](../SOURCES.md#s148m-norwegian-minute-records), Isojunno | Minute tables and exposure summaries cannot establish individual click arrivals. |

We separately checked the current repository trees for [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) and [S590Z](../SOURCES.md#s590z-dominica-feeding-buzzes). They matched the ledger revisions below. Wensveen et al. have three files including a processed R workspace. Zaffina et al. have 431 files including 258 NPZ and 45 CSV files. Neither tree lists standalone audio files. The [Dominica documentation](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data/dswp/README.md) describes derived products. File suffixes alone cannot exclude embedded signals. We found no new qualifying public pair. This screen can miss alternate species names, unindexed archives and data available by request.

## Replay outside the checkout

The catalogue can change. Only metadata and file listings enter this screen. No new observations enter the [forecast](dive-coupling-plan.md).

```sh
set -e
curl -fsSG https://api.datacite.org/dois \
  --data-urlencode 'query=(titles.title:"sperm whale" OR titles.title:"Physeter macrocephalus") AND types.resourceTypeGeneral:Dataset' \
  --data-urlencode 'page[size]=1000' -o dc
curl -fsSL 'https://api.github.com/repos/PaulWens/sperm-whale-RL-v-Distance/git/trees/0a36e4c7cccc514bf19796b3ae5f087bda9d4904?recursive=1' -o norway
curl -fsSL 'https://api.github.com/repos/nplresearch/sperm-whale-foraging-tactics/git/trees/8ae26d84773c1748a65d23e0a3a6799161f6f79e?recursive=1' -o caribbean
python3 - <<'PY'
import json,re
d=json.load(open('dc'))['data']
print(len(d))
for r in d:
 a=r['attributes']
 s=a['titles'][0]['title']+' '+' '.join(x['description'] for x in a['descriptions'])
 if re.search('dtag|d-tag|tagged|tag\\b|tags\\b|animal.borne|biologg|bio-logg',s,re.I) and re.search('audio|acoustic|hydrophone|sound|click|coda',s,re.I):
  print(r['id'],a['titles'][0]['title'][:95])
import json,collections,pathlib
for f in ('norway','caribbean'):
 d=json.load(open(f))
 assert not d['truncated']
 paths=[x['path'] for x in d['tree'] if x['type']=='blob']
 print(f,d['sha'],len(paths),collections.Counter(pathlib.Path(p).suffix.lower() for p in paths))
PY
```
