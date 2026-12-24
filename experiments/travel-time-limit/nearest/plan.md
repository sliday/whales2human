# Plan: who is "the nearest whale" in PR 2549's second answer?

Written 2026-12-24, revised after gates 1 and 2 (after gate 2 only wording). Type: **post hoc correction of our own page**, on three spent encounters. It recalibrates a method. It is not news about whales, and the listener stage stays at 0 of 4.

**Outcomes seen so far: nearly all of them, from throwaway runs (section 9).** We expect "depends on the meaning". This is a careful repeat with frozen code and a second author, not a test of an open question.

> **Not for the outside author.** They get `plan-outside.md`, the one base file it names, and the data. If the two plans ever differ in a rule, stop and settle it before the freeze.

**Base plan** = [`plan.md`](../../../experiments/travel-time-limit/plan.md) at commit `e75f67b6ecf264fe2fda2f53fb65caa82b7bd518`, SHA-256 `aaa4b88040a37beccb83e3c2a034472dfcb11d35fe7c74652b51a750f6c72c2b`. Its outside version, `plan-outside.md`, has SHA-256 `33cf100066827c0701f2a34415abe57199a7871d805474754b3784d606e3e894`. Data, score, exact ties, filling, planting, random numbers and "missed by both beats" are taken from there **unchanged**. Only what differs is written here.

## 1. The correction that is published whatever comes out

Settled by two counts, the modeller's and an independent one from the text (`audit/numbers.md`, all 98 moves), for meaning A as published:

- **The unit is a click with a regular interval before and after** (a "change"), because only these can enter the score. They are 63% of the clicks in the scored minutes. 43% of them were pushed. In 13% of these minutes none of them was, in 22% fewer than one in ten.
- Over **every** click of the same minutes: 42% pushed, no push in 8% of the minutes, fewer than one in ten in 19%. So about 92% of the scored minutes had a push on at least one click (gate 2 with its own program, and the planner with the published modules, all 98 moves).
- Of the clicks that the nearest-only score **uses**, 51% were pushed by some whale and 29% by the very whale being scored.
- 69% of the missing pushes: the chosen whale's track did not cover that moment. 31%: a gap in it that could not be filled. One shared 10-s bin is enough to be "nearest".

Text, word for word:

> **Correction, 24 December 2026.** Behind our second answer, the whale chosen as nearest often had no click cycle in the record at that moment, and then nobody pushed. We counted the clicks with a regular interval before and after, because only these can enter the score. In the minutes that were scored, only 43% of them got a push. In 13% of these minutes none of them did, and in 22% fewer than one in ten. Our frozen plan said that "some whale pushes in nearly every minute that can be scored". Counting every click, about 92% of the scored minutes did have at least one push. But the sentence was misleading: most clicks got none, and we had not counted them. It also called this meaning "the kindest to the published limit". That is wrong: in trial runs two other meanings let fewer pushes escape.

It goes out as it stands if the run is not accepted by 20:00. After scoring:

- **"No verdict":** the text stays, with "in trial runs".
- **Any other verdict, and cells 44 and 46 both miss a smaller share of sets than cell 24:** "in trial runs" becomes "in a later run".
- **Any other verdict, and they do not:** the last two sentences become: 'It also called this meaning "the kindest to the published limit". We had no evidence for that.'

**Where it goes.** The frozen base plan is not edited. Old numbers stay visible, marked with the meaning they belong to.

