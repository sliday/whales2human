# Plan: buzz after buzz, check A1 of T-429 on three dates it did not use

Owner @kateryna-che. Agent: Claude through Claude Code. 23 December 2026. Committed before the true clock was scored on these dates.
Parent: [T-429, thirty checks](../../theories/failed/thirty-checks.md) by @lazarevtill, check A1. Track: [T01](../../theories/current/dive-intention.md).

When one tagged whale starts a **buzz**, the burst of fast clicks near prey, does the other start one of its own 3 to 30 s later, more often than its own habits predict?
A1 asked this on two dates and came close: +3.8 points, p = .064. Three more dates have buzzes in the lists and usable clocks. None has been scored to the second.

| Explanation | What it predicts |
| --- | --- |
| The listener answers, or takes the buzz as news of food | More buzz starts 3 to 30 s later, and fewer extra 63 to 90 s later |
| Both feed in the same minutes on the same prey (**strongest rival**) | As many extra in both windows |
| Neither | None in either |

## The rule, from A1, unchanged

The code is [`a1.py`](../thirty/a1.py), imported and not edited. In words, from [its plan](../thirty/plans.md):

- **Buzz.** In the full click list of a tag, runs of at least 3 gaps in a row under 0.2 s, joined when less than 0.5 s apart, kept with at least 10 such gaps.
- **Caller's event.** A buzz start with no buzz click of its own in the 10 s before. Its time on the listener's clock is t.
- **Listener at t.** At least 5 usual clicks (both neighbouring gaps over 0.2 s) in the 10 s before, a click in the last 2 s, no buzz click of its own in the 10 s before.
  Both lists cover t − 10 to t + 90 s. No time marked bad within t − 40 to t + 120 s on either tag. Bad times are usual clicks that both lists hold.
- **Who counts.** A listener with at least 10 buzzes per hour of clicking (spans without a silence of 300 s). A caller with at least 20 buzzes in the shared time.
- **Outcome.** Y = 1 if a buzz of the listener starts in (t + 3, t + 30]. The later window is (t + 63, t + 90].
- **Expected share e.** The listener's own share over all whole seconds of its record in the same state, by time since its last buzz ended in this run of clicking: under 30, 30 to 90, 90 to 300 s, longer or none.
- **Score.** Mean of Y − e over the events of a date, then mean over dates with at least 20 events.
- **Chance.** The same with the caller's clock wrong by 120 to 1,200 s in whole seconds, both ways, 2,162 clocks. One-sided, more.

**The one addition.** Two dates belong to a sonar experiment. Every 10 s of a list outside the baseline minutes of [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) is marked bad, so no event lies near sonar. T-429 kept those minutes.

## Data

Click times from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Add the seconds to the second tag to get the first tag's clock.

| Date | Pairs | Seconds | Clock from |
| --- | --- | --- | --- |
| 2003-09-10 Mediterranean | sw03_253a and b, a and c, b and c | 582.55, 2363.91, 1781.36 | T-1284 |
| 2019-09-12 Norway | sw19_255b and c | 3092.0 | depth, [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061) |
| 2019-09-16 Norway | sw19_259a and b | 3804.0 | depth, #2061 |

Second 0 of 255b, 255c, 259a and 259b is 1568272302.4, 1568275394.4, 1568625922.4 and 1568629726.4 UTC. Depths at clicks fit the UTC minute depths there to 1 or 2 cm.

Not used: 2018-05-20 and 2019-08-29, scored by A1. 2021-08-03, where A1 had 8 events. 2005-07-18, where only one of three lists holds buzzes. Other near dates, whose lists hold none.

## Decision

1. p ≤ .05 on the three dates. 2. The window 3 to 30 s beats the window 63 to 90 s, p ≤ .05. 3. All three dates above zero.

All three: a lead that repeated, not a demonstrated answer. Only the first: the whales feed in the same minutes, no sign of an answer. p > .05: **the near miss of A1 did not repeat**.

Reported, never deciding: windows 3 to 15 s and 3 to 60 s, each pair, the second clock off by 10 s, sonar minutes left in, and buzz starts within 3 s of one on the other tag, which would hint at one buzz on two lists. A second program will recount from this text.

## What this can see

`--calibrate` never looks at the true clock. About 680 events. If one in ten of the listener's non-buzzes turned into a buzz, the test would find it in 92% of tries, one in twenty in 42%.
At wrong clocks the score is +3.1 points, not zero, so the wrong clocks and not zero are the comparison.

## Already seen

The score of A1 on its two dates. On the dates here: buzz counts, the calibration, and scores of vertical movement after buzzes (#2061, not supported). By the minute, buzzes of the 2019 pairs were compared in
[T-95](../../theories/failed/delayed-buzz.md), [T-1230](../../theories/current/buzz-history.md) and others, without a firm link. Not the seconds after a buzz. **Exploratory**, reused recordings.

## Limits known now

Nobody measured that a buzz reached the listener. 255b and c were tagged 6.4 km apart and 259a and b 4.8 km. For 2003 the distances are unknown. A buzz is an attempt, not a catch.
