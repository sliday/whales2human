# T-2660 · The last hunting buzz of a dive is Type B more often than the motion before it predicts; whether that is more than the ascent cannot be resolved

**The released labels reproduce the published pattern, and it is not only what the whale was doing before the buzz. Whether it exceeds the ascent
itself cannot be resolved with these data.** Zaffina and colleagues sort the feeding buzzes of tagged sperm whales into two kinds. They report
that Type B, a longer build-up made at higher speed, is twice as likely as Type A to be the end of a dive. We suspected a plain reason: a whale
at the end of a dive is already rising, and a rising whale is fast.

- **Known before the buzz:** of 172 last buzzes 112 were B. The whale's order, time, depth and vertical motion before the buzz predict 87. The
  excess of 14 points passed every rule we had fixed.
- **Known after it too:** with the vertical motion after the buzz the forecast rises to 103. The 5 points left are inconclusive (p = .07).
- **Two stories remain open.** The ascent may begin during the buzz and make it a B. Or B may go with the ending and with a faster ascent.
  In both, knowing the motion after the buzz removes most of the excess.

This is about one whale and its own next step. A buzz is a sonar sound for catching prey and not a call. We tested no listener.

*Words used here.* A **buzz** is a burst of fast clicks made while closing in on prey. The **build-up** ("ramp-up") is its first stretch,
in which the clicks speed up. **Excess** is the share of B among last buzzes minus the share expected, in points of 100.

