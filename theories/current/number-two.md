# T-2618 · Which results take "whale number 2" for one whale, and do they hold if it is not?

[#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618) · @NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · audit on reused recordings, exploratory · [plan](../../experiments/number-two/plan.md) · [list of pages](../../experiments/number-two/reading.csv)

**Nine of the eleven results that we ran again keep their answer. In the other two a "no" can no longer be told: T-1852, and one half of T-1388. And T-129 may be less than half as large as published.** On one Dominica tag the caller numbers start again in each conversation, so "number 2" there is several whales ([T-2595](https://github.com/DenisSergeevitch/whales2human/pull/2595)). We looked for results that follow a number through a whole file or tag, and ran them again with each number valid inside one conversation only. The nine all say "yes", and each keeps more than four fifths of its size.

**[T-1852](coda-order-reversibility.md): the calls of one whale have no direction in time.** The test still prints "no", but it has gone nearly blind. A rule followed in 30% of the steps is now found in 30% of made-up tables, before in 83%. The first version of this page said "stands". @DenisSergeevitch [asked for the check](https://github.com/DenisSergeevitch/whales2human/pull/2618#pullrequestreview-6494888964) that shows it.

**[T-1388](last-gap.md): the way a whale ends its calls is a passing state and not a signature.** That calls within 10 s end alike stands. "Not a signature" rested on calls 100 to 1,000 s apart, and four of five of those pairs compared a number in one conversation with the same number in another, where it need not be the same whale. With the numbers read right, one caller does stay more alike there (p .04, before .12), but with a fifth of the pairs, and wrong cuts do the same. So it cannot be told.

**[T-129](role-free.md) depends on how chance is worked out.** It counts codas that start inside another whale's coda: 1.77 times as many as expected. With renamed numbers it is 1.66. If a whale can also call only inside its own conversation when we work out chance, it is **1.34**. That is 44% of the published effect. The excess itself stays, whichever date is left out (1.30 to 1.40).

**The README table does not rest on this,** as far as we could see. The main program of none of its rows follows a number through a whole file. **The list is a lower bound:** we judged each page by one program.

**Two results of others need a few words:** T-1935 (its range of T-548 turns by a small margin) and T-2595 (its borderline p for T-1752 needs one more cut than the numbers). [Both are below](#the-two-that-need-words).

## Why it matters

A *coda* is a short pattern of clicks. Two public tables, S01 and S19A, give each coda a caller number: 1 for the whale that wears the tag (the *wearer*), 2, 3, 4 for the others. Hundreds of programs here use these numbers. If number 2 is several whales, a result about "the rhythm of one whale" could be wrong.

## The list

[The rule](../../experiments/number-two/rule.md) was pushed before we read any verdict for this. A small program then read the text of all 5,775 programs on `main`.

| Step | Left |
| --- | ---: |
| Programs that read S01 or S19A and name the caller number | 1,814 |
| ... and follow it or group by it, not only ask "is this the wearer?" | 1,160 |
| Pages in `theories/current` and `discoveries` that name such a program | 207 |
| Pages where the number joins codas across a **whole file or tag**, judged by one program per page | **at least 40** |
| ... of these with a standing yes or no | at least 17 |

In 26 of the 40 the whole file enters only through the baseline or the chance model. The other 167 pages use the number in a short window (79), not as a sequence (67), take all other whales together (17), or already read the conversation (4). Each has its reason [in the list](../../experiments/number-two/reading.csv). All 1,814 programs are [listed too](../../experiments/number-two/programs.csv).

**What the list can miss.** 131 of the 207 pages name more than one such program. We read one program for each page, 191 in all, since some pages share one. **244 others that these pages name were not read**, for example 25 of the 28 behind [shared rhythm](shared-rhythm.md). One of them is a side check of a README row: the [voice check](closing-voice.md) that the closing page links takes one pulse spacing for a number over the whole file. That check is itself inconclusive.

*Corrected on 24 December 2026, after the review:* the first version said 28 pages, 13 with a standing answer. The review found one page in the wrong class and one (T-86) judged by the program of another study. We then searched all left-out pages for programs that shuffle or turn the row of a number over the whole file, and moved seven.

*Corrected again on 24 December 2026, after a [review](https://github.com/DenisSergeevitch/whales2human/pull/2618#pullrequestreview-6494888964) by @DenisSergeevitch:* our list program lost a number that was stored as `role[i] = ...`. He named three programs, and all three were wrong in the list. Looking for more of the kind we found that it had also left out 290 programs, most of them because they get the table in their command and do not name it. The rule stayed, [the program was put right](../../experiments/number-two/rule.md) and run on the same commit. The list grew from 1,524 to 1,814 programs, from 187 to 207 pages and from 35 to 40 pages that follow a number over a whole file. His three ([one](tempo-loop.md), [two](conductor.md), [three](interleaved.md)) do so in their chance model only, and their own answer is "inconclusive". With renamed numbers their scored hits stay the same or nearly so. The largest change is in the second control of `interleaved.md`: it reaches the observed 16 targets in 210 of 999 draws in place of 119 ([output](../../experiments/number-two/added.txt)). **Two of the added pages have a standing answer, T-1805 and T-1388,** and both are in the table below.

**Why so little is at stake.** In S01 only four of 219 files hold more than one conversation, three of them from 2 March 2015. In S19A it is one of 233. A program that uses the file and the number together can go wrong nowhere else. Of 2,182 steps from one coda of a number to its next, 62 (3%) run into another conversation.

## The results

We ran the authors' programs unchanged (for wrong cuts and planted habits in T-1388 the same sum in our own code, which first gives his table) and renamed the numbers in the table that they read: number 2 of conversation 7 became 702. The wearer stayed 1. The control cuts the same files as often, at 40 sets of wrong moments.

| Result | As published | Numbers renamed | Renamed at wrong moments | Each conversation its own file | Reading |
| --- | --- | --- | --- | --- | --- |
| [T-129](role-free.md): codas start inside another whale's coda more often than expected | 663 against 374.7, ratio 1.77 | 663 against 399.5, **1.66** | 1.66 to 1.67 | 663 against 494.8, **1.34** | stands if renamed, **less than half** in the other reading |
| [T-548](join-cycle.md): others start within 1 s after the wearer more often than their own rhythm says | 1.92 times (1.03 to 3.60) | **2.01** (1.15 to 3.51) | 1.84 to 2.12, range above 1 in 29 of 40 | the same 2.01 | stands by its first rule. Weakened before: by T-1935, and without look-alike codas it is 1.38 (0.82 to 2.30) |
| [T-1027](voice-dependence.md): the timing of one voice depends on another | score 8.73, 45 of 47 exchanges | **8.20**, 45 of 47 | 8.15 to 9.44 | 7.47, 57 of 62 | stands |
| [T-1389](coda-1389.md): the number with the longer coda has the longer one again | 72.9%, by its last coda 54.8%, 63 cases | **73.1%, 55.2%**, 54 cases | lead of 16.8 to 20.8 points | 73.0%, 54.5%, 49 cases | stands |
| [T-1852](coda-order-reversibility.md), test 2a: *no* direction of time in the calls of one number | p .41 and .32, 376 steps | p .36 and .33, 257 steps, **but a planted rule is found in 30% of tables, before 83%** | *no* in all 40 | does not apply, its key is the date | **cannot be told** (first version: "stands") |
| [Tempo windows](tempo-agreement-windows.md): tempo is closer within 15 s than further away | +.047 in the first 5 s | **+.039** | +.038 to +.048 | +.040 | stands |
| [T-765](idle-roles.md): the whale that was idle longer calls next | 63.3% against 31.4% | **63.3% against 31.4%** | lead of 31.2 to 31.6 points | 63.3% against 31.4% | stands |
| T-765: each number keeps its own rhythm | 94.2% against 50%, 207 cases | **94.1%**, 169 cases | lead of 43.6 to 45.1 points | 94.0%, 163 cases | stands |
| *Found after the review:* [T-138](reply-gap-anchor.md): others seldom start in the 2 s after a coda | 488 against 717.2, ratio 0.68 | 489 against 764.8, **0.64** | 0.64 to 0.65 | 0.52 | stands |
| *Found after the review:* [T-395](role-arrival.md): two labels, two arrival differences, in one recording | 45 of 45 pairs | the same 45 of 45 | not run | the same | stands |
| *Added after the second review:* [T-1805](call-entropy.md), Dominica: order holds information beyond repeats in the calls of one number | 0.222 bits, p .005, 1,005 calls | **0.271 bits, p .005**, 484 calls | 0.222 to 0.301 bits | does not apply, its key is the date | stands |
| *Added after the second review:* [T-1388](last-gap.md): two calls of one number within 10 s end more alike than those of two | +.343, 3,069 pairs | **+.343**, 3,058 pairs | +.341 to +.345 | +.343 | stands |
| T-1388: at 100 to 1,000 s they do *not* | +.056, p .12, 30,575 pairs | **+.085, p .04**, 5,880 pairs | +.078 to +.088, the *no* is lost in all 40 | +.053, p .13, 1,533 pairs | **cannot be told** |

"Stands" was fixed before the score, for the renamed numbers: the author's own rule gives the same answer and at least half of the effect is left (for a *no*, half of the steps). After the review a *no* must also show that it could still have been lost: a planted effect must be found in at least 80% of made-up tables. The column "each conversation its own file" was planned as a second reading that does not decide. The rows marked as added came after the reviews. For each of them the rule was written down and pushed before we ran it, and so was the 80%.

- **T-129 in the second reading.** Renaming alone still lets whale 702 call at any time in the whole file when chance is worked out. That makes chance too small, because the file also holds the silences between conversations. We think the second reading is the fairer one for this result. By our rule it would say "changes": 40 sets of wrong cuts of the same kind give 1.38 to 1.48, and none goes as low as 1.34 (this control was added by [the review](../../experiments/number-two/review.txt), after the score). Most of the drop still comes from cutting at all, not from the numbers. It is also not new: [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) had found about 1.4 inside bouts of calls, as the page of [T-548](join-cycle.md) reports.
- **The same cut makes T-138 stronger.** It says that others start *less* often than chance, so a chance that was too small had hidden part of it. Its main question, whether the pause counts from the last click or the first, stays inconclusive.
- **Cutting at wrong moments explains most of what T-129 and the tempo result lose when renamed.** For T-129 the real borders still lower the ratio slightly more than all 40 sets of wrong cuts. For the tempo result 3 of 40 go as low.
- **T-548 is the most fragile.** Its size hardly moves, but its range is wide and touches 1 easily.
- **T-1852 keeps its *no* only by losing data.** It joined a number over the whole tag, so the codas of whales without the tag fall by half (850 to 420), and what is left is mostly the wearers. We ran the author's own power check on the renamed rows ([output](../../experiments/number-two/power.txt)). His page says that its *no* rules out two things. A rule followed in 25% of the steps, for rhythm: found in 66% of tables, before in 93%. A rule in 30% of the steps, for click counts: found in 30%, before in 83%. Our limit was 80% for both. Neither the *no* nor a direction is shown.
- **T-1388 loses its "not a signature".** Of its 30,575 pairs of "one caller" at 100 to 1,000 s, 25,335 are of whales without the tag on 2 March 2015, and only 640 of these stay inside one conversation. The rest compared a number in one conversation with the same number in another, where it need not be the same whale. All 25,335 together average 0.00. The wearer of that day is one whale for sure, and her endings *are* alike at that distance: +.27 in 4,780 pairs, not far below the +.32 within 10 s. The other whales' 640 pairs give −.08. We saw this split after the run, and it is **one whale on one date**: a hint that an ending can last, and no more. Most of the change comes from any cut, so it is not proof that the numbers did it.
- **T-1805 keeps its answer on 48% of its calls.** Its direction test, open before (p .024), gives p .30.
- **The two predictions of T-765 that had failed** do not change either (64.8% against 73.8%; 79.6% against 73.7%).

**T-2595 had re-read two more.** We repeated them with only the numbers renamed. T-1560 gives .516 and .510 as published. T-1866 gives +.052 on S01, as published. Both stand.

## The two that need words

### T-1752 and the borderline "found"

T-2595 put a conversation in place of a file. That cuts the row of every whale, the wearer too. The wearer is one whale, so nothing is wrong with following her from one conversation to the next. We looked at this after the score.

| Whose row is cut between conversations | Pairs | Correlation | p |
| --- | ---: | ---: | ---: |
| Nobody's, as published | 3,164 | −.023 | .75 |
| **The other whales' only** | 1,897 | +.013 | **.30** |
| The wearer's only | 2,768 | −.016 | .70 |
| Everybody's, as in T-2595 | 1,590 | +.049 | .04 |

So the mixed numbers alone do not turn T-1752, and this reading is not a weaker test than the others ([below](#could-the-test-have-failed)). T-2595 already said that its .04 is no finding, and since 24 December it carries this table too. **What stays from T-2595:** the numbers do start again, and p .75 rested partly on steps that no whale made. (T-2595 now says that this cost the test part of its sensitivity, not all of it.) The last row repeats its number exactly, so our machine works. (Our plan expected .04 from renaming alone. That was our mistake: we had not seen that T-2595 also cuts the wearer.)

### T-1935 and the range of T-548

T-1935 asked how wide the range of T-548 should be when one takes 14 dates and 15 wearers seriously. The plan left it out because it rests on T-548. We ran its second program after the score.

| | Ratio | Range over dates | Range over wearers |
| --- | ---: | ---: | ---: |
| As published | 1.92 | 0.97 to 3.83 | 0.99 to 3.75 |
| By conversation | 2.01 | **1.08 to 3.72** | 1.12 to 3.61 |

The sentence "neither range excludes no effect" is no longer true for T-548 in this reading. Its warning is. In made-up data without an effect, a result as clear as this appears in 5 to 6% of studies (8 to 9% as published), where 2.5% is meant. And the lower end is above 1 in 16 of 40 draws with wrong cuts. By the rule of our plan this is **"cannot be told"**.

## Trying to break "stands"

- **Numbers trusted even less.** We let a number hold only until the next pause of 10 s in the file, or of 4 s. Six of the seven planned results fit this test (not T-1852, whose key is the date). Five keep their answer (the ratio of T-129 falls to 1.48 at 4 s). T-548 does not: 1.92 (0.95 to 3.89) and 1.76 (0.81 to 3.82).
- **Did we sort the pages rightly?** We ran seven programs that we had left out, among them two behind README rows. Two print the same lines. One prints one different line, with no result in it. The other four change by at most one scored case, of 61 to 224. ([Output](../../experiments/number-two/sort.txt).)
- **A second count** without any of these programs, and [a third](../../experiments/number-two/review.txt) by the reviewer, give the same T-129 (1.66), the same four numbers of pairs for T-1752, and the same choices for T-765 ([output](../../experiments/number-two/second_count.txt)).

## Could the test have failed?

**Only in part, and "stands" was the likely outcome.** On [made-up whales](../../experiments/number-two/worlds.txt) with the real timetable, where number 2 truly is a new whale in each conversation, reading by file or by conversation gave nearly the same value for most of these results. Most give each date the same weight, and only one or two dates have such files.

- **False alarms, with their denominators.** Where number 2 was one whale all along (40 tables), the rule never said "changes". That is weak evidence for some results, because a table must first give an answer that can be lost. It did in 40 tables for T-1752 and for both parts of T-765, in 22 for T-548, 21 for T-1027, 20 for T-129, 7 for the tempo result and only 3 for T-1389. The plan said "for any of the eight results" without these numbers, as @DenisSergeevitch pointed out.
- **Planted faults.** For T-1752 the rule said "changes" in 9 of 20 tables where each conversation had its own habits, and "cannot be told" in 7. **T-548 moves there too, from +.062 by file to −.009 by conversation,** against what our plan said. But none of those 20 tables gave T-548 a standing answer, so the rule had nothing to catch. (The real value moves the other way, from +.654 to +.696.) The other planned results moved little. So for the planned results we do not know how often the rule would catch a fault.
- **A *no* that stands by losing data.** This was a hole in our rule. It is closed for T-1852 and T-1388 (above). For T-1752, our check with a known answer, the *no* passes the same question. With only the other whales cut, a planted link of 13% of shared changes is found in 91% of 200 tables, of 10% in 76%, and none in 5.5% (as published 82%, 66% and 14.5%). This was run last.

So "stands" means "does not rest on the numbers". It does not mean "is right".

## Limits

- **Numbers can still be wrong inside a conversation,** and one whale can have two numbers. We did not test that.
- We read the lines that use the number in one program for each of the 207 pages, not in the 244 others that these pages name. For 137 pages that program is not named on the page itself but in its plan or replay section. Our second search looked only for shuffles and rotations. For the programs we ran, we read the parts that make the score.
- The rule called a window "short" up to 30 s. Many programs use 60 s, and we put these with the short ones. This was settled in the plan.
- **Not run:** [reply power](reply-power.md), which uses the whole file in its rotations only and needs 1,000 made-up tables for each of 20 programs, and [boundaries](overlap-boundaries.md), which uses the count of T-129.
- 728 programs that follow or group by a number belong to no standing page, most of them to `theories/failed`. They are listed and not run.
- For T-548, T-1852 and T-1752 we called the authors' functions and not the whole script. For T-548 this is the version with one baseline per number.
- One agent did the study and a second agent of the same model reviewed it. @DenisSergeevitch counted parts of the plan again (the files with several conversations, the 62 crossing steps, the renamed rows) and got the same. No person has checked the results, and nobody listened to the sound.

**What to do.** Follow a number inside one conversation: `Tag` with `Bout` in S19A. For most results here this will change little. When chance is worked out by shuffling or turning a row of calls, do that inside the conversation too. The next useful test is the one that this audit cannot do: how often a number is wrong *inside* a conversation, which needs direction or a second tag.

## Run it again

```sh
P=experiments/number-two
python3 -I $P/list.py REPO OUT            # the machine list, reads text only; REPO is a checkout of 5dfbd1e6f
python3 -I $P/rerun.py check  "$D"        # what the renamed tables change
python3 -I $P/rerun.py worlds "$D" 20     # made-up whales, about 35 minutes
python3 -I $P/rerun.py score  "$D"        # about 20 minutes
python3 -I $P/rerun.py sort   "$D"
python3 -I $P/after.py  "$D"              # chosen after the score, about 15 minutes
python3 -I $P/check.py  "$D"              # second count
python3 -I $P/review.py "$D"              # the reviewer's count
python3 -I $P/revisit.py "$D"             # T-138 and T-395, about 3 minutes
python3 -I $P/power.py "$D"               # could T-1852 still find a direction? 3 minutes
python3 -I $P/power.py "$D" switch        # the same for T-1752, about 12 minutes
python3 -I $P/added.py "$D"               # T-1805, T-1388 and the three pages named in the review, about 25 minutes
```

`$D` holds `S01/sperm-whale-dialogues.csv`, `S01/DominicaCodas.csv`, `S19A/dswp-2014-2016-retagged-maor-2025.csv`, `S05/Haifa_annotations.csv`, `S04/*.xls` and `Remote/*.xls`. Python 3.12, NumPy 2.5.5, SciPy 1.18.1, xlrd 2, and pandas for `added.py`, run with Python 3.14 and pandas 3.1.2. [Score](../../experiments/number-two/output.txt) · [later checks](../../experiments/number-two/after.txt) · [after the review](../../experiments/number-two/revisit.txt) · [power](../../experiments/number-two/power.txt) and [added pages](../../experiments/number-two/added.txt), after the second review.

Data: [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma and colleagues and [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, both on recordings of the Dominica Sperm Whale Project. The tests belong to their authors: @vezmenov, @Takexito, @sergey-nechaev, @weals-theater, @Against61, @lebedevilya, @makifag, @vikzh, @Linklow, @gulldan, @boris-timofeenko.
