# Plan · Which reading do blind readers take?

@vikzh with Claude Code (Opus 5.6) · follow-up to [T-1509](README.md) · written before any reader was started

[T-1509](README.md) found four texts whose counts could not be reached without a rule that only a program held. It names the next test: give the four texts to blind calculators as they stand. This is that test. It checks our records and says nothing about whales.

## Why it is worth doing

T-1509 had one reader, who says that a second reader may split differently. If blind readers reach the published count, the gap was one person's reading. If they agree on another count, the text says something the program does not do. If they disagree with each other, the text is open.

## Already seen

Both counts of every case, the program lines behind them and the verdicts, all from T-1509. The readers see none of this. I wrote the packets, so a hint could slip in. [readers_packets.py](readers_packets.py) builds them from files in this repository and prints every change made to a text.

## Packets

| Case | Text given | Disputed rule | By the program | By T-1509's reading |
| --- | --- | --- | --- | --- |
| #1354 | Its [plan](../gap-reordering/plan.md), and the release times it takes from `dive.py` | Which calls the 2 ms screen covers | A and the three history calls: 91 issues, 56 turns | A only: 107, 59 |
| #1369 | Its [plan](../companion-depth/plan.md), the clock table it links, and one sentence of the [page](../../theories/failed/companion-depth.md) | When the companion's next hunt "had not started" | It had not left the surface: 90 dives | It had not clicked: 103 dives |
| #1445 | Its [plan](../stay-for-food/plan.md), [T-1229's plan](../companion-stop/plan.md), and the clocks other plans print | When a record starts | Second 0 of the tag: 46 hunts | First listed click: 43 hunts |
| #1452 | Its [plan](../last-minute-new-pair/plan.md) and [T-1405's plan](../last-minute/plan.md) | When a stay at the surface begins | Last sample below 50 m: 4 stays | At 10 m: 2 stays. At 200 m: 6 |

**Two texts print their own answer, so "as they stand" would not be blind.** The sentence from the #1369 page holds the count 90. The #1445 plan lists 46 cases by date. Both are masked. After a reader has handed in #1445, it gets the masked numbers and is asked if it would change a reading. That shows whether a printed count repairs the gap.

**Constants already known to be missing are supplied** (release times in #1354, clocks in #1369 and #1445). Without them nothing can be counted, and T-1509 has reported them.

Inputs are the seven files of [readers-inputs.sha256](readers-inputs.sha256), all used by the four studies. No new encounter.

## Readers

Three fresh agents. Each gets all four packets, in a different order, with the [rules](readers-rules.md) adapted from [T-1359](../plan-only/rules.md). Each writes down every unclear point and the reading it takes before it counts anything. No reader is told that a rule is disputed, or which one.

I search every command they ran. A reader that opened the repository, GitHub, the web or another reader's folder is replaced, and that is reported.

## What is compared

1. **Reading.** For each case, the reading of the disputed rule in the reader's written choices or, if it wrote none, in its program: *program*, *T-1509* or *other*. This decides, not the count, because another small difference can move a count.
2. **Noticed.** Did the reader name the disputed point as unclear before counting?
3. **Count and verdict** against the published ones.

## Decision, fixed now

| The three readings of a text | The text |
| --- | --- |
| All as the program | Is clear. The gap was one reader's |
| All the same, not as the program | Says something else than the program does |
| Anything else | Is open |

**Predictions.** #1354 and #1369: all three read the text as T-1509 did. #1445: at least two take the first listed click. #1452: the three do not agree. The planned verdict is the published one in all twelve.

**What follows.** For a text that says something else or is open, I propose one sentence for the page that names the rule and the count under the other reading. No published number changes.

## Limits known now

- Three readers from one model family are not three people. They may share a habit, and most authors here use similar agents.
- Four texts chosen because they failed once. No rate can be claimed.
- The masks and the supplied constants make two texts better or worse than a visitor finds them.
- A reader's count can differ for reasons nobody has listed. Such a case is reported and not explained away.

## Change before any reader was started

Mendeley Data answered the request for the two S06 depth files with a check for automated visitors, which I do not work around. Case #1452 therefore waits. The readers start with the other three packets, each in a different order, and get packet 04 afterwards if the files arrive. Without them the case is reported as not tested. The decision table does not change.
