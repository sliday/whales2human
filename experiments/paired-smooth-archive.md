# S2079F · Which Figshare records add paired sound and depth?

On 23 December 2026 we checked [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and searched Figshare after [the Zenodo screen](https://github.com/DenisSergeevitch/whales2human/pull/2072).
The dataset query returned 100 then 79 records, 179 distinct IDs.
We inspected titles for acoustic, tracking and dive studies and selected
14 records below. These reduce to **nine file groups** by shared DOI,
size and published checksum. No selected inventory listed paired continuous
audio with synchronized depth, independently identified callers and
verified direct arrivals across multiple dives.

The strongest title match, “Information on the sperm whale DTag recordings”,
lists a 5,632-byte spreadsheet. Eight Japanese dive-table listings represent
four tables. The two Alaska records also share a file signature. Neither
a repeated catalogue entry nor a second table establishes a new deployment.

| Researchers and deposit | Figshare IDs | Listed files |
| --- | --- | --- |
| Fais et al. (2016), [DTag recording information](https://doi.org/10.1371/journal.pone.0150660.t001) | 3129040 | XLS |
| Vachon et al. (2022), [Ocean nomads or island specialists?](https://doi.org/10.6084/m9.figshare.19732274.v1) | 19732274 | XLSX |
| Oliveira et al. (2022), [Vessel exposure and dive ascents](https://doi.org/10.6084/m9.figshare.21355338.v2) | 21355338 | CSV |
| Amano et al. (2023), submarine canyon dives, [table 1](https://doi.org/10.3389/fmars.2023.1150308.s003), [2](https://doi.org/10.3389/fmars.2023.1150308.s004), [3](https://doi.org/10.3389/fmars.2023.1150308.s005), [4](https://doi.org/10.3389/fmars.2023.1150308.s006) | 24531829/24543064, 24531832/24543070, 24531835/24543073, 24531838/24543076 | Four pairs of PDFs |
| Posdaljian et al. (2024), [Recording effort](https://doi.org/10.1371/journal.pone.0285068.t001) | 26168726 | XLS |
| Wild et al. (2024), [Satellite-tagged whales in the Gulf of Alaska](https://doi.org/10.3389/fmars.2024.1394687.s001) | 26920600/26936680 | One PDF listed twice |

Metadata only. No files downloaded from these deposits or redistributed.
Consult the original records for terms. This title and inventory screen
can miss embedded data, unselected records and unpublished archives.

## Replay in an empty external directory

Search results can change. The selection below fixes the IDs used
for the second step. Compare published metadata without fetching audio.

```sh
set -e
for page in 1 2 3 4 5; do
  curl -fsSL --max-time 60 -H 'Content-Type: application/json' -d '{"search_for":"\"sperm whale\"","item_type":3,"page_size":100,"page":'"$page"'}' 'https://api.figshare.com/v2/articles/search' -o "$page.json"
  test "$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))))' "$page.json")" = 100 || break
done
python3 - <<'PY'
import json,glob,re
d={x['id']:x['title'] for f in glob.glob('[1-5].json') for x in json.load(open(f))}
print(len(d))
for k,v in sorted(d.items()):
 if re.search(r'acoustic|click|DTAG|dive|diving|tagging|tagged|hydrophone|recording|biosonar|coda|foraging',v,re.I):print(k,v[:94])
PY
for id in 3129040 19732274 21355338 24531829 24543064 26920600 26936680 26168726 24531832 24531835 24531838 24543070 24543073 24543076; do
  curl -fsSL --max-time 40 "https://api.figshare.com/v2/articles/$id" -o "$id.meta"
done
python3 - <<'PY'
from collections import defaultdict
from pathlib import Path
import json
groups=defaultdict(list)
for path in sorted(Path('.').glob('*.meta')):
    record=json.loads(path.read_text())
    for f in record['files']:
        groups[record['doi'], f['size'], f['computed_md5']].append((path.stem,Path(f['name']).suffix))
for key, members in groups.items():
    print(key, members)
print('groups', len(groups))
PY
```