| Place | What changes |
| --- | --- |
| `experiments/travel-time-limit/results.md` | The correction on top. The bold headline, the table under "The two answers", section 2, "The old r", "Limits by delay" and the cell tables get "nearest whale as published first" and both shares of section 4. "By the rules of the plan both corrections are **supported**" gets the new verdict beside it |
| The same page, "Checks" | Withdrawn by quotation: "'Told the whale' shows that the single whale's push is there, and that the published beats dilute it." New: it catches a push that is missing or clearly too small, and only in minutes in which the pushing whale can be scored. Sign, exact size and time are checked by the receipt |
| The same page, "How firm the answers are" and "Repeat it" | The column for question 2 is marked "nearest whale as published first". `QUESTION 2: supported` stays as the output of the old command, with the new verdict beside it. The new commands, running time and number of sets are added |
| `theories/current/side-by-side.md` | The headline, the 53% row, "One whale only" |
| `LOG.md`, row of PR 2549 | The 53%, "no limit found up to 12 ms", "both questions supported" |
| Text of PR 2549 | The one-sentence claim, the 53% row, "One whale only" |
| `DISCOVERY_REVIEWS.md` and the row in `theories/current/README.md` | They do not quote the 53%, but say that the limit assumes every whale pushing. They get a link to the correction. Under "falls" this half of the sentence goes |
| `SOURCES.md`, `experiments/README.md` | No wrong number. They get the new use and the new commands |

The **fixed partner** (45 of 50 at 5 ms, 23 of 50 at 12 ms), the **delayed nearest-whale cells** and the "stricter nearest-only beat" (8 instead of 55 of 100) were also published without any share reached. Every page that quotes them says so and prints both shares beside them.

## 2. Question

**Does the answer "a 5 ms push from the nearest whale only escapes both published beats" depend on who counts as the nearest whale?**

| | This correction | Rival |
| --- | --- | --- |
| Prediction at 5 ms | open under one meaning, excluded under another | the same answer under all three |

The meanings differ in two things at once: whether anybody pushes, and whether the pusher is the whale that the score looks at. **So no cause is claimed.** Only the muted cell (section 4) holds the second roughly apart from the first, and it does not decide.

**Unit of independence:** the encounter. There are three, all spent, and 16 July 2017 holds about 80% of the weight. More planted sets make the arithmetic more precise. They add no whales.

## 3. The three meanings

At most one whale pushes at a click. The minute is that of B's **recorded** click. "Good gap" means at least 0.5 ms in that minute. "Has a phase" means in the filled copy, at the rebuilt click s_k - 10M - L.

**"Whale" means one followed track, here and on the page.** A track lasts about 48 s in the median. A whale that falls silent under A may go on under another track number, and a change of pusher under B may be one animal. Nobody has measured how often.

| Meaning | Who pushes | What it stands for | What it cannot stand for |
| --- | --- | --- | --- |
| **A. As published** | the smallest good gap in the minute. If that track has no phase, nobody | the track nearest in direction at some time in the minute, taken to be silent whenever the record has lost it | a real whale that the tracker lost. It would go on pushing |
| **B. Nearest now** | at each click, the smallest good gap among tracks that have a phase at that moment | B reacts to whichever track is nearest and clicking just then. The pusher can change within a minute | one lasting partner |
| **C. Nearest that can be scored** | the smallest good gap among tracks whose pair-minute passes the score's own rules on the **recorded** tracks. If it has no phase at a click, nobody | the nearest track that clicks through enough of the minute, clear of B's own clicks | a choice that a whale could make. It is a favourable case, defined by the score |

**No meaning is "the right one",** and the page says so. Which whale a real B would react to is unknown, and no result here can settle it. The list is closed: no meaning is added or removed, whatever comes out.

- B uses the gap of the whole minute, as A and the score do. The modeller's version used the 10-s bin and is another meaning.
- C: the minute must be a counted minute of the recorded B, the gap good, and at least 15 clicks left under "Clicks used", with A's clicks as recorded. It is settled before the rebuild and does not depend on L.
- **Exact ties:** all rules of the base plan's section 3 hold, with its margin of 1e-9. In each meaning, whales within 1e-9 ms of the smallest gap *among those who can be chosen* are tied, and the first in the file wins. There is no margin for the beats against the published values: at or below counts as missed.

## 4. Score

**Primary score: the share of planted sets missed by both published beats at 5 ms without delay, for each meaning.** Missed means a pooled beat at or below +9.1166 **and** a nearest-only beat at or below +12.1248, r recomputed. States come from the exact two-sided 95% interval against 2.5%, as in the base plan. The page writes "excluded" for closed.

