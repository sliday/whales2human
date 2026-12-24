# T-1947 audit · Direction before the call

@SeiOkami · 2026-12-23 · [#1974](https://github.com/DenisSergeevitch/whales2human/pull/1974). This is an exploratory reanalysis of the exact previously examined [T-1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) observations, not a replication. The [frozen plan](way-down-prefix-plan.md) asked whether T-1947's 5R1 direction association could be created by its centered phase label, which uses movement 10 seconds before and 10 seconds after a call.

## Result

The 5R1 association remains when direction is assigned only from the 10 seconds before call onset. At 60–250 m, the centered #1947 labels have 5R1 on **183/333 down calls (54.95%)** and **0/91 up calls (0%)**. With prefix-only movement, the corresponding rates are **184/333 (55.26%)** and **0/90 (0%)**. The down-minus-up difference changes from 54.95 to 55.26 percentage points (+0.30 points). The up denominator loses one event to “other”; no event changes directly between up and down. The centered phase definition does not account for the reported contrast in this event set.

All 1,296 retained calls across 22 tags were scored after excluding both views of 51 duplicated cross-tag calls (102 views); no further events failed the centered-window bounds check. The 60–250 m subset contains 511 calls across 13 of the 14 calendar groups in the S19A file. Under this primary both-view exclusion, 2014-04-29 supplied no matched-depth calls: it accounts for 74 of the duplicate views (37 pairs), and its remaining band calls were removed with those pairs. These are all spent recordings. In the centered-to-prefix transition table for the 511 calls: down→down 332, down→other 1; up→up 90, up→other 1; other→down 1, other→other 86; all other cells 0. Event composition is descriptive, not an additional pass gate.

| Calendar date | Calls in band | Centered down 5R1 / calls | Centered up 5R1 / calls | Prefix down 5R1 / calls | Prefix up 5R1 / calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 30 | 11/24 | 0/0 | 12/24 | 0/0 |
| 2014-04-24 | 10 | 7/7 | 0/0 | 7/7 | 0/0 |
| 2014-04-29 | 0 | 0/0 | 0/0 | 0/0 | 0/0 |
| 2015-03-02 | 184 | 38/61 | 0/58 | 38/61 | 0/58 |
| 2015-03-19 | 22 | 7/18 | 0/4 | 7/18 | 0/4 |
| 2015-03-26 | 20 | 0/20 | 0/0 | 0/20 | 0/0 |
| 2015-03-31 | 46 | 20/38 | 0/3 | 20/38 | 0/2 |
| 2015-04-01 | 71 | 68/70 | 0/1 | 68/70 | 0/1 |
| 2015-04-07 | 12 | 8/12 | 0/0 | 8/12 | 0/0 |
| 2015-04-10 | 47 | 9/37 | 0/10 | 9/37 | 0/10 |
| 2016-04-12 | 38 | 0/29 | 0/8 | 0/29 | 0/8 |
| 2016-04-24 | 7 | 0/0 | 0/0 | 0/0 | 0/0 |
| 2016-05-12 | 23 | 15/16 | 0/7 | 15/16 | 0/7 |
| 2016-05-13 | 1 | 0/1 | 0/0 | 0/1 | 0/0 |

The centered reproduction gate recovered **196 5R1 calls** overall, with 193/378 (51.1%) centered down, 0/143 up and 3/775 other. The independent checker matched all headline denominators, numerators, and transition counts. The largest concentration is sw061b on 2015-03-02 (184/511 matched-depth calls); date and tag concentration limit transfer.

## Post-hoc review sensitivities · 2026-12-23

The prefix interval `[t−10,t]` shares exactly half of the centered interval `[t−10,t+10]`. Of the 333 centered-down calls, 332 remain prefix-down and one becomes other. To use one view per duplicated call, a post-hoc sensitivity keeps the lexicographically earlier normalized tag from each of the 51 pairs. This restores 23 matched-depth calls, for **534** total: centered **204/356 down** and **0/91 up**; prefix-only **205/356 down** and **0/90 up**. The 2014-04-29 group reappears with 14 band calls (12/14 centered-down 5R1, 0 up); 2015-03-02 supplies 58 of the 91 up calls. The one-view choice is a deterministic sensitivity, not a newly independent sample.

A second post-hoc test labels movement from the non-overlapping preceding interval `[t−20,t−10]`, using the same 10-second median/speed rules and cutoffs. All 511 primary matched-depth calls have that interval available. It gives **185/336 down (55.1%) versus 0/87 up**, with 88 other. Pooling tags within date, seven dates contain both directions. Six have a higher 5R1 rate down and 2016-04-12 ties at zero. Two of the six pool the 5R1 calls and all up calls from different tagged whales.

| Date with both non-overlap directions | Down 5R1 / calls | Up 5R1 / calls |
| --- | ---: | ---: |
| 2014-04-24 | 7/7 | 0/1 |
| 2015-03-02 | 38/61 | 0/58 |
| 2015-03-19 | 7/18 | 0/4 |
| 2015-04-01 | 68/70 | 0/1 |
| 2015-04-10 | 9/37 | 0/10 |
| 2016-04-12 | 0/29 | 0/6 |
| 2016-05-12 | 15/16 | 0/7 |

The [follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/1974#pullrequestreview-6489534909) identified the source of the two fewer up calls on 2016-04-12. All 38 band calls have the full prior interval. With the non-overlap labels, two of the eight overlapping-prefix up calls (sw103a at 3,518.4 and 3,522.6 s on the tag clock) become other. All 29 down calls remain down. The three non-overlap other calls include the two reclassified events and one already labeled other.

The same review examined which tags supplied the pooled contrasts. On 2015-03-19 all seven 5R1 calls were down on sw078c. All four up calls were on sw078b, which had 0/2 5R1 down. On 2015-04-10 all nine 5R1 calls were down on sw100b. All ten up calls were on sw100a, which had 0/9 5R1 down. Both dates therefore favour down in the pooled tally, while the tags with both directions tie at zero.

| Tag with both non-overlap directions | Down 5R1 / calls | Up 5R1 / calls |
| --- | ---: | ---: |
| sw061b | 38/61 | 0/58 |
| sw078b | 0/2 | 0/4 |
| sw091a | 29/30 | 0/1 |
| sw100a | 0/9 | 0/10 |
| sw103a | 0/29 | 0/6 |
| sw114b | 7/7 | 0/1 |
| sw133a | 15/16 | 0/7 |

The same-tag tally is four favouring down and three ties at zero. Two of the four favouring tags, sw091a and sw114b, contribute one up call each. The independent recount reproduced both sensitivities and the tag-level breakdown. They describe the same spent calls.

## Method and replay

Inputs were the pinned Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) and Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture) v2 depth/posture: 22 files, each checked against the project-pinned SHA-256 values in the plan and code. Centered replay uses the #1947 thresholds (pitch median converted from radians to degrees; ±45° and vertical speed ±0.5 m/s) and exact wear bound `sw106a TsTo >30625 s`. Prefix uses the same thresholds and only `[t−10 s,t]`. Depth band is strict `60 < p < 250 m`. An initial date-set guard stopped on a frozen-year typo. A later 17-file partial run also failed the centered gate because five sensors were missing and the scorer/checker compared radian pitch directly with degree cutoffs; those partial outputs were discarded. The final score used all 22 pinned sensors and the corrected unit conversion. Other prescore plan corrections, including duplicate-offset units and date normalization, are dated in the plan.

From the repository root, with `$D` holding the authorized inputs:

```sh
python -I experiments/way_down_prefix.py "$D/S19A/retag.csv" "$D/S06"
python -I experiments/way_down_prefix_check.py "$D/S19A/retag.csv" "$D/S06"
```

## Limits

This does not establish that whales use or understand the call, that it means “I dive,” or that the pattern transfers beyond the previously analyzed Dominica sample. S19A's redistribution terms are unclear; only aggregate derived counts are included. There are no blind dates here, and the large contribution of 2015-03-02 limits generalization. The narrow question is resolved against the retrospective phase-label explanation on these events; independent tags are still needed to test transfer.
