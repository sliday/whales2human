# Plan: do sperm whales have a way of calling that belongs to the day?

@NikitaZhidkov, prepared with Claude Code (Claude Opus 5.6) · 24 December 2026 · written before any two call lengths of one day were compared for this question · [program](day_style.py) · [counts](counts.txt) · [trial on made-up worlds](control.txt)

## Question

Sperm whales call in short groups of clicks, codas. Here "length" means the number of clicks. When a group of whales ends its five-click calls on a longer gap than on its other days, does it end its calls of seven or eight clicks on a longer gap that day too? If so, calls of different kinds share a style that belongs to the day, on top of what the group, clan (families with one dialect), place and season give.

**Why it matters.** Several pages here ([T-1650](../../theories/current/count-rhythm.md), [T-1709](../../theories/current/accent.md), [T-1685](../../theories/current/contrast.md)) take days of one group as repeats of one thing. A style shared for some hours by whales near each other would be something new.

**Closest result.** [T-2603](https://github.com/DenisSergeevitch/whales2human/pull/2603) found that groups that end fives late end sixes late too (+.53, 30 groups). A look after the score asked whether this is the group or the day. Seven Greek families pointed to the day, the Caribbean did not, and one date made half of the day-by-day link. T-1650 had the same doubt in the Pacific (+.40 on the same dates, +.37 on different dates, 23 encounters). [Gero and others 2016](https://doi.org/10.1098/rsos.160061) treat a day as one sample to allow for likeness within a day. We found no paper that measures a day's style shared by calls of different lengths. We did not read all of the older papers in full.

**Data shared with them.** All of it. The Pacific table served T-1650, and the other two served T-2603. New are the comparison (a group against itself on other days), six lengths more, and the Pacific as the main table.

## What was already seen

- The T-2603 and T-1650 numbers above. Fives with sixes of the same date, in the Caribbean and Greece, were seen by day. The main test leaves out all pairs of neighbouring lengths, so five with six does not enter.
- Counts of calls, days and groups, and how widely daily means spread for each length alone.
- One rehearsal of the scoring code on dealt-out days printed values of single lengths with their numbers of calls. Real pairs could be pieced together from it. We did not do that, and the measure and rules were fixed. Only one constant (.10 to .09 in the reading NO) was changed later, from the made-up worlds.
- **Not seen:** any two lengths of one real day side by side.

## Data

| Sea | Version | Rows kept |
| --- | --- | --- |
| Pacific, [S02](../../SOURCES.md#s02-pacific-codas), Hersh and others 2022 | SHA-256 `96bbf264…84acf` | with a clan and a full date |
| Caribbean, [S28V](../../SOURCES.md#s28v-caribbean-repertoires), Vachon and others 2022, CC BY 4.0, sheet `FULL` | `0fbb7f49…ff63c8` | with a label other than `UNK` in `FVUnit` |
| Greece, [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh and others 2026, CC BY-SA 4.0 | `67148f6e…ebe2d71` | `loc` HEL, a named family (`socunit` not empty and without `UNK`), a named dialect |

Calls of 3 to 10 clicks whose number of positive gaps is the click count minus one. A call whose every gap is within 2 ms of an earlier kept call of the same table, date and length is a second copy and is left out. Every number left out is in [counts.txt](counts.txt).

**Block: days of one group close in time.** Days are compared only inside a block.

- Pacific: same clan and place, each date at most 2 days after the one before. The table has no group names. Groups there stay together for about a week, so such a run is mostly one group, but not surely.
- Caribbean: same label and calendar year. Mixed labels (such as F-U) count as groups of their own.
- Greece: same family, dialect and calendar year.

| | Blocks | Days | Pairs of lengths | Calls |
| --- | ---: | ---: | ---: | ---: |
| Pacific | 37 | 106 | 820 | 12,574 |
| Caribbean | 18 | 42 | 151 | 4,517 |
| Greece | 9 | 19 | 58 | 954 |

That is 167 days in 64 blocks. In the Pacific 106 of 258 dates can be used, in the two other seas fewer than half. The rest have one usable length or no second day close by.

## Measure

1. **Lean** of a call: the log of its last gap over the mean of its earlier gaps. It does not depend on speed.
2. For each day and length with at least 3 calls: the mean lean, minus the mean of these daily means over the block. A length needs two such days in the block.
3. Multiply by n/(n + 4), n being the number of calls, so that few calls count for less. Divide by the root mean square of such values for that sea and length.
4. **Link:** over all days and all pairs of lengths **at least two clicks apart**, the sum of products of the two values, divided by half the sum of their squares. 1 is full agreement, 0 none.

**Why two clicks apart.** If a click is added to a five by mistake, it becomes a six with the rhythm of that day's fives. That makes a false link between neighbours, wherever the click falls. It cannot link five with seven, except when two mistakes meet.

**Chance.** Within each block the values of each length are dealt out again among the days that have this length. 9,999 deals, two-sided p, seed 20261224.

## Main rule

**YES** needs all of these. "p" always comes with a positive link.

1. All seas together: p ≤ .01.
2. Without the day that adds most to the link: p ≤ .05.
3. Without the block that adds most: p ≤ .05.
4. The Pacific alone: p ≤ .20. 5. The Caribbean and Greece together: p ≤ .20. In these two the groups have names, so a change of group cannot make the link.

**NO:** rule 1 fails and the link is below +.09. In 95% of worlds with a true link of .3 it is higher.
**UNDECIDED:** anything else.

When a day or block is left out, the values of the others stay as they are.

## Can the rule tell?

300 made-up worlds each. Real calls, with every length dealt out among the days of its block, so that no link is left. Then a link or an error is planted. "True link" is the correlation of the real day values, before noise. T-2603 found +.53 between groups, so we call .4 a plausible size.

| World | Mean link shown | YES |
| --- | ---: | ---: |
| No link | +.00 | 0.3% |
| Every length wanders on its own from day to day, or jumps once | +.00 | 0% |
| True link .2 | +.12 | 20.0% |
| True link .3 | +.18 | 57.0% |
| **True link .4** | +.24 | **79.0%** |
| True link .5 | +.32 | 88.3% |
| True link .4 that lasts over several days | +.10 | 11.7% |
| Extra click in 2.7% or 4.8% of calls: any gap split, an earlier gap, an echo 5 to 30 ms after a click, before the call, after the call | at most +.04 | at most 0.7% |
| The same, all errors heaped on one day in five, or on the second half of such days | at most +.04 | at most 0.7% |
| Missed first, inner or last click in 4.8%, heaped | at most +.01 | at most 0.7% |
| **Last click of all calls of a day marked up to 10, 20 or 30 ms too early or late** | +.04, +.13, +.25 | **0.7%, 30%, 88%** |

2.7% is the share of calls whose click count differed between two tags off Dominica, 4.8% its upper limit ([T-1554](../../theories/current/missed-click-slope.md)). So wrong counts hardly fool the rule. A habit in placing the last click can, if it is as large as 20 ms. A style that lasts for days will mostly be missed, since the block mean takes it away.

## If YES: whales or marking?

One person may mark one day in one sitting, with one threshold, recorder and playback speed. Speed cannot change the measure. The tables never show two groups on one day or, on more than a few days, two recorders, so those tests are not possible. Two others are.

**A. Inner clicks only.** Drop the first and last click of every call and repeat the measure on calls of five clicks or more (last inner gap over the mean of the earlier inner gaps; 134 days, 594 pairs). A habit in placing the first or last click foretells **0**. A style of the whole rhythm foretells a link. If the true link is .3, .4 or .5 there, p ≤ .05 comes in 80%, 97% and 99% of worlds. Misplaced last clicks pass in 4%, wrong counts in 3 to 9%.

**B. First against second half of the day.** Split a day's calls, in the order of the table, at the middle. For each length with 3 calls in each half take the change of the mean lean. Do two lengths change together? (Weight k/(k + 2) with k = 1/(1/n₁ + 1/n₂), scaled as above; chance: the sign of each change is drawn again.) 193 days. One setting for the day foretells **0**. Whales that shift, or take turns, foretell a link. A true link that carries .2 or .4 of the usual variance between days is found in 56% and 94% of worlds.

| A | B | Reading |
| --- | --- | --- |
| p ≤ .05 | any | Not made by placing the first or last click. With the table above, no marking slip we could think of makes it. Which whales, one or many, stays open |
| fails | p ≤ .05 | A part of the style changes within the day, which one setting per day cannot make. The rest open |
| fails | fails | Cause open, said in the title |

B is reported and read also when the main rule says no, because a style of an hour would hide from it.

**One talkative whale** passes A and B just as well as a style shared by many. The tables name too few callers to part them. This will be said next to any yes.

## Shown without a vote

- One half of a day with the other half, against other days: does the style hold through the day?
- Fading: is a length closer to another length on a day at most 2 days off than on a later day of the block? 69 near and 107 far pairs of days. Chance: whole days change places. This finds a style that lasts days in only 20% of worlds, so a miss says little.
- Each sea, each Pacific clan, the Pacific without Galápagos, neighbouring lengths, each pair of lengths, the mean of the call type taken off (Pacific), the first gap, speed, a 95% range over blocks, and every day with its values.

A test turned round in time has no meaning for the main rule, since neither length comes first.

## What it cannot show

- Who called. A day's style may be one whale's.
- In the Pacific, a run of days may hold two groups. Then "day" may mean "group".
- Whether whales notice the style or mean anything by it.
- Clans were named from whole days of calls. Days are compared inside a clan, so this should not matter.
- Other habits of a marker, such as choosing which calls are clear enough to mark.
- We screened this one question in depth. It was given to us by the review of T-2603.
