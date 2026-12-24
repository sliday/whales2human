# Plan: do companions come up together only because they went down together?

Written on 2026-12-23, before any two dives were compared by the gap between their starts *and* the gap between their ends. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

Four close sperm whales in the Gulf of California came back to the surface within two minutes of a companion 50 times, against about 29 by chance ([T-1565](../../theories/failed/together-again.md), [T-1669](../../theories/current/gulf-clocks.md)). "Coming up together is the clearer sign", says the second page. Nobody asked where it comes from. At the surface whales can see and touch each other. Hundreds of metres down, in the dark, sound is what is left. So it matters **where the whales got into step: at the surface before the dive, or during it.**

| Explanation | Dives begun within 5 min of each other | Dives begun further apart |
| --- | --- | --- |
| **Carried over.** They leave together and each dives for its usual time | end together as often as their usual dive times give | the same |
| **A joint dive.** Whales that go down together also stay down for the same time | end together more often | **no more than chance** |
| **They meet.** A whale below times its return by a companion, whenever that one went down | more often | **more often** |

The last column separates the second from the third. A joint dive can be agreed at the surface. A meeting after dives begun at different times cannot.

**Closest results.** [T-1434](../../theories/failed/end-together.md): 12 pairs of dives begun within a minute off Dominica, not shown. Its wider set, begun within five minutes, ended nearer than chance (3.8 against 6.7 min, p .029, one of ten side checks), and the page asks to "freeze it and test it on new pairs with pressure". This plan does that too. [T-1229](../../theories/current/companion-stop.md) and [T-1328](../../theories/current/silence-or-schedule.md): a hint that a whale which began 3 to 15 min later stops early, unclear. [T-1526](../../theories/failed/who-waits.md) asks about rests, not dives. Shared encounter: the whales of T-1540, T-1565, T-1566, T-1642, T-1656, T-1669 and the open #1931, #2040, #2394. As far as I found, none relates the gap between two ends to the gap between the two starts. The nearest is "rise faster" in #1931: with a companion ahead, a whale's way up was not shown to be quicker (p .11).

## Data

Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0, depth once a second, no sound ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)). `accessory.csv.zip`, SHA-256 `6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c`. [dives.py](dives.py) makes [dives.csv](dives.csv), 2,106 dives of ten whales, SHA-256 `9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6`.

- **A dive:** a stretch at 10 m or deeper that passes 200 m, begun at least 10 min into the record. The commonest reading above 6 m of each tag counts as the surface and is subtracted. It *leaves* at the last second above 10 m and is *back* at the first second above 10 m.
- **Whales:** 4400837, 4405841, 4405843 and 4405963, tagged on 27 March 2007, within about 2 km of each other while their records overlap.
- **Window:** comings up from 27 March 21:50 UTC, three hours after the last tagging, to 30 March 00:00, as in T-1565. Dives that leave between 27 March 18:50 and 30 March 03:00 can be partners and take part in the dealing.

## Score

For each of the six pairs, each coming up of the whale with the lower number is set beside the nearest coming up of the other. It is **joint** if they are at most **2 minutes** apart. T-1565 used one minute and asked for two in the next test. Joint cases are split by the gap between the starts of the same two dives: at most **5 minutes** (the line of T-1434) or more.

**Chance.** Every whale keeps its starts. Its dive times change places inside runs of six neighbouring dives, the runs beginning at a random place, 9,999 times. This keeps every common start, each whale's usual dive time and slow changes over some hours, since a dive resembles the last one ([T-1567](../../theories/current/dive-memory-again.md)). A dealt dive may outlast the next start (14% do). Records that slide as a whole, which have no such fault, were used to check the false alarms.

**Rule.** One-sided p, limit .025.

- **They meet** if the cases *begun apart* exceed chance.
- **Only dives begun together** if they do not, the cases begun together do, and fewer than 22 cases begun apart are seen. If whales that meet had made all 50 joint cases, 22 or more would be seen in 95% of tries.
- **Undecided** otherwise.

**Second score, its own rule from T-1434.** Dives that are each other's nearest start, within 5 min: median minutes between the two ends. One-sided p ≤ .05 against the same dealing: "they end together".

## Counts, seen before the score

| Whale | Comings up that count | Dive time, median and middle half, min |
| --- | ---: | ---: |
| 4400837 | 76 | 23 (19 to 26) |
| 4405841 | 77 | 29 (22 to 33) |
| 4405843 | 22 | 23 (16 to 26) |
| 4405963 | 55 | 37 (32 to 41) |

By the chance above, 13.1 joint cases are expected from dives begun within 5 min and 19.4 (sd 3.9) from dives begun further apart.
102 pairs of dives begun within five minutes, where T-1434 had 16.

**Already known.** The total of 50 (19 in the first six hours of the window, 31 later) and its 29 by chance with sliding records. With starts kept, chance gives 32.5, so carrying over explains few of the extra cases, and **"carried over" alone has nearly lost before this test**. How the 50 divide by the gap between the starts has not been looked at, nor has any list of joint cases. I read T-1434, T-1565, T-1669 and T-1540, and the plans and summary table of #1931.

## Would the test notice? Made-up whales

200 worlds each ([output](plan-output.txt)).

| World | They meet | Only begun together | Undecided |
| --- | ---: | ---: | ---: |
| Whales that meet, as many joint cases as published | **62%** | 0% | 37% |
| Whales that meet, in 30% of chances | **98%** | 0% | 2% |
| Joint dives only, half of them end together | 4% | **70%** | 26% |
| Joint dives only, 80% | 6% | **60%** | 34% |
| *Traps* | | | |
| No link, whole records slid | 1% | 2% | 96% |
| Common starts, own dive times | 3% | 0% | 96% |
| Same food: half or 80% of what is unusual about a dive's length is common to both | 4% | 0% | 96% |
| Whales that ignore each other below but wait for each other at the surface, 50% and 90% | 2% | 0 to 4% | 94 to 98% |

So a "they meet" is hard to get by a trap. A miss at the published strength happens in about four of ten tries.

## Planned checks, no vote

From hour 6, 9 and 12, since T-1669 found the clustering strongest in the first hours. Within 1, 3 and 5 min. "Apart" as more than 3 or 10 min. Dealing in runs of 4, 10 or the whole record. Each pair alone. Without 4405841 and 4405963, whose clocks or habit are in doubt. The four whales tagged on 2 April, mostly kilometres apart, as a control where no link is expected.

## What it cannot show

- **One group, two days.** The p-values speak about these hours.
- **No sound.** "They meet" would not show that a whale heard its companion. Something outside, such as a boat, could bring both up at once.
- The clocks may be off by up to a minute or two (T-1669). That blurs joint cases in both columns alike.

## Notes added after the score, 23 December 2026

Nothing above was changed. A review found two faults in it.

- "A meeting after dives begun at different times cannot [be agreed at the surface]" is wrong. The whales rest about 8 minutes between deep dives, so one that leaves 6 minutes later may have been with its companion.
- The table of made-up whales left out whales with no link that keep the real starts and never dive past their own next start. They pass in about 11% of tries, not in 1 to 4% ([output](after-review.txt)).

The [result page](../../theories/current/up-together.md) gives the counts under the stricter chance.
