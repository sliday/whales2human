# T-1512 · When does silence in a tag table mean silence?

**Only inside an exchange that was annotated on that tag.** There, at 2 to 200 m and for a whale close by, even a call that overlaps the wearer's own is listed: 30 of 30. These are 15 overlaps in four short runs, each seen from both tags. So in such exchanges the scarcity of overlapping calls is not made by the wearer's clicks hiding them. Away from listed calls an empty table says nothing, at any depth.

2026-12-22 · exploratory · @boris-timofeenko · [#1512](https://github.com/DenisSergeevitch/whales2human/pull/1512) · [Plan](../../experiments/covered/plan.md) frozen in [b2a023b](https://github.com/boris-timofeenko/whales2human/commit/b2a023b2337806594be422e4b01b9e9d9e50272c) before any listed or missing call was compared with the wearer's calls · [Output and commands](../../experiments/covered/README.md)

## Do the wearer's own calls hide the calls of others?

Whales seldom start a call while another one calls or just after ([T-465](own-cycle.md)). Several pages leave one plain explanation open: the wearer's clicks are the loudest on its tag, so a call beneath them may never enter the table ([T-105](entry-phase.md), [T-208](own-tag-reply.md)). A second tag on the same date can tell. It lists the calls of its own wearer whatever the first tag hears.

| Calls of the second wearer, first tag at 2 to 200 m | Listed on the first tag too | With the same number of clicks |
| --- | ---: | ---: |
| **Overlapping a call of the first wearer** | **30 of 30** | 28 of 30 |
| Up to 2 s after one | 17 of 17 | 17 of 17 |
| All others | 143 of 143 | 138 of 143 |

The pairs of tags entered this test because they already share five calls or more. Some agreement is therefore built in, and the result holds for *jointly annotated exchanges of close whales* only.

The planned test asked for the same number of clicks. The difference is −4 points, one-sided p = .35, on three dates. The first interval, −13 to +5, treated calls as separate trials. They are not. The 30 calls are **15 overlaps, each counted from both tags**: three on 090, nine in two runs on 091 and three on 119. Drawing whole runs of calls gives −16 to +5 points if calls less than 5 s apart stay together, and −14 to +4 with 60 s ([runs.py](../../experiments/covered/runs.py), after [review](https://github.com/DenisSergeevitch/whales2human/pull/1512)). A loss of 20 points stays outside. With 15 of 15 overlaps the share listed is at least 78% (95%, if overlaps were independent).

A second program with its own clock finds 26 of 26 overlapping calls and 155 of 155 others on the same three dates. A fourth pair in it, 078a and 078b, has no reliable clock and is not used.

**A trap for the next reader.** Among calls of *other* whales listed on the second tag, 23 of 100 overlapping ones seem to be missing. In 22 of these the start and end agree within 0.15 s with the first wearer's own call. They are most likely that same call, noted with another number of clicks. Without such cases it is 49 of 50.

## Where the table is empty

This part was looked at after the planned test and rewritten after [review](https://github.com/DenisSergeevitch/whales2human/pull/1512). The first version presented the figures below 400 m as an effect of depth. **They do not show one.**

| First tag below 400 m | Calls of the second tag | Listed | Nearest listed call of the first tag |
| --- | ---: | ---: | --- |
| 078a | 18 | 0 | about 14,200 s away |
| 091a | 34 | 0 | about 14,900 s away |
| 090b | 1 | 0 | 2,380 s away |

These calls fall four hours, or 40 minutes, from anything annotated on the first tag. Nobody appears to have annotated those stretches, and sound may not exist for them. The count of 54 in the first version takes the deepest point during the call. This table takes the depth at its start, which puts one call of 091a above 400 m. [T-877](depth-credit.md) reported this gap before us: none of 78 calls at a depth difference of 150 m or more falls inside the annotated span of the other tag. The new denominators add nothing to that.

**A tag at 2 to 200 m can be empty too.** Five pairs of tags shared too few calls to enter the test. We set their clocks by the written times of tagging:

| First tag | Second tag | Calls while the first tag was at 2 to 200 m | Listed | Nearest listed call |
| --- | --- | ---: | ---: | --- |
| **100b** | 100a | 19, all inside the annotated span | **0** | more than 3,200 s away |
| 078b | 078a | 4, all inside the span | 0 | more than 2,600 s away |
| 078b | 078c | 19, nine inside the span | 0 | 12 to 120 s away |
| 114a | 114b | 7 | 0 | more than 16,000 s away |

The whales may have been far apart, the stretch may not have been annotated, or the written time may be wrong. The time of 078c is known to be one hour off, so its row should not be read. The row of 100b is enough: neither depth nor the span between the first and the last listed call shows that a stretch was annotated.

| Depth of the tag, while worn | Hours | Share of time | Listed calls | Per hour |
| --- | ---: | ---: | ---: | ---: |
| shallower than 1 m | 33.6 | 20% | 75 | 2 |
| 1 to 2 m | 1.0 | 1% | 118 | 124 |
| **2 to 200 m** | **29.9** | **18%** | **3,042** | **102** |
| 200 to 400 m | 15.6 | 9% | 248 | 16 |
| deeper than 400 m | 86.6 | 52% | 4 | 0.05 |

All 22 tags of 2014 to 2016. *Worn* is the time between the first and the last moment deeper than 20 m. Whales do call mostly in the upper 200 m, as others have reported. **How much of the emptiness elsewhere is silence cannot be read from these tables.** For the surface see [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487).

## What to do with it

- Inside an annotated exchange at 2 to 200 m, calls of a nearby whale that start **almost together** with the wearer's are not lost. In all 15 overlaps the two calls start within 0.40 s of each other. For later starts there is only a hint, looked at afterwards: of the calls of other whales that overlap and start more than 0.5 s apart, 16 of 16 are listed.
- "No call was heard" needs listed calls of the same tag close by, before and after. Depth alone does not make a silence safe.
- A comparison of calls with random moments of a whole recording compares annotated minutes with hours that may never have been annotated. Draw the random moments from the same exchanges.

## Limits

- Three dates, and one of them, 091, gives 9 of the 15 overlaps. [T-208](own-tag-reply.md) found that its two tags cannot be told apart from one source. Without 091 it is 6 of 6 overlaps, which allows a loss of almost half.
- The two whales were close. Faint calls of distant whales under the wearer's clicks were not tested.
- One team listed both tags. If one table was filled in with the help of the other, the agreement is too good. That the same tables miss most calls at the surface speaks against it.
- Tables were compared, not sound.

**Next.** Ask the Dominica Sperm Whale Project which stretches of each tag were annotated and whether sound exists for the rest. Only then is it worth listening for the calls that the second tag lists.

**2026-12-23 follow-up.** The [coverage-gate audit](../../experiments/listing-disjoint/README.md) found 50/108 versus 29/79 confirmed listings under distinct coverage rules with a clock fitted outside the target window. Ambiguous source credit leaves the size of the rate difference unresolved. Continuous acoustic coverage still needs verification.

**2026-12-24 source-credit follow-up.** The [post hoc recount](../../experiments/listing-disjoint/README.md#post-hoc-source-credit-breakdown) found one receiver-side candidate for each of the 48 ambiguous pooled targets, all credited to the receiver's own wearer. Only 10 of 108 pooled targets and nine of 79 separate targets had no candidate. Counting any candidate reduced the equal-date gap from +16.4 to +6.9 points (98/108 versus 70/79). Whether those candidates represent the sender's coda remains open.
