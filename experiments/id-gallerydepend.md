# The 24 natural hits span 23 components but only one label on one date

Local [plan](id-gallerydepend-plan.md) · [Code](id_gallerydepend.py) · [Votes](id-gallerydepend-weights.csv) · [Dates and omissions](id-gallerydepend-summary.csv)

The [galleryjack](id-galleryjack.md) veto and the equal-volume
gap benchmark tied in hit mass for every panel, weighting and
single-date omission. Of the 24 natural hits all were label 5703
on February 18. Clips 347 and 348 shared one PCM component.
Omitting February 18 leaves no natural hits. This supports a
dependency audit only.

## One unit of weight per PCM component within each mask

Use #2144's 173 components. The 19 repeated anchor windows touch
14 components containing 32 of 231 clips. Filtering those entire
query components removes 12 of 108 tested components. Leave the
fit and gallery unchanged. Divide component weight equally over
all its clips including refusals, or select the lowest clip number
without using labels or predictions. For each configuration rank
original calls by gap to match the veto mass within date and mask.

| Schedule | Weight | All queries | Correct / issued | Filtered queries | Filtered correct / issued |
|---|---|---:|---:|---:|---:|
| Natural | Clip |144|24 / 25|116|24 / 25|
| Natural | Component |108|23 / 23.5|96|23 / 23.5|
| Natural | First clip |108|23 / 23|96|23 / 23|
| Masks | Clip |305|31 / 35|233|28 / 30|
| Masks | Component |225|27.4 / 29.9|195|26.5 / 28|
| Masks | First clip |225|28 / 30|195|27 / 28|

The perfect first-clip result comes from dropping the only natural
error. Component 176 contains an abstention on clip 176 and a
wrong 5727 issue for unseen 5130 on clip 187. The fixed first
clip never tests that issue. Under fractional weight the veto
retains a half error on an absent name and the gap control a half
error on an enrolled name.

With masks both methods retain error mass 1 on enrolled names,
1 on hidden names and 0.5 on other absent names. Excluding shared
components leaves 1, 0.5 and 0 respectively. A component can
reappear across masks. Even equal hit mass does not ensure the
same underlying examples. Before filtering, the veto's masked hits
span 29 components and the gap's 30. Neither count establishes
independent encounters or independent source labels.

## Replay

Place this alongside the galleryjack results. Run
`python3 -IB experiments/id_gallerydepend.py ../inputs/id-sharedmarks-anchors.csv`
using [the #2144 anchor table](https://raw.githubusercontent.com/alitsvin/whales2human/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv).
An optional second argument specifies the galleryjack decisions
CSV in another directory. The script checks both hashes and uses
rational weights until writing aggregate counts.
