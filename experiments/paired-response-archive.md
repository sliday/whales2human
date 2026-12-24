# Public audio behind the paired-turn question

On 23 December 2026 we looked for continuous raw waveforms and synchronized depth from two attached tags over multiple overlapping dives. Caller assignment needs evidence independent of the rhythm being matched. Arrival needs a direct peak on B with competing sources, echoes and clock error checked. Neither the [dataset discussion](https://github.com/DenisSergeevitch/whales2human/issues/1062) nor this public repository search yielded a new qualifying pair.

The [Vogt et al. logger study](../SOURCES.md#s147c-logger) describes the paired deployment in Fig. 9A. The discussion already records a request. We did not contact the team. To check for public files released alongside the software we inventoried all 26 public Project CETI repositories and a tag analysis tool, DeepEcho, identified by a GitHub search for sperm whale tag data. See [credits](../SOURCES.md#s2014a-repository-inventory).

**Five audio paths among 2,223 files.** Only two repository trees had matching extensions. [Click-separator](https://github.com/Project-CETI/Click-separator/tree/8aee41a51bc997fde1e4ffef2fc5c815eab2639a) had Clicks_example.wav. [Coda-detector](https://github.com/Project-CETI/Coda-detector/tree/9974e04c0ababe93086583cfce512c27beac28d9) had the near-field and far-field examples and two noise files. No paired deployment clock or synchronized depth record was identified for those examples. Two of the examples were already reviewed in [S506E](../SOURCES.md#s506e-public-audio-examples). No example enters the forecast.

The inventory tests filenames and sizes only. It cannot exclude audio inside other formats, external storage, release assets or unpublished recordings. It cannot verify arrivals. The [movement test](paired-response-plan.md) instead reuses paired annotations and separate sensor files. A second annotation of a coda does not add another encounter.

## Replay the pinned tree query

Run from the checkout with Python 3 and GitHub CLI. The inventory columns are repository, commit, file count, audio path count and audio bytes reported by GitHub. To check for later additions compare with `gh api --paginate 'orgs/Project-CETI/repos?per_page=100' --jq '.[] | select(.private==false) | .full_name'` and replace the commit with HEAD for a current tree.

```sh
python3 - <<'PY'
import json, re, subprocess
from pathlib import Path
totals = [0, 0, 0]
for line in Path('experiments/paired-response-trees.txt').read_text().splitlines():
    repo, rev, *counts = line.split()
    url = f'repos/{repo}/git/trees/{rev}?recursive=1'
    tree = json.loads(subprocess.check_output(['gh', 'api', url]))
    assert not tree['truncated'] and tree['sha'] == rev
    files = [f for f in tree['tree'] if f['type'] == 'blob']
    audio = [f for f in files if re.search(r'\.(wav|flac|aif|aiff|ogg|mp3|x3|sud|m4a|raw|w64)$', f['path'], re.I)]
    actual = [len(files), len(audio), sum(f['size'] for f in audio)]
    assert actual == list(map(int, counts))
    totals = [x+y for x,y in zip(totals, actual)]
    for f in audio:
        print(repo, f['path'])
print(totals)  # [2223, 5, 41510874]
PY
```
