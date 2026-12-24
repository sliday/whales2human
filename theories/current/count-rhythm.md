# T-1650 · Do codas of five and six clicks share a rhythm?

**Yes, in this table, beyond what the clan explains. Exploratory: every row was already read by many earlier pages.** When the five-click codas of an encounter end on a longer gap than is usual for their clan, its six-click codas tend to do so too. The link is +.62 over 62 Pacific encounters, p .0001. The 95% interval is +.40 to +.77, and +.24 to +.80 when whole place-years are redrawn. The page claims only a rhythm shared within an encounter, beyond clan; it does not show that click count and rhythm depend on each other. A link beyond place is not shown.

This is about how codas are built. It does not show that a rhythm means anything or that a whale responds to it.

2026-12-22 · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · [Plan](../../experiments/count-rhythm-plan.md), committed as 3aa9dcc5f before the score but not public by then · [output](../../experiments/count-rhythm-results.txt) · [later checks](../../experiments/count-rhythm-stress.txt) · [replay](../../experiments/README.md#count-rhythm)

*Later, 24 December 2026:* [T-2617](../failed/day-style.md) compared days inside one group. Lengths one click apart, like fives and sixes, also shift together from day to day (+.36), and wrong click counts are not excluded as a cause. For lengths two clicks apart or more its planned test found no clear link (+.03, 95% range −.09 to +.23). It does not contradict the links between encounters on this page.

## What was compared

Hersh et al., [S02](../../SOURCES.md#s02-pacific-codas): 22,068 codas of seven clans, with 3 to 10 clicks and a full date, after exact copies are dropped. An encounter joins dates of one clan up to 2 days apart. It counts with 10 or more fives and 10 or more sixes, in a clan with at least three such encounters: 6,022 fives and 2,618 sixes in six clans.

For each coda we take the log of its last gap over the mean of its earlier gaps. This does not depend on tempo and uses no type label. We average it over the fives and over the sixes of an encounter, take off clan means and correlate. Chance comes from shuffling encounters inside clans.

## The planned tests

| Test | Encounters | Link | p |
| --- | ---: | ---: | ---: |
| Main | 62 | +.616 | .0001 |
| Without any one encounter | 61 | at least +.567 | at most .0008 |
| Without any one clan | 43 to 59 | at least +.575 | at most .0040 |
| Shuffled inside clan and place | 41 | +.656 | **.042** |
| The same, dates up to 7 days apart joined (added after the score) | 35 | +.590 | **.14** |
| Dates up to 30 days apart joined | 45 | +.480 | .005 |
| Tempo of both counts taken off | 62 | +.616 | .0001 |
| Against worlds with no link and 5% wrong click counts | 62 | false link +.04 to +.09 | at most .0004 |

All planned tests pass, so the reading fixed in the plan is "shared rhythm beyond clan". The place test passes only under its rules: at least three encounters in a group, dates at most 2 days apart joined. Even 20% wrong counts give a false link of at most +.29 on average (p .011). The link by clan: SI +.92 (three encounters), PO +.85, RI +.70, FP +.66, SH +.60 and **REG +.20**. The Regular clan spaces its clicks evenly nearly everywhere, so it has little to share.

## Checks added after the score

- **A mix of clans?** An FP and an SH encounter of 2014 have evenly spaced fives, as the Regular clan does. A mixed or mislabelled encounter would shift fives and sixes together. If only codas with a last gap over 1.25 times the others are kept, evenly spaced codas cannot make the link. It stays: +.755, p .0001, 32 encounters.
- **A few odd encounters?** Without the 3 encounters farthest from their clan +.517 (p .002), without 6 +.389 (p .021), without 10 +.340 (p .091). Removing the extremes always weakens a correlation, but much of the evidence is in them.
- **Place.** A link beyond place is not shown. With dates up to 7 days apart joined into one encounter it is .14 (35 encounters, +.590), and with 30 days .15. The p of .042 also needs groups of three or more encounters. With two or more it is .054, by ranks .34, and without Galápagos 2014 .36. Two Galápagos groups, FP and SH, carry 91% of the link. Leaving out one encounter lifts p above .05 in 7 of 41 cases.
- A second program, standard library only, gives the same +.616. Ranks give +.456 (p .004), medians +.488 (p .006), the share of codas with a slow ending +.419 (p .005).
- Other pairs of counts, not independent of the main one: 4 and 5 +.50, 5 and 7 +.64, 7 and 8 +.83, 6 and 7 +.38 (p .061).

## Independent check (22 December 2026)

A separate Claude Code (Opus 5.6) session recounted the link from the words of this page, then read the programs and tried to break the result. It is not a check by another person. Everything below the first row was thought of after the score.

| Attack | Result | Reading |
| --- | --- | --- |
| Recount from this page | +.617, 64 encounters. With the rules now stated above, the same +.616 and 62 | Reproduced |
| One recording habit | A stretch of all gaps changes nothing. Relative to same-day fours +.45 (p .005), to same-day sevens +.58 (p .0003). A shared error in the last gap alone would need to be about 35% to make +.58 | Unlikely to be the whole link |
| Another clan, same place and year | +.13 (one-sided p .04), without Galápagos 2014 +.06 (p .19) | A little is shared |
| Fives and sixes from different dates | +.37, from the same dates +.40, 23 encounters | Too few to decide |
| Duplicates | Without 71 sixes that match a five of their encounter plus one click +.60 | Holds |
| Wrong counts aimed at the last or longest gap | Mean false link at most +.06 at 5%, +.21 at 20% | Holds |
| Only codas whose earlier gaps are close to even | Within 0.7 to 1.5 times their median: +.415 (p .17, 33 encounters). Within 0.8 to 1.25 times: −.116 (p .71, 27 encounters). All codas of those 27 encounters: +.217 (p .09) | **Does not hold.** The link rests on codas with uneven earlier gaps |
| Shuffled inside clan and place | p .042 in groups of 3 or more encounters, .054 with 2 or more, .059 with 4 or more. Ranks .34. Dates up to 7 days apart joined .14, 30 days .15. Inside clans alone 30 days still give +.48 (p .005) | **Not shown beyond place** |
| Few encounters | Without any one year at least +.478 (p .005). Without the five that carry most +.34 (p .045), without eight +.17 (p .31) | Rests on few |

**What the filter on even gaps can say.** A wrong click count can make an earlier gap look uneven, so this filter was meant to remove such errors. It also removes real codas that are uneven by nature. The stricter filter keeps 5,004 of 6,022 fives and 1,347 of 2,618 sixes, and no FP encounter is left. 18 of the 27 encounters are of the Regular clan, which has little to share. So it does not refute the link. It shows where the link comes from: clans and codas with uneven gaps. The first version of this table left this row out.

[Recount](../../experiments/count-rhythm-audit/recount.py) · [output](../../experiments/count-rhythm-audit/recount.txt) · [attacks](../../experiments/count-rhythm-audit/attacks.txt) · [follow-ups](../../experiments/count-rhythm-audit/followups.txt) · [wrong counts](../../experiments/count-rhythm-audit/wrong_counts.txt) · [dates joined](../../experiments/count-rhythm-audit/joins.txt)

## What is already published

[Hersh et al. 2022](https://doi.org/10.1073/pnas.2201692119) report "rhythmic 'motifs' in their identity codas" for most clans. The Regular clan's nine identity codas are all evenly spaced. So a shared rhythm **between clans** is known. New here, as far as our search of abstracts and open texts shows, is the same link **between encounters of one clan**, tested on raw gaps. Rendell and Whitehead 2003 and Weilgart and Whitehead 1997 were not read in full.

## Limits

- S02 names no whales. One whale may give most codas of an encounter, so this can be a whale's style, a group's, or that of a place and season.
- Clan labels come from whole repertoires. The checks limit the effect of wrong labels and cannot exclude it.
- The rate of wrong click counts was measured off Dominica, not in the Pacific.
- An error in marking the last click, shared by all codas of an encounter, is not excluded.
- Among codas with nearly even earlier gaps the link is not shown.
- One catalogue and one ocean. New encounters are needed to confirm it.

**What it changes.** A test that treats click count and rhythm as separate signals should hold the encounter fixed, or it will find this link.

**Next decisive test.** Named whales with both counts on several dates: is the link inside one whale, or between whales of a group?