| Sets | Open | Closed |
| ---: | ---: | ---: |
| 3,000 | 93 or more | 58 or fewer |
| 1,500 | 51 or more | 25 or fewer |
| 1,000 | 36 or more | 15 or fewer |
| 600 | 24 or more | 7 or fewer |
| 400 | 18 or more | 3 or fewer |
| 300 | 14 or more | 2 or fewer |

### Two shares reached (new, required)

A click k is reached if a whale was chosen there and has a phase. Exact wording: `plan-outside.md`, section 3.

| | Over which clicks | Counts if |
| --- | --- | --- |
| **R, by any whale.** On the page: "clicks with a regular interval before and after, in the scored minutes: pushed" | all changes in counted minutes of the rebuilt B with at least one scored pair-minute, each minute once | click k is reached |
| **S, by the scored whale** | the clicks **kept** in the pair-minutes that the nearest-only beat scores | click k is reached **and the pusher is that pair's A** |

- Both also weighted by I / u^4 of the nearest-only row. Beside R: the share of minutes with fewer than one in ten changes reached (exactly one in ten is not fewer), and with none.
- **Pooling over a cell is always a ratio of sums:** numerators and denominators are added over all its sets, then divided. This also holds for the minutes and the weighted versions.
- **R and S stand beside every missed share,** on every page and in the verdict table.
- All shares come from pairs moved apart by 2 to 10 minutes. For real same-minute pairs they are unknown, and this run does not count them. The page says so.

**Clarified on 2026-12-24, before the freeze,** after the outside author listed its readings. The same rules stand in `plan-outside.md`, section 3:

1. The minutes with "none" and with "fewer than one in ten" reached count pushes from **any** whale, over the same changes as R.
2. The nearest-only row of a minute is the **scored** pair-minute with the smallest gap. If the nearest whale has too few clicks left to be scored, a farther whale stands in. The minute is not dropped.
3. Meaning B, ties: the 1e-9 ms is taken against the smallest gap among the whales that have a phase at that click.
4. Meaning C: only whales that B hears can be chosen.
5. Meaning C: the 15 clicks are counted with A's recorded clicks and B's recorded times. A minute that counts only after the rebuild has no pusher.
6. Muting goes by the minute of B's recorded click. It changes who pushes, never what is scored.
7. A change belongs to the minute of the **rebuilt** click k. Its pusher was chosen by the minute of the **recorded** click k.
8. Weighted shares: the minute's own fraction (R, or S of its row) times I / u^4 of its nearest-only row.

### Cells

Seeds `default_rng(1_000_000_000 + 10_000_000 * cell + i)`, i from 0. Source: filled copy.

| Cell | Meaning | Push, ms | Delay | Sets |
| ---: | --- | ---: | ---: | ---: |
| **23, 24** | A | 4, 5 | 0 | published, 150 and 400. Not scored anew |
| **43** | **B** | **4** | 0 | **600** |
| **44** | **B** | **5** | 0 | **1,500** |
| **45** | **C** | **4** | 0 | **1,000** |
| **46** | **C** | **5** | 0 | **3,000** |
| 47 to 51 | B | 3, 6, 8, 10, 12 | 0 | 400, 600, 600, 400, 400 |
| 52 to 56 | C | 3, 4.5, 6, 8, 12 | 0 | 400, 1,500, 600, 400, 400 |
| 57 to 60 | B | 5, 8, then 5, 8 | 1 s, then 2 s | 300 each |
| 61 to 64 | C | 5, 8, then 5, 8 | 1 s, then 2 s | 300 each |
| 65 | C muted | 5 | 0 | 400 |

**14,600 new sets.** The throwaway program took 404 s for 13,000 sets with 8 workers, but the built one also works out receipts and shares and takes **about 16 minutes**. Cells and numbers of sets do not change after the freeze. Bold cells decide.

