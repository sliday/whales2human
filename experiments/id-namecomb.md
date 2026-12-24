# Changing isolated marks left each supported ordering unchanged

Post hoc sensitivity of [nameref](id-nameref.md). [Plan](id-namecomb-plan.md)
· [Code](id_namecomb.py) · [Per case](id-namecomb-decisions.csv)
· [Support and averages](id-namecomb-summary.csv)

All 167 within-clip choices on 20 seconds preserved the original
decision for their second. Seventeen seconds had more than one choice.
The 14 successes stayed correct and **none of the six ties resolved**.
These choices reuse audio. The unit remains a second with two true
labels and groups already supplied, clustered in 18 components.

| Names | Seconds / components | Choices | Always correct | Always tied | Any reversal | Mean credit, seconds / components |
|---|---:|---:|---:|---:|---:|---:|
| 5560 and 5561 |14 / 13|129|8|6|0|78.57% / 78.85%|
| Other pairs |6 / 5|38|6|0|0|100% / 100%|
| All |20 / 18|167|14|6|0|85% / 84.72%|

Use every combination of two qualifying anchors per original clip
in the original second and take the Cartesian product. The worst,
best and mean half-tie scores agree within each second. Under summed
absolute distance a tie can persist when both peaks fall to the same
side of both reference medians. Stability of the assignment does
not imply stability of each lag or a uniquely identifiable animal.

## Deleting prior dates

Only later queries are exposed to each deletion. On common support
no first-two or alternative decision changed. Both losses on each
of January 23 and February 1 affect the same two February 2 cases.
Deleting January 23 leaves no earlier 5561 and deleting February 1
leaves no earlier 5130 for them.

| Removed | Exposed | Supported | Supported 5560/5561 | Other supported | First-two and all-choice credit on common support, before and after |
|---|---:|---:|---:|---:|---:|
| Jan 23 |20|18|14|4|83.33%|
| Jan 26 |20|20|14|6|85%|
| Feb 1 |20|18|14|4|83.33%|
| Feb 2 |18|18|14|4|83.33%|
| Feb 3 |4|4|1|3|87.50%|
| Feb 7 |1|1|1|0|50%|

The only query after February 7 tied even before deletion. This
subset offers no directional evidence. No new encounter was tested.
Direct lag dot products and a separate autocorrelation enumeration
agreed on all 871 supported combinations including deletion repeats.

## Replay

Run [nameref](id-nameref.md) first with the same S07 audio and #2144
anchors. The third argument is the checked original decisions table.

```bash
set -eo pipefail
tmp=$(mktemp -d)
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
python3 -IB experiments/id_namecomb.py ../inputs "$tmp/anchors.csv" experiments/id-nameref-decisions.csv
git diff --exit-code -- experiments/id-namecomb-*.csv
```
