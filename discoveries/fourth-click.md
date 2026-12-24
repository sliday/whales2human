# W04 · By click four, the chance of a longer call changes

Suppose a whale leaves **440 ms** and **400 ms** between its first three clicks. Its average beat is 420 ms. If the next gap takes 105 ms, it has accelerated more sharply than if it takes 150 ms. In Caribbean recordings, the sharper change went with a much higher chance of reaching seven clicks.

## The prediction

Require each of the first two gaps to last at least 220 ms. Require the third to last at least 15 ms and less than 160 ms. Divide gap three by the average of gaps one and two. Call a ratio below one third *sharp* and the rest *mild*. Score whether the annotation reaches seven clicks.

| Sample | Reached seven after sharp | After mild | Matched sharp cases vs expected |
| --- | ---: | ---: | ---: |
| [Dominica development](../SOURCES.md#s01-dominica-dialogues) | 30 / 63 | 18 / 368 | 30 / 63 vs 7.67 |
| [May 2018](../SOURCES.md#s04-may-recordings) | 7 / 11 | 3 / 47 | 4 / 8 vs 1.67 |
| [July birth encounter](../SOURCES.md#s05-birth-encounter) | 10 / 22 | 7 / 607 | 10 / 21 vs 1.67 |
| [Older Dominica, 2005–2012](../SOURCES.md#s01-dominica-dialogues) | 4 / 11 | 6 / 271 | 4 / 7 vs 1 |
| **Caribbean total** | **51 / 107** | **34 / 1,293** | **48 / 99 vs 12** |
| [Main Pacific](../SOURCES.md#s02-pacific-codas) | 9 / 24 | 9 / 87 | 5 / 19 vs 4 |
| [Separate Galápagos sample](../SOURCES.md#s03-galapagos-codas) | 0 / 2 | 0 / 5 | No matches |
| [Historical IDcall annotations](../SOURCES.md#s19-idcall-watkins-and-balearic-codas) | 3 / 10 | 8 / 253 | 3 / 9 vs 0.33; underpowered |
| [Retagged S01 development encounters](../SOURCES.md#s19a-retagged-deployment) | 29 / 62 | 20 / 364 | 29 / 62 vs 7.67; descriptive full-call-label subsets |

For each sharp case, find up to three mild calls from the same date and collection. For each of the first two gaps, the larger value divided by the smaller must be at most 1.15. Rank by summed squared log differences of those two gaps. Sum the peers' fractions reaching seven to get the expected count. Round only after summing.

The [retagged Dominica reanalysis](fourth-click-dominica.md) passed its numeric cross-annotation criteria on the **same S01 development encounters**, not new biological encounters. Its same-repertoire subset gave 13 observed versus 13 expected on 45 cases, but `guy_coda_type` and `decision_tree_coda_type` are assigned from complete codas. These are answer-conditioned descriptive breakdowns, not fair forecasting controls or proof that repertoire explains the advantage.

An [exploratory S28V broad-group check](fourth-click-caribbean-repertoire.md) left the Caribbean transfer unchanged at **7/19 versus 1/3** under both `FVgrp` and `FVgvOLD`, with no changed peer list. Because the restrictions change nothing, they cannot distinguish explanations. S28V lacks per-coda type labels; 6/24 sharp and 23 mild location keys are blank and explicitly flagged.

The [Pacific type breakdown](fourth-click-pacific-repertoire.md) changed the weak remainder from **5/19 versus 4** to **2/14 versus 2**; the broader clan subset remained **4/18 versus 3**. On the same 14 type-matched cases the ordinary reference is **2 versus 1.5**, and only one peer list changes. Types 48/412 always have four clicks and 83/87 always eight, so exact type conditions on the answer and cannot establish a repertoire explanation.

The [birth-encounter context check](fourth-click-birth-context.md) did not attenuate its result: same-`SegmentWhale` controls gave **10/21 versus 1/3**, and same-recording controls **8/18 versus 1/2**. Exact coda type is unlabelled in that source.

A [May 20 subset reanalysis](fourth-click-may20.md) gives **3/9 versus 1/3** under both ordinary and same-tag matching. May 20 is already one of the original two May encounters, so this is not new biological encounter evidence.

## How the conclusion could change

A [robustness check](fourth-click-birth-robust.md) (T-197, [PR #197](https://github.com/DenisSergeevitch/whales2human/pull/197)) finds that leaving out the birth encounter leaves the Caribbean matched result at 38/78 vs 10.33. The manual Dominica development estimate is +0.354 and the automatic birth estimate is +0.397; those encounters used different annotation methods, so inflation stays open.

The Caribbean result uses many calls from one birth encounter. It is an exploratory comparison after inspecting the collections. The small Pacific advantage after matching is a reason to test local recording and repertoire differences. Most sharp Caribbean examples still stop before seven.

**Is it the same call in both oceans?** [Apparently not](fourth-click-tail-opening.md). The 29 Caribbean sevens with this opening continue in one shared rhythm: 19 from outside the launch set and 10 from the older Dominica row above. Other calls with a closely matched third gap come near it too. The 18 Pacific ones do not, and their late gaps are uneven. This may be why the Pacific score is weak.

**Which calls are left out, spelled out later.** This page used to say only that the development sample "excludes disputed duplicate assignments". The two rules below return the published Dominica and May counts ([rebuild from the text](../experiments/from-words/README.md) and its [reviews](https://github.com/DenisSergeevitch/whales2human/pull/1449)):

- **Dominica development:** when a call appears on two tags of one date, the first view in file order stays and the other is left out. Views match if they have the same number of clicks and every gap agrees within 2 ms. This is not the W02 rule, which drops both.
- **May 2018:** the eight worksheets with a blank `Focal` column, so without caller roles, are left out: `sw140b` 7, 8, 28, 30, 31, 33, 36 and 38. This was worked out afterwards from the counts. With them the May row is 7/16 sharp, 4/70 mild and 4/13 matched vs 1.67, and the Caribbean matched result is 48/104 vs 12 ([recount](../experiments/claims-multiplicity/README.md), first reported in [#1449](../experiments/from-words/README.md)).

In the birth encounter the same rebuild finds 609 mild calls instead of 607. The two extra calls have a third gap of exactly 160.0 ms ([recount](../experiments/claims-multiplicity/README.md)).

Row 110 uses a nine-click reconstruction from [WhAM clip 1301](../SOURCES.md#s07-wham-clips). We left out the May file that inspired this comparison, `sw143a_Coda_8`. Later checks suggested at least one apparent seven could combine two shorter calls. We retain the original score and flag the ambiguity.

**Are the sevens merged calls?** On the Dominica development dates, gaps 4–6 of the 30 sharp sevens [repeat across bouts](fourth-click-tails.md) more closely than merges of real neighboring calls. That makes accidental merging an unlikely main source. It does not exclude selective merging or a longer coda type.

**What does the next click add?** On other Caribbean dates, sharp openings with a [fifth click within 130 ms](fourth-click-fifth.md) reached seven in 10 of 15 calls. After a slower fifth click it was 2 of 20. Most of this comes from S28V (7/11 against 1/13). The older Dominica row above gives 3/4 against 1/7. On another team's sheets from 2022–2023 the slow half did not repeat (2/2 against 7/9). The Pacific is unresolved.

**Does the other voice leave room?** In a [follow-up on reused recordings](../theories/failed/fourth-return.md), sharp openings predicted the caller reaching seven on the early dates. Delaying the predicted start of the other voice failed the comparison with shifted cues. On the May dates only one group allowed the labels to move.

**Outside the launch comparison.** On 1981–1995 and 2018–2020 Caribbean recordings outside the published W04 launch comparison, the frozen rule gave 7/19 matched sharp cases reaching seven against 0.33 expected, on nine matched dates, five of them with hits ([T-28](fourth-click-new-encounters.md)). 10 of the 19 cases carry the unit label `UNK`, so the number of independent whale groups is unknown, and the source audio is not public, so a coda-boundary convention is not excluded. The 2018–2020 hits all come from two days of Dominica project files. These are recordings of the same population outside the W04 launch comparison, not a new population; the Mediterranean collection has no eligible openings.

**Do the sevens elsewhere share a rhythm?** Gaps 4–6 of 12 sharp sevens on other dates [match those from Dominica 2014–2015](fourth-click-tail-transfer.md) far better than merged calls do. They are not clearly separated from intact calls of similar tempo. Mild sevens match too. Four of ten birth rows do not fit. Without them the matched birth score is 6/21 vs 1.67.

The [historical IDcall check](fourth-click-idcall.md) preserved PR #28's frozen rules and found the same direction, but one sharp case lacked a peer. Nine matched cases missed the ten-case support floor, so it is not a positive transfer or an independent encounter sample.

[Counts by date and how to add them](../experiments/README.md#fourth-click) · [Test the ending against independent annotations](../theories/current/endings.md) · [Birth-exclusion robustness](fourth-click-birth-robust.md)
