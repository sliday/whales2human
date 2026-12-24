# Catalogue quartet support fails the component budget

[Plan 70621e834](id-namefour-plan.md) · [Component clocks](id-namefour-components.csv) · [Second-level support](id-namefour-seconds.csv) · [Day and name pair table](id-namefour-results.txt)

**No eligible test with both past names can receive four slots.**
Among 173 components, 97 have one full second, 69 have two, six
have three and only one has four. Component 59 has one suitable
second (index 3, seven marks of 5703 and two of 5727) on January
23, the first date. Even allocating every slot to this second
would provide no past reference. No peak search or name prediction was run at this quota.

## Follow-ups with different inputs

The initial budget test ended at coverage. The following diagnostics
were planned separately after that result. Run this page first,
then the linked replays in order.

1. [Expanded search](id-namedaypool.md) allowed four or thirteen
   peaks **per second**. Of 21 seconds with both earlier labels,
   three and thirteen respectively retained two marks per label.
2. [Supplied groups](id-nameref.md) removed the search step entirely.
   With both names and memberships supplied, the pulse lag put 14
   pairs in the correct order and tied six. One second was excluded
   because one group crossed clips.
3. [Mark choice](id-namecomb.md) left these 20 outcomes unchanged
   over 167 combinations. The combinations reuse the same recordings.
4. [Detected centers](id-namechain.md) required the same four marks
   as step 2 among the thirteen peaks from step 1. Only 10 seconds
   qualified. Moving to peak centers yielded six correct orders,
   three ties and one reversal. This still supplies group memberships
   and the candidate names.

These checks test correspondence to existing annotations. They do
not estimate identification accuracy on new animals. Acoustic
measurements [may inform catalogue labels](id-pooledlag.md), limiting the
independence of the reference labels.

## Opportunity before the quota

Use the union of labelled 44.1 kHz mono crops on the #2144 clock
from the earliest labelled crop in each component. All intersections
agree and there are no internal gaps. Every component has a partial
tail. Of 1,275 anchor occurrences, 1,156 fall in 257 full seconds.
Removing repeated 441-frame windows leaves 1,122. Requiring separation
above 441 frames from every other anchor leaves 1,116. Frequency
and isolation include out-of-grid anchors.

|Condition|Seconds|
|---|---:|
|Exactly two original catalogue labels|63|
|At least two marks of each|44|
|After removing every repeated window occurrence|39|
|After requiring isolation as well|38|
|Both labels on strictly earlier dates|21|
|Both still available after excluding affected reference clips|21|
|Both previously available and component has four slots|0|

The 38 seconds belong to 34 components, the 21 to 18. February 3
and the pair 5560/5561 each account for 15 of those 21. Prior
availability means at least one labelled crop per name. It cannot
establish that those recordings are usable for verification.

|2005 date|Full seconds|Two each isolated|Both past|
|---|---:|---:|---:|
|Jan 23|86|10|0|
|Jan 26|9|0|0|
|Feb 1|36|7|0|
|Feb 2|17|2|2|
|Feb 3|50|15|15|
|Feb 7|13|3|3|
|Feb 17|16|1|1|
|Feb 18|29|0|0|
|Mar 2|1|0|0|

[#2173](https://github.com/DenisSergeevitch/whales2human/pull/2173)
used supplied seven-mark groups and [#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175)
searched bounded intervals. Their support does not imply feasibility
under the [whole-component budget](https://github.com/alitsvin/whales2human/blob/1a94bf6e02b63c2cd1ed1381f9bef03b6682891e/experiments/id-wholebudget-plan.md).
The [four-peak comparison](https://github.com/alitsvin/whales2human/blob/140f761fcfac87968ad800d987c87f5df0b1eb2c/experiments/id-fourreject-plan.md)
requires four issued candidates even to form one proposal.
Longer continuous recordings with at least four full seconds per
component and earlier references on both labels would support a
future test. Changing the budget or pooling across clips would
change the question. Acoustic matching informed the anchors, and
labels do not independently verify physical sources.

## Replay

Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) catalogue
data and Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips)
via [the pooled-lag table](id-pooledlag-features.csv) for catalogue
labels and dates and [#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv)
for clocks and repeated windows. The scorer checks both table hashes
and the S07 1–362 audio digest from [#1519](id_joint.py).
Python 3.11.6 with NumPy 2.3.5. The check independently reconstructs
interval unions, immediate-neighbor isolation and first reference days.

```bash
set -eo pipefail
tmp=$(mktemp -d)
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
a="$tmp/anchors.csv"
python3 -IB experiments/id_namefour.py ../inputs "$a" | cmp - experiments/id-namefour-results.txt
python3 -IB experiments/id_namefour_check.py ../inputs "$a"
git diff --exit-code -- experiments/id-namefour-*.csv
```