**C muted** (beside the verdict): as C, but whole minutes of B, drawn at random with chance 0.43, get no push. The chance was set so that R comes near A's. Its draws come from a second generator, `default_rng(2_000_000_000 + 10_000_000 * cell + i)`, described in `plan-outside.md`, section 2. Set against A it shows what differs at the same R, when the pusher is more often the scored whale. The page reports the numbers and claims no cause. It is not a fourth meaning and can never decide.

**Limit for each meaning,** by the base plan's rule: "open up to a ms, excluded from b ms", where b is the smallest closed size with every larger size also closed. Otherwise "none found up to 12 ms". With no size open it reads "no size open, excluded from b ms". A keeps its published "none found up to 12 ms".

**Beside the verdict:** cells 57 to 65 (no limit is stated from two sizes), the published r, each beat alone, and the share of sets at or below 16 July's own pooled value (+4.0460). The nearest-only beat has no published value by date, so "missed by both" cannot be split by date. The page says so.

**No new statistic on real same-minute pairs.** Only the published +9.1166, +12.1248 and +4.0460 are used.

## 5. Checks

"Stops" means no verdict.

| Check | Passes if | What it could catch | Stops |
| --- | --- | --- | --- |
| **S, the push arrives where the score looks.** The check that was missing in PR 2549 | at least **2/3**, pooled, in cells 45 and 46 | a push that is made, but by a whale the score does not look at | yes |
| **R, somebody pushes** | at least **2/3**, pooled, in cells 43 to 46 | a planting in which nobody pushes | yes |
| **The same code on meaning A** | R **and** S of cell 24 are **below** 2/3 | a check that cannot fail | yes |
| **Old cells again,** all sets of cells 23 and 24, before the freeze | every beat within 1e-6 of the published rows, 98 and 212 missed | a change that broke the old planting | no freeze |
| **Receipt** in cells 43 to 56 and 65: a second function works out pusher and push again from the finished track, and chooses the pusher with code of its own | within 1e-7 s, no other pusher | wrong whale, sign, size or time | yes |
| **Told the whale,** cell 46: score only pair-minutes whose A pushed at more than half of the minute's changes | median beat at least 0.8 x 28.12 = **22.496** (28.12 is the published median of cell 8, 5 ms from every whale) | a push that is missing or clearly too small. **Not** a reversed sign, a doubled size or a delay of 2 s: all three passed on made-up tracks, and the receipt catches them. **Not** a push that lands on another whale's rows: those are left out by construction | yes |
| The same for cell 44 | reported only | | no |
| **Outside program,** cells 24 and 43 to 46, sets 0 to 99 | section 6 | a wrong reading of the text | yes |

- **No bar for S under A and B.** A low value belongs to their meaning. It is printed.
- **The bars of 2/3 apply to each named cell by itself,** and to the plain share, not the weighted one.
- Both bars of 2/3 were chosen after the values had been seen: R 0.43, 0.98 and 0.76, S 0.29, 0.52 and 0.90 for A, B and C.
- **If a check that stops fails after scoring:** a rerun only if the program departs from the text, with the same seeds and both results shown. Otherwise "no verdict". No bar, cell or number of sets is changed for it.
- **For information,** no scoring: R and S in all sets of cells 23 and 24, and in sets 0 to 49 of the published cells 8 and 25 to 34. For "every whale", R counts a click if at least one whale pushed, S if the scored whale did.
- **Positive control:** 12 ms under B and C (cells 51 and 56) should be closed. If either is not, the page says that the beats cannot catch even 12 ms from one whale. This does not stop the verdict.
- **No push, anchor, every whale:** published cells 1 to 3, 6, 8 and 21. With size 0 the meanings are identical, so nothing is run again.
- Future cue, own past and shared situation: not applicable. Nothing here claims a response.

## 6. The outside author

A fresh agent that has seen neither this run nor round 2 of the free group. It works from `plan-outside.md`. **Its report is in before our scoring starts.** It also does cell 65. A disagreement there removes that cell from the table and from the receipt check and stops nothing else, unless the fault lies in a step that all cells use.

