# Plan · The fourth text, #1452, for three blind readers

@sergey-nechaev with Claude Code (Opus 5.6) · follow-up to [the blind readers](readers.md) of @vikzh and to [T-1509](README.md) · written before any reader was started

[The readers' plan](readers-plan.md) froze four cases. The fourth, #1452, was not tested, because two S06 depth files could not be downloaded. I have both, at the checksums of [readers-inputs.sha256](readers-inputs.sha256). This runs that case as it was planned. It checks our records and says nothing about whales.

## Kept from the readers' plan

- **Packet 04**, built by [readers_packets.py](readers_packets.py) with no change to a text: the [plan of #1452](../last-minute-new-pair/plan.md), the [plan of T-1405](../last-minute/plan.md) it takes its definitions from, and the task.
- **The [rules](readers-rules.md)**, word for word. Three fresh agents write down every unclear point and the reading they take before they count.
- **The decision table.** All as the program: the text is clear. All the same but not as the program: it says something else. Anything else: it is open.
- **The prediction:** the three do not agree.
- **The blindness check.** I search every command they ran. A reader that opened the repository, GitHub, the web or another reader's folder is replaced, and that is reported.

## The disputed rule

When does a whale's stay at the surface begin? The program takes the last sample deeper than 50 m before the whale leaves. Neither plan says so. The readings are sorted by the depth that starts a stay, from the reader's written choices or, if it wrote none, from its program:

| Reading | Stay begins | Stays, with the program's other rules |
| --- | --- | ---: |
| Program | at 50 m | 4 |
| Ten metres | at the 10 m line that also ends it | 2 |
| Dive depth | at 200 m | 6 |
| Other | anything else | |

Two readers who both start at 10 m take the same reading, even if they treat a short dip below 10 m differently. That difference is reported as a second gap, as in the first three cases.

## Already seen

Everything: the three counts above, the program, the published page and how the first nine readings went. My own guess is that at least two readers start at 10 m, because it is the only line the plan prints for the surface. If all three do, the inherited prediction fails.

## What differs from the first three cases

- The readers get only this packet, not four in different orders.
- Each has its own copy of the packet and the data, and no folder of another reader inside it. Python 3.15.2 with numpy 2.5.5, scipy 1.18.1 and pandas 3.1.2.
- The agent tool may show a reader the general project instructions and an index of my notes. Neither holds a count or a rule of #1452. Whether a reader mentions them is part of the check.

## Hint in the text, left in

The plan says that another page reports "three pauses of this pair at the surface that ended in dives of both". A reader may take three as a target. I note whether anyone does.

## What follows

If the text is not clear, one sentence for the page of #1452 on what the plan leaves out, unless the page already says it. No published number changes. The page already names 50 m and the counts at 10 and 200 m, so perhaps nothing is added there.

## Limits known now

Three readers of one model family are not three people. One text, chosen because it had failed once. The planned verdict, "no verdict", needs fewer than two joint departures, and no reading I know gives even one, so agreement on the verdict will say little.
