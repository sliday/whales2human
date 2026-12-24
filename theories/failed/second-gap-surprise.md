# T02 · Does an unexpected second gap bring the other whale in sooner, or change its rhythm?

**No to both.** After two clicks of a call a listener can already tell whether its third click came when expected. We scored that surprise for calls of other voices and asked whether the tag wearer then started sooner, or changed the rhythm of its own next opening. Adding the surprise made the timing forecast 1.16% and 0.10% worse and the rhythm forecast 0.24% worse.

2026-12-21 · exploratory, on spent dates · @danissimov with OpenAI Codex, packaged by Claude · [Programs, plans and output](../../experiments/second-gap-surprise/README.md)

## Why ask

A fixed rhythm label, as in the [identity-call test](https://github.com/DenisSergeevitch/whales2human/pull/189), gives the same score to a gap whatever came before. Here the same gap scores differently after different histories of the same voice in the same recording, and the forecast is made at click three, before the call's type is complete. [T-1069](late-surprise.md) later asked a related question about the final gap.

## What was done

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026), one tag on each of 14 dates, with [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. 2024) as a recount of the overlapping recordings. Both from the Dominica Sperm Whale Project. **B** wears the tag, **A** is another voice.

At A's third click the surprise is −log2 of the smoothed share of A's earlier openings in this recording that had the same second-gap bin after the same first-gap bin. The [plan](../../experiments/second-gap-surprise/plan.md) gives the bins, the screens and the thresholds. Every case has a marked start by B from 0.10 to 5 s later. Each date is scored by fits that saw neither it nor another date of the same wearer.

## Result

| | Development, 7 dates | Later, 7 dates |
| --- | ---: | ---: |
| **Time to B's next start**, cases | 145 | 41 |
| Squared log error with B's pace only | .855685 | .856234 |
| With A's gaps, activity and how common the gap is | .780812 | .802679 |
| With the surprise added | .789890 | .803452 |
| **Gain from the surprise, 2% needed** | **−1.16%** | **−0.10%** |
| **Switch of B's rhythm**, cases and switches | 140, 13 | 38, 2 |
| Brier error without and with the surprise | .029805 and .029877 | .166124 and .166019 |
| **Gain from the surprise, 2% needed** | **−0.24%** | +0.06%, too few switches to judge |

The slope for timing was +0.019 ln seconds per bit, opposite to the prediction, and turned to −0.033 without the largest date. All 13 development switches came from one date, 2 March 2015.

**The cue itself is real.** Knowing the first gap lowered the log loss for the second gap of the same call on all 14 dates. A listener could hear the surprise. The wearer's next start and rhythm did not follow it.

Counts by date, the shift control and the worst misses are in the [timing result](../../experiments/second-gap-surprise/results.md) and the [rhythm result](../../experiments/second-gap-surprise/rhythm-results.md). An independent program recounted all 186 timing cases and all 178 rhythm cases.

## What to preserve

- A gain over B's pace alone (.856 to .781) comes from A's raw timing and the activity of the bout, not from surprise. Report the step that adds only the cue.
- The same harness later tested a dip inside the opening, a forecast of A's ending and a change of type ([T-1832](https://github.com/DenisSergeevitch/whales2human/pull/1832)). None helped predict B.

**Next decisive test.** Continuous recordings with located callers, where one can ask first whether B answers at all. Both tests here are conditional on a marked return.

## Limits

- Every date had been used before. The plans were frozen and signed in the owner's local repository before scoring. That history is not in this repository.
- Roles are the source authors' labels. We do not know that B heard A.
- A missing mark is not silence. Nothing here speaks to the chance of a reply.
- The rhythm test has 13 switches on one date and two later ones.
