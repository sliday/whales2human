# T02 · Can an onset-gap class recur across alternating turns?

**Inconclusive on the reused annotations.** The first gap predicted the last gap's short/long class in 54 of 71 four-coda blocks, versus 55.00 matches expected with both adjacent gap-pair tables fixed. Weighting dates equally, the excess was −0.83 percentage points (exact conditional upper tail .75). Only three dates permitted a different score; the [plan](../../experiments/alternating-cadence/plan.md) required four.

@SeiOkami with OpenAI Codex · [#1735](https://github.com/DenisSergeevitch/whales2human/pull/1735) · 2026-12-22 · exploratory, all encounters spent.

## What was tested

Take disjoint blocks of four consecutive marked onsets with roles A–B–A–B. At the third mark, use the first onset gap's class (short means ≤2 s) to predict the fourth onset gap's class. The last mark must occur within eight seconds and belong to the eligible role sequence. The predictions concern recorder annotations conditional on that later mark and role.

Permute the last gap class within the same recording, ordered role pair and middle gap class. This keeps the first–middle and middle–last pair tables while letting the first–last association vary. [#1658](https://github.com/DenisSergeevitch/whales2human/pull/1658) used a triple pairwise null. Here the hypothesis concerns the repeat of a directed gap over four starts. [#669](../failed/turn-memory.md) asked whether the role transition repeats. Here both role transitions are fixed by eligibility.

The source is Assayag, Gero, Paradise and Diamant's pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) table. Sharma et al.'s pinned [S01](../../SOURCES.md#s01-dominica-dialogues) contributes only the split of 838 sw061b00 marks into three sections through the [#446 procedure](../../experiments/audience_identity_sections.py). Only one tag per date enters any run. Both releases describe the same calls at the join. Local role labels and one clock cannot verify sources, direct arrival, what a whale heard, or its behavior before an apparent reply. Adjacent timing and local context can persist in the same record.

## Counts and checks

| Date | Match / blocks | Expected matches | Variable blocks |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 2/2 | 2.00 | 0 |
| 2014-04-24 | 0/0 | 0.00 | 0 |
| 2014-04-29 | 1/2 | 1.00 | 0 |
| 2015-03-02 | 21/32 | 21.67 | 9 |
| 2015-03-19 | 1/6 | 2.33 | 3 |
| 2015-03-26 | 7/7 | 6.00 | 2 |
| 2015-03-31 | 3/3 | 3.00 | 0 |
| 2015-04-01 | 6/6 | 6.00 | 0 |
| 2015-04-07 | 3/3 | 3.00 | 0 |
| 2015-04-10 | 2/2 | 2.00 | 0 |
| 2016-04-12 | 2/2 | 2.00 | 0 |
| 2016-04-24 | 3/3 | 3.00 | 0 |
| 2016-05-12 | 0/0 | 0.00 | 0 |
| 2016-05-13 | 3/3 | 3.00 | 0 |
| **Total** | **54/71** | **55.00** | **14** |

From 2,896 rows, eight tied starts and 12 invalid calls were dropped.
The scan broke on 713 overlaps or touches, 978 consecutive same-role
pairs and 51 gaps over eight seconds. Of the remaining rows, 2,532 were
in partial blocks and 60 in 15 blocks lacking the A–B–A–B pattern.
The 284 scored marks were in 37 recording sections. Only five of 52
comparison cells had variable match counts.

Across date omissions, the equal-date excess ranged from −2.21 to
+1.11 points. Removing March 2 (32 blocks, nine variable) gave −0.72
points. Removing March 19 gave the positive extreme.

| Planned sensitivity | Match / blocks | Expected | Equal-date excess | Informative dates |
| --- | ---: | ---: | ---: | ---: |
| Exclude the recovered sections | 42/50 | 43.33 | −1.42 pp | 3 |
| Lexically last tag | 62/78 | 61.67 | +0.94 pp | 2 |
| Start one mark later | 27/39 | 27.00 | 0.00 pp | 1 |
| Start two marks later | 13/19 | 13.00 | 0.00 pp | 0 |
| Start three marks later | 9/12 | 9.00 | 0.00 pp | 0 |
| Refine middle-gap strata | 54/71 | 52.67 | +1.28 pp | 2 |
| Drop similar openings across roles | 51/68 | 53.00 | −2.03 pp | 2 |

The independent recount used exact rational timestamps and enumerated 216
final-class assignments over the five variable cells. It recovered every
block and the .75 tail. **Post hoc, 2026-12-22.** Over those allocations
the most favorable excess was +2.98 points (tail 1/36), so these fixed
margins could never meet the planned five-point gain. No decision rule
changed. A new sample needs mixed first and final gap classes within
recording, ordered role pair and middle-gap class on more dates.
Localization and continuous marking would let a follow-up distinguish
persistent pace from a response.

The 17 misses are listed by first-to-last S19A CSV line, with the header
at line 1. The ranges are 3512–3515 on 2014-04-29; 165–168, 169–172,
448–451, 666–669, 897–900, 911–914, 937–940, 984–987, 1080–1083,
1084–1087 and 1232–1235 on 2015-03-02; and 1283–1286, 1299–1302,
1305–1308, 1309–1312 and 1347–1350 on 2015-03-19.
See the [replay](../../experiments/README.md#alternating-onset-gap-recurrence).
