# T-2507 · Does calling that is started from outside keep itself going?

**Undecided.** People played a sonar ping to groups of dolphins every 25 seconds, and the dolphins whistled more after it. We asked whether such a burst lasts as long as one the dolphins start themselves. Half of the expected rise came (share **0.50**), but the range runs from **−3.34 to 1.94**. It holds both answers: 0, nothing carries on, and 1, all of it does.

**Why it matters for whales.** When one whale calls, others call more in the next seconds. Either calls draw calls, or the whole group is in the same mood. Watching free animals cannot separate the two. Starting the calls from outside can. We found no open recording that does this with sperm whales and calls timed to the second, so we used common dolphins.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2507](https://github.com/DenisSergeevitch/whales2human/pull/2507) · 24 December 2026 · [plan, public before the score](../../experiments/push-from-outside/plan.md) · [output](../../experiments/push-from-outside/output.txt) · [independent recount](../../experiments/push-from-outside/check.txt) · [replay](../../experiments/README.md#push-from-outside)

## What was known

The recordings and the main facts come from [Casey and colleagues 2024](https://doi.org/10.1371/journal.pone.0302035) ([S2507D](../../SOURCES.md#s2507d-dolphins-and-sonar-pings)). They found:

- more whistles in the 5 s after a ping, "often abating within ~ 10 s";
- the strongest answer to the **first** ping, up to 15 times as many whistles as before it;
- a possible reason, "recruitment or reinforcement (i.e., positive feedback)". That is our "calls draw calls". Their other reason: animals whistle to find their closest partners.

**New here** is one comparison: does the burst last as long as a natural burst of the same size? Our plan did not mention the 10 s or the feedback idea. It should have.

## The comparison

A program counted the whistles that began in each second. Eight groups on eight dates heard 191 usable pings. Eight other groups had the same schedule with no sound.

First we learned from 17,763 seconds without sonar how long a natural burst lasts. After a burst of 1 unit in seconds 3 to 6, a group is still 0.42 units louder in seconds 7 to 14. A unit is the usual spread (standard deviation) of that group's counts per second. Then we made the same forecast for the bursts after a ping.

| | Extra burst, seconds 3–6 | Rise promised for 7–14 | Rise that came | Share (95% range) |
| --- | ---: | ---: | ---: | ---: |
| **All pings, planned** | +0.34 | +0.14 | +0.07 | **0.50 (−3.34 to 1.94)** |
| Same schedule, no sound | +0.04 | +0.02 | +0.12 | no burst |
| Schedule moved 12 s earlier | −0.08 | −0.03 | +0.12 | no burst |
| Schedule moved 12 s later | −0.08 | −0.03 | 0.00 | no burst |

**The burst passes the planned limit, but narrowly** (t 2.92, 2.37 needed). Without group 2021_08 or without 2021_10 it falls just short (t 2.41 and 2.38, 2.45 needed). The published 5 s result supports it, though on the same recordings. It does not appear when the schedule moves by 12 s. Of all 25 shifts the true one is fourth. The three above it start 1 to 3 s earlier, because whistling already rises in seconds 1 and 2.

**The rise after it is too small to see.** Groups without any sound rose by +0.12 on the same schedule, simply because their level drifted.

| Group | Extra burst | Promised | Came |
| --- | ---: | ---: | ---: |
| 2019_01 | +0.78 | +0.33 | +0.61 |
| 2019_07 | +0.34 | +0.14 | +0.02 |
| 2019_08 | +0.08 | +0.03 | −0.08 |
| 2021_08 | +0.72 | +0.30 | +0.28 |
| 2021_09 | +0.12 | +0.05 | +0.07 |
| 2021_10 | +0.62 | +0.26 | −0.24 |
| 2021_12 | +0.10 | +0.04 | +0.03 |
| 2021_13 | −0.06 | −0.02 | −0.13 |

No group left out and no other choice of seconds in the plan gives a decision. Three experiments were left out by the plan for too few whistles: 2019_10, 2021_11 and 2021_05.

## The first ping is far stronger than the rest

Casey and colleagues published this. The first and last rows of the table were side rows in our plan and decide nothing. The rest of this section was chosen [after the score](../../experiments/push-from-outside/after-output.txt).

| | Extra burst | Promised | Came | Share (95% range) |
| --- | ---: | ---: | ---: | ---: |
| First ping, 8 groups | **+2.23** | +0.94 | +0.78 | 0.84 (−0.37 to 1.88) |
| First ping without 2019_01 | +2.07 | +0.87 | +0.36 | 0.41 (0.09 to 0.79) |
| Pings 2 to 24 | +0.26 | +0.11 | +0.04 | burst too weak to judge |

**Does it last like a natural burst of the same size? Not settled.** One group decides. With all eight groups the rise that came is +0.78 against +0.96 after natural bursts. Without 2019_01 it is +0.36 against +0.89. A first ping may also alarm the group. Then the mood itself has changed, and a burst that lasts says nothing about calls drawing calls.

**Do the dolphins get used to the pings?** The authors say no: in the groups that answered the first ping, the answer "did not abate over the course of the exposure". Our counts of the same files show a large drop after the first ping. Whistles per second, 5 s after a ping begins minus 5 s before, mean of eight groups:

| Ping 1 | 2–6 | 7–12 | 13–18 | 19–24 |
| ---: | ---: | ---: | ---: | ---: |
| **+9.5** | +2.8 | +2.2 | +1.4 | +1.0 |

By this measure the answer goes on fading after ping 2 (t −3.30, 2.37 needed, 7 of 8 groups). By our planned burst it does not clearly do so: +0.38, +0.17, +0.34, +0.15 (t −1.30). So the drop after the first ping is clear, and the slower fade depends on the measure. [Counts](../../experiments/push-from-outside/followup.txt).

## How fast do they answer?

We hoped for a reaction time to replace the 0.15 s that other tests here borrow from trained dolphins. **These data cannot give it.** They are timed to whole seconds.

- **Planned:** over all pings no single second passes the corrected limit (highest t 2.9, 3.75 needed).
- **After the score, first ping only:** from 2 to 3 s after the ping begins, all eight groups are louder than before it, by 4.1 units on average. The rise lasts to about 8 s.
- **Seconds 0 to 2 cannot be used.** In group 2021_09 the ping itself was almost certainly counted as whistles. In the first second of a ping the count is up in 21 of 24 pings, on average from 2.1 to 4.6, and then falls back at once. The ping needs about 0.7 s to reach the dolphins, so they cannot answer that fast. The planned windows start at second 3 and are not touched.

**Is the clock right?** The files do not list the pings. The paper gives the first at the start of the trial and one every 25 s after it. The start of each trial is in [Southall and colleagues 2024](https://doi.org/10.1098/rsos.240650), Table 1, and agrees to the second for 7 of the 8 groups. For 2021_10 it is 3 s earlier than in the file. With that start the answer stays undecided: share 0.61 (−3.53 to 1.70). This matters, because in our made-up cases a clock 2 s late gave a false "carries on" in 11% of sets.

## What this does not show

- **Nothing here says that calls draw calls, or that they do not.**
- The test had moderate power. For a burst of this size it finds the right answer in 39 to 48% of made-up cases, as the plan said.
- A group is one voice. Nobody knows which dolphin answered whom.
- These are dolphins and whistles, not sperm whales and codas.
- **The recorder changes during the trial in six of eight groups**, because the authors always took the nearest one. That can shift the level. With only the 115 pings heard on the recorder used just before the trial, the answer is undecided too: share 0.24 (−1.30 to 5.00, the edge of our search).
- The plan says each group heard 24 pings. The paper says "up to 24" and that one trial was cut short, without naming it. The published sound totals of our eight groups fit full trials. We could not confirm it.
- A finer comparison that removes slow drift looked useful after the score. On made-up bursts that carry on fully it gave 0.4 instead of 1, so we do not use it.

## What would decide it

**Single sounds, far apart, and more groups.** Later pings start a much smaller burst than the first, so they add mostly noise. About 20 groups that each hear one sudden sound, with calls timed to 0.1 s and the time of the sound on the same clock, would serve better than 24 pings to eight groups. For sperm whales, the tag recordings of the Norwegian sonar and killer-whale trials would do if the codas around each start, and the second it began, were published. The open tables we know of give the start by the minute.

## How it was checked

One agent did the study. A second agent of the same model wrote its own program from the plan, without the first program, and got every planned number (share 0.499). It also found the faults listed below. No person has checked it.

*Corrected 24 December 2026, after that review and before the PR was marked ready. No planned number changed. The first version said that a train of pings "wears off" without saying that the source paper concludes the opposite. It presented the first-ping result as our own lead, called the burst "real" without its narrow margin, and did not know that the start times can be checked.*
