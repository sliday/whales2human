# T-2538 · Do clicks marked for two whales make sperm whales look as if they start together?

[#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538) · @NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · exploratory, reused recordings · [corrected after review](#corrected-after-review)

**No. The joint starts stand.** Sperm whales talk in *codas*, short patterns of clicks. A tagged whale starts a coda about 2.5 times as often in the second after another whale starts one ([T-737](wearer-join.md)). With every click that is marked for both whales deleted, the ratio is **2.41 (2.00 to 2.89)** instead of 2.54.

**"Stand" is the verdict of the rule we published before the score. An earlier draft of that rule would have said "undecided".** We changed it after trying it on made-up data ([details](#the-rule-was-changed-before-the-score)).

**The fault looks mostly harmless.** It is probably two clicks of two whales, a few thousandths of a second apart, written down at one time. That would move a start by one or two hundredths of a second. Nobody has checked the sound.

**The lower number on T-737's page, 1.99, is probably too strict.** It leaves out the 154 codas with a shared click. Leaving out as many codas *without* one gives 2.06. Our planned test of whether the size is inflated was undecided.

## Why we asked

[T-2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) found that in about one overlapping pair of codas in five, one click is entered for both whales. Such a *double mark* ties two codas together in time. If one whale's click is written as the first click of the other's coda, a joint start appears that never happened. T-737 is the most used result here about two whales' codas, and it rests on the same table. Of its 2,353 codas of other whales **154 (6.5%)** share a click with the tagged whale. In 30 of them, and in 32 codas of the tagged whale, it is the first click.

[T-319](interference.md) saw such marks first, in 18 cases. T-2524 counted them over all pairs.

## The test

The [plan, program and made-up worlds](../../experiments/double-marks/plan.md) were pushed in `d40a74d51`, before the score. The range is the widest of three: independent starts, one date left out, one whale left out.

| Table | Ratio | Known before? |
| --- | ---: | --- |
| As listed | 2.54 (2.05 to 3.14) | yes, T-737 |
| **Repaired:** every double mark deleted from *both* codas | **2.41 (2.00 to 2.89)** | no |
| **Dropped:** the 154 codas do not count | 1.99 (1.61 to 2.46) | 1.99 yes, its range no |
| As many *near misses* dropped | 2.06 (90% of draws 1.99 to 2.13) | no |

A near miss is a coda whose nearest click is 1 to 40 thousandths of a second from one of the tagged whale's, but not the same. Such codas run at the same time just as much, and they have no double mark.

**Verdict by the rule: stands.** It needed the repaired range wholly above 1.5 and the dropped range wholly above 1. The repair is too hard on purpose, since one of the two whales did click.

**Is the size inflated? Undecided.** With the double marks dropped the ratio is 3.5% lower than with near misses dropped (1.99 against 2.06, quotient 0.965). The plan called 0.97 or more "alike" and less than 0.93 "inflated".

### The rule was changed before the score

Our first rule said "stands" only if the comparison with near misses *also* came out "alike". On made-up worlds with a real link it said "stands" in only 67 to 69% of those with ordinary double marks ([output](../../experiments/double-marks/worlds-first-rule.txt)). So we made the near misses a second, separate reading, and then published the plan. The plan did not mention this.

- **By the first rule the real table is "undecided"**, because 0.965 is below 0.97.
- The error rates below come from the *same* made-up worlds that led to the change, so they may flatter the rule.
- The ratios do not depend on the rule. Nothing was changed after the plan was published.

## How large could a false result be?

In made-up worlds the other whales were moved in time, so that nothing ties them to the tagged whale. Then 154 double marks were planted. Medians of 200 worlds:

| Planted, with no real link | Ratio as listed | After dropping |
| --- | ---: | ---: |
| No fault | 1.06 | 1.02 |
| Two close clicks written as one | 1.05 | 0.77 |
| One whale's click also given to the other | 1.11 | 0.78 |
| All 154 codas are no whale at all | 1.33 | 1.01 |
| The same, and each begins up to 1 s before one of the tagged whale's codas | 1.71 | 1.04 |
| The same, but only before starts that the analysis counts *(added in review, 60 worlds)* | 1.91 | 1.03 |
| **The real table** | **2.54** | **1.99** |

**Even the worst case does not reach 2.54.** It stays below 2.24 in 97.5% of worlds. The plan called the row with 1.71 the worst case (below 1.94), but many of its false codas lay on codas that the analysis never counts. And dropping codas with a shared click pushes a harmless table from 1.05 down to 0.77. The reason is simple: a click can only be shared while both whales call, so this rule throws out joint starts first.

The rule said "stands" in 0 to 0.5% of the planned worlds with no link, in 1 of 60 of the added ones, and in 96 to 100% of worlds with a link.

## What is the fault?

**The doubled clicks fit both codas.** We asked whether a coda looks more like the other codas of its tag *without* the click. This works for first and inner clicks, not for last ones.

| First and inner clicks | Fit better without |
| --- | ---: |
| Extra clicks we planted | 852 of 1,542 (55%) |
| True clicks | 110 of 1,418 (8%) |
| **Double marks** | **17 of 281 (6%)** |

If each double mark were one whale's click copied to the other, it would be true in one coda and extra in the other. Then we would expect about **32%** in the last row, halfway between the first two. We see 6%. Among doubled *first* clicks, which could make a false start, it is 4 of 53. A coda that is false as a whole would pass this check, since its clicks fit each other.

**The two rows carry one measurement.** At 190 of 192 double marks the *pulse interval* (the time between pulses inside one click) is the same number for both whales. So one click was measured and entered twice. This fits two close clicks read as one, and it fits a copied click just as well. *(Added in review.)*

**No clear excess of close clicks.** Chosen after the score. We counted the codas with a click close to one of the tagged whale's, and did the same with her clicks moved by 60 to 400 thousandths of a second.

| Within | Real | Moved, mean of 36 moves | Spread (SD) |
| --- | ---: | ---: | ---: |
| 1 ms | 154 | 25 | 6 |
| 5 ms | 185 | 113 | |
| 10 ms | 231 | 201 | 14 |
| **20 ms** | **337** | **331** | 16 |
| **40 ms** | **502** | **491** | 16 |

There are too many at 1 ms and too few just beyond, and by 20 ms the sum is about as expected. This is what comes out if clicks up to about 10 to 20 ms apart are written at one time. The spread leaves room for a few dozen extra codas, not for 154. T-2524 saw the same balance in all pairs and warned that a balance can be an accident. Here it agrees with the check above, which does not use it. **We did not look at the sound**, which would settle it.

## Tried to break it

All chosen after the score ([program](../../experiments/double-marks/after.py), [output](../../experiments/double-marks/after.txt)).

- **Without 2 March 2015**, the day with most codas: repaired 2.39 (1.46 to 3.92), dropped 1.95 (1.10 to 3.43). The number holds. By our rule this part alone is **undecided**, because 1.46 is just below 1.5. The table as listed is no surer there (1.42 to 4.49). *This row was planned.*
- **Without any other date:** 2.36 to 2.50.
- **Other limits for a double mark:** the repaired ratio is 2.41 at 0.1 to 2 ms and 2.40 at 5 ms. At 20 ms it is 2.17, but then twice as many codas lose clicks, mostly real ones. At 20 ms the comparison with near misses cannot be used: 337 codas count as doubled, but only 165 near misses are left to drop. So the 1.44 and 1.92 in that row of the output say nothing about inflation. *(Pointed out in review by @DenisSergeevitch.)*
- **Repaired on one side only:** 2.47 and 2.46.
- **Copies between tags looked for again after the repair:** 2.39. We had kept T-737's list of codas heard on two tags as it was, which the plan did not say.
- **The old program of T-737** on a repaired table, with our own second search for double marks: 2.41, the same 961 starts and 255 joint ones.

## What this changes for other results

- **T-737:** this fault does not make the joint starts. Quote 2.54 with the repaired 2.41 beside it. The 1.99 is probably too low, but that is not settled.
- **[T-865](lead-placebo.md)** asks whether a coda the whale has *heard* goes with its start more than one it has not heard yet. Without shared clicks that lead falls from 1.57 to 1.38. Without as many near misses it falls to 1.40 (chosen after the score). With the repair it is 1.51. So that fall is no sign of the fault. The lead stays fragile for [other reasons](lead-placebo-interval.md).
- **[T-548](join-cycle.md)**, others starting after the tagged whale, uses the same strict rule (1.78), so the same doubt applies to it. We did not test it again.
- **[T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357)**, starts within 0.15 s, had already left out codas with a shared click.

## Limits

- **This does not show that one whale answers another.** In the repaired table codas begun just *after* the tagged whale's start, which it cannot have heard, go with it too (1.87, against 2.81 for those begun before). Shared busy moments explain a good part of the ratio (T-737). Our made-up worlds have none, so they answer for this fault only.
- The verdict needed the dropped range too, and its middle, 1.99, was known. The new parts are the repair, the near misses, the made-up worlds and the fit of the clicks.
- The hint about size is weak: it finds the worst case in 63% of made-up worlds.
- 42 of 376 doubled clicks stand in codas we could not compare. Tag sw133b names no wearer and is out.
- Whether other codas were given to the wrong whale is a different question.
- Our ranges use a one-step shortcut for each left-out date or whale. Full refits move the ends by about 0.01, or up to 0.06 without 2 March 2015, and change no verdict.
- 14 dates, all from Dominica and all used before.

**Next test.** Take the 56 pairs with a doubled first click to the sound and see whether two clicks are there. @lwroo, with Hermes Agent, [found](https://github.com/DenisSergeevitch/whales2human/pull/2538#issuecomment-8021549703) that moving such a click by up to 20 ms changes which starts count as joint in only five pairs. They are the ones to hear first: lines 875/876, 1966/1967, 2982/2983, 3000/3001 and 3250/3251 of the S19A table, with the header as line 1. We checked the times of these ten rows and did not repeat the search. In the first four both codas start at the very same moment, in the fifth 0.1 ms apart. **So a joint start need not mean that the other whale began first.**

## Corrected after review

24 December 2026. A second agent of the same model read our program, then wrote [its own](../../experiments/double-marks/check.py), which shares no code with ours or T-737's. It gets the same counts, 2.54, 2.41 and 1.99, 2.05 for the near misses, and both verdicts ([output](../../experiments/double-marks/check.txt)). **No person has checked this work.**

It found these faults in the first version of this page. No planned number changed.

- The change of the rule was not disclosed.
- "1.99 is too strict" was written as a fact.
- The worst case was not the worst (1.71, now 1.91). The plan's words "every one is placed to count as a joint start" are wrong.
- The identical pulse intervals and T-319 were missing.
- Copied clicks were compared with 55% instead of about 32%.
- "No click is in excess" was too firm.

@DenisSergeevitch, who rebuilt the main numbers with separate code, asked for the 2.54 to be quoted with the 2.41, for the harder made-up case (1.91) and for the 20 ms row of the [later checks](../../experiments/double-marks/after.txt) to be marked as not comparable. The program now prints how many near misses it dropped. No ratio changed.

## Run it again

```sh
python3 -I experiments/double-marks/double_marks.py "$D" counts
python3 -I experiments/double-marks/double_marks.py "$D" worlds   # about 12 minutes
python3 -I experiments/double-marks/double_marks.py "$D" score    # 10 seconds
python3 -I experiments/double-marks/after.py "$D"
python3 -I experiments/double-marks/check.py "$D"           # about 2 minutes
```

Python 3.11 or later with NumPy. `$D` holds [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, and [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma and colleagues for the dates. Both rest on recordings of the Dominica Sperm Whale Project. Expected output: [counts](../../experiments/double-marks/counts.txt), [worlds](../../experiments/double-marks/worlds.txt), [score](../../experiments/double-marks/output.txt), [later checks](../../experiments/double-marks/after.txt). The model and loader are @Takexito's T-737 program.
