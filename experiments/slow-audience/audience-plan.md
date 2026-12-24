# Plan: does a whale make slow clicks for an audience?

Written on 2026-12-23. Owner @abarsegov, with a Claude Code agent. Builds on [slow clicks and the next minute](../slow-listeners/plan.md).

## Question

Slow clicks are thought to be a signal of males. Many animals call more when others can hear them. If slow clicks are meant for the whales around, a whale should make them more often when more others hunt within hearing. So the usual clicks of others would predict its next slow clicks.

## Seen before

[2022](audience-development.txt), Northeast Channel.

- Recordings with one hunting whale have slow clicks in 12.6%, with two to six in 10.9 to 12.8%. No rise.
- Slow clicks are not lost in a crowd. We put 5,400 real rows of them into recordings that had none and found 90%, 88 to 92% with one to six others.
- The planned score: odds x0.91 (0.70 to 1.15) for each other whale, 283 recordings.

In 2023 and 2024 the slow clicks and the listeners of the minute around them have been scored. How many whales are there without slow clicks has not been compared. We know from [the test about hours](hours-plan.md), made just before, that an hour with slow clicks has 1.5 others and the hours around it 0.8, counted with hours nobody read as 0. That mostly says that hours were read when whales were heard, and it does not tell the score below.

## Test

[`audience.py score 2023 2024`](audience.py), once.

- **Sets:** a recording with slow clicks against those without, one or two hours before or after, at the same minute of the hour. So season, time of day and the company of the hour are the same.
- **Others:** whales with usual clicks more than 90 degrees from the caller, in all recordings of the set. When it does not make slow clicks the caller hunts itself and must not count as its own audience. It would have to pass the recorder to do so.
- **Score:** odds of slow clicks for each other whale, by conditional logistic regression. Weeks are drawn for the interval.
- **No audience effect** if the upper end is below 1.25 and the interval includes 1 or lies below it.
- **Audience effect** if the lower end is above 1.
- Otherwise undecided.

With callers drawn by hand in 2022, a true x1.25 was called "no effect" in 2% of 200 trials, x1.15 in 17%. With no effect 59% were called so on that one season. We expect more on two.

Our guess: no audience effect. Reported without a vote: 15 and 60 degrees, one hour only, 2 to 6 hours, shares by number of whales, planted rows in both seasons.

## What it cannot tell

- The audience is what our recorder hears. Whales that are silent, or far from us and near the caller, are missed.
- Slow clicks carry further than usual clicks. They may be meant for whales many kilometres away. Then the number near by should not matter, as we expect.
- A caller is a direction, not a known male. Two effects may cancel: more listeners, and fewer males among larger companies. The comparison within two hours limits that but does not remove it.

## Outcome, 2026-12-23

Scored once with `audience.py` as frozen in 512187e9b. [Output](audience-test.txt).

Odds of slow clicks for each other whale: **x1.02 (0.87 to 1.21)**, 421 recordings in 47 weeks. **No audience effect, by the rule.**

- The two seasons differ: 2023 x0.90 (0.75 to 1.08), 2024 to 2025 x1.23 (0.90 to 1.60). The second alone is undecided. [Each season](audience-seasons.txt).
- [Planted rows](audience-planted.txt): 88 and 89% found, 84 to 91% with one to six others.
- [Power](audience-power.txt), computed after the score on the same sets: with no effect the test says so in 86% of trials, a true x1.25 is found in 90% and missed as "no effect" in 2%.

**Two definitions that the plan leaves out**, found by @YevgeniyMovsesov, who [recounted both tests](https://github.com/DenisSergeevitch/whales2human/pull/2122#pullrequestreview-6482360703) from the plan and the tables with a program of their own and got every point, count and mean.

- A week is a block of seven days counted from 1 January 1970, a Thursday, for each recorder. It is no calendar week.
- The table of shares, which has no vote, takes only recordings longer than 400 s, so that a short one does not look silent.
