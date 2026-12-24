# S2043G · Are there new paired streams in public code releases?

23 December 2026 · @loglapa with Codex

After [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and the [CETI logger inventory](https://github.com/DenisSergeevitch/whales2human/pull/2033),
I searched GitHub README text. The queries below returned 54 distinct
repository names in their first pages combined. I selected six leads
about whale tags, tracking, click intervals, foraging or audio annotation
for file and README checks. None established continuous raw audio and
synchronized depth on two different wearers with verified caller identity
and direct arrivals on multiple dives.

Only the coda review repository listed standalone recordings in the
formats checked. Its README identifies 20 WAV excerpts from the
Dominica Sperm Whale Project via Project CETI ([S07](../SOURCES.md#s07-wham-clips))
and one 104-second NOAA/SWFSC OGG example. These do not document a
paired dive record. This screen can miss other names, embedded audio,
external archives, release assets or restricted recordings. It does
not infer absence of audio inside binary containers.

## Public snapshots

Project stewards and revisions below. Metadata only, link to originals.
No software from these projects was executed. No recordings or third-party
code redistributed. No additional reuse rights assumed.

| Repository | Files | Relevant scope |
| --- | ---: | --- |
| [TiagoAMarques/DeepDiverCueRates](https://github.com/TiagoAMarques/DeepDiverCueRates/tree/9b41514eee37fac4e6d271cb870746800523cd35) | 10 | T. A. Marques, C. S. Marques and K. C. Gkikopoulou · click data, raw sound excluded by README |
| [Project-CETI/avatars-code](https://github.com/Project-CETI/avatars-code/tree/d57146125560941802ca8684df3a4af91b2ce1a6) | 476 | [Bhattacharya et al.](../SOURCES.md#s987a-dominica-bearings-and-fluke-positions) · tracking and simulation |
| [teaganksmith/sperm-whale-codas](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281) | 71 | Isolated codas and NOAA example as above |
| [nplresearch/sperm-whale-foraging-tactics](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e) | 431 | [Zaffina et al.](../SOURCES.md#s590z-dominica-feeding-buzzes) · derived features, raw streams excluded by README |
| [leaschmutsch/sperm-whale-squeal-analysis](https://github.com/leaschmutsch/sperm-whale-squeal-analysis/tree/73cff4d54ac0da7d4bfc591e1c9ac52dc8a4a124) | 9 | Analysis code and illustrations |
| [morganrivers/whale-ici-data](https://github.com/morganrivers/whale-ici-data/tree/e1bfe28d443658f8a39f1933840810cccbc0f6cb) | 37 | Compiled interval and provenance tables |

## Replay outside the checkout

The search can change. Inspect the linked README files and compare
the pinned inventories with GitHub CLI and Python 3.

```sh
for term in '"sperm whale" DTAG' '"sperm whale" "tag" acoustic' '"sperm whale" "synchronized"'; do
  gh api -X GET search/repositories -f q="$term in:readme" -F per_page=100 --jq '.items[].full_name'
done | sort -u > projects
wc -l projects
while read -r repo rev; do
  gh api "repos/$repo/git/trees/$rev?recursive=1" > "${repo##*/}.tree"
done <<'REVISIONS'
TiagoAMarques/DeepDiverCueRates 9b41514eee37fac4e6d271cb870746800523cd35
Project-CETI/avatars-code d57146125560941802ca8684df3a4af91b2ce1a6
teaganksmith/sperm-whale-codas eea375246e03cf7600a56a844d79ef5371f15281
nplresearch/sperm-whale-foraging-tactics 8ae26d84773c1748a65d23e0a3a6799161f6f79e
leaschmutsch/sperm-whale-squeal-analysis 73cff4d54ac0da7d4bfc591e1c9ac52dc8a4a124
morganrivers/whale-ici-data e1bfe28d443658f8a39f1933840810cccbc0f6cb
REVISIONS
python3 - <<'PY'
from pathlib import Path
from collections import Counter
import json
for file in sorted(Path('.').glob('*.tree')):
    data=json.loads(file.read_text())
    assert not data['truncated']
    paths=[item['path'] for item in data['tree'] if item['type']=='blob']
    print(file.stem,data['sha'],len(paths),Counter(Path(p).suffix.lower() for p in paths).most_common(12))
    print([p for p in paths if Path(p).suffix.lower() in {'.wav','.flac','.x3','.aif','.aiff','.mp3','.ogg','.au','.m4a','.zip','.tar','.gz'}])
PY
```
