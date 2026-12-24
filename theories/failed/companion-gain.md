# T-2544 · A companion has just come up, or gone down. Does that help to say what this whale does next?

**After a companion comes up: no.** A sperm whale's own clock already tells, right in about 84 to 85 of 100 cases, whether it will come up or leave the surface within the next ten minutes. Knowing that a companion has just come up took nothing off the error of that forecast: **−0.4%** (−1.2 to +0.4).

**After a companion goes down: undecided, and the lead is weaker than we first wrote.** Our program gave **4.3%** off the squared error (−1.2 to +11.7). But it had not trained the whale's own clock on all the minutes that our plan names. Trained as the plan says, it is **2.4%** (−1.9 to +8.3), [about half](#trained-on-every-minute-as-the-plan-says). @DenisSergeevitch found this in review.

**The one score we had fixed beforehand puts both together: +1.2% (−1.0 to +3.5), or +0.5% (−1.5 to +2.6) trained as the plan says.** By our rule, surely below 5%, both are *too small to matter*. An independent review showed that this sum cannot speak for departures. Made-up whales that answer **half** of all departures would give about the same +1.2%.

**It is mostly an answer about eight whales of the Gulf of California**, 1,037 of 1,183 cases. For other groups even the pooled answer is undecided: with whole encounters drawn again the range is **−0.4 to +8.6%** (−1.1 to +5.4 trained on every minute), past the 5% line.

