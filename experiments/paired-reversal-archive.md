# S2091A · Are there independent recordings in the second audio release?

**Zero additional WAV files by published content hash.** On 23 December
2026 the [orrp DSWP listing](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
and the [MoralityEQ listing](https://huggingface.co/datasets/MoralityEQ/DSWP/tree/67e6eca484cf7a56518506e293f75bc1aafdba08)
each had 1,501 distinct WAV hashes. The names and SHA-256 values
matched one for one. Treat both as the [S07](../SOURCES.md#s07-wham-clips)
clips from the Dominica Sperm Whale Project, published for WhAM by
Orr Paradise and colleagues. We compared metadata only. A different
repository owner or revision adds no encounter here.

Following [#2088](https://github.com/DenisSergeevitch/whales2human/pull/2088)
and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
we also inspected [Project CETI](https://github.com/Project-CETI)'s
public GitHub trees. Among 2,145 file entries in 26 repositories,
five matched the audio suffix list below. Guy Gubnitsky and Project
CETI's [Coda-detector](https://github.com/Project-CETI/Coda-detector)
lists near-field, far-field and two noise examples. [Click-separator](https://github.com/Project-CETI/Click-separator)
lists one example. See [S506E](../SOURCES.md#s506e-public-audio-examples)
for prior checks and unresolved provenance. [WhAM](https://github.com/Project-CETI/wham)
points back to S07.

No new simultaneous tags verified with continuous sound on both,
synchronized depth, independently identified callers and direct click
arrivals across multiple dives. This filename screen can miss embedded
recordings (including in MAT files), other suffixes, release assets,
private archives and external links. A supplemental OpenAlex query was
rate limited and one GitHub keyword query timed out. Neither counted
as a negative result. No recordings downloaded for this screen.

## Replay outside the checkout

Use an empty directory with GitHub CLI, curl and Python 3. The public
organization list and Hugging Face search can change. Compare the live
names against the snapshot. The tree IDs and dataset revisions below
fix the input to the comparisons.

```sh
set -e
mkdir trees
gh api 'orgs/Project-CETI/repos?type=public&per_page=100' --jq '.[].name' |sort >repos
cat >pins <<'END'
Analysis-for-ship-noise cc526321b417b67655dcc9a8aa5dda240fbc370f
Click-separator 8aee41a51bc997fde1e4ffef2fc5c815eab2639a
Coda-detector 9974e04c0ababe93086583cfce512c27beac28d9
Complete_automated_PAM_pipelne 62823c291ce22b115a46f93f1fcd54758d2fbbc9
Database-for-ship-noise 3c0fe9dc49c08c315995ae92e4de9045e07f2b82
Glider_Backseat_Driver 83489668132fa8445fa1a9e1561ac3217c8741e6
Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics 547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c
Sperm_whale_click_presence_detector 9c1c425862439d5701376819689cef657a240220
Sperm_whale_localization cc24c43284ac3bacfaa36bf073da4d8af551f0a0
avatars-code d57146125560941802ca8684df3a4af91b2ce1a6
avatars-data b8b728e20c292b1d342bfb8f18819864d3fdfea3
buildKernelAndModules a3f377ce298d3e661e936e53cfd442eb7251514b
ceti-stream 9eeb5e3f59e5aa0a8a2c5dbe0cf1e5b5e7797d59
click-detector 5fe1e821a10ead4f1c4832bbeca6ea2704137279
coda-vowel-phonology be751b8761c87813754dba10ad7068a9e71367c0
data-ingest d7993a4c1e271d90898e54f79f322c02e7b0e7ab
galapagos-spectral-properties f573b83c54e771adf37248698f33a1b8e66a15ed
libCetiRecovery fdd26baf995d198dea72ef8b0cc7595a56689f0d
segmentations_infrastructure 22772d5ba39ee99f527462ff0612ebc79cd76c24
sw-combinatoriality 7228c8eed2cc27ddd23b74c51aeccec9d762389e
tag-vizier dd847726c8d576e962ac06a53db922a41f4f7265
theory-of-umt b5444a8678db8a06fc53317c40efff860d61003a
whale-birth-data-and-analysis-suite 440ccab6c877b757a44e358330eaecb01fa42494
whale-tag-embedded 1e3507aa31b186e524c0f3453336daed3011b2a7
whale-tag-recovery a001f780dea90272bfe02de39355b4fbf2b9d113
wham 00a8b787c040db23cd51ac4417481a09ac354985
END
cut -d' ' -f1 pins |sort |diff - repos || echo 'Check for changed repositories'
while read -r repo sha; do
  gh api "repos/Project-CETI/$repo/git/trees/$sha?recursive=1" > "trees/$repo.json"
done <pins
curl -fsSL 'https://huggingface.co/api/datasets?search=DSWP&limit=100' -o search.json
curl -fsSL 'https://huggingface.co/api/datasets/orrp/DSWP/revision/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be?blobs=true' > orrp.meta
curl -fsSL 'https://huggingface.co/api/datasets/MoralityEQ/DSWP/revision/67e6eca484cf7a56518506e293f75bc1aafdba08?blobs=true' > MoralityEQ.meta
python3 - <<'PY'
from pathlib import Path
from collections import Counter
import json
audio={'.wav','.wave','.flac','.aif','.aiff','.mp3','.ogg','.m4a','.w64','.au','.x3','.bwf'}
total=Counter()
for f in sorted(Path('trees').glob('*.json')):
    doc=json.loads(f.read_text())
    assert not doc['truncated']
    paths=[x for x in doc['tree'] if x['type']=='blob']
    exts=Counter(Path(x['path']).suffix.lower() for x in paths)
    total.update(exts)
    print(f.stem,doc['sha'],len(paths),exts.most_common(4))
    for x in paths:
        if Path(x['path']).suffix.lower() in audio:
            print('audio',x['size'],x['path'])
print(sum(total.values()),sum(total[k] for k in audio),total.most_common(30))
import json
def inventory(owner):
    d=json.load(open(owner+'.meta'))
    audio={x['rfilename']:x['lfs']['sha256'] for x in d['siblings']
           if x['rfilename'].lower().endswith('.wav')}
    print(owner,d['sha'],len(d['siblings']),len(audio),len(set(audio.values())))
    return audio
a,b=map(inventory,['orrp','MoralityEQ'])
print('same map',a==b,'extra hashes',len(set(b.values())-set(a.values())))
PY
```
