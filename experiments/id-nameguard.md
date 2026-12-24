# A shorter exclusion interval recovered 98 more clean marks at depth 13

Post hoc [plan](id-nameguard-plan.md) · [Code](id_nameguard.py) · [Marks](id-nameguard-marks.csv) · [Seconds](id-nameguard-seconds.csv) · [Dates and omissions](id-nameguard-summary.csv)

**The planned detection check passed on these reused clips.**
Keep the same 13 places per full second and the original reference
isolation. Change only the greedy exclusion radius from 441 to 176
frames. The latter is twice the matching tolerance of 88 frames.
Strict separation above that distance prevents overlapping windows
of potential matches. This is a fixed engineering comparison
motivated by [blocker spacing](id-namespacing.md), with no separate
test of catalogue assignment or physical identification.

| Anchor set | Total | 441 hits | 176 hits | Gained | Lost | Both |
|---|---:|---:|---:|---:|---:|---:|
| Original quartets |80|55|69|15|1|54|
| Other marks in those components |76|58|69|15|4|54|
| Remaining 155 components |960|748|821|80|7|741|
| All |1116|861|959|110|12|849|

The same 20 supplied quartets now had 14 full detections instead
of ten. All ten survived. The additions were 200:1 on February 2
and 217:1, 230:0 and 237:0 on February 3. Omitting any single date
left 58–98 net extra hits overall, 53–73 outside the supplied
components, and one to four additional complete quartets. The two
panels have different components but share dates and recording
context.

## Review burden

| Depth and radius | Clean hits | Unmatched | Close secondary | Secondary unmatched | Seconds allowing two marks per label |
|---|---:|---:|---:|---:|---:|
|4 at 441|550|478|0|0|6|
|4 at 176|553|475|96|79|6|
|13 at 441|861|2480|0|0|20|
|13 at 176|959|2382|853|737|27|

Secondary means a weaker admission within 441 frames of an earlier
admission in the same list. This does not distinguish multipath,
other clicks or background peaks. No assumption of silence follows
from an unmatched pick. Despite additional competition, the same
six seconds permitted a balanced quartet in the first four, leaving
251 unsupported. At depth 13, seven more seconds allowed at least
one balanced quartet. Annotation-guided selection would still be
needed to find those opportunities.

## Replay

As in #2296 use complete seconds on the merged 44.1 kHz PCM clock,
retaining clips and partial tails as context. Require each reference
window to be unique and each anchor isolated by more than 441 frames
even across second boundaries. Independent iterative peak removal
reproduced all tables. Python 3.11+, NumPy 2.3.5, SciPy 1.17.1 and
S07 mono WAV 1–362.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-namedaypool-peaks.csv" -o "$tmp/id-namedaypool-peaks.csv"
curl -fsSL "$base/f2ca077273316398d77b6bdc8ea0d627ca8a263d/experiments/id-nameattrition-marks.csv" -o "$tmp/selected.csv"
python3 -IB experiments/id_nameguard.py ../inputs "$tmp/anchors.csv" "$tmp" "$tmp/selected.csv"
git diff --exit-code -- experiments/id-nameguard-*.csv
```
