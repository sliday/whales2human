# A proposed row usually allows several four-event trains

[Plan](id-fourtrains-plan.md) · [Frozen scores dd2f892b0](id-fourtrains-sets.csv) · [Decisions](id-fourtrains-decisions.csv) · [Report data](id-fourtrains-results.txt)

**One contested clip has an unambiguous target.** Of 28 proposed
short clips, eight have no aligned set, 17 have 2–5 distinct detector
sets for the very same locator, and just three have exactly one.
Two of those three have no alternatives. In the remaining clip 300
both spectrum and level favor the proposed set over six competitors.
They share one, two or three detections with that set in respectively
one, three and two comparisons. Four rows fit the winning set.

The full search found 2,686 distinct sets in the 362 mono clips.
Three had unsupported features, all outside proposed four-click
clips. Restricting a claim to a unique row for the top set gives
only 8 locator agreements in 193 claims by spectral shape and 7
in 194 by level. Of those claims 185 and 186 respectively fall on
longer clips. Removing each locator still gives 190 and 191 claims
respectively, including five each on the 28 short files. The seven
provisional 5722 clips give one matching row in one spectral claim
and one in two level claims. Both issue two alternatives on removal.
These comparisons omit the length gate and any cross-file veto.

## Post hoc compatibility bound

[Additional plan d771af5a0](id-fourtrains-compatible-plan.md) · [Per clip](id-fourtrains-compatible.csv)

For an intentionally lenient test, credit **any** winning set
compatible with the locator, including sets matching multiple rows.
Among the 20 supported clips (20 PCM components), spectrum recovers
19 and level 17. Uniform set choice expects 6.75. The compatible
spectral winners also match 37 other rows. On the seven 5722 clips
spectrum recovers 7 and level 6 against 1.75 expected. The seven
spectral winners have 24 additional row matches.

| Date in 2005 | Supported | Shape compatible | Level compatible |
|---|---:|---:|---:|
| Jan 23 |2|2|2|
| Feb 1 |2|2|2|
| Feb 7 |2|2|1|
| Feb 15 |7|6|5|
| Feb 27 |7|7|7|

On 18 contested clips, averaging compatible versus incompatible
sets within each clip then across clips gives 85.5% pairwise wins
for spectrum and 74.4% for level. For 0/1/2/3 shared detections
the shape fractions are 93.9/90.3/80.1/90.1% across 11/16/18/18
clips. Repeated comparisons are dependent. The lenient test cannot
tell which of several compatible peak sets corresponds to emitted
clicks. The apparent advantage over level is two clips in a selected
sample. No verified physical identities or new training labels follow.

## Replay

Use the release directory D and environment from [fourjoin](id-fourjoin.md)
in this PR checkout. No intermediate [fouranchor](id-fouranchor.md)
score file is needed.

```bash
set -eo pipefail
F=experiments
A=experiments
python -IB experiments/id_fourtrains.py D "$F" "$A"
python -IB experiments/id_fourtrains_check.py D "$F" "$A" | cmp - experiments/id-fourtrains-results.txt
git diff --exit-code -- 'experiments/id-fourtrains-*.csv'
```
