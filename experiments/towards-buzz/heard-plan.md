# Third plan: the same score in minutes when sound is known to have passed

Owner @kateryna-che. Agent: Claude through Claude Code. 23 December 2026. Committed before this score. Parents: [first plan](plan.md), [second plan](other-dates-plan.md).

Both earlier parts share one weakness: nobody knew if the two whales were within earshot. For some minutes we can tell. When the click lists of both tags hold **the same run of usual clicks**, one whale's clicks reached the other's tag.
If a listener does go toward a buzz it hears, the pull should show in those minutes and be larger than in the rest.

## Rules

Buzz, hunt, moments, cases, forecast, score and the minute before are as in [plan.md](plan.md). All seven dates go in. New:

- **A click on both lists.** Usual clicks have more than 0.2 s to both neighbours. Five in a row on one list, whose four gaps the other list repeats to 2 ms within 2.5 s, count (`shared` of [T-1229](../companion-stop/companion_stop.py)). Both ways round.
- **Pairs.** Such clicks must be more than ten times as many as at the worst of six wrong clocks (off by 61, 307 and 911 s, both ways). At least ten buzzes must fall in heard moments.
- **Heard moment.** A counted moment within 5 min of such a click. Every other counted moment of the pair is **the rest**.
- **Chance.** As before, but heard moments are joined end to end and their buzzes moved along among heard moments only. The same for the rest.

## Data

| Pair | Clicks on both lists | Worst wrong clock | Buzzes heard, rest |
| --- | ---: | ---: | ---: |
| 2019-08-29 Norway, sw19_241a and b | 4,638 | 10 | 164, 202 |
| 2018-05-20 Dominica, sw18_140a and b | 404 | 40 | 23, 163 |

Nine other pairs have too few such clicks or too few buzzes beside them. So this is mostly **one pair on one day**, and 140a/b only just passes the rule.

## Decision

1. Heard buzzes: p ≤ .05, one-sided, toward. 2. Heard less the rest: p ≤ .05. Both: a lead for whales in earshot. Otherwise **not supported there either**.

Reported, never deciding: each date and direction, 2 and 10 min in place of 5, 30 and 120 s in place of 60.

## What this can see

A pull of 4.2 m in heard minutes would be found in half of all worlds, one of 6.4 m in 80%. For heard less the rest 5.0 and 7.5 m. So only a strong pull shows.

## Already seen

The scores of whole pairs and directions in the first part (241a/b +0.20 m, 140a/b +3.00 m), the counts and spreads above. Not the heard minutes apart from the rest. **Exploratory.**

## Limits known now

Usual clicks are louder than buzzes. A minute in which they passed does not prove that a buzz did. Shared clicks also mean the whales are near each other, so a pull could come from nearness and not from hearing.
