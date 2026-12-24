# S2052H · Does a second DSWP listing add paired recordings?

23 December 2026 · @loglapa with Codex

After checking [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and [#2043](https://github.com/DenisSergeevitch/whales2human/pull/2043),
we searched Hugging Face dataset names. Two DSWP listings had different
revision IDs. **All 1,501 WAV names, sizes and published LFS SHA-256
values match.** Each inventory has 1,501 distinct audio objects and only
two other files, README.md and .gitattributes. Count the collection once.

* Original [orrp/DSWP](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be),
  Paradise et al., WhAM (2025), Dominica Sperm Whale Project via CETI,
  [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
* Second listing [MoralityEQ/DSWP](https://huggingface.co/datasets/MoralityEQ/DSWP/tree/67e6eca484cf7a56518506e293f75bc1aafdba08),
  credited to the same field collection. Public metadata only. No
  files redistributed or new reuse permissions assumed.

The [original card](https://huggingface.co/datasets/orrp/DSWP)
describes isolated calls from different recording systems without
per-file device attribution. Neither inventory supplies continuous
dual-tag audio and synchronized depth with verified sources and arrivals
on multiple dives. No inference about unlisted archives. No waveform
downloads or new joins to the movement data.

## Replay outside the checkout

The live name queries gave 10, 105, 3, 7, 0, 25 and 0 records in
order. We followed the two exact DSWP dataset names. Name searches
miss alternative spellings and nonpublic records. The versioned
comparison below is independent of changes to the live search.

```sh
set -e
for q in sperm whales dswp cetacean dtag ceti physeter; do
  curl -fsSL --max-time 60 "https://huggingface.co/api/datasets?search=$q&limit=1000" -o "$q.json"
  python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(len(d),[r["id"] for r in d if r["id"].endswith("/DSWP")])' "$q.json"
done
for pair in orrp/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be MoralityEQ/67e6eca484cf7a56518506e293f75bc1aafdba08; do
  org=${pair%/*}
  curl -fsSL --max-time 60 "https://huggingface.co/api/datasets/$org/DSWP/revision/${pair#*/}?blobs=true" -o "$org.meta"
done
python3 - <<'PY'
import json
def inventory(org):
    d=json.load(open(org+'.meta'))
    files=d['siblings']
    waves={r['rfilename']:(r['lfs']['sha256'],r['size']) for r in files if r['rfilename'].lower().endswith('.wav')}
    print(org,d['sha'],len(waves),len(set(waves.values())),[r['rfilename'] for r in files if r['rfilename'] not in waves])
    return waves
a,b=map(inventory,['orrp','MoralityEQ'])
print('same files',a==b,'same name and content',sum(a.get(k)==v for k,v in b.items()),'new objects',len(set(b.values())-set(a.values())))
PY
```
