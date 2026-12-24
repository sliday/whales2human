# The 67 J calls have consistent labels but no independently verified emitters

[Plan 2fe2d7a1e](id-pairjlabels-plan.md) · [Code](id_pairjlabels.py) · [Day and tag evidence](id-pairjlabels-days.csv) · [Checks](id-pairjlabels.txt)

Paircoverage retained 67 of 68 late J 1+1+3 rows for 5981 and 5987 after one repeated day/gap exclusion. **All 67 have internally supported annotations, zero show competing focal credit, and all 67 remain unresolved for independent source attribution.** The eight second views have no focal determination. The remaining 59 have no reciprocal timing link under this check.

| Date | S01 ID | Tag | Queries | Other tag linked | Both IDs photographed |
|---|---|---|---:|---:|---|
| 2014-04-24 |5987|sw114b|19|0|yes|
| 2015-04-10 |5981|sw100a|25|0|yes|
| 2016-05-12 |5987|sw133a|9|8|yes|
| 2016-05-13 |5981|sw134a|14|0|yes|

The [#768 timing check](id-retag.md) links eight to sw133b, each role 2 with missing Focal and IDN zero. These same eight have another S01 sequence on their date within 2 ms per gap. None duplicates another of the 67. [#1057](shortlist.py) flags no broad dual-focal disputes. A conservative deletion of every near match leaves just one 5987 query on May 12. None of the 67 matches any of the 282 early J templates' underlying calls within 2 ms per gap.

## What the sources establish

All joins use unique coda numbers. [S19A](../SOURCES.md#s19a-retagged-deployment) agrees with [S01](../SOURCES.md#s01-dominica-dialogues) on date, IDN, unit, count and timing within 1 ms. Role 1, positive focal, type and both [S58B](../SOURCES.md#s58b-spectral-labels) name and focal fields agree on each target. The deployment name also appears on 21–25 rows per tag outside positive focal credit. The two S19A files are identical copies. [S1663B](../SOURCES.md#s1663b-dominica-photographs) places both IDs on every date using nonmale positive-ID photos, without matching any individual click to a photographed source.

S01 documents acoustic evidence including channel delay and pulse intervals in speaker assignment. Earlier [S24G](../SOURCES.md#s24g-identity-cues) work used photographs and acoustic size. No field here specifies which cue determined each ID. Inter-pulse intervals within clicks differ from the inter-click shares used for scoring. We found no evidence that the actual shape score generated these labels. Neither independent source localization nor independence from acoustic selection can be assumed.

## Day and tag confounding

The frozen paircoverage test plan 64adc6e02 and its implementation use four through-2010 templates, supplying unit and type. Shape and duration costs do not take day, tag, role or ID as features. No training date coincides with a late target. Labels select the repeat panel and score the answers. The separate hidden-name diagnostic also uses the answer to remove a template.

Within the 67, each of four dates, four tags and 12 REC values identifies just one label. Consequently even an apparent success does not isolate a stable caller trait. The 37 comparison calls on April 10 add 5979 on a different tag and no second date. They cannot give a shared date for 5981 and 5987. A decisive check needs multiple shared dates, independently localized events and control of recording channel. No model was fitted or rerun.

Replay with the paircoverage inventory from 72a347f84.

```sh
python3 -IB experiments/id_pairjlabels.py ../inputs experiments/id_paircoverage.py | diff - experiments/id-pairjlabels.txt
git diff --exit-code -- experiments/id-pairjlabels-days.csv
```
