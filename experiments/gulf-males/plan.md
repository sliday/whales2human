# Plan: are groups of females and young heard less, or more, after a large whale than before it?

Written on 23 December 2026, before anything about the groups around a real large-whale episode was computed. Public before the score.
@AndreyBobrov with Claude Code (Claude Opus 5.6).

## Why

Most questions here about a second whale end with four to ten cases. A recorder that listens for years has more. In the Gulf of Mexico three recorders ran from 2010 to 2017, and analysts marked by hand who was heard: small whales (presumed females and young), a middle class, or large whales (presumed adult males).

Large males are thought to rove between groups and stay hours or days with each ([Whitehead 1993](https://doi.org/10.1139/z93-093); Solsona-Berga et al. 2022). If groups react to a male, or a male brings groups along, the day after him should differ from the day before.

**What is known.** The authors of the data describe seasons, trends and densities of the three classes ([2022](https://doi.org/10.1002/rse2.278), [2024](https://doi.org/10.3354/meps14693)). They count slots with two classes. We found no test of the order in time, there or in this project.

## Data

[S397G](../../SOURCES.md#s397g-gulf-click-classes), Hildebrand 2019, CC0, 218 files, checked by hash. Slots of five minutes with the number of clicks, the seconds recorded and three flags. The project used it twice, for a gap in fast clicks ([T-397](../../theories/failed/gulf-presence.md)) and for missing labels ([#1665](../gulf-visits/README.md)).

**Seen before this plan:** the total time of each class by site and period, the number, length and year of the large episodes ([count.txt](count.txt)), and how often the small class is heard at places moved away from them. Nothing about the small class before or after a real episode. The program prints that only with `--score`.

## Rule

1. A slot counts as recorded with 150 s or more of effort. A group is heard in it if the small-class flag is 1.
2. **Large episode:** slots with the large-class flag, joined if the next one starts no more than 12 h later. From the first to the last flag.
3. **Before and after:** the 24 h that end one hour before the first flag, and the 24 h that begin one hour after the last. A whole day on both sides keeps the hour of the day out of it. The hour next to the episode is left out because labels were given by looking at stretches of a day.
4. An episode counts if at least 95% of each window was recorded. That gives 168 episodes in 122 site-weeks: 37 at DT, 57 at GC, 74 at MC. Too little recording drops 29 before, 34 after and 36 on both sides ([count.txt](count.txt)).
5. For each window, the share of recorded slots in which a group is heard. **Score: the sum of the shares after, divided by the sum before,** over all episodes of the three sites.
6. **p, two-sided:** in 99,999 draws whole weeks (seven days from 1 January 2010, by site) are turned round, before for after. Interval: whole weeks drawn again.

## Vote

One, over all sites and years. Not split, because the years from 2014 on alone would find a halving in only 57% of made-up worlds. **p decides**, also if the interval disagrees.

| | We write |
| --- | --- |
| p at most .05, ratio below 1 | At three recorders, mostly Mississippi Canyon, the small class is labelled for fewer hours in the day after a large whale than in the day before |
| p at most .05, ratio above 1 | The same, with "more hours" |
| p above .05 | No difference shown. A fall below [lower end of the interval] and a rise above [upper end] are left out |

**What a significant result must carry in the same sentence.** Five lines beside the vote are marked (*). If one of them gives a ratio on the other side of 1, or p above .05, the headline names it. If the middle class shows a change in the same direction with p at most .05, we say that it is not about large males. 23 lines are printed beside the vote, so one of them may well reach .05 by chance.

**Foretold:** p above .05 and a ratio between 0.75 and 1.3. Anything else is a miss. This foretells little, because without any effect the interval is about as wide.

**What it can see** ([planted.txt](planted.txt)). The episodes of each week were moved together to a random place of the same site, with no large whale within three days and no group labelled inside. Then the 25 hours after each episode were changed in the record itself, 600 times each. A visit is a run of labels with breaks of up to 2 h, taken out whole:

| Change put in | Ratio | Found |
| --- | ---: | ---: |
| none | 0.99 | 6% |
| visits cut by 30% | 0.71 | 52% |
| cut by 40% | 0.62 | 76% |
| cut by half | 0.52 | 93% |
| a day of the site laid over 30% of the days | 1.42 | 75% |
| over 40% of the days | 1.53 | 93% |

**So a fall by a third is missed about every second time.** With every real episode in place and the record of the groups moved by a month or more, 1,185 ways, p is .05 or less in 4.9% ([moved.txt](moved.txt)).

## Beside it, no decision

- (*) Only episodes with no small flag within 3 h of the first and the last large flag. If the end of a group's visit is sometimes labelled "large" by mistake, the vote sees a fall that is not there. This line does not. It also loses part of a real, quick effect.
- (*) Every slot with clicks and without a middle or large flag counts as a group. It gives back group labels that an analyst may have left out after a large whale.
- (*) Without GC in 2016 (41 of its 57 episodes) and (*) without MC in 2012 (33 of its 74), where the same whale may have been heard again and again. (*) Without the three weeks that differ most.
- Each site alone and left out. Each half of the years. Every site and year with the same weight. The share of each site in all hours, and the number of weeks with any difference.
- 48 h, and 12 h, which compares different hours of the day. Episodes joined up to 6, 24 and 50 h. With 50 h no window can hold another episode. Episodes with five flags or more. Episodes without a slot that has both flags. The middle class in place of the large one. Clicks without a label counted as their nearest label within 3 h. The hours by distance from the episode, three days each way.

All of it was rehearsed with the record of the groups moved by 200 days ([rehearsal.txt](rehearsal.txt)).

## What it cannot show

- **Not that they hear him.** Food that moves away takes both away in turn. A difference would be an order in time, not a reaction.
- **Not whether they meet.** A large whale is labelled mostly when no group clicks over him. So only before against after is fair, not how often both are heard.
- **Labels are a judgement** by eye from click intervals. 63% of the slots with clicks in visits of the large class have none (#1665). A group heard badly may pass for a large whale. If that happens at the end of its visits more than at the start, it alone makes a fall. In a test on invented records, 3% of visits with a wrong last hour gave a ratio of 0.68.
- **Analysts read a day forwards.** After "large" they may go on calling doubtful clicks large, or leave them without a label. That too makes a fall. The second line marked (*) sees the second case only.
- **Large whales are heard further away** than groups. A male may be far from the groups that the recorder hears.
- One sea, three places, no individuals.
- **Fewer weeks than it seems.** In many weeks no group is labelled on either side. They add nothing.

## Checked before the score

A second agent read this plan and the program, without the data, and tried to break them on invented records. Turned round in time, before and after changed places exactly in 8,999 episodes. A recount from the words of the plan gave the same windows. Its objections changed the planted worlds, which had been too kind, the lines marked (*), the wording of the vote and the limits.
