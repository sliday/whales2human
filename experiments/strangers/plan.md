# Plan: how often do whales that never met pass a test for companions?

Written on 2026-12-23 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Many tests here ask whether two tagged whales act together, and take chance from an altered record of one of them: hunts scattered, hunts shuffled, the record slid. Whether such chance is fair is usually checked on made-up whales. Real whales have habits: they rest at certain hours, dive in rows of like dives, and settle after tagging. **Two whales tagged on different dates cannot act together. Every test they pass is a false alarm.**

**Data.** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques et al., link only. The 50 tags that are the only one of their date and give at least four hunts and three hours. Hunts as in T-1229.

**Studies.** Fourteen pairs of strangers make one study, the number of close pairs in [T-1351](../../theories/current/hunt-together.md). Drawn 2,000 times from 1,500 pairs. Two ways to set them side by side: first hunts **within 10 minutes** of each other, as for whales tagged one after the other, and **up to 3 hours apart**.

| Test | Score of a pair |
| --- | --- |
| Same minutes | correlation of "hunts in this minute" (like T-1351) |
| Start together | share of B's hunts that begin within 2 minutes of one of A's |
| Stop after stop | share of B's hunts that end within 5 minutes after one of A's |
| Same depth | product of the two depths, less each whale's mean, in hunts that overlap by half |
| Nearer in one dive | the score of T-1566 |

| Chance | What happens to B |
| --- | --- |
| Scatter | each hunt goes to any time |
| Shuffle | hunts and pauses each in another order |
| Slide | the whole record moves round its end by at least 20 minutes, its depths by any number of dives |
| Short | the whole record moves by only 20 to 60 minutes |

**Reading, fixed now.** Share of studies with one-sided p ≤ .05: up to 7% is fair, 7 to 10% a little easy, **above 10% too easy**. Whales without memory (`--plan`, [output](output.txt)) give 3 to 8% for scatter, shuffle and slide, and 10 to 11% for depth under a short slide.

**What we expect.** Scatter too easy for the same minutes. Shuffle too easy for depth, because neighbouring dives are alike ([T-1376](../../theories/current/dive-memory.md)). Slide fair nearly everywhere, except for whales whose first hunts begin together.

**Also planned.** A second seed. Without the Norwegian tags. Six pairs in place of 14. A second program for the row "slide".

**Limits known now.** Strangers do not share a day. Weather, prey or a time of day that acts on both companions gives further false alarms that this test cannot see. So the shares are a lower limit. The studies draw on 50 whales and are not independent.