- Moves and all whole-number counts behind R and S must be equal, set by set. Both beats must agree within **1e-6**, the weighted sums within one part in a million.
- One set in 100 per cell may differ if a click on the edge of a 1e-9 margin is shown and the set stays on the same side of both published values.
- Afterwards it counts the misses, R and S in all rows of our cells 43 to 46. These must be equal.
- If the two differ, the captain compares both with the text, without looking at which reading helps. The program that departs from the text is corrected and run again on the same seeds, and both results stay visible. If the text allows both readings: no verdict.

## 7. Verdict

B and C each get one word from the rule that PR 2549 used for its second question:

| Word | Condition |
| --- | --- |
| **escapes** | 4 ms **and** 5 ms are open |
| **caught** | 5 ms is closed |
| **unsettled** | anything else |

A is "escapes", as published. The first rule that fits is the verdict:

| Verdict | Condition |
| --- | --- |
| **No verdict** | a check marked "stops" fails |
| **The answer falls** | B **and** C are caught |
| **It holds for all three meanings** | B **and** C escape |
| **It depends on the meaning** | one of B and C escapes, the other is caught |
| **Inconclusive** | anything else: B or C is unsettled |

Until both files of the outside author are in (its sets, and its count of our rows), any verdict is printed with "(provisional)".

**The exact sentences.** N is the missed share. [state] is "open" or "excluded by the 2.5% rule". Shares are whole percent, below 10% with one decimal.

- **Holds:** "If only the nearest whale pushes, a push of 5 ms escapes both published beats under all three meanings of 'nearest' that we tried: in 53%, N_B% and N_C% of planted sets, all open."
- **Depends:** "Whether a push of 5 ms from the nearest whale only escapes both published beats depends on who counts as the nearest whale. It is missed in 53% of planted sets (open) if that is the nearest whale of the minute, clicking or not, in N_B% ([state]) if it is the nearest whale clicking at that moment, and in N_C% ([state]) if it is the nearest whale that the score can use. We cannot say which of these a real whale would follow, so we give no single limit for one whale."
- **Falls:** "Our second answer does not stand as a general statement. Under the two other meanings of 'nearest' that we tried, a push of 5 ms from one whale is excluded by the 2.5% rule: it is missed in N_B% and N_C% of planted sets. The published 53% holds only for the meaning published first."
- **Inconclusive:** "This run does not settle whether our second answer depends on who counts as the nearest whale. The published 53% holds only for the meaning published first." Then one sentence for B and one for C, by its word:
  - *escapes:* "For [meaning], 5 ms escapes: it is missed in N% of planted sets (open)."
  - *caught:* "For [meaning], 5 ms is excluded by the 2.5% rule: it is missed in N% of planted sets."
  - *unsettled:* "For [meaning], the rule gives no answer: 4 ms is missed in N4% (interval, open / unclear / excluded) and 5 ms in N5% (interval, open / unclear)."
- **No verdict:** the correction of section 1, the failed check, and "The 53% should not be used until this is repaired."

**After each of the first four, always:**

> "At 5 ms, the push reached R_A%, R_B% and R_C% of the clicks with a regular interval before and after, in the scored minutes. Of the clicks that the nearest-only score used, S_A%, S_B% and S_C% were pushed by the very whale being scored. Trial runs before the freeze had pointed to 'depends on the meaning', and we chose the two other meanings after seeing the first of these runs. With only the first two meanings, the result would be: 5 ms [escapes under both / escapes under the first and is excluded under the second / escapes under the first and is not settled under the second]. 'Whale' here means one followed track."

R and S come from cells 24, 44 and 46, over all their sets. The bracket follows from B's word: escapes, caught, unsettled. It is no second verdict. Then comes the table: meaning, R, S, missed share with interval and state at 4 and 5 ms, limit.

**In every case**

- "No limit was found up to 12 ms" may stand only next to "for the meaning published first".
- If 4 ms is open under B and C, the page may add: "At 4 ms a push from one whale escapes under all three meanings, while the same push from every whale is excluded (0 of 150)." It is not a rescue of the 5 ms statement.
- The word "supported" for question 2 is kept only under "holds". Otherwise the verdict above replaces it, with the old one still visible.

