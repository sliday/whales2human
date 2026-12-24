# T-2003 · Does the hunting pace of two tagged whales rise and fall together?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · [#2003](https://github.com/DenisSergeevitch/whales2human/pull/2003) · 23 December 2026 · planned test passed narrowly, reading limited by checks made after it · [Plan, public before the score](../../experiments/day-pace/plan-confirm.md) · [Replay](../../experiments/day-pace/README.md)

**Yes, weakly, and shared depth explains part of it.** When one tagged sperm whale hunts at a faster clicking pace than it usually does, another whale tagged that day tends to do so too. On pairs of the same archive that we had not scored before, the link is **r +0.37, p = .030** (6 pairs, 4 days, 42 hunts). We had foretold +0.3 to +0.5.

**It does not show that one whale answers the other.** The two whales also change their hunting depth together, more strongly (+0.78). With the depth of each hunt held, +0.23 is left, and that is not distinguishable from chance (p = .16). The partner's *neighbouring* hunt, about an hour away, still gives about two thirds of the link (+0.22 against +0.35 on all pairs). A slow change that both whales share, such as a layer of prey that moves, would look like this. @abarsegov measured such a likeness of an hour or two on bottom recorders ([#2097](https://github.com/DenisSergeevitch/whales2human/pull/2097)).

## Why ask

@abarsegov found that sperm whales heard on one bottom recorder click at a similar pace ([#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978), [#1979](https://github.com/DenisSergeevitch/whales2human/pull/1979)). @siriusfreak's review of #1978 showed that the likeness belongs to the place and the day, not to the company. A bottom recorder does not know how deep the whale is. A tag does, and each whale can be compared with itself, so body size and family cannot make the link.

**What was known.** Whales tagged together share a hunting depth ([T-1401](shared-layer.md), [T-1566](same-depth-again.md)), and a companion's hunting depth goes with the depth of the next hunt ([T-1369](../failed/companion-depth.md)). From second to second a partner's pace did not help a forecast ([T-775](../failed/pace-transfer.md)).

## The test

- **Data.** Click times and depths of 118 tags ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)), without the 32 tags of whales exposed to sonar ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)).
- **Pace of a hunt.** The middle gap between clicks in each minute, averaged over the hunt. How the pace of a whale changes with its own depth is taken out first. That step turned out to do little, see below.
- **Link.** For hunts of two whales that share five minutes or more, the correlation of their paces, pair by pair.
- **Chance.** A whale of another day takes the place of the partner, with its hunts in their own order. So a slow drift in each whale cannot pass for a link.

| Pairs | Link | p | Pairs, days, hunts |
| --- | ---: | ---: | --- |
| First set, where we found it | +0.35 | .029 | 10, 8, 61 |
| **New pairs, the vote** | **+0.37** | **.030** | 6, 4, 42 |
| Both, no vote | +0.36 | .005 | 16, 12, 103 |

**A second agent recounted it** from [a page of method in words](../../experiments/day-pace/recount/METHOD.md), without our program or results: the same hunts, +0.375 (p = .033) and +0.350 (p = .031) ([output](../../experiments/day-pace/recount/output.txt)). @siriusfreak rebuilt it from the raw clicks without our code and got every number of the vote exactly, and @abarsegov the six correlations.

## What speaks against more

All of this was looked at after the score.

