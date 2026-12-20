# T01 · Can five fast clicks tell us the caller is descending?

**We cannot use this rule as a reliable description of the caller's movement.**
On the seven original dates we found 18 fast openings after gaps in the annotations.
The tag showed rapid descent before 11 of them. Seven gave false alarms.
The later dates supplied only six eligible openings of either tempo.

We tested a necessary prediction for one literal reading of a fast opening.
We did not test what a whale understands. The distinction matters even
when a sound predicts a movement.

## Two similar calls in different situations

On 26 March 2015, the same tag recorded these two five-click calls
about 19 minutes apart. Each of the four gaps differed by at most
**1.4084 ms** between calls. We found these examples among repeated calls
after the main comparison.

| Tag `sw085a` | First call | Second call |
| --- | ---: | ---: |
| [S01](../../SOURCES.md#s01-dominica-dialogues) row | 1778 | 1889 |
| [S22](../../SOURCES.md#s22-retagged-dominica-codas) row | 1750 | 1859 |
| First to fifth click | 495.87 ms | 498.87 ms |
| [Depth](../../SOURCES.md#s06-depth-and-posture) at first click | 6.68 m | 119.55 m |
| Previous five seconds of movement, ending one second before the call | Up 0.047 m/s | Down 1.295 m/s |
| Maximum depth through the next three minutes | 15.46 m | 356.34 m |

Both teams credited the wearer. Their tables agree on the start and all four gaps.
They used the same recordings. They could share a mistake about the caller.
We lack independent source locations and direct sound paths.

The first call followed another role's last click by 239 ms.
The second followed the previous call by 1.70 seconds.
We shifted the alignment in 0.1 s steps up to two seconds either way.
Before the first call the tag rose at 0.038 to 0.088 m/s.
Before the second it descended at 1.275 to 1.300 m/s.

Timing alone at this tolerance cannot separate the two cases.
Other acoustic features, earlier exchanges or the surrounding activity could matter.
We cannot tell whether the two calls carried the same message.

## Select the calls without looking at dive length

In [W02](../../discoveries/dive.md) we selected submerged trips.
Here we started from annotated openings at any depth.
We used the [plan](../../experiments/context-plan.md) after we saw earlier results on these dates.
We treat both sets as exploratory.

We required local wearer credit in both tables. We removed competing
starts through click five and possible double credits on other tags.
In the main sample we also required 60 seconds without an annotated
start on the tag before the call. A gap does not establish silence.

| Selection, in order | Original | Later |
| --- | ---: | ---: |
| S01 marks on included tags | 3,029 | 758 |
| Exclude other roles or unusable openings | 1,944 | 536 |
| Exclude unresolved S22 matches or roles | 27 | 0 |
| Exclude possible double credits | 90 | 19 |
| Exclude incomplete records | 19 | 10 |
| Exclude competing starts | 238 | 41 |
| Retain in the wider sample | 711 | 152 |
| Remove recent starts | 681 | 146 |
| Retain in the main sample | 30 | 6 |

At click five, a span under 500 ms predicts prior descent of at least
0.9 m/s. We used the change in filtered depth from six seconds to one
second before click one. The label describes the tag wearer.

| Sample | Dates | Hits | False alarms | Misses | Correct negatives | Correct vs expected within tag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 7 | 11 | 7 | 1 | 11 | 22/30 vs 18.00 |
| Later | 4 | 3 | 1 | 2 | 0 | 3/6 vs 3.00 |
| Original with repeats | 7 | 136 | 56 | 20 | 499 | 635/711 vs 486.86 |
| Later with repeats | 4 | 72 | 18 | 23 | 39 | 111/152 vs 82.64 |

We exchanged fast labels within each tag while holding the number of alarms fixed.
On the original dates, precision was 61.1% and recall was 91.7%.
We required 90% for each. The equal-date gain was 13.88 percentage points.
We omitted each date in turn and obtained 7.86 to 16.19 points.
Eight of 128 whole-date sign reversals matched or exceeded the gain.
We required a fraction at most 0.05. On the later dates the gain was zero.

| Original date | Openings | Correct | Expected within tag |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 3 | 3 | 3.0 |
| 2014-04-24 | 2 | 2 | 1.0 |
| 2014-04-29 | 3 | 3 | 3.0 |
| 2015-03-02 | 8 | 4 | 3.0 |
| 2015-03-19 | 3 | 3 | 3.0 |
| 2015-03-26 | 5 | 3 | 2.6 |
| 2015-03-31 | 6 | 4 | 2.4 |

In the main sample, the closest opposing fast openings on one tag were
`sw061b` rows 56 and 879. Their largest gap difference was 15.33 ms.
The tag descended at 1.375 and 0.071 m/s. We found no opposing pair
on one tag in the small later sample.

## Check the repeated calls

With repeats, the original gain was 20.86 points (2/128 sign reversals).
The later gain was 15.59 points (2/16). A sequence of calls on one dive
can contribute many successes. These calls do not provide independent encounters.

On `sw061b`, rows 268 and 412 differed by at most 0.7251 ms per opening gap.
The tag descended at 1.695 m/s and rose at 0.087 m/s, respectively.
The calls had different lengths, nine and 18 clicks.

We then required equal lengths and differences below 2 ms for **all** gaps.
We counted fast pairs on the same tag at least 60 seconds apart.
Both original pairs crossed the speed cutoff. The second pair was
`sw061b` rows 72 and 237 (1.114 and 0.816 m/s).
One of three later pairs crossed it, `sw091b` rows 2771 and 2798
(0.851 and 1.376 m/s). In both of these pairs the tag descended
at both times. Neither main sample had a complete match.

## Decision

Reject this timing rule as a reliable indicator of rapid descent.
Keep the association as a clue about context. The same observations cannot
establish a word, an intention or an instruction for another whale.
See the [tests for either direction](../current/dive-intention.md#evidence-for-translation).

[Reproduction](../../experiments/README.md#caller-context) · [Decisions](../../experiments/context-events.csv) · [Sources](../../SOURCES.md)