**What cannot change the verdict:** the muted cell, delayed cells, other sizes, the published r, either beat alone, dates, the fixed partner, the modeller's version by 10-s bins, and question 1. **Never written:** that a whale pushes another, that one meaning is right, that a result under C is a limit for real whales, or why the meanings differ.

## 8. Power

Throwaway program (`nearest-planner/power.py` in the scratchpad), moved pairs, 600 sets each, cell 46 with 2,000. As a test it gave 55 of 100 for sets 0 to 99 of cell 24, as published. The chances average over what these sets leave unknown (Jeffreys prior). They assume that all checks pass.

| World | Missed by both at 4 / 5 ms | Holds | **Depends** | Falls | Inconclusive |
| --- | --- | ---: | ---: | ---: | ---: |
| **Full effect:** B and C as defined | B 40 / 20%, C 7.3 / 1.1% | 0.00 | **0.99** | 0.00 | 0.01 |
| **Half effect:** in C, a coin per minute decides between the pushers of A and C | B as above, C 35 / 12% | **1.00** | **0.00** | 0.00 | 0.00 |
| **No effect:** B and C push like A | 69 / 52% | **1.00** | 0.00 | 0.00 | 0.00 |
| Both like C | 7.3 / 1.1% | 0.00 | 0.00 | **0.93** | 0.07 |

- **At half the effect the verdict is "holds", rightly by its own rule:** 5 ms still escapes in 12%. The verdict asks whether the *answer* at 5 ms changes, not whether the share does. The table under every verdict shows the share.
- **Smallest useful effect:** a meaning under which 5 ms goes from open to closed. 5 ms and 2.5% are PR 2549's own.
- If the true share of C were 2% instead of 1.1%, cell 46 would close in only 43% of runs. Otherwise the result would be "inconclusive".
- C at 4.5 ms lies near the line (3.3%) and may stay unclear.

## 9. What has already been seen

**Published:** cells 23 to 30, all of PR 2549. **Real pairs:** only T-1171's published values.

**The modeller, round 2,** on the seeds of cell 24, missed by both:

| Meaning | Result |
| --- | --- |
| A | 212 of 400 at 5 ms. By size: 163, 150, 136, 118 and 64 of 200 at 3, 3.5, 4, 4.5 and 6 ms |
| C | 6 of 400 at 5 ms. 71, 39, 14, 6 and 0 of 200 at 3, 3.5, 4, 4.5 and 6 ms |
| B, but with gaps by 10-s bin | 59 of 200 at 5 ms. 100, 21 and 1 of 200 at 4, 6 and 8 ms |

**The planner, before gate 1,** seeds from 7,000,000,000, missed by both, no delay, 600 sets each unless noted:

| Meaning | 3 | 4 | 4.5 | 5 | 6 | 8 | 10 | 12 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | | 412 | | 312 | | | | |
| B | 391 | 240 | | 119 | 40 | 0 | 0 | 0 |
| C | 202 | 44 | 20 | 22 of 2,000 | 0 | 0 | | 0 |
| Coin between A and C (R 0.59) | | 208 | | 74 | | | | |

- With a delay, of 100: B at 5 and 8 ms 47 and 8 (1 s), 70 and 17 (2 s). C 10 and 0 (1 s), 46 and 10 (2 s).
- Told the whale at 5 ms, median: A +24.0, B +23.6, C +26.6. The bar is 22.496.
- On sets 0 to 99 of cell 24: A 55, B 21, C 2. A first trial of 40 sets per rule at 5 ms: A 21, B 5, C 0, coin 3.
- So expect limits of about 8 ms for B and 5 ms for C.

**Gate 1,** seeds from 8,800,000,000, missed by both: at 5 ms A 228 of 400, B 105 of 600, C 5 of 1,000, C muted 108 of 400. At 4 ms B 83 of 200, C 15 of 200. Not in the power table.

**Shares reached at 5 ms.** Three counts: independent (all moves), gate 1, and the planner after gate 1 (40 sets per row, seeds from 7,500,000,000, no beat worked out).

