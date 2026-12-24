# Exclusive assignment requires at least 13 whole-clip abstentions

[Plan](id-pcmexclusive-plan.md) · [Components](id-pcmexclusive-blocks.csv) · [Clips](id-pcmexclusive-clips.csv) · [Checks](id-pcmexclusive-results.txt)

**Timing choices alone cannot remove all sample reuse between labels.**
Among 173 components, 157 never collide and four can avoid a possible
collision by a suitable choice of tied sets. Twelve still contain
at least one conflict in every assignment. Component 226 alone retains
at least three collisions and requires two abstentions.

| Joint outcome across 231 clips | Fixed centers | Tied sets allowed |
|---|---:|---:|
| Minimum pairs of cross-label detections at equal times |19|14|
| Minimum distinct conflicted sample times within clocks, summed |19|14|
| Minimum clips dropped to reach zero |15|13|
| Maximum retained |216|218|
| Distinct minimum deletion subsets |32,768|8,192|
| Clips absent from every optimum |0|0|
| Clips absent from at least one optimum |30|26|
| Clips ever in conflict before deletion |30|34|

Tied sets reduce minimum losses on Jan 23 from two to one and Feb 3
from nine to eight. Feb 1 and Feb 2 each require two. The other five
dates require none. All 26 optional abstentions involve labels 5560
(11), 5561 (10), 5130 (4) or 5727 (1). When kept, 21 of those 26
have only one possible timing set across optimal solutions. Dropping
all 34 possible contributors leaves 197 clips safe under every choice,
at a larger cost than #2144's observed 30 exclusions.

Across the 16 potentially affected components there are 576 joint
timing choices minimizing pair collisions if all clips stay. Eight
components have a unique minimizer, which can still contain collisions.
With abstention, 1,658,880 assignments of retained timing sets and
minimum deletions remain in those 16 components alone. None has a
unique full solution. Four components (94, 230, 237 and 240) have a
unique deletion subset because they require no deletions. The other
157 components include 45 with multiple timing solutions unrelated
to collisions.

## Verification and limits

The [earlier audit](id-pcmoffset.md)
computed joint minimum and maximum pair counts. This check enumerates
all assignments again and adds abstention as an explicit whole-clip
state. A retained clip must take one complete solution. All detections
at a given #2144 component sample must have the same catalogue label.
A second calculation fixes a timing choice for every clip, constructs
the graph of conflicting clips and exhaustively covers its edges.
Minimizing over these covers reproduced the exact sets of optimal
deletions on every component. Ties are possibilities with unknown
probabilities. The calculation uses labels retrospectively and cannot
choose which clip to trust. Eliminating shared centers leaves potential
shared contexts, common recording conditions and unresolved sources.

## Replay

Python 3.11 standard library with #2144 anchors at 5147a3601, tied
sets from markambiguity at 4db5d7aeb and local id-pooledlag-features.csv.

```sh
python -IB experiments/id_pcmexclusive.py \
  ../inputs/id-sharedmarks-anchors.csv \
  ../research-id-markambiguity/experiments/id-markambiguity-sets.csv \
  | cmp - experiments/id-pcmexclusive-results.txt
git diff --exit-code -- 'experiments/id-pcmexclusive-*.csv'
```
