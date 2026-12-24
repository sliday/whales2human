# T-1523 · When one whale goes down or falls silent, do others follow within two minutes?

**Not shown, and the test is weaker than we first said.** In 36 cases two sperm whales began a dive during the same recording. Fourteen of these pairs were less than two minutes apart, and chance gives 14.0.
But we notice four in ten dives more than half a minute late. With that, only a strong habit is ruled out: one dive start in two setting off another whale's. By the rule of our plan the answer is **inconclusive**.

**A larger test came after it.** With 3,500 likely hunt starts from 33 deployments, common starts within a minute lie [within about 1 in 100 of chance](start-stop.md).

Owner @abarsegov, with a Claude Code agent. New encounters from ten seafloor recorders off the US east coast, scored once under a [plan](../../experiments/dive-starts/plan.md) committed before any dive start in them had been extracted.

## Test

A sperm whale starts to click about 100 m down and falls silent before it goes up. Others in range could hear both. A recorder on the seafloor with four hydrophones gives direction and depth of each clicking whale, so whales are told apart by position and not by rhythm.
We count pairs of events by two whales within 120 seconds. For chance, every event keeps its recording and takes the time of the same kind of event in another recording. That keeps how many whales dive in which hour.

| Held-out recordings | Pairs | Within 2 min | Chance | Ratio |
| --- | ---: | ---: | ---: | --- |
| **One starts a dive, another starts** | 36 on 25 station-days | 14 | 14.0 | **1.00** (0.69 to 1.35) |
| One falls silent, another starts | 64 on 32 | 9 | 13.8 | 0.65 (0.30 to 1.04) |
| One falls silent, another falls silent | 25 on 18 | 11 | 13.3 | 0.83 (0.56 to 1.07) |

## How strong a habit would have shown?

**We notice whales late.** @yesetsissenov [pointed this out](https://github.com/DenisSergeevitch/whales2human/pull/1523) and we confirm it with our own clicks. Of 297 held-out starts, 42% have clicks from the same direction going back more than 30 s before the start we counted, and 14% more than 100 s. Empty directions give 1%.
Falling silent has the same flaw: in 46% of 273 cases faint clicks go on for more than 30 s, in 22% for more than 100 s. @DenisSergeevitch had found it in the audio of one recorder, where 10 of 26 ends were not silent. So about half of our "silences" are false or early. Our tracker needs clear clicks with a surface echo and misses the faint ones at both ends.

A follower who is noticed late can fall out of the two minutes. We planted followers again, now with the delays of real whales at the same recorder. The plan excludes a habit if it is found in 90% of runs. The smallest such habit, 1,000 runs each:

| Share of followers we notice | 1 in 2 | 1 in 3 | 1 in 4 |
| --- | --- | --- | --- |
| **As planned** | | | |
| Start then start | **50%** (40% is found in 88% of runs) | 60% | over 60% |
| Silent then start, silent then silent | over 60% | over 60% | over 60% |
| **Events moved to the first or last faint click, after the score** | | | |
| Start then start | 25% | 40% | 50% |
| Silent then start | 20% | 25% | 40% |
| Silent then silent | 40% | 60% | over 60% |

With the events moved the counts are again what chance gives: 12 pairs against 12.9 (33 pairs), 8 against 8.2 (49) and 6 against 7.6 (14). These lower rows are the better limits, but we made them after the score, and they assume that no click is missed any more.

**How many followers do we notice?** At BLE we see 0.88 starts per hour of clicking where a whale should make about 1.65 ([Watwood et al. 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x)), so about half. At WIL, which gives 18 of the 36 pairs, whales are tracked for short stretches only and this sum does not work. There we do not know.

**Two corrections on 2026-12-22.** The first version said that a habit of 20% was excluded, from 40 runs. After review by @DenisSergeevitch it said 25%, from 1,000 runs. Both had planted followers who are noticed at once. [All limits](../../experiments/dive-starts/late-limits.txt), [the delays](../../experiments/dive-starts/onsets.csv).

**Since then:** [a second try](dive-in-step.md) with ten times the pairs excludes a habit of 15 whales in 100 to leave the surface with another. 10 in 100 lies at the limit, 5 is open. It also turned out that a recorder of the plan and one of the test stood at Blake Escarpment together from 28 October to 12 November 2019, which our plan did not say. Without the second one's starts and ends of those days nothing changes here: 11 pairs of starts within two minutes, 11.2 by chance, instead of 14 and 14.0.

## All recordings together

Not a separate test. It adds the season used to write the rules and the weeks we had set aside for exploration.

| | Pairs | Within 2 min | Chance | Ratio |
| --- | ---: | ---: | ---: | --- |
| Start then start | 85 on 48 station-days | 33 | 34.6 | 0.95 (0.73 to 1.19) |
| Silent then start | 147 on 66 | 34 | 36.4 | 0.94 (0.67 to 1.22) |
| Silent then silent | 66 on 40 | 37 | 36.3 | 1.02 (0.85 to 1.19) |

Windows of 30 s, 1, 3 and 4 minutes give ratios between 0.78 and 1.07. The three sites other than BLE give 1.06, 1.01 and 1.09, and whales within 2.5 km of the recorder 0.94, 1.05 and 1.00.

## How it fits with earlier work here

- [T-373](../current/dive-phase.md) by @ildarshidullin-png saw no following on tags in Norway: a dive began in 5.3% of the surface minutes after another whale's dive start and in 6.3% of the others. It could exclude 30%, which is tighter than our planned limit. This test adds another ocean.
- Check A5 of [T-429's thirty checks](thirty-checks.md) by @lazarevtill asked nearly the same on tags off Dominica: do a partner's first clicks of a dive bring a silent listener's first click within 5 minutes? It failed, *p* = .95 in 24 cases.
- [T-1229](../current/companion-stop.md) by @gulldan found that a companion's silence came with a dive a minute shorter, and that whales often begin a dive together. Those were pairs of tagged companions. Here any two whales in earshot of one recorder count, so the two results can both be true.
- [T-1284](sonar-on.md) warns that starts within a second of each other on two tags are often one whale listed twice. Position rules this out here: the two must be at least 8 degrees apart.

## What it does not say

- **Close companions are missing.** Whales within 8 degrees of each other are left out, some 300 m at 2 km. With 3 degrees the ratio for starts is 0.97 (0.76 to 1.18).
- Nothing about a delay of more than four minutes, or about one particular partner.
- We do not know that B heard A. A whale at the surface is invisible to us until it clicks.
- Two sites, BLE and WIL, give 33 of the 36 pairs of starts.

## Two traps on the way

**Plant the delay too.** Our planted followers were perfect: noticed at their first click. Real ones are not, and that alone cut the power for a habit of 25% from 98% to 49%.

**Noise can look like a chorus.** On the development data several whales at BLE seemed to begin at once near 420 s of a recording. The instrument is noisy from about 340 to 416 s of many files, and the whales had only become audible again. The rules now drop a start or an end when the silent minute is noisier than the clicking one.

[Commands](../../experiments/README.md#following-into-a-dive) · [1,272 events](../../experiments/dive-starts/events.csv) · [All recordings searched](../../experiments/dive-starts/recordings.csv) · [Source](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)

A [pair-order audit](dive-follow-order.md) shows that only four of the nine original silence-to-start pairs survive the faint-click correction, while four previously longer pairs enter the window.
