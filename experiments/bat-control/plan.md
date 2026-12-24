# Plan · Does the rhythm of a call tell what a seen listener does next?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · 23 December 2026

**Not public before the score.** The note was kept on our own computer and is copied as written, with file names as they were. The program is now [score.py](score.py).

**Not in the plan:** 9,000 calls, weaker reactions, controls without a reaction, and 500 or 200 tries in place of 200. They were added after the score.

2026-12-23T05:46:54Z
## A control on animals whose listener is seen: does the rhythm of a call tell what the addressee does next, and only in some situations? Rule written before any call was set against an outcome

Data: Prat, Taub, Pratt, Yovel 2017, Egyptian fruit bats, annotations and voice segments, CC0. No sound is opened: only what coda tables also have, the times of sounds.
Published by the same team (Prat et al. 2016, Sci Rep): full acoustics tell emitter, addressee, context and behaviour above chance. Not known to us: rhythm alone, the part that depends on the situation, and how many cases it takes.
Case: emitter and addressee known, context 2 to 12 with 100 cases or more, the addressee's action known before and after, at least two voice segments inside the annotated section.
Outcome: the addressee leaves (flies or crawls away) or not (stays, cowers).
Rhythm, 8 signs: ln number of segments, ln whole time, ln median segment, ln median pause, ln segments a second, spread of segments, ln first segment, ln first pause. Scaled on the training days.
Known before the call (base): context, actions of both before, who calls, who is addressed.
Days: half of the recording days set aside by a seeded draw, opened once. Models are ridge logistic, the penalty chosen on the open days by leaving out fifths of the days.
  A = base. B = base + rhythm. C = B + rhythm by context.
  Q1, average effect: loss of A minus loss of B on the held-out days. Q2, depends on the situation: loss of B minus loss of C. Days change sign, one-sided p <= .05 = SHOWN.
  Q3, size of sample: from the open days n = 100, 300, 1,000, 3,000 cases are drawn to train and as many held-out cases to test, 200 times. How often is B or C better than A at p <= .05?
  Q4: the rule of our whale page (#1895), pairs of cases of one day in different contexts ranked right by rhythm alone, on the held-out days.
Prediction from the owner's idea: Q2 is shown and is larger than Q1.
GO if each half has 300 or more leavings and 40 or more days.
A rival for Q1 and Q2: a call is short because the addressee has already left. So everything is repeated with the first two segments and the pause between them only.

### Outcome, 2026-12-23
GO: open 9,283 cases on 125 days with 636 leavings, held out 9,991 on 125 with 811. Run once.
Q1 NOT SHOWN: rhythm added to what was known before the call costs 0.17% of the loss (p .75). Q2 SHOWN by the letter (p .042), but rhythm by situation is no better than no rhythm at all (+0.13%, p .32), and with the opening of the call only it is gone (p .15). So no usable sign of the next move in rhythm alone.
Q4: situation from rhythm 60.6% of pairs (chance 50%, p .01), best for pups' isolation calls (82 to 92%). Whales in #1895: 90 to 96%, three situations.
Planted afterwards (planted.py, odds x1.65 for one sd of call rate, 7% leave): alike in all situations found in 29% with 1,000 cases, 76% with 3,000, 99% with 9,000. Opposite in half of the situations: the average model finds it in 3, 10, 54%, the model with situations in 9, 38, 95%. With 100 cases never.
So a reaction of that size is excluded for these bats, a weaker one (x1.35) is not. Rhythm is not the whole call: the authors report that full acoustics do tell behaviour. Leaving or staying is a coarse outcome.

### Corrected the same day, before anything was published
The first program did not converge at small penalties (overflow warning in the output), so penalty 10 was taken for all three models. With steps that are halved until they help, the open days choose 1, 1 and 3.
Then Q2 is NOT SHOWN: +0.02%, p .46 (first run +0.31%, p .042). Q1 stays NOT SHOWN (-0.23%, p .79). Both together -0.21%, p .71. The owner's prediction fails.
At penalties of 10 and more Q2 passes, but the base is then worse and rhythm never beats it. Q4 and the planted table are unchanged in substance.
