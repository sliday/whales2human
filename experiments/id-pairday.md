# The late J contrast has no common receiver

[Plan 96089fae9](id-pairday-plan.md) · [Secondary plan 944b28c21](id-pairday-overlap-plan.md) · [Code](id_pairday.py) · [Late support](id-pairday-late.csv) · [Historical checks](id-pairday-historical.csv) · [Counts](id-pairday.txt)

**No strict late comparison.** Among 347 late S01 calls whose names already have earlier same-unit/type/count templates through 2010, the only same-day pair is J 1+1+3 on April 10, 2015. The 37 calls of 5979 on sw100b and 25 of 5981 on sw100a have consistent focal metadata. They share neither a tag nor a REC. Even projecting complementary [clock-supported views](id-retag.md) supplies no common tag. Each of the 21 S19A tags and 144 REC values with a nonplaceholder positive ID has only one such ID across all types. A comparison on these two deployments cannot rule out tag recognition.

## Historical channel control

The [S07 sequence subset](id-sequence.md) offers 29 same-component pairs with different names and matching unit/type/count. Twelve pairs have earlier qualifying S01 histories for both names. All 12 share at least 50 ms of identical mono samples directly. **Zero have disjoint coda spans** under the half-second padding rule with 25 ms guards. The historical screen covers the available linked clips, not every S01 recording.

After seeing this support limit, we froze a channel-only comparison on the 12 overlapping F 1+1+3 pairs. Six pairs allow the same marked sample for both names. The other six have no overlapping 441-sample windows under any tied mark sets. The single-channel test prevents using a different receiver for each label within a pair. It cannot verify the separation of interleaved calls, acoustic source, annotation independence or propagation.

| Same channel | Pairs | Dates | Shape paired | Duration paired | Shape separate | Duration separate |
|---|---:|---:|---:|---:|---:|---:|
| All overlapping spans |12|4|12/12|5/12|14/24|16/24|
| Also separate click windows |6|3|6/6|3/6|6/12|8/12|

On the six with separate windows shape always assigns the two labels correctly when required to use one of each. Given individual calls, it gets only one of each pair right. With equal dates the paired comparison is 100% versus 66.67%, and separate choices are 50% versus 66.67%. These few selected cases do not establish transferable identity recognition.

Use earlier daily mean templates of S01 gap shares or duration with equal days per name. The lower total squared distance wins and the equivalent dot product verifies each pair. The source archives [S01](../SOURCES.md#s01-dominica-dialogues), [S19A](../SOURCES.md#s19a-retagged-deployment) and [S58B](../SOURCES.md#s58b-spectral-labels) reuse annotations. No deployment name was assigned as a source. Further evaluation requires calls from independently localized animals on a common channel with separate events.

Use the inventory in this branch and save the [derived mark sets](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markambiguity-sets.csv) as `../inputs/id-markambiguity-sets.csv`. The script checks the digest. Install NumPy and soundfile and place [S07](../SOURCES.md#s07-wham-clips) clips 1–362 and 777–816 in `../inputs/S07/` as numbered WAV files.

```sh
python3 -IB experiments/id_pairday.py ../inputs experiments/id_paircoverage.py ../inputs/id-markambiguity-sets.csv | diff - experiments/id-pairday.txt
git diff --exit-code -- 'experiments/id-pairday-*.csv'
```
