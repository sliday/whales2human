# Plan: does a whale change the coda it is making when another whale starts to call over it?

Written on 24 December 2026, before any look at how entered codas end. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov. Exploratory: all recordings were used before for other questions.

A **coda** is a short pattern of clicks. A coda is **entered** if another coda starts while it is still running.

## Question

One sperm whale is in the middle of a coda. Another starts its own on top of it. Does the first whale break off, or run on, or does it finish the coda as its rhythm so far foretold?

This is the shortest possible answer from one whale to another. It needs no guess about who listens: a whale that is calling is there, awake and close enough to be recorded together with the other.

## Closest results, and why ask again

- [T-532](../../theories/current/prolong.md) asked this for tag wearers in 2014 to 2016 and is **inconclusive**: odds of stopping 0.93 times the usual (0.71 to 1.23), 260 entered codas. Its own page says that "inconclusive" was the likely outcome even if nothing happened, and it hangs on how rhythm enters its formula: 1.32 without the last gap.
- [T-42](../../theories/failed/overlap-ending.md) found no early endings: 114 against 114.8, 558 against 558.8 at the birth, 15 against 15. Its outcome was coarse, "at most two more clicks", true of nine codas in ten anyway. It could not see a coda that ran on.

**What is new.** Those tests treat a stop as a matter of chance at every click. But a coda of a known rhythm nearly always ends at the same click. If we compare a coda with others *of the same rhythm so far*, its end is nearly certain in advance, and one whale in twenty that does otherwise stands out. Two more changes: all whales count and not only the wearer, because no label of the caller is needed, and the remote recordings of 2022–23 are added. They were not used for this question.

## Rivals

| Explanation | Early ends | Runs on | Backwards in time |
| --- | --- | --- | --- |
| Finishes as begun | as in matched codas | as in matched codas | as in matched codas |
| Reacts | more, or | more | little change |
| Longer rhythms are entered more often | as matched: rhythm so far and time spent are equal | as matched | as matched |
| Clicks of the two whales mixed up by the marker | may be more | may be more | little change |

## Data

Hashes are checked by the program against [inputs.sha256](../inputs.sha256), [paired-opening.sha256](../paired-opening.sha256) and [prolong.sha256](../prolong.sha256). Nothing is redistributed.

