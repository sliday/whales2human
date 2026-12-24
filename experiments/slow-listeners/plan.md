# Plan: do hunting whales react when another whale begins to make slow clicks?

Written on 2026-12-23 after a look at 2023 and before any listener of 2022 or 2024 to 2025 was measured. Owner @abarsegov, with a Claude Code agent.

## Why

Male sperm whales make *slow clicks*, one every 5 to 8 seconds, much louder at low pitch than the clicks they hunt with. They are thought to be a signal to other whales, heard over tens of kilometres. If they are, something should change in a whale that hears one. Nobody has shown what. Two looks in this project had a handful of cases ([Andenes](../../theories/failed/bleik-clangs.md) had seven forecasts).

At the Northeast Channel, the entrance to the Gulf of Maine, slow clicks are common, and other whales hunt at the same time. Four hydrophones tell their directions apart. That gives hundreds of cases.

## Measure

- **Bout:** five slow clicks or more from one direction. Usual gap 4.3 to 8 s, steady within 12%, energy mostly below 4 kHz, no other click from there within 2.5 s.
- **Listener:** a whale with usual clicks at least 15 degrees from every bout of the recording.
- **Time clicking:** share of 5-second steps with two clicks or more.
- **Beginning:** the first slow click, at least 60 s from both ends of the recording and 90 s after the beginning of the bout before.

Every listener is compared with itself, the minute after against the minute before.

## Data

AEON recordings of the Northeast Channel, three a hour, in hours with at least 30 low clicks in the first 45 s of the first recording. Three recorders at one place: 2023 (AMAR700) for this plan, **2022 (AMAR511) and April 2024 to April 2025 (AMAR370) for the test**.

**Seen before:** a count of slow trains in all three years with a rougher program. The pace and drift of the whales in all three years, for [another question](https://github.com/abarsegov/whales2human/tree/claude/aeon-new-recorders). Nothing about listeners before and after a bout, and nothing about two slow clickers in one recording, outside 2023. @yesetsissenov asks in [#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681) whether slow clicks come in groups of one size, on some of the same recordings. We do not look at that.

## What 2023 shows ([output](development.txt))

- 332 bouts in 275 recordings on 84 days. If every slow click is moved by up to 2 s, 78 bouts are left, so up to a quarter may be chance rows.
- **Listeners go on clicking.** 559 of them clicked 28.6% of the time before and 1.1 points less after (-3.1 to +1.3). Random moments of the same recordings give -2.4 to +2.0.
- **No answer.** Another whale slow-clicks in 15.1% of the recordings with a bout, and in 15.0% of the recordings 15 to 45 minutes away.
- Nothing in the hours after either.
- We looked for a reaction in more ways: pace, loudness, direction of travel, loud and faint callers. None was seen.

## Rules, for 2022 and 2024 to 2025 together

The 95% intervals draw whole weeks.

1. **They go on hunting** if the change in time clicking lies between -0.04 and +0.04 with its whole interval. **They react** if the interval leaves out 0 and the change lies outside 95% of random moments. If both are true, the change is real and small, and we say so. Otherwise the question stays open.
2. **Slow clicks are not answered in kind** if another whale slow-clicks in the same recording at most half as often again as in the recordings 15 to 45 minutes away, with the whole interval. **They are answered** if the interval of the difference lies above 0.

Fewer than 300 listeners or 12 weeks: no verdict.

**We expect** both to come out as in 2023: no reaction, no answer.

**What the test can see.** With one year of data, a silence of one minute in 10% of the listeners is found in every one of 100 trials, in 5% of them in 71 trials.

## What it cannot show

- That slow clicks mean nothing. The answer may come later, from farther away, or from whales that do not hunt.
- That a listener heard the clicks. Both whales are within hearing of the recorder, and slow clicks are loud, but we do not know the distance between them.
- Who the listeners are. Species and sex are read from the sound, not seen.

## A trap we met

Around every slow click the number of clicks of other whales falls for half a second, before it too. That is the recorder and not the whales: a loud slow click raises the noise level of its second, and faint clicks are then missed. With a level that does not depend on it the dip is gone. It can only push rule 1 towards a reaction.
