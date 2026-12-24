# Plan: does the excess of near-simultaneous starts exist in other years?

Written on 2026-12-23, after [plan.md](plan.md) was scored and before any count on the three collections below. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

**Why.** [T-2357](../../theories/failed/answering-alone.md) rejects answering alone on the tags of 2014 to 2016. [T-1099](../../theories/failed/last-round.md) asked whether the fast starts exist elsewhere. In May 2018 it had 4 against 4.8 expected, too few.

**The idea.** One whale cannot start two codas 0.15 s apart. So two starts that close are two whales, whoever they are, and no caller label is needed. That opens recordings whose callers are unknown.

**Closest results.** [T-129](../../theories/current/role-free.md) counts overlaps of any kind without labels, and in the remote recordings of 2023 finds fewer than its reference (0.79). [T-1068](../../theories/current/remote-join.md) looks at 0 to 0.2 s after an onset for 27 inferred listeners there: 6 against 7.16. Both speak against a repeat. What separates the explanations is the shape within half a second, which neither gives.

## Score

Over all pairs of codas in one recording: **A** = (pairs starting less than 0.15 s apart / 0.15) divided by (pairs 0.15 to 0.5 s apart / 0.35).

- A is 1 if starts ignore each other. Answers that need 0.15 s push it below 1. Starting together pushes it above 1.
- Both windows need two whales, almost always. The number of whales and codas missed because they overlap therefore change A little, unless the closest pairs are missed most. That would lower A.

**Screen.** In time order, a coda is dropped if an earlier kept one started within 2 s and either shares a click with it (1 ms), or matches it as an echo: at one common lag all clicks of the shorter coda but at most one, and at least three, lie within 3 ms of clicks of the other. 1 and 10 ms are reported too. A row needs at least two clicks.

**Range.** 95%, redrawing whole groups 5,000 times.

## Development, already seen

On 2014 to 2016 (one tag for each of 14 dates) A = 1.32 (1.04 to 2.02). Planted worlds of plan.md, 500 each: no link 1.04 (0.81 to 1.29), answers only 0.60 (0.49 to **0.76**), together 1.19 (0.99 to 1.45). [Output](elsewhere-develop.txt).

## Scored once

| Collection | Groups redrawn | Note |
| --- | --- | --- |
| Tags of May 2018, [S04](../../SOURCES.md#s04-may-recordings) | 27 sheets | Two dates. The three overlapping sheets of sw140b (19, 21, 26) stay out. Sheets without labels are used |
| Remote recordings 2022–23, [S62R](../../SOURCES.md#s62r-remote-codas) | file number, letters joined | No tag, other annotators |
| Birth of 8 July 2023, [S05](../../SOURCES.md#s05-birth-encounter) | 17 segments | One encounter, annotated by a program |

**Rule for each collection:**

- **Repeats** if the lower end of the range is above 0.76, so answering alone is rejected there too. **Clearly together** if it is also above 1.
- **Does not repeat** if the upper end is below 1.04, the lower end of 2014 to 2016.
- **Undecided** otherwise, or with fewer than 20 pairs within 0.5 s.

The main question is answered "yes, elsewhere too" only if at least one of the two collections marked by people (May, remote) repeats and neither fails. The birth alone cannot decide it, because a program separated its voices.

**Limits known now.** The planted 0.76 comes from the rhythms of 2014 to 2016. All three collections were used before for other questions. Dominica whales throughout: this is another set of dates, not another population. On a remote recorder two starts can seem up to some tens of ms closer or further apart than they were, by the path to each whale.

**Note after review, 2026-12-23.** A of 2014 to 2016 is counted over whole recordings, the planted limits inside the screened clusters of plan.md. Found by @siriusfreak. The limits stay as frozen. In the same clusters A is 1.26 (1.02 to 1.91).
