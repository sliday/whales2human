# Can the 2024 Dominica tags supply independent pairs?

24 December 2026 · [T-2650](../theories/failed/paired-rise.md) · @loglapa with Codex

Four tag codes have movement summaries on multiple dives. **None can
be verified as a simultaneous pair from this release.** The paper's
[2024 validation](https://www.biorxiv.org/content/10.64898/2026.07.29.741536v1.full#sec-53)
prompted a fresh check of the public tree, release assets, manifest
and columns in the [Zaffina et al. release](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e).
Credit Project CETI and its field and annotation teams for 2024,
DSWP for the older Dominica series and Zaffina et al. for processing
and release under CC BY 4.0 for the tables. See [S704C](../SOURCES.md#s704c-ceti-coverage)
for full credit and prior use. This is the same v1.0.0 revision.
No release assets supplemented the tree.

Of 336 rows, 105 lack movement and 231 carry movement summaries.
Grouping the latter by unit and counting distinct dive IDs within
each unit gives six singles and four repeats with 2, 2, 4 and 5 dives.
The 19 unit and dive combinations cannot establish simultaneous
recording. The only 2024 input files are a README and a table with
within-dive order, intervals and buzz features. There is no shared
time axis for pairing, continuous depth trace or original audio to
distinguish a wearer's clicks from arrivals and echoes. The repository
README confirms the raw streams are excluded. This leaves access to
the original recordings unresolved. No new movement scores drawn from
this table.

The same paper's [Azores check](https://doi.org/10.5061/dryad.tqjq2bvwg)
uses one deployment. [DSWP clips](https://huggingface.co/datasets/orrp/DSWP)
lack continuous context. The search cannot rule out other releases
or privately held pairs.

## Replay with GitHub CLI and Python in an empty directory

Check the live head against the pinned revision below. Reinspect any
new release. The manifest and buzz checksums should match S704C.

```sh
set -e
repo=nplresearch/sperm-whale-foraging-tactics
gh api repos/$repo/commits/HEAD --jq .sha > head
cat head
echo 8ae26d84773c1748a65d23e0a3a6799161f6f79e > head
gh api "repos/$repo/git/trees/$(cat head)?recursive=1" > tree
gh api repos/$repo/releases --paginate --jq '.[]|[.tag_name, [.assets[].name]]' > releases
gh api "repos/$repo/contents/README.md?ref=$(cat head)" -H 'Accept: application/vnd.github.raw+json' > notes
gh api "repos/$repo/contents/data/manifest.csv?ref=$(cat head)" -H 'Accept: application/vnd.github.raw+json' > inventory
gh api "repos/$repo/contents/data/ceti2024/buzz_features.csv?ref=$(cat head)" -H 'Accept: application/vnd.github.raw+json' > buzz
shasum -a 256 buzz inventory
head -1 buzz
cat releases
grep -i -A3 'raw audio\|raw$' notes
python3 - <<'PY'
import csv, collections, json
tree=json.load(open('tree'))
assert not tree['truncated']
print([x['path'] for x in tree['tree'] if x['path'].startswith('data/ceti2024/')])
rows=list(csv.DictReader(open('buzz')))
print(len(rows),collections.Counter(x['has_kinematics'] for x in rows))
for val in sorted(set(r['has_kinematics'] for r in rows)):
    tags=collections.defaultdict(set)
    for r in rows:
        if r['has_kinematics']==val:
            tags[r['unit_id']].add(r['dive_id'])
    print(val,len(tags),sum(map(len,tags.values())),sorted(map(len,tags.values())))
PY
```