| Collection | Source | Days or parts | Marked by |
| --- | --- | ---: | --- |
| Tags 2014–16 | [S19A](../../SOURCES.md#s19a-retagged-deployment) | 14 days, for each the tag with most codas | people |
| Tags May 2018 | [S04](../../SOURCES.md#s04-may-recordings), 27 sheets without sw140b 19, 21, 26 | 2 days | program, checked by people |
| Remote 2022–23 | [S62R](../../SOURCES.md#s62r-remote-codas), 33 sheets | 17 groups of neighbouring file numbers, which may share a day | program, checked by people |
| Birth 8 July 2023 | [S05](../../SOURCES.md#s05-birth-encounter) | 1 encounter, 17 parts | program |

The first three decide **together**. The birth is one encounter and is reported beside them. All are whales off Dominica.

## Rules

1. **Click times.** Start plus the gaps between clicks. A row stops at the first empty, zero or missing gap. Rows of S19A with more than 41 clicks have an unknown end and are never scored. Codas of one click are left out.
2. **Screen.** In order of time, a coda is dropped if an earlier kept one started within 2 s and either shares a click with it (1 ms) or is its echo: at one common lag all clicks of the shorter but at most one, and at least three, lie within 3 ms of clicks of the other. As in T-2357.
3. **Begun in the clear.** Only codas of three clicks or more, with no other coda sounding from 0.15 s before to 0.15 s after their first click. Codas that start together are another question ([T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357)).
4. **Entry.** The first click of the first other coda that starts inside it.
5. **Time to react.** Clicks count from the first one, third or later, that comes 0.15 s or more after the entry. A coda with no such click is left out. 0.15 s is about the fastest start after a sound in our earlier plans. 0 and 0.3 s are reported.
6. **Matched codas.** At click k: codas of the same day begun in the clear that also reached click k and were not entered up to then, with every gap so far within 15% (0.15 in log). The five nearest in time, same recording first. Fewer than three: click k is not judged.
7. **Foretold end.** If at least 80% of the matched codas end at click k, an end is foretold there. If at most 20% do, going on is foretold. Going from click to click: the coda **ended early** if it stops where going on was foretold, and **ran on** if it goes on where the end was foretold. The first of the two counts. If no click could be judged, the coda is "not comparable". It is counted and listed.
8. **Comparison.** The same walk is done for each of the matched codas of the first click in rule 5, against its own matched codas. The effect is the share of entered codas that ended early (or ran on) minus the mean share among their matched codas. In percent of entered codas.
9. **Range.** Whole days are redrawn 2,000 times (seed 1). 97.5% each, because there are two directions.
10. **O − E**, reported only: the sum over judged clicks of "stopped" minus the share of matched codas that stopped. It also uses rhythms without a clear end. Positive means shorter.

## Counted before the plan

Nothing about how entered codas end was printed.

| | Codas | In the clear | Entered | With time to react | With matched codas | Days with such |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tags 2014–16 | 3,185 | 2,191 | 413 | 371 | 331 | 11 |
| Tags May 2018 | 758 | 576 | 121 | 104 | 93 | 2 |
| Remote 2022–23 | 1,184 | 824 | 124 | 97 | 67 | 6 |
| **Three together** | 5,127 | 3,591 | 658 | 572 | **491** | **19** |
| Birth 2023 | 5,731 | 3,438 | 810 | 639 | 547 | 17 parts |

So 75% of the entered codas can be used. The others are rare rhythms, or were entered too late.

## Decision, for the three together

- **Yes, it changes:** for early ends or for running on, the range lies above 0 and the effect is at least 2.5%. It is called a **possible reaction** only if the birth points the same way and the same test backwards in time gives less than half of it, and it still needs a check of the sound for clicks listed with the wrong whale. Otherwise: "a difference, reaction not shown".
- **No, it finishes as begun:** both ranges stay below 5%, one whale in twenty.
- **Undecided** otherwise.

Printed with it, without a vote: the same test **backwards in time**, codas that **began over another** (they show what mixed-up clicks do without an entry), 0 and 0.3 s to react, gaps within 10 and 20%, ten matched codas, without the largest tag sw061b, and every day.

## Can the test see it?

100 made-up copies of the four collections for each row, [output](worlds.txt). In all but the last two kinds every real entered coda takes over the clicks of a clear coda near it in time that is removed from its own place. Days, busy minutes, rhythms and moments of entry stay real, and nobody has reacted. Then a share of the entered whales reacts.

| Made-up whales, three together | Yes | No | Undecided | Birth: yes |
| --- | ---: | ---: | ---: | ---: |
| **Nobody reacts** | **1** | 98 | 1 | 0 |
| 1 in 20 runs on by a click | 87 | 7 | 6 | 96 |
| 1 in 10 runs on by a click | 100 | 0 | 0 | 100 |
| 1 in 20 breaks off | 86 | 8 | 6 | 88 |
| 1 in 10 breaks off | 100 | 0 | 0 | 100 |
| 1 in 10 reacts, half break off and half run on | 97 | 1 | 2 | 100 |
| Marker's mistake in up to 1 of 10, nobody reacts | **87** | 4 | 9 | 100 |
| Invented, nobody reacts | 0 | 95 | 5 | 0 |
| Invented, extra clicks more common in lively spells | 1 | 69 | 30 | 4 |

- **Marker:** in one entered coda of ten the next click of the other whale is listed as its own, if it fits the rhythm.
- **Invented** whales are made from nothing: two to five of them, each with its own two to four rhythms that it keeps to for a while, its own pace, no overlap with itself, lively spells with three times as many calls, some rhythms entered far more often than others, and 5% of codas unlisted (15% if overlapped). None reacts. In the second kind extra clicks are four times as common in lively spells, when more whales also come in.

**What this tells us before the score.**

- A reaction of one whale in twenty is found in 86 to 87% of tries, and a false yes comes in at most 1% (4% for the birth in the worst kind).
- **The test cannot tell a whale that runs on from a click listed with the wrong whale.** The test backwards does not help with that: it stays near +1 and 0 in both. So a "yes" for running on needs the sound before it is called a reaction, and the page will say so. A "no" is not touched by this, unless a mistake and a reaction cancel exactly.
- Backwards in time the test gives about +1% early and 0% run on when nobody reacts, so only a larger value there is a warning of something shared by both whales.

## What it cannot show

- Changes in the gaps or in the loudness of a coda whose number of clicks stays the same.
- What happens when both start within 0.15 s.
- Rhythms seen fewer than three times on a day.
- Whether the first whale heard the other. "No" would not say so either.
- Other places than Dominica.

## Notes after the score, 24 December 2026

- **A slip in the program.** Rule 7 says "at most 20%". Because of rounding the program did not count exactly one of five as 20%. The second count, written from this text, found it. Corrected in `score.py`. The first score is [output-before-fix.txt](output-before-fix.txt) and the table above comes from [worlds-before-fix.txt](worlds-before-fix.txt). The corrected ones are [output.txt](output.txt) and [worlds.txt](worlds.txt). No verdict changes, and every row of the table for the three together stays within one try of a hundred.
- **What rule 6 hides.** Matched codas share the whole rhythm so far, also the gaps after the entry. A whale that changes to another rhythm of its own after the entry is then judged by the new rhythm. `posthoc.py` shows that the test does not notice this. The result is about breaking off and running on, not about a change of rhythm.

## Notes after an independent review, 24 December 2026

Another agent of the same model recounted everything from this text ([check.py](check.py), [check.txt](check.txt)) and attacked the test. The rules and the verdict above stay as they were. What the result may be said to show is narrower.

- **A whale that stops at once is not tested.** Rule 5 judges a coda only if a click follows 0.15 s or more after the entry. A whale that makes no further click drops out: the entry then falls after its last click. The copies in which whales "break off" all keep that one click. With the stop at once planted in 10, 30 and 60% of the entered codas, the planned test still says "no" (check.txt, part 3).
- **Reactions bunched on some days are seen less often.** The made-up copies spread them evenly. [check_clustered.txt](check_clustered.txt) bunches them.
- **"One whale in twenty" in this text means one coda in twenty.** Whales were not counted.
- **Two lists missing from the data table.** Remote files whose numbers are at most 5 apart form one group: 27, 37–38, 70, 86, 93, 104–109, 116, 131, 157, 163–164, 181–184, 190–192, 203–205, 213, 221–225, 232, 239. The tag with most codas on each of the 14 days: sw061b, sw078a, sw085a, sw090a, sw091b, sw097a, sw100b, sw103a, sw106a, sw114b, sw115b, sw119a, sw133b, sw134a.
- **Days that supply judged codas** are 10, 2 and 5, so 17 and not 19. The table "Counted before the plan" counts days with matched codas for at least the first click.
