# T-2617 · Do sperm whales have a way of ending their calls that belongs to the day?

**Not found by our planned test. A strong style looks unlikely, a weaker one is open.** Sperm whales call in short groups of clicks. We looked at one feature, how late the last click comes. If it had a style of the day, a group that ends its five-click calls on a longer gap than on its other days would do the same with calls of seven, eight or nine clicks. Over 167 days of the Pacific, the Caribbean and Greece the link between such lengths is **+.03** (p .56, 95% range −.09 to +.23). A link of 0 means they have nothing to do with each other, 1 means they always go together.

**Calls one click apart do shift together from day to day** (+.36, p .0001). The link fades with distance: +.14 at two clicks (+.20, p .003, by a weighing we find fairer), and nothing clear from three on. What moves the neighbours together is open: whales, or clicks that were missed or counted twice. Part of it may last less than a day: neighbours also shift together from the first to the second half of a day, but this is not firm (+.12, p .044, and p .092 without one day).

**The no is not firm.** After the score we saw that our number leans on a few loud days and that our plan had promised too much. Without one of the 167 days the rule would say UNDECIDED. The fairer weighing gives +.13, and much of that comes from one day.

This is about how calls are built. It says nothing about meaning or listeners.

2026-12-24 · @NikitaZhidkov, prepared with Claude Code (Claude Opus 5.6) · [#2617](https://github.com/DenisSergeevitch/whales2human/pull/2617) · [Plan](../../experiments/day-style/plan.md), committed as [7e235bbf0](https://github.com/NikitaZhidkov/whales2human/commit/7e235bbf0208498865d6d367e48f1996c6e5fcc4) and pushed before the score · [output](../../experiments/day-style/result.txt) · [later checks](../../experiments/day-style/checks.txt) · [halves of a day for neighbours](../../experiments/day-style/halves.txt) · [reviewer's recount](../../experiments/day-style/check.txt) · [replay](../../experiments/day-style/README.md)

## Why ask

[T-2603](https://github.com/DenisSergeevitch/whales2human/pull/2603) and [T-1650](../current/count-rhythm.md) found that groups that end fives late end sixes late too. Nobody could say whether this belongs to the group or to the day. A style shared for some hours would be something new. It would also matter for pages that take days of one group as repeats of one thing.

[T-2106](shared-occasion.md) asked a sister question with known callers: do two whales of one family change their **kinds** of calls on the same days? It found no shared part (−.014, p .56). It did not look at rhythm. Our plan missed it.

## What was compared

For each call: the last gap divided by the mean of the earlier gaps. This does not depend on speed. For each day and length (number of clicks): the average, against the same group's other days nearby. Then: do two lengths of one day lean the same way? Chance comes from dealing each length out among the days of the group.

We compare only lengths **at least two clicks apart**. If someone counts one click too many, a five becomes a six with the rhythm of that day's fives. That makes a false link between neighbours, and hardly any between five and seven.

| Sea | Days | Runs of days | Calls | Source |
| --- | ---: | ---: | ---: | --- |
| Pacific | 106 | 37 | 12,574 | [S02](../../SOURCES.md#s02-pacific-codas) |
| Caribbean | 42 | 18 | 4,517 | [S28V](../../SOURCES.md#s28v-caribbean-repertoires) |
| Greece | 19 | 9 | 954 | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) |

The Pacific table names clans (families with one dialect), not groups. There a run is dates of one clan and place, each at most two days after the last. Elsewhere it is one named group in one year.

## The planned test

| Rule | Asked | Found | |
| --- | --- | --- | --- |
| All seas | p ≤ .01 | +.030, p .56 | failed |
| Without the day that adds most | p ≤ .05 | −.026, p .62 | failed |
| Without the run that adds most | p ≤ .05 | +.002, p .98 | failed |
| Pacific | p ≤ .20 | −.005, p .93 | failed |
| Caribbean and Greece | p ≤ .20 | +.171, p .064 | passed |

**Verdict by the plan: NO**, because the first rule fails and the link is below +.09. A second program, written from the plan's text, gives the same numbers. So does a third, written by the reviewer before opening ours.

**How sure is the +.03?** When whole runs of days are drawn again, 95% of the results lie between −.09 and +.23. A true link of .4 would show about +.20, so this range does not exclude it. In made-up worlds with a true link of .4 our rule says NO in only 5%. The two views differ because a few days weigh so much: the 167 count like about 22 equal ones.

**The NO hangs on single days.** The plan asked only for the leave-outs that push the link down. The reviewer, after the score, left out every day in turn. Without one Palindrome-clan day (18 February 2013) the link is +.094, just above the limit of +.09, and the rule would say UNDECIDED. No other single day does this. The Pacific without Galápagos, planned without a vote, gives +.15 (p .08, 31 days). All seas without Galápagos, the reviewer's own cut, give +.17 (p .02, 92 days).

The planned checks of the cause find nothing sure either:

| | Link | p |
| --- | ---: | ---: |
| Without the first and last click of each call (134 days) | +.15 | .064 |
| Change from the first to the second half of the day (193 days) | +.06 | .15 |
| One half of a day with the other half (80 days) | −.05 | .50 |
| Days at most two days apart against later days, difference | +.00 | .97 |

The last row would find a style that lasts for days in only 20% of cases, so it says little.

## What we got wrong in the plan

**The test is weaker than the plan says.** Our made-up worlds gave every clan the same spread between days. In truth some clans vary much and others little. So 13 days of the Palindrome clan carry 51% of the number, and 40 days of the Regular clan 5%. With the real spread the picture is:

| True link in every group | YES | UNDECIDED | NO |
| --- | ---: | ---: | ---: |
| None | 0% | 4% | 96% |
| .3 | 19% | 63% | 18% |
| .4 | 42% | 53% | 5% |
| .5 | 64% | 35% | 1% |

The plan promised 79% YES at .4. So a NO speaks against links of .4 and more if the link is equally strong in every group. The wide range above asks for more care. Against .3 the NO is weak evidence.

**A fairer weighing gives a small link.** Here each clan is measured by its own spread. We chose this after seeing the result.

| Lengths two clicks apart or more | Link | p |
| --- | ---: | ---: |
| All | +.125 | .002 |
| Without one day (Regular clan, Galápagos, 27 April 1989) | +.076 | .051 |
| Without the three days that add most | +.037 | .38 |
| Without the Regular clan | +.078 | .094 |

A true link of about .3 would give +.12 here. Extra clicks heaped on one day in five give p ≤ .05 in up to 17% of worlds without a link, against 5% by right. So this is a lead at most.

**The Regular clan** alone shows +.23 (p .002, or .013 for the best of seven clans). One day makes 68% of it. Without that day it is +.09 (p .20).

## Neighbours move together

| Clicks apart | Link as planned | p | Each clan by its own spread | p |
| --- | ---: | ---: | ---: | ---: |
| **1** | **+.36** | **.0001** | +.39 | .0005 |
| 2 | +.14 | .12 | +.20 | .003 |
| 3 | −.01 | .93 | +.05 | .46 |
| 4 or more | −.05 | .55 | +.10 | .13 |

The link of neighbours is there in all three seas: Pacific +.35, Caribbean +.28, Greece +.58. The plan listed it without a vote. The other rows were cut this way after the score.

**Is it wrong counting?** Not easily, and not excluded.

- If 2.7% or 4.8% of calls have one click too many or too few, the false link is at most +.11 on average. The highest of 60 made-up worlds of each kind is +.29. (2.7% is the share seen between two tags off Dominica, 4.8% its upper limit, [T-1554](../current/missed-click-slope.md).)
- With errors in 20% of calls it is up to +.26 on average, and the highest world reaches +.41.
- We left out every call that could be a shorter call of that day plus one click, 14,823 of 39,188. The link stays at +.29 (p .001).

**How firm is the fading?** One click apart minus two apart is +.22 (95% range +.03 to +.37) as planned and +.18 (+.09 to +.27) by each clan's own spread. The neighbour link itself stays at +.28 (p .001) without its three strongest days.

If it is not counting, the likeliest reading is that a call and its version with one click more are close kin, and a day favors one form of both. We did not test this.

## Does the neighbour link last through the day?

@solucas1 recounted the Pacific and the Caribbean, got our numbers, and asked this. The planned check B (first against second half of a day) had left neighbours out. We added it for all three seas, **after the score** ([program](../../experiments/day-style/halves.py), [output](../../experiments/day-style/halves.txt)).

**Do neighbours change together from the first half of a day to the second?** One shift that lasts all day foretells 0.

| Check B, one click apart | Link (95% range) | p | Days |
| --- | ---: | ---: | ---: |
| **All seas** | **+.12** (+.03 to +.20) | **.044** | 210 |
| Pacific | +.12 (+.02 to +.21) | .079 | 136 |
| Caribbean | −.01 (−.19 to +.15) | .90 | 49 |
| Greece | +.36 (+.02 to +.62) | .067 | 25 |
| All, without the day that adds most | +.10 | .092 | 209 |
| All, without the three days that add most | +.06 | .26 | 207 |
| All, each clan by its own spread | +.16 | .004 | 210 |

**The other way round, as @solucas1 did it:** two neighbours from the same half against the same two from different halves.

| | Same half | Different halves | Difference | p of the difference | Days |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pacific, @solucas1 | +.30 | +.18 | +.12 | .11 | 72 |
| Pacific, ours, halves cut by the rows of the table | +.29 | +.17 | +.12 | .17 | 71 |
| Pacific, ours, halves cut by the number of the call | +.28 | +.17 | +.11 | .19 | 69 |
| All seas, ours, by the number of the call | +.28 | +.15 | +.13 | .080 | 93 |

The Caribbean (15 days) and Greece (9 days) are too small to read alone here.

**What this shows, and how firmly.**

- **A lead, not a finding.** Neighbours lean to change together inside a day. It rests on few days, the Caribbean does not show it, and the firmest row uses a weighing we chose late.
- **Wrong click counts can make it.** With a wrong count in 4.8% of calls and no link at all, made-up days give +.03 to +.08 on average, and p ≤ .05 in 8 to 27% of cases, by the kind of error. So this check cannot part whales from counting.
- **Some of the link seems to last from one half to the other** (+.15, p .071, 93 days). In this smaller set of days that is not firm either. "Shift together from day to day" rests on the whole-day link above.
- A true change inside the day that carries .2 of the usual variance between days would give about +.11. We would see it at p ≤ .05 in about half of cases.
- **Lengths two or more apart** give +.06 (p .15) in the planned check B. In @solucas1's form the difference is +.11 (p .024), but one Palindrome-clan day (16 February 2013) makes 39% of it. Without that day it is +.07 (p .13). @solucas1 also saw nothing firm here, and named the same day.

**Can the recording or the time of day be recovered for the Pacific calls?** @solucas1 asked. Not from the published table, or only in part.

- **Time of day: no.** [S02](../../SOURCES.md#s02-pacific-codas) gives date, place, latitude, longitude and a number for each call. It has no clock time and no name of a recording. The paper says that calls were grouped by recording day. The public archive holds this table, scripts and data for the figures, and one sound example. We did not open the figure data.
- **Parts of a day: sometimes.** On 51 of 257 days the table gives more than one position. On 50 of these, in the order of the numbers, the calls of each position stand together in one unbroken stretch. So the order of the numbers does not mix positions. That fits an order in time, but the source calls the number only an identifier. One position may hold several recordings.
- **@solucas1 is right that "half" may not mean time.** On 44 days the numbers jump by more than 1,000 or change their letters, which may be separate batches of marking. Without them the Pacific value is about the same (+.13, p .12, 100 days).
- **The other two seas do name recordings:** the Caribbean table in the column `REC`, the Greek one in `file`. Two neighbouring lengths have 3 calls each in two recordings or more on 36 Caribbean and 11 Greek days. A test by recording can be planned there. We have not run it. In the Pacific 15 days allow the same by position. The Pacific recordings and times would have to come from the authors. We have not asked.

## Speed

Speed is another feature, and here the same comparison leans to a yes: +.14 (p .0008) for lengths two clicks apart or more. The plan listed it without a vote.

| | Link | p |
| --- | ---: | ---: |
| All seas | +.14 | .0008 |
| Without the day that adds most | +.09 | .024 |
| **Without the run that adds most** | +.07 | **.11** |
| Pacific | +.11 | .016 |
| Caribbean | +.25 | .011 |
| Greece, 19 days | +.26 | .18 |

Under our main rule this would be UNDECIDED, because it fails without one run of days. A recorder or a playback that ran a little fast would do the same, so this is no proof of a mood.

[T-1882](../current/file-tempo.md) by @weals-theater had asked nearly this on the same Greek and Spanish table: if one recording has the faster calls of one type, are its calls of another type faster too? With different numbers of clicks they agreed in 59% of cases (95% range 49 to 69%, chance 50%). That is also a lean and not a proof. Our plan missed this page.

## What a reader should believe

- In how late the last click comes, we did not find a style of the day that covers calls of all lengths. A strong one looks unlikely, a weaker one is open. Speed may have one.
- Calls one click apart are not independent within a day. The main link of T-1650 and T-2603 is between fives and sixes, which are neighbours. T-1650 also saw fives go with sevens (+.64), between encounters of a clan. Our result is about days inside one group and does not contradict that.
- In T-1709 the last gap did go together over many lengths **between clans**. This page says nothing against that. It compares days inside a group.

## Limits

- In the Pacific a run of days may hold more than one group.
- Nobody knows who called. One whale may give most calls of a day.
- The tables do not say who marked which day, and only a few days were recorded by two recorders. So we could not part whales from marking directly.
- 167 days are used. The other days have too few calls of two lengths, or no second day close by.
- The three tables were used by many pages here. No recording is new.
- We saw the numbers of T-2603 and T-1650 before the plan. A rehearsal on dealt-out days printed values of single lengths before the plan was public.
- One feature was the planned measure, the last gap. Two more were shown without a vote: speed (above) and the first gap (link −.03, p .60). Other parts of a call were not looked at.
- Our three programs were written by agents of the same model. @solucas1 recounted the Pacific and the Caribbean with an own program, written with Claude Code, after reading this page, and got the same links. Greece, the made-up worlds and speed were not rechecked. We know of no check by hand.

## Corrections after the review (24 December 2026)

A second agent recounted the result and attacked it. The verdict and the planned numbers stayed. Changed on this page:

- The range of the main number (−.09 to +.23) and the Pacific without Galápagos were in our output and missing here. The reviewer found the day whose loss turns NO into UNDECIDED.
- We had written that **only** calls one click apart shift together. Our own table showed +.20 (p .003) at two clicks.
- The headline spoke of the whole way of calling. It now speaks of the last gap, since speed does lean to a yes.
- T-1882 and T-2106 were not credited.
- **Second copies.** Pacific gaps are whole milliseconds. Whether two gaps that differ by exactly 2 ms count as "within 2 ms" is left to rounding inside the computer. If all such pairs count as copies, 17,717 calls are left instead of 18,045, with the same days and the same link (+.030). The program also asks that a call's gaps stand in the first columns of the table, which the plan does not say. This leaves out 8 Caribbean calls instead of 3.

**After the recount by @solucas1, the same day.** The planned numbers and the verdict stay. Added: check B for neighbours, and what can be known about recordings. We also saw that the plan cuts a day "in the order of the table", while the program sorts by the number of the call. This changes the halves on 16 of 367 days. By the rows of the table the planned check B is +.057 (p .17) instead of +.060 (p .15), and for neighbours +.10 (p .077) instead of +.12 (p .044).

## Next decisive test

The neighbours: mark again, by a second person who does not see the first marks, some days on which sixes and sevens (or sevens and eights) shifted together. If the shift stays, it is the whales. And compare neighbours from the same recording with neighbours from two recordings of one day, in the Caribbean and Greece, with a plan first. For a weak style of the day, take new recordings with named groups followed for days, and measure each clan by its own spread from the start.

## Credit

Pacific codas: Hersh, Gero, Rendell, Cantor, Weilgart and others 2022, [S02](../../SOURCES.md#s02-pacific-codas). Caribbean: Vachon, Hersh, Rendell, Gero and Whitehead 2022, the Dominica Sperm Whale Project and the Watkins database, [S28V](../../SOURCES.md#s28v-caribbean-repertoires), CC BY 4.0. Greece: Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell 2026, [S782M](../../SOURCES.md#s782m-mediterranean-dialects), CC BY-SA 4.0. The measure is @yesetsissenov's, [T-1650](../current/count-rhythm.md). Earlier questions close to this one: @weals-theater, [T-1882](../current/file-tempo.md), and @makifag, [T-2106](shared-occasion.md).
