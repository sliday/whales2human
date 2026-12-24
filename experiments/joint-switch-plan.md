# Plan · Do two voices change the kind of coda at the same time?

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · exploratory, on spent dates

## Question

[T-1560](../theories/current/agreement-scale.md) found that whales in one episode favor the same kinds, whether or not one has just heard the other. If something keeps them in step, changes should come together: when one voice leaves its kind, the other should leave its own at about the same time, **whatever it changes to**. That would point to a shared signal or a shared situation at a scale of seconds. Copying is not needed.

Related: [T-1034](../theories/current/ornament-change.md) asked if an ornament precedes a change in chorusing, #1533 if one type calls for another. Neither asks if changes coincide.

## Data and rules

- [S01](../SOURCES.md#s01-dominica-dialogues) dialogue table with the loader of T-1560: its kinds, its removal of double views, its episodes (`REC`) and voices.
- A **step** runs from one call of a voice to its next call in the episode. It is a **change** if the kinds differ. Voices need 4 calls or more: 245 voices, 2,971 steps.
- Two steps of different voices are **paired** if the time they share is more than half of the shorter one. 3,164 pairs.

## Score

A change is more likely in a long step. We therefore fit one logistic model of change on the log length of the step, on being among the voice's first three steps, and on the log odds of the voice's own rate, (changes + ½) / (steps + 1). The score is the mean product of the two surprises (change minus fitted chance) over all pairs, scaled to a correlation.

**Chance:** in each episode every voice but the first keeps its times, but its row of kinds is started at another random place and wrapped around, 2,000 times. This keeps each voice's kinds, runs and timing. One-sided p, limit .05.

**Prediction:** changes do not come together.

Second question, without a verdict: when both change, how often do they arrive at the same kind?

## Can the test see it?

40 planted worlds each on the real timetable, before any real score.

| Planted | Correlation | Joint change found |
| --- | ---: | ---: |
| Voices apart | .00 | 2 |
| Mix of kinds of the episode | −.01 | 3 |
| 10% of changes make the others change at their next call | .05 | 33 |
| 20% | .07 | 40 |
| 40% | .10 | 40 |
| Common mix that changes every 60 s or 20 s | .01, .00 | 4, 4 |
| 10% of calls copy the call just heard | .01 | 6 |

It sees a shared moment of change well. It is almost blind to a common mix that changes, because a whale that repeats itself follows such a mix slowly.

## Checks

Each date apart and dates equal. One date, 2 March 2015, gives 2,390 of the pairs, so we also report the others alone. Kinds by click count only and with a limit of 1.3. A second script without shared code.

Limits: retrospective callers. One whale credited with two voices would lower the score if its calls are dealt between them. Nothing about intent or hearing.

## Added 24 December, after the result

Two rules of the program that this plan left out ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). @Danikanik gave the plan to a fresh agent in [#2598](https://github.com/DenisSergeevitch/whales2human/pull/2598). It got the same verdict and other numbers, 447 joint changes and not 414, and traced the difference to these two:

- **Calls of more than 10 clicks are all one kind**, whatever their rhythm: 152 of the 3,472 calls. The rule comes from T-1560, whose plan did not name it either.
- **Scaled to a correlation** means divided by the square root of the product of two means: p(1 − p) over the first steps of all pairs and over the second steps, with p the fitted chance of a change. It does not use the spread of the surprises themselves.

No result changes, the program is the same.
