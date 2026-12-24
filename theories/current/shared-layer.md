# T-1401 · Do whales share a hunting depth because the food is there, or because they are together?

**Undecided.** Whales that we took for companions drift in hunting depth together (agreement +.36, where 1 is full and 0 is none, p = .015). For whales that are apart this is not shown (+.10, p = .30).
But the pairs apart are too few to say that the two groups differ.

**Corrected on 23 December 2026 in [#2040](https://github.com/DenisSergeevitch/whales2human/pull/2040): nine of these tags were on whales exposed to sonar**, and the page did not say so. They are all of our tags off Norway: 241a/b, which holds 73% of the weight of +.36, and every pair with a measured distance.
Without them the companions still agree (+.55), but no pair at a known distance is left. **So the question of the title was not tested here on whales without known sonar** ([below](#without-the-whales-exposed-to-sonar)). We then asked it of [other whales, with GPS](far-drift.md): a group agrees again (+.55), and whales kilometres apart do not (+.02 in April).

**In warm water the agreement is stronger: +.55 on 14 pairs (p = .0001).** One pair off Norway holds 73% of the weight of +.36 and hides this.

**On the way we found a trap.** Whales in warm water hunt shallower and shallower as the tag record goes on, by about 13 m per hour, on 11 of 13 dates (p = .023). So two whales
that never met can look linked in depth.

@katymyk with Claude Opus 5.6 through Claude Code · [#1401](https://github.com/DenisSergeevitch/whales2human/pull/1401) · follows [T-1369](../failed/companion-depth.md)
· [plan](../../experiments/shared-layer/plan.md), [committed before the score](https://github.com/katymyk/whales2human/commit/1a21df20b02b46fd858a733067f387820f2ef4bd), locally until this PR
· [score](../../experiments/shared-layer/output.txt) · [checks](../../experiments/shared-layer/checks.txt) · [replay](../../experiments/README.md#a-shared-hunting-depth).
Exploratory: every date was used here before.

## The test

[T-1369](../failed/companion-depth.md) found that whales of one day share a depth that drifts. A layer of prey that rises and sinks over a wide area would move distant whales alike too. Whales that only keep together would
agree when near and not when apart.

| Pairs, by [click times and depths](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) | Agreement | p | By date |
| --- | ---: | ---: | --- |
| Together, 15 pairs, 11 dates | **+.36** | .015 | 95% +.29 to +.77 |
| of these, 241a/b off Norway, exposed to sonar | +.29 | .12 | one date, 73% of the weight |
| of these, 14 pairs in warm water | **+.55** | .0001 | |
| Apart, 7 of 10 pairs, 4 dates | +.10 | .30 | +.87, +.05, +.14, +.02 |
| of these, 4 pairs off Norway, 5 to 65 km apart, exposed to sonar | +.07 | .36 | +.14, +.02, 96% of the weight |
| of these, 3 pairs in warm water, distance not measured | +.80 | .015 | +.87, +.05 |
| Difference | | | 95% -.43 to +.67 |

The four dates apart are 24 April 2014, 19 March 2015, 5 July 2017 and 12 September 2019. The last two hold 96% of the weight. Weight on this page is always a pair's or a date's share of the divisor of the score. The program also prints an interval for Apart, +.02 to +.80. It cannot reach zero, because all four dates are above it, so do not read it as evidence.

Each hunt is compared with its own whale's mean of the day, for hunts of two whales that overlap by five minutes or more. Chance turns each whale's depths round within its day. The plan asked for a clear difference to say "together" and for a
yes in Apart to say "a wide layer". Neither happened.

**Within one region these pairs do not show that being together adds agreement.** Off Norway the pair together has +.29 and the four pairs apart +.07. In warm water it is the other way round: +.55 on 14 pairs together, +.80 on three apart. We made no test of the difference by region, and one pair and three pairs could not decide one. @sergey-nechaev pointed to the regions [in review](https://github.com/DenisSergeevitch/whales2human/pull/1401#issuecomment-7956066739). Our first wording said that pairs together do not agree more in either region, which is false off Norway, as @siriusfreak [found](https://github.com/DenisSergeevitch/whales2human/pull/2040#issuecomment-7988403812). So +.55 says that warm-water whales of one day agree. It does not say that being near matters.

**The divisor.** The plan says "the same sum of sizes". The program divides, for each pair, by the root of the product of the two weighted sums of squares. With the plain sum of the sizes of the products the score is +.41 (p .04) and +.18 (p .29), and the verdict is the same.

**A weak no.** If two distant whales had half of their drift in common, Apart would have passed in 54 to 60% of tries. Three of its ten pairs had fewer than three matched hunts.

## Without the whales exposed to sonar

The click table holds 32 tags of whales that were exposed to sonar at some time while they wore the tag, and does not mark them. @siriusfreak and @boris-timofeenko found this ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)).
We took their list and did not read the authors' own table again. One sonar can move two whales at once, and our score would call that a shared depth. We wrote a [plan](../../experiments/shared-layer/sonar-plan.md) and [recounted](../../experiments/shared-layer/no_sonar.txt).

| Pairs without an exposed tag | Agreement | p | Each pair the same |
| --- | ---: | ---: | ---: |
| Together, 14 pairs, 10 dates | **+.55** | .0001 | +.52 |
| Apart, 3 pairs, 2 dates | +.80 | .015 | +.39 (p .11) |
| Difference, 95% by date | -.25 | | -.53 to +.69 |

- **By the letter of our first rule this reads "a wide layer".** We do not take it. The three pairs were known before this recount, nobody measured their distance, and the result is one pair: without 114a/b it is +.05 (p .46), and without the course of the day +.69 (p .06).
- **241a/b tells little without sonar.** The first run of 29 August 2019 began at 16:43 UTC ([S164F](../../SOURCES.md#s164f-double-deployments), Table 3.4). Of its 25 matches 21 lie wholly after that (+.31, p .10) and three before (+.19, p .39).
- **This shows no effect of sonar.** The exposed whales are males of another sea and other years. An unmarked tag means that no exposure is known.

## Were the companions near each other?

@yesetsissenov asked this [in review](https://github.com/DenisSergeevitch/whales2human/pull/1401). Our plan put pairs together because the clicks of one whale are on the other's list. **In this table that does not show for seven of the 15 pairs**: they
share no more clicks than 60 wrong clocks give ([count](../../experiments/shared-layer/near.txt)).

| Pairs | What we know | Agreement | Each pair the same |
| --- | --- | ---: | ---: |
| 119a/b, 061b/c, 078c/d, 090a/b, 091a/b, 241a/b | More shared clicks than any wrong clock | +.33 (p .07) | +.61 (p .0004) |
| with 140a/b and 215a/b | Well above the usual wrong clock, not above every one | +.32 (p .06) | +.50 (p .0009) |
| 254a/b/c, 222a/b, 228a/b, 078a/c, 078a/d | No more than wrong clocks | +.58 (p .002) | +.50 (p .009) |

- **Five of the seven have other evidence.** The distances between 254a, b and c were measured from their own clicks ([S344L](../../SOURCES.md#s344l-three-tag-distances)). 222a and 222b were seen together over several years
  ([S300D](../../SOURCES.md#a-separate-azores-pair)). 078a and 078c share nine codas ([#1363](https://github.com/DenisSergeevitch/whales2human/pull/1363)).
- **For 228a/b and 078a/d we know of none.** The clocks of 2010 are printed starts, so shared clicks could not show there anyway.
- **On the pairs with clear shared clicks alone the planned score would not have passed**, because 241a/b then weighs even more. Counting each pair the same, it would.

## Trying to break it

All chosen after the score.

- **Every pair counted the same.** Together gives +.50 (p .0002), pairs 5 to 65 km apart +.03 (p .42).
- **Three warm-water pairs with few shared sounds gave +.80, but that is one pair.** 114a/b has +.87 on 6 hunts. The other two rest on the 3 hunts of 078b.
- **The course of the day does not explain the companions.** We took out what whales of other dates do at the same time after tag-on. Together in warm water stays at +.56 (it was +.55).
- **A straight trend taken out of each whale** leaves Together at +.23 (p .10). With so few hunts per whale this also removes slow drift that two whales really share.
- **Without any one date** Together stays between +.33 and +.55, p at most .04.
- **A second program** by the same agent, sharing no code, gives [+.3620 and +.0992](../../experiments/shared-layer/recount.txt) on the same 122 and 55 matches. @yesetsissenov's own scorer gives +.362 and +.099.

## The trap

Laid over each other from tag-on, 307 warm-water pairs from different dates agree a little (+.15). In the first hour after tag-on whales hunt 64 m deeper than their own mean, and after 8 to 12 hours 58 m shallower.
Time of day and getting used to the tag would both do this, and we did not separate them. Off Norway we do not see it (+1 m per hour, five dates).

**For companion tests on this table:** compare with whales of other dates at the same time after tag-on. Shuffling a whale's own day hides this course.

## What this does not say

- **Nothing about communication.** T-1369 could not show that a whale uses the depth at which it heard another one.
- **Distance, sex and place are mixed.** The pairs known to be far apart are males off Norway. Most near pairs are from warm water. For the other pairs apart nobody measured the distance.
- **Sonar.** All pairs known to be far apart were in [sonar trials](#without-the-whales-exposed-to-sonar). Leaving out hunts after the first active sonar of 2017 changes nothing (+.09), but that keeps the hunts of 2019 after sonar.
- [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) finds similar depths in the same minute on seafloor recordings, between whales near one lander. It has no far pairs either.

**What would settle it:** more pairs tagged on one day in warm water, a known distance of several kilometres apart. [A second test](far-drift.md) had such pairs in the Gulf of California, but tagged a week after the group they are compared with.