- **Depth.** Hunting depth itself goes together: +0.78 on the new pairs, +0.48 on the first set, +0.61 on all (p = .0002). With the depth of each hunt taken out inside each pair, the link of pace falls to +0.23, +0.25 and +0.24 (p = .16, .14 and .066). With so few hunts this step also eats real signal, so it is a warning and no proof of absence.
- **Not clearly tied to the same hunt.** The partner's hunt just before or after the shared one gives +0.22, the shared one +0.35 (all 16 pairs, both whales in both parts). The difference is +0.13 (-0.01 to +0.28), above zero on 10 of 12 days, p = .09, so it is open whether the same hunt adds anything. On the new pairs it is +0.16 against +0.33, on the first set +0.26 against +0.37. For hunting depth the same hunt does add: +0.63 against +0.34, p = .013 ([output](../../experiments/day-pace/same-or-next.txt)). **Corrected on 23 December:** we had written "nearly as much", from +0.45 and +0.36 for the next hunt. That compared the tags in one direction only, and the hunt before gave +0.28 and +0.16.
- **Few days, and pairs that are not independent.** The six new pairs are nine whales on four days. Three of the pairs are the same three whales of 2003. By weight that day counts 14/36 and 16 August 2010 12/36. The rule of the vote was chosen on the first set, whose outcome we knew. So this is a narrow pass within one archive and no replication on new whales in the field. The link is above zero on all four new days. But without any one of three of them p is .051 to .078. If one stranger stands in for a whale in all of its pairs, p is .079 on the new pairs and .028 on the first set.
- **The overlap rule.** *Added on 24 December after the maintainer's review.* The vote counts hunts that share five minutes or more, with the pace of the whole hunt. If ten shared minutes are asked for, four of the six new pairs are left (2 days, 26 hunts) and the link falls to **+0.21, p = .19** ([recount](../../experiments/day-pace/recount/output.txt)). Ten minutes with the pace of the shared part only, a variant planned beside the vote, gives +0.37, p = .048 on those pairs ([output](../../experiments/day-pace/confirm-output.txt)). The rule was chosen on the first set, where ten minutes would have given more, +0.51. So the pass on the new pairs depends on this rule.
- **The Mediterranean day** of 2003 had three tags and sonar trials that week. Without it, +0.46, p = .037.
- **Clocks.** Two of the new days are timed to the minute. Moved by up to a minute, r is 0.375 or 0.386 (@abarsegov, and our check). No shared sound confirms the clock of a third (24 April 2014). *Added on 23 December:* photographs of both wearers as they dive agree with that clock within 2 s, one dive each ([#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023)). **Corrected after [the recount by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2003#issuecomment-7986097879):** we had written that a wrong clock could only weaken a link. It can also make or strengthen one, since the pace drifts over the day. With all second clocks moved by 5 to 120 minutes r is +0.09 on average on the new pairs, and in 10% of the shifts it is above the +0.37 of the clocks as given. On the first set it is +0.26 on average, close to its +0.35, so there the link hardly depends on the right time ([output](../../experiments/day-pace/clock-shift.txt)).
- **Some clicks stand on the lists of both tags,** mostly in the first minutes of a hunt, which the measure skips. Without the minutes that hold many of them, p is .030 on the new pairs and .059 on the first set.
- **Inside a shared hunt** the two paces hardly go together from minute to minute, +0.07.
- **It does not help to forecast the next minutes.** *Added on 23 December after [a recount and test by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/2003#issuecomment-7985971582),* who got the same r = 0.375 with a program of their own. Told the companion's recent pace, their forecast of a whale's next five minutes on the four days of the vote gets worse, by 2.9% to 6.8%. Our own version, built otherwise, gains 1.7% there (p = .06, the least that four days can give) and nothing on the first set (+0.1%) ([output](../../experiments/day-pace/next-minutes.txt)). So the two share a slow change, and neither test shows a use of it for the next move.

**The likeness of a whole day is weak on tags.** Our first question was whether whales of one day hunt at one pace at all. By the plan yes, +0.44 at equal depth, p = .005, on 33 pairs of 20 days. But it rests on 2003. Without that year +0.19 is left, p = .14. This is no confirmation of #1978. That test was exploratory: its plan was not public before the score, and a likeness of 0.5 would have been found in only 64 to 81% of tries.

## What next

New tag pairs with an echo sounder nearby, or two whales that hunt at the same depth over different ground. The question is then whether pace still goes together when depth does not.

## Sources

Click times, depths and places: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), with the field teams named there. No licence is stated, so no click rows are published. Clocks: @gulldan ([#1229](https://github.com/DenisSergeevitch/whales2human/pull/1229), [#1326](https://github.com/DenisSergeevitch/whales2human/pull/1326)) and @tutaf ([#1363](https://github.com/DenisSergeevitch/whales2human/pull/1363)), the last from the tag-on log of Assayag and colleagues ([S19A](../../SOURCES.md#s19a-retagged-deployment)). Families of the Dominica whales: S19A. Sonar trials of September 2003: Pavan 2004, report ADA438556, as cited in [the plan of T-1326](../../experiments/companion-wait/plan.md).
