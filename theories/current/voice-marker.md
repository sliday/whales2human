# T-71 · Voice marker · Does each whale's pulse interval confirm who made the call?

**Question.** Every recipient test so far treats role `1` on a tag as the whale wearing that tag. Does a physical voice marker, the inter-pulse interval (IPI), confirm that label?

**Short answer.** The planned test was **inconclusive**: only 8 calls could be scored, and all 8 agreed with the label. Two things matter more. The same whale's interval tends to be similar across deployments. It also **gives evidence of a possible caller mismatch**: 13 doubly credited calls on two dates lie nearer one wearer's signature in both tag views (a 14th splits), and two of the 45 [W02](../../discoveries/dive.md) trips lie nearer another whale's interval than the labelled wearer's. It cannot settle the 37 double credits of 29 April 2014.

## Why a pulse interval can point to a caller

Each sperm whale click is a short train of pulses. The gap between pulses comes from sound bouncing inside the head, so it scales with head length. It stays stable for one animal and differs between animals of different size. The [Assayag et al. table](../../SOURCES.md#s19a-retagged-deployment) gives an IPI for each click of 3,933 codas recorded on 22 tag deployments of named Dominica whales. We take the median click IPI of each coda.

This is an audit of who made each call, not a test of a listener. It decides whether the listener tests in this repository rest on a supported premise. [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) showed that some calls carry role `1` on two tags at once. It could not say which credit was wrong.

## The planned test

The [plan](../../experiments/ipi-roles-plan.md) was frozen in commit `692c054` before any IPI distribution was computed. A call heard on two tags on the same day was linked without roles or IPI. The link required the same number of clicks, every gap within 2 ms, and a consistent clock offset between the two tags. 329 links resulted. Shifting the offset by 30 s leaves none. Then we asked whether the IPI measured on the *other* tag was closer to the labelled wearer's usual IPI than to the second wearer's.

| Check | Result | Planned decision |
| --- | --- | --- |
| P2 · far-view IPI closer to the labelled wearer | **8/8** (Wilson 95 % 68–100 %), all on 19 March 2015 | **Inconclusive**: fewer than 20 calls could discriminate |
| P3 · same whale on different deployments | 8 pairs from 4 whales, 0.000–0.058 ms apart; different whales: median 0.254 ms, 10th percentile 0.058 ms | **Inconclusive by a tie**: 7/8 strictly below the 10th percentile (8/8 with the inclusive convention), none above the median |
| Recording geometry | Own tag minus other tag: median +0.017 ms over 171 links, about two samples | Below the 0.10 ms trigger, no correction |
| P1 · focal codas near their tag's signature (descriptive) | 1,290/1,406 | Not used for the verdict |

The planned test failed to discriminate for a biological reason. Whales tagged on the same day often have almost the same IPI: SALLY and TBB differ by 0.017 ms, PINCHY and FORK by 0.12 ms, TBB and SAM by 0.18 ms. The planned rule required 0.20 ms.

## What we found afterwards (exploratory)

The checks below were chosen after seeing the planned result. Three independent reviewers, each with a different angle, tried to refute them. Their objections narrowed the claims to what follows.

**Returning whales tend to have similar intervals.** Shuffling names over the 18 named signatures never matched the observed mean same-whale difference of 0.025 ms in 20,000 permutations. That tests average similarity within whales, not identification of an individual: signatures of different whales overlap, so assigning a call to a particular whale needs a separate assignment test. About 10 % of different-whale pairs lie within 0.058 ms, for example ATWOOD and SAM, or FRUIT and SOURSOP on the same day.

**Of fourteen double credits, thirteen lie closer to one wearer's signature in both views, and one splits.** A call labelled as the wearer on both tags must be wrong at least once. The voice suggests which credit is more plausible; it cannot exclude an individual, because signatures of different whales can lie within 0.06 ms of each other. The count depends on the signature estimator. With **single-credit** signatures (focal codas not credited on the other tag, `ipi_roles.py`, E4): on 31 March, 7 pairs are nearer PINCHY in both views and 1 splits (S19A rows 2227/2514, header = 1: 3.3667 ms is nearer FORK's 3.3000, 3.4333 ms nearer PINCHY's 3.4417). On 1 April, all 6 are nearer SAM. With the original **all-focal** signatures, 31 March gives 6 concordant pairs and 2 split.

| Date | Double credits | IPI on both tags | Known voices | Reading |
| --- | ---: | --- | --- | --- |
| 31 Mar 2015 | 8 | 3.37–3.52 ms | PINCHY 3.44; FORK 3.27 and 3.32 on two other deployments | 7 nearer PINCHY than FORK in both views, 1 split (single-credit signatures) |
| 1 Apr 2015 | 6, in one 22 s bout | 3.08–3.16 ms | TBB 2.92 on three deployments; SAM 3.09 | All 6 nearer SAM than TBB in both views; a third whale near 3.1 ms is not excluded |
| 29 Apr 2014 | 37 | 2.78–3.03 ms | TBB 2.92; SALLY has no other deployment | **Unresolved.** The calls match TBB, but SALLY's own voice is unknown |

On 29 April, SALLY's 22 singly credited codas form at least two clusters (about 3.32 ms and 2.98–3.30 ms). If her true voice were near 2.92 ms, the double credits would lie as close to her as to TBB, and her other "own" codas would lie nearer someone else's interval. Overlapping signatures cannot assign these calls to an individual either way. The wearer label on that tag is uncertain, and the data cannot resolve it.

**Two launch trips show a possible caller mismatch.** W02 rows 2100 and 2152 (S01 row numbers, header = row 1) are credited to PINCHY on 31 March 2015. Their IPIs are 3.30 and 3.26 ms on her tag, and 3.33 and 3.26 ms on FORK's tag. Only 6 of PINCHY's 134 singly credited codas are at or below 3.30 ms. Nearby on her tag, codas near 3.28 ms alternate with codas near 3.44 ms a few seconds apart, so this is not drift. The voice fits FORK or an untagged whale of similar size better than PINCHY. Six of PINCHY's own singly credited codas are as low, so the labelled whale cannot be excluded with certainty. FORK's own tag marks both calls as another whale's. Row 2100 is one of W02's fast openings followed by a long dive. As a sensitivity analysis only, removing both rows would leave W02 at 40/43 sound hits; the launch result is unchanged. If FORK was the caller, the event would pair one whale's call with *another* whale's dive, which is the question of [T01](dive-intention.md). We cannot claim that from this evidence.

**Side observation.** On 31 March and 19 March 2015 the fitted clock offsets differ from the tag-on times in the table by exactly 3,600 s. One tag's start time in that metadata is probably an hour off. The links do not use it.

## What this means for listener tests

Use role `1` as a caller identity only where the voice agrees. Before scoring a listener response, drop or flag calls whose IPI is more than about 0.10 ms from the wearer's signature, measured on singly credited codas. Count separately every call credited on two tags. On 29 April 2014, treat the wearer label as unreliable for both tags. The marker cannot replace the labels where two candidate whales are within 0.10 ms of each other.

## Proposed next test

1. Freeze this rule: signature = median IPI of singly credited focal codas, with at least 10 codas. A call disagrees if it is more than 0.10 ms from the labelled wearer and closer to another candidate whose signature is more than 0.10 ms away.
2. Apply it unchanged to deployments not in this table. Examples are the 2018 Gubnitsky and Diamant tag recordings ([S04](../../SOURCES.md#s04-may-recordings)) or raw DSWP tag audio. Measure IPI there yourself from the waveform.
3. Prediction: at least 90 % of singly credited focal codas agree; double credits resolve to one wearer in both views. If the rule fails there, use waveform direction or tag acceleration (the flutter a whale's own click produces on its tag) instead of IPI.

**A check with names from photographs, 24 December 2026.** [T-2547](../failed/photo-names.md) named 62 recordings of hunting clicks by the tail photographed just before. The nearest pulse interval gave the right whale in 48% of 32 scored dives, against 30% for shuffled names (p = .084, not shown). The test was too weak to refute the marker. For 13 of 14 tags the wearer's codas read higher than the clicks after its photographed dives, by 0.01 to 0.24 ms. So do not mix the two without a check.

**What would change our minds.** IPI read independently from raw audio that disagrees with the table values. Or a second deployment of SALLY at about 2.92 ms, which would return the 29 April double credits to her.

[Plan](../../experiments/ipi-roles-plan.md) · [Replay](../../experiments/README.md#voice-marker-audit) · [Log](../../LOG.md) · [Sources](../../SOURCES.md#s19a-retagged-deployment)