| Meaning | R | S | S, weighted |
| --- | --- | --- | --- |
| A | 0.43, 0.43, 0.43 | 0.29, 0.29, 0.30 | 0.28, –, 0.28 |
| B | 0.98, 0.98, 0.98 | 0.52, 0.52, 0.53 | 0.54, –, 0.54 |
| C | 0.76, 0.76, 0.76 | 0.90, 0.90, 0.91 | 0.91, –, 0.90 |
| C muted | –, 0.42, 0.43 | –, 0.51, 0.51 | –, –, 0.45 |

At 4 ms the planner found R 0.98 and S 0.53 for B, 0.76 and 0.92 for C.

**Gate 2 and after, pushes only, no beat:** gate 2 repeated the planner's 40 sets per row (A at 5 ms, B and C at 4 and 5 ms, C muted at 5 ms, seeds from 7,500,000,000) and got the same shares to four decimals. It also counted A at 5 ms over all 98 moves, seeds from 9,100,000,000. The planner counted that again, seeds from 7,700,000,040. Pushed, over every click: 42.2 and 42.5%. Minutes without any push: 7.7 and 7.7%. Under one in ten: 18.5 and 18.5%.

**The build and the outside author, before the freeze:**

- The builder ran all sets of cells 23 and 24 again (published seeds): every beat as published, 98 and 212 missed. Two faults put into the first 5 sets of cell 24 on purpose had to disagree, and did.
- It counted pushes and receipts only, 40 sets per row with the seeds of the unused cell 650: A at 5 ms, B and C at 4 and 5 ms, C muted at 5 ms. No beat and no missed share.
- It timed the new cells' work on the real tracks without any output of results.
- The outside author ran sets 0 to 99 of cell 24: 55 missed by both, as published.

**Chosen after seeing results:** meanings B and C themselves (the modeller, after noticing the missing pushes), the gap by minute in B (after the modeller's 30% by 10-s bin and the independent R, but before anyone had its missed share), S and the muted cell (gate 1, after its runs), the bars of 2/3, "told the whale" being required for C only, and the numbers of sets. **Not chosen here:** 4 and 5 ms, 2.5%, "missed by both", and the rule behind "escapes" and "caught".

## 10. Steps and output

**From gate 1 until the freeze, nobody runs B, C or C muted on the real tracks in a way that prints or saves a beat or a missed share, with any seed.** Allowed: made-up tracks, cells 23 and 24, and R and S. Meanings, cells, sets and bars do not change.

1. **Build.** New files import the published modules, which stay byte-identical and are frozen by checksum too: `nearest.py` (pushers, R, S, cells 43 to 65), `recheck.py` (receipt), `judge.py` (table, checks, verdict), `check_real.py` (checks on the real tracks before the freeze) and `test_nearest.py`. Cells 1 to 42 and their results stay as they are. Python 3.12.13, numpy 2.5.5, scipy 1.18.1, numba 0.68.1. Tests on made-up tracks, among them: a nearest whale without clicks (A gives no push, B passes to the next whale), a usable whale behind a nearer one that is not usable, a tie, a planting without pushes that the bar on R must refuse, and one in which only a whale that is not scored pushes, which the bar on S must refuse while R passes.
2. Run cells 23 and 24 again. List **every** run on the real tracks before the freeze, with seeds and what it printed, those of section 9 and of both gates included.
3. Freeze both plans, the programs and the input. Commit. Until then the outside author may program, but runs only made-up tracks and cell 24.
4. The outside author runs its other cells and reports.
5. Score once: 43 to 46, then the rest. The run may stop and resume by set. One heavy job through the governor, 8 workers.
6. Compare with the outside sets, let the outside author count all rows of 43 to 46, then the verdict.

**Output:** one row per set (kept outside the public tree). One row per cell with meaning, size, delay, sets, R and S (plain and weighted), minutes under one in ten and with none, missed by both with interval and state, each beat alone, medians, both r. Then the limits, the checks and the verdict sentences.