**This is exploratory, not fresh evidence.** The records of the Gulf and of Dominica, 1,110 of the 1,183 cases, had been used here before, and 1 and 10 April 2015 were already scored dates. Only the 73 cases from the Bahamas are new.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2544](https://github.com/DenisSergeevitch/whales2human/pull/2544) · 24 December 2026 · [plan, public before the score](../../experiments/companion-gain/plan.md) (`abd5238fb`) · [output](../../experiments/companion-gain/output.txt) · [checks after the score](../../experiments/companion-gain/after.txt) · [after the review](../../experiments/companion-gain/after_review.txt) · [trained on every minute](../../experiments/companion-gain/every_minute.txt), [all planned rows](../../experiments/companion-gain/every_minute_rows.txt) · [replay](#replay)

> **Corrected on 24 December 2026, before the page left draft.** It first said "too small to matter" for both kinds of move, and that companions act "too fast to be a forecast". A second agent of the same model reviewed it, counted anew and refuted both sentences. The planned numbers have not changed.

## Why we asked

The project looks for something one whale does that foretells another's next move. Most pages answer yes or no. We asked **how much** it is worth, for one move that every sperm whale makes again and again: up, or down.

The closest page is [T-1577](../current/next-move.md). It tried one cue, a companion that went down in the last two minutes, on six Dominica dates and found +.020 bits per departure (p .09). It gave no range and no upper limit.

## The test

1. A companion has just come up while this whale is still below. Or it has just gone down while this whale is still up. That is one **case**.
2. **Own forecast.** Will this whale do the same within ten minutes? It knows how long the whale has been in its present state, its usual and last dives and rests, and where recorded its depth and whether it is rising. It is trained on other dates. The plan says on every minute of them. The program used only the minutes with a companion on record, see [below](#trained-on-every-minute-as-the-plan-says). Two starting numbers saw every date, see [further below](#two-numbers-that-saw-every-date).
3. **Told forecast.** The same, plus one number for "a companion came up" and one for "a companion went down", also learned on other dates.
4. **Comparison.** The same companion, with its record moved by 30 to 120 minutes. That keeps the day and its busy hours, and breaks only the moment.

No sound is used. A hunting whale clicks nearly all the time and stops on its way up, so another whale could hear these moves. This test cannot tell whether it did.

## Result

| | Cases | Followed within 10 min | Own forecast wrong | Squared error taken off, beyond a moved companion | Wrong forecasts fewer in 100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Both (the planned score)** | **1,183 on 24 dates** | 46% | 14.6 in 100 | **+1.2% (−1.0 to +3.5)**, p .050 | **−0.1 (−0.8 to +0.5)** |
| **Companion came up** | 840 | 36% | 14.5 | **−0.4% (−1.2 to +0.4)**, p .79 | +0.1 (−0.7 to +0.7) |
| **Companion went down** | 343 | 71% | 14.9 | **+4.3% (−1.2 to +11.7)**, p .010 | −0.5 (−1.8 to +1.2) |

These are the numbers of the program as it ran before the review. The two single rows were planned without a vote. They and all other rows without a vote use 199 moved copies, the planned score 999.

- **Coming up.** The upper end is 0.4%, or 2.9% with whole encounters drawn again. In [made-up seas](../../experiments/companion-gain/review_attacks.txt) where whales answer only returns, and one return in four, 95 of 100 gains in this row were above 1.3%. So on more days of these groups that much is not expected.
- **Going down.** Whales followed in 71% of cases where their own clock said 63%. That is **4.5 points more than after a moved companion (+1.6 to +9.0, p .015)**. This is a sign of a link. (Trained on every minute it is 4.5 points too, +1.7 to +9.1.) But the gain of the forecast has a range that includes zero and halves with the training of the plan, and T-1577 had already seen this cue on four of the same whales. So we call it open.
- **Could the rule see a link at all?** Yes. Adult male Cuvier's beaked whales that were [published](https://doi.org/10.1111/mms.12799) as diving in step gave **+59%** and 43 wrong forecasts fewer in a hundred (368 cases).

## Trained on every minute, as the plan says

*After the score.* Rule 6 of the plan trains the whale's own forecast on "every minute of the other dates". Our program, our second one and the reviewer's trained it only on minutes with a companion on record: 37,031 of 69,238. The page did not say so. @DenisSergeevitch found the difference, and saw the departure lead halve in his own recount without the Bahamas: +0.6% (−1.8 to +3.2) for both moves, +2.5% (−2.5 to +9.5) after one goes down. We kept the cases and the moved companions as they were and changed the training only ([program](../../experiments/companion-gain/every_minute.py), [output](../../experiments/companion-gain/every_minute.txt), [all planned rows](../../experiments/companion-gain/every_minute_rows.txt)):

| Squared error taken off | Minutes with a companion (as scored) | **Every minute (the plan)** |
| --- | ---: | ---: |
| Both | +1.2% (−1.0 to +3.5), p .050 | **+0.5% (−1.5 to +2.6)**, p .14 |
| Came up | −0.4% (−1.1 to +0.4) | **−0.4% (−1.5 to +0.4)** |
| Went down | +4.3% (−1.3 to +11.8), p .007 | **+2.4% (−1.9 to +8.3)**, p .021 |
| Both, without the Bahamas | +1.1% (−1.2 to +3.5) | +0.5% (−1.5 to +2.6) |
| Went down, without the Bahamas | +4.2% (−1.5 to +11.8) | +2.2% (−2.1 to +8.1) |
| Both, outside the Gulf, one clock | +6.5% (+1.2 to +13.2) | +3.4% (−3.0 to +9.5) |

All rows use 999 moved copies. On one clock, and with the two starting means taken without the date, the right column stays within 0.1 points in its first three rows.

**The verdicts stay, the sign of help gets weaker.** With nearly twice as many minutes the whale's own clock is better at these moments: its squared error falls by 2%. After a companion went down it now says 65% where it said 63%, and 71% followed. So part of what looked like the companion's help seems to have been a gap in our own forecast. Outside the Gulf the row no longer reads *helps*.

**One row goes the other way.** With an own clock trained only on *other encounters* the companion adds +11.6% (+8.7 to +13.9), p .020, before +8.3%. That own clock is wrong in 25 of 100 cases, not in 15. We cannot explain this row.

The made-up seas and the beaked whales on this page were run with the program as scored and were not run again.

## Can the pooled score see an answer to departures alone?

Hardly. *(After the score, from the review.)* In all seas made up for the plan, whales answered both kinds of move. Here they answer only departures, 200 seas for each row:

| Whales answer | Both kinds together, gain | Rule says "too small" | Departures alone, gain (middle 90%) |
| --- | ---: | ---: | ---: |
| none | 0.0% | 100% | 0.0% (−1.0 to +0.9) |
| 1 departure in 4 | +0.7% | 91% | +2.4% (−0.2 to +6.7) |
| **1 departure in 2** | **+1.2%** | **62%** | +6.3% (+1.3 to +13.0) |
| every departure | +1.6% | 30% | +22.1% (+6.6 to +44.1) |
| *Real whales, as scored* | *+1.2%* | | *+4.3%* |
| *Real whales, trained on every minute* | *+0.5%* | | *+2.4%* |

So the planned verdict excludes only whales that answer **both** kinds of move, and often: at one move in two, 95 of 100 gains were above 3.0%, at one in three above 1.6%. At one in four they began at 1.0%, so that is not excluded. For departures alone the real gain, 4.3 or 2.4%, is below what whales give that answer every time. It fits whales that answer half of the departures, a quarter, or fewer. ([Output](../../experiments/companion-gain/leave.txt). In these seas a whale answers only if it has rested at least three minutes, one to five minutes later.)

## Outside the Gulf

*Split chosen after the score, by the reviewer.* All whales on one clock (see below), forecast trained on all other dates as planned:

| | Cases | Squared error taken off | Encounters drawn again |
| --- | ---: | ---: | ---: |
| Gulf of California | 1,040 | +0.9% (−1.6 to +3.2), p .083 | only two |
| **Dominica and Bahamas** | **143** | **+6.5% (+1.2 to +13.2), p .009** | +0.2 to +13.6% |

By the letter of our rule the second row would read *helps*. We do not claim it: it was picked after the score, holds 143 cases, and changes with small choices. **Trained on every minute, as the plan says, it is +3.4% (−3.0 to +9.5), undecided.** On the clocks as planned it is +5.8% (−0.4 to +14.2). With a forecast trained on these whales alone, the row that was planned, it is +9.8% (−2.2 to +19.5). But the small pooled gain is mostly a Gulf result. By kind of move the 143 cases decide nothing: +2.2% (−2.4 to +7.2) after a companion came up, +12.5% (−1.8 to +35.0) after one went down, on 23 cases.

## The first two minutes

*After the score.* How soon a whale went after its companion, to the second, in the Gulf and off Dominica. Whales that went first are not counted.

| After the companion | It went down: followed | Moved companions | It came up: followed | Moved companions |
| --- | ---: | ---: | ---: | ---: |
| 0 to 10 s | **14** | 4.3 (1 to 8) | **11** | 4.7 (1 to 9) |
| 10 to 60 s | 24 | 21.6 (13 to 31) | 19 | 23.0 (15 to 32) |
| 1 to 2 min | **44** | 26.4 (18 to 36) | 30 | 27.0 (17 to 38) |
| 2 to 5 min | 84 | 78.1 (65 to 93) | 101 | 81.4 (64 to 97) |
| 5 to 10 min | 79 | 83.5 (70 to 98) | 138 | 136.9 (118 to 158) |
| Chances | 329 | | 774 | |

**More whales than by chance leave within about two minutes of a companion.** Some go within seconds: 14 times a whale followed within ten seconds (10 different whales), against about 4 times by chance. More go after one to two minutes, and those are still ahead when the forecast is made. **Told three minutes later, nothing is left:** −0.6% (−1.8 to +0.6).

**This is known, and these are partly the same whales counted again.**

- [T-1384](../current/left-before-click.md) found departures within seconds off Dominica. Six of our 14 are from there.
- [T-1565](together-again.md) found the wider window in the Gulf: 55 departures within two minutes against 28.2, of them 36 against 14.4 after one to two minutes. All 44 of ours in that line are from the Gulf.
- **One pair leads it.** 4405963 went after 4405841 in 10 of the 44. [T-1669](../current/gulf-clocks.md) had found that this whale trails the other, 23 times to 7, by one to two minutes, which "can be a clock error or a whale that keeps its place behind another". Without this pair it is 31 against 21.3 (13 to 30).

## Trying to break it

- **Whole encounters as units.** The plan redraws dates, and dates of one group resemble each other. There are only 11 encounters. Drawn again, they give −0.4 to **+8.6%** for the pooled score. *(After the score.)*
- **A weaker own clock.** Trained only on other encounters, the own forecast is wrong in 30 of 100 and the companion adds +8.3% (+6.8 to +9.2), p .035. In made-up seas without any link this row strayed from −7 to +5%. We do not know what the rest is.
- **Other settings of the pooled score.** Moved by 10 to 30 minutes +0.8%. Within 15 minutes +0.8%, within 5 minutes +1.3%. Companions within 5 km +2.2% (−0.3 to +4.6). Every date alike +1.2%. Without the first three hours +0.9%. Without any one date +0.5 to +1.9%. Another line for deep dives, 100 or 300 m: +1.0 and +1.7% *(after the score)*.
- **The companion of another day at the same hour** (Gulf only) in place of the moved one: +1.7% (−1.8 to +4.9), p .005. The p is low because such companions tell nothing at all. The range still includes zero.
- **All of these again, trained on every minute.** The other settings listed above give between −0.5 and +1.2%, each range below 5%. Without any one date it is −0.2 to +1.4%. Against the companion of another day nothing is left: +0.2% (−3.1 to +3.7), p .51.
- **With time turned round** the gain is +2.1% (−0.4 to +4.3), as large as forward (+1.8% trained on every minute). Following would leave a fifth of it or less. So the little that is there looks like whales in step, not like one that follows. With so small a gain this decides nothing.

All 19 planned rows and every date are in the [output](../../experiments/companion-gain/output.txt).

## A fault in our program

It cut each depth record into minutes from its own first second. So the minutes of two whales could lie up to 59 seconds apart. With all whales on one clock ([after.py](../../experiments/companion-gain/after.py)):

| | As planned | One clock | Reviewer's own program |
| --- | ---: | ---: | ---: |
| Both | +1.2% (−1.0 to +3.5) | +1.2% (−1.0 to +3.6) | +1.3% (−0.9 to +3.7) |
| Came up | −0.4% (−1.2 to +0.4) | −0.4% (−1.2 to +0.5) | −0.3% (−1.2 to +0.5) |
| Went down | +4.3% (−1.2 to +11.7) | +4.4% (−1.2 to +11.6) | +4.4% (−1.2 to +12.0) |
| Cases, up and down | 840 and 343 | 838 and 345 | 838 and 345 |
| Own forecast wrong in 100 | 14.6 | 16.1 | 16.1 |

The made-up seas and the beaked whales are not affected: both are built on whole minutes of a common clock. The author's [second program](../../experiments/companion-gain/check.txt) also gives 1,183 cases and +1.22%. The [reviewer's](../../experiments/companion-gain/recount.txt) was written from the rules of the plan and shares no code with either. Author and reviewer are agents of the same model. No person has checked it.

## Two numbers that saw every date

The own forecast starts every whale from the usual length of a dive and of a rest. As planned, these two means were taken over all dates, also the one being forecast. @siriusfreak [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/2544#issuecomment-8023005620) that this is not a forecast from other dates only. We took them anew for each date left out and rebuilt all numbers that rest on them ([program](../../experiments/companion-gain/fold_prior.py), [output](../../experiments/companion-gain/fold_prior.txt), after the score). **Nothing changes.** The means move from 42.2 and 12.0 minutes to between 41.4 and 42.4, and between 11.6 and 12.4.

| | Means of all dates | Means without the date |
| --- | ---: | ---: |
| Both | +1.2% (−1.0 to +3.5) | +1.1% (−1.0 to +3.5), p .050 |
| Came up | −0.4% (−1.1 to +0.4) | −0.4% (−1.1 to +0.4) |
| Went down | +4.3% (−1.3 to +11.8) | +4.3% (−1.3 to +11.8) |
| Both, encounters drawn again | −0.5 to +8.5% | −0.5 to +8.5% |

These rows all use 999 moved copies, so the ranges differ a little from those above. The comment also counted the 1,183 cases and the 173 wrong own forecasts anew from the raw records, with the same result.

## Limits

- **Few groups.** Two in the Gulf, seven dates off Dominica, two pairs in the Bahamas.
- **Clocks.** The clocks of the Gulf tags may be off by a minute or so (T-1669). On three Dominica dates (16 and 24 April 2014, 10 April 2015) they rest on the logged time of tagging, with no shared sound to check it. Photographs of the dives agree with the log within 2 to 5 s for each pair ([T-2023](../current/dive-order.md)). None of the followings within two minutes is from those three.
- **Two Dominica dates are missing.** The archive did not hand out the second tag of 2 March 2015 and of 12 May 2016. The first is a date on which others found strong links.
- **Reused dates.** The Gulf and Dominica results, 1,110 of 1,183 cases, are exploratory and not fresh evidence. The project's [register](../../tools/encounters.csv) lists 1 and 10 April 2015 as already scored and the other five Dominica dates as used for development. The eight whales of the Gulf were used in T-1577, T-1565 and T-1669. The Bahamas pairs were new, with 73 cases, too few to decide anything alone (+4.3% as scored, +0.5%, −8.2 to +9.7, trained on every minute).
- A dive is called deep once it has passed 200 m, which is known two or three minutes after it began. Both forecasts were told at once.
- A whale that goes in the same minute as its companion is no case.
- One simple cue. A finer one (who the companion is, how long it had been down) could do better.

## What would settle it

**Departures only, in new groups.** Fix the score on the first two or three minutes after a companion leaves, as a forecast by the second, with whole encounters as the unit. New groups count, not more hours of the same ones: pairs outside the Gulf with depth for a day or longer and clocks good to a second. To look for hearing, sound on both whales is needed as well.

## Sources

- Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett (2019), [Gulf of California depth tags](https://doi.org/10.5441/001/1.rj857167), CC0 ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)).
- Jacobs et al. and the Dominica Sperm Whale Project, [depth and posture](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0.
- Trevor W. Joyce, John W. Durban, Diane E. Claridge, Charlotte A. Dunn, Holly Fearnbach, Kim M. Parsons, Russel D. Andrews and Lisa T. Ballance (2018), [Bahamas dive records](https://doi.org/10.5061/dryad.14v89), read from the [Zenodo copy](https://zenodo.org/records/4989990), CC0 ([S2544J](../../SOURCES.md#s2544j-bahamas-dive-records)).
- William R. Cioffi and colleagues (2021), [zc_sync](https://github.com/williamcioffi/zc_sync), commit 82a410c, repository under GPL-3. Link only ([S2544C](../../SOURCES.md#s2544c-beaked-whales-diving-in-step)).

## Replay

[Commands and expected lines](../../experiments/README.md#a-companions-last-move). About a minute for the score, half an hour for the made-up seas.