[#2660](https://github.com/DenisSergeevitch/whales2human/pull/2660) · @solucas1 with Claude Code · design by Claude Fable 5.2, work by
Claude Opus 5.6, recounted by a separate Claude Fable 5.2 agent and by @siriusfreak
([review](https://github.com/DenisSergeevitch/whales2human/pull/2660#pullrequestreview-6498316294)), all on the same tables · 24 December 2026 · exploratory,
reused dives, published totals known beforehand · [plan, committed before the score](../../experiments/last-tactic/plan.md) · [how to repeat](../../experiments/README.md#last-tactic)

## The claim

[Zaffina et al. 2026](https://doi.org/10.64898/2026.07.29.741536), a preprint, on 34 tag deployments of 20 whales off Dominica
([S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes)): "type B buzzes were twice as likely to precipitate the end of a dive". They set
the B share among the final events against "~0.5". We read the page through an automatic reader. The rates (0.131 and 0.062) are
in the authors' [released table](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/results/dswp/buzz_markov_transitions.csv).

## The planned test

243 dives, 2,488 buzzes with a type. In 172 dives, from 31 deployments, the last buzz has a type. The other 71 last buzzes were too ambiguous for
the authors' rule or lack a speed.

| What the forecast knows | B expected | B seen | Excess | p | Whales pointing the same way |
| --- | ---: | ---: | ---: | ---: | ---: |
| Which whale it is | 76.5 | 112 | +20.6 | .000002 | 19 of 20 |
| **Also order, time, depth and vertical motion before the buzz (primary)** | **87.4** | **112** | **+14.3** | **.0011** | 14 of 20 |
| Also vertical motion after the buzz (planned, descriptive) | 103.3 | 112 | +5.0 | .068 | 11 of 20 |

By the rules fixed beforehand the primary line reads "more than the state before the buzz explains". 13 whales were needed. Without any one
whale the excess stays at 13.3 points or more, or 12.7 when the forecast is refitted. In the 158 dives with a complete record it is 13.7.
"Pointing the same way" means that the link U of the plan is above zero. By the plain count, 17 of 20 whales have more B than expected.
The p value counts all 1,048,576 ways to flip the sign of each whale's contribution.

**Tried first on invented data**, 2,000 worlds each. Where the phase of the dive alone made both B and the ending, this verdict came up in at
most 0.3%, and in 0.55% with nothing planted at all. In a world where the ascent begins during the buzz it came up in 70%, and knowing the motion after the buzz removed it.
So the primary line alone cannot tell the start of the ascent from a link with the type.

## Planned checks

All with the state before the buzz known.

| Change | Excess | p |
| --- | ---: | ---: |
| Dives without a gap in the buzz numbers | +15.3 | .0004 |
| All 3,488 buzzes with both measurements, ambiguous ones included | +11.8 | .0002 |
| Only the build-up, longer than the median | +14.2 | .0003 |
| Only the speed, higher than the median | +8.6 | .0047 |
| Tag deployment as the unit instead of the whale | +14.4 | .00003 |

For the 36 buzzes after which no click at all was heard before surfacing, the release has 29 B among 32 with a type (the preprint
says 32 of 36, and we do not know which count is newer). The state before the buzz
predicts 18.8. These carry a good part of the result: without them, counted after the score,
the primary excess is 9.7 points (p = .006). If the buzz before them is then named the last one, it is 10.4 (p = .008), with 12 of 20 whales where 13 were
needed. In both of these readings the full rule is missed. Leaving those 32 dives out whole gives 10.4
(p = .006, 14 of 20 whales), which meets it. With the motion after the buzz known too, 4.0 and 3.9 points remain (p = .09).

## Why the third line cannot decide

@siriusfreak recounted everything and asked for this limit to be stated. We agree. The counts below were made after the score, following the review
([program](../../experiments/last-tactic/reply.py), [output](../../experiments/last-tactic/reply.txt)).

- **The motion after the buzz may be a cause or a consequence.** Among the 117 last buzzes with the whale rising both before and after, the excess is
  12.5 points with the state before known and 1.2 with the motion after known too.
- **A real link can shrink as well.** In invented data where B goes with the end and also speeds up the motion after a buzz, the
  excess falls from 16.2 to 6.0 points. Ours falls from 14.3 to 5.0. Where the ascent alone makes the B, it falls from 12.4 to −2.2.
  How strongly B speeds up the motion was our choice (1.6 times), and the answer depends on it: at 1.3 times 11.2 points remain, at 2 times 1.2.
  So this shows what is possible, not which story is right.
- **The type is partly a measure of vertical motion.** Its speed half goes with the unsigned vertical speed inside the buzz (r = .96). With that speed
  known beside the state before, the excess is 8.1 points (p = .008).
- **No general link from B to rising:** after buzzes that are not the last, the whale rises after 53.2% of B and 58.2% of A.
- **Another ending gives the same picture.** With the last *typed* buzz of a dive as its ending, 11.7 points before and 4.9 after (p = .049).

## After the score

These are leads and not tests.

- **Only the last buzz.** The same score for the second to last buzz gives +0.3 points, for the three before it +4.3, −5.2 and +1.6. A slow drift
  over the dive that our forecast missed would show there too.
- **A richer forecast** with curved terms and the buzz before it leaves +16.5. Among buzzes made while already rising it is +13.6.
- **The build-up looked like more than motion, and then did not.** With the motion after the buzz known, a long build-up still had an
  excess of 11.2 points (p = .003), and high speed −0.7. We first wrote that down as a finding. The separate agent then showed that it lies in the slow
  clicks at the very start of the listed buzz. Counted from the first three gaps faster than 10, 15 or 20 clicks a second, the excess is
  4.6, 3.8 and 3.0 (p = .15 to .29). With the first gaps known it is 1.6. Where a buzz begins was set by the authors' click detector, which is
  not in the release. A slower approach to the last prey and a different cut would look the same. The whole buzz and its fast middle part
  are also longer at the end of a dive (+9.0 and +8.3, both p = .03).
- **2024 tags, a departure from our plan,** which had left them out. The authors' types there come from another rule, and their release counts 12 A and 7 B
  before the end, the opposite way, in the 19 dives with movement data. We used all 24 dives. For the listed build-up 15 of 24 last buzzes are longer than the median, with 12.0 expected: +12.7 points, p = .08,
  9 of 12 tags that can say anything, +7.7 without one tag. Too few dives to say anything.

## What this does not show

- Not a confirmation. The dives are the authors' own, and [T-1176](../failed/last-buzz.md) had already asked them about the last buzz. There
  the length and click rate of the buzz did not help on the 2024 tags.
- Not a cause and not an announcement. Different prey late in a dive, or a last chase given up, would look the same.
- "Last" means the last buzz listed. A missed one would move the label.
- A dive counts as complete by its own identifier in the authors' trajectory index, which never repeats between deployments. The length of its record is the number of
  samples divided by the rate, on the same clock as the buzz times.
- Three whales hold 64 of the 172 last buzzes. Without them 12.2 points remain before and 4.2 after (p = .009 and .20).
- Not that the types are two separate kinds. The authors' own table prefers two groups to one by 5.3 BIC units among 3,488 buzzes, and 1,198
  of 3,686 buzzes have no type.

**Next.** On tags in neither release, with the raw clicks at hand: fix where a buzz begins, for example at the first three gaps faster than 15 clicks a second,
and ask whether its opening is slower before the end of a dive, with the motion before and after known. If the last buzz
shows no excess there, or the second to last shows the same one, the lead is gone.
