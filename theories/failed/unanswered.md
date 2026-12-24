# T-1317 · A whale does not visibly stop calling because nobody answered

22 December 2026 · @ponikarovskii with Claude Code (Claude Opus 5.6) · [#1317](https://github.com/DenisSergeevitch/whales2human/pull/1317) · [Frozen plan](../../experiments/unanswered-plan.md) ([commit 270917f](https://github.com/ponikarovskii/whales2human/commit/270917f41708368160febaa61d2aacd00eec6b99), before any score) · [Replay](../../experiments/README.md#unanswered-codas)

**After a coda that no other voice had answered for ten seconds, the tag wearer fell silent for a minute in 21 of 153 cases (13.7%), against 48 of 772 (6.2%) after a coda with a recent voice. Read backwards in time, the same recordings give 17 of 139 (12.2%) against 46 of 784 (5.9%).** A whale cannot react to a silence that has not happened yet, so the backward contrast is not the wearer reacting to it. The forward one exceeds it by 1.0 point (95% interval −5.9 to +8.5, p = .77). By the frozen rule, shared beginnings and ends of calling sessions are enough to explain it.

**Status: exploratory, failed.** Both opposite predictions failed: "stops when unanswered" and "calls again when unanswered". All dates had been used here for other questions.

## Question

Two whales are trading codas and one goes quiet. If codas work like a conversation, the other should stop sooner. If they work like contact calls, it should call again, as Japanese macaques do after an unanswered coo ([Koda 2004](https://doi.org/10.1163/1568539042729685), [Sugiura 2007](https://doi.org/10.1111/j.1439-0310.2007.01349.x)).

- **Prediction time:** the end of a wearer's coda, when another voice had called 10 to 60 s earlier.
- **Cue:** no other voice started a coda in the last 10 s.
- **Outcome:** the wearer starts no coda in the next 60 s.
- **Comparison:** a forecast from the wearer's last gap, its and the others' calls in the last minute and time since the session began, fitted without the scored date.
- **Rival:** whales that start and stop together without reacting. The same scorer runs with time reversed. A second bar, +.083, comes from invented whales that ignore each other and slow down over a session as much as the real ones could.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged Dominica Sperm Whale Project recordings by Assayag, Gero, Paradise and Diamant: 22 tags, 14 dates, 65 sessions. The `Bout` column numbers coda bouts through each deployment, which lets us tell a pause between bouts from a hole in the table. Windows next to a missing number were left out. That reading of `Bout` is ours and the authors do not document it. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) focal clicks show that every tag but 106a kept recording for at least a minute after its wearer's last coda.

Of 1,423 wearer codas, 925 were used. Of the rest, 235 had no other voice 10 to 60 s earlier, 150 touched a hole or tag-on, 109 were credited to two wearers at once and 4 had an outcome that hung on such a coda.

## Result

Effects are differences in stopping, unanswered minus answered, after subtracting the forecast and within date.

| | Effect | 95% interval | p |
| --- | ---: | ---: | ---: |
| Forward, `F` | +.079 | +.025 to +.149 | .011 |
| Backward, `R` | +.069 | +.015 to +.131 | |
| **`D = F − R`** | **+.010** | **−.059 to +.085** | **.77** |

The rule for a reaction needed `D` above +.083 with p ≤ .05. Stops out of codas, by date:

| Date | Forward, unanswered | Forward, answered | Backward, unanswered | Backward, answered |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3/18 | 2/39 | 3/15 | 2/47 |
| 2014-04-24 | 1/3 | 1/10 | 0/0 | 1/13 |
| 2014-04-29 | 0/6 | 1/10 | 0/1 | 4/14 |
| 2015-03-02 | 5/34 | 15/308 | 4/43 | 14/298 |
| 2015-03-19 | 1/12 | 2/43 | 1/6 | 2/48 |
| 2015-03-26 | 5/27 | 4/128 | 1/20 | 6/126 |
| 2015-03-31 | 5/38 | 6/67 | 3/29 | 5/56 |
| 2015-04-01 | 0/1 | 5/48 | 1/3 | 3/49 |
| 2015-04-07 | 0/1 | 1/9 | 1/1 | 1/14 |
| 2015-04-10 | 0/2 | 6/58 | 2/11 | 3/60 |
| 2016-04-12 | 1/9 | 2/32 | 1/8 | 2/31 |
| 2016-04-24 | 0/0 | 1/7 | 0/0 | 1/7 |
| 2016-05-12 | 0/2 | 1/11 | 0/2 | 1/14 |
| 2016-05-13 | 0/0 | 1/2 | 0/0 | 1/7 |
| **All** | **21/153** | **48/772** | **17/139** | **46/784** |

## Trying to break it

- **The forward link itself is fragile.** Without sw061b, `F` is +.054 (p = .14) and `R` is +.074. With dates weighted equally, `F` is +.021 and positive on 7 of 12 dates. Adding the cue to the history forecast improved held-out prediction on 6 of 14 dates.
- **`D` stays small under the planned changes, but not when dates count equally.** Cue windows of 5, 15 and 20 s give −.005, +.029 and +.027. Stops of 30 and 120 s give +.048 and +.030. Leaving out any one date gives −.020 to +.019. The smallest p is .23. With dates weighted equally (post hoc, asked for in review), `R` is +.122 and `D` is −.10, the opposite sign from a reaction. Much of that is 2015-04-07, which has a single unanswered coda backwards. Without that date `F` is +.033, `R` +.040 and `D` −.007.
- **Second scorer.** Written from the plan with the standard library and without importing the first, by the same agent. It returns the same 925 and 923 codas, the same stops and the same `F`, `R` and `D` to four decimals.
- **Missed answers.** Where two tags shared a clock, 36 unanswered codas could be looked up in the other tag's catalogue. None had another voice there. Codas shared by two tags carry the same intervals in both, so the catalogues are not independent and this check is weak.
- **Depth.** The planned dive check applied only if the main rule passed, so it was not run.

## What it could have missed (post hoc)

The plan's invented whales shared their sessions too loosely: their `R` was near zero and the real one is +.069. Its power figures were therefore too high. We planted a reaction in the real sessions instead, after drawing each session's direction of time by lot.

| Extra chance of quitting after an unanswered coda | Mean `D` | Detected | `D` as small as ours |
| ---: | ---: | ---: | ---: |
| 0% | −.001 | 0.3% | 62% |
| 5% | +.038 | 12% | 21% |
| 10% | +.077 | 38% | 7% |
| 15% | +.110 | 61% | 1.3% |
| 20% | +.154 | 82% | 0% |

Quitting after 15% or more of unanswered codas is hard to square with these recordings. Quitting after 5 to 10% is not excluded.

Also post hoc: in 17 of the 21 unanswered stops the other voices stayed silent for the next minute too. After 34 of the 48 answered stops somebody else went on calling.

## Counterexamples

After 132 of 153 unanswered codas the wearer called again within a minute, so silence is a poor sign that it is done. 48 of the 69 stops followed a coda with a recent voice.

## What this does not show

- That whales ignore silence. A real reaction could hide behind an equally strong backward effect, for example if others are slow to answer a whale that has just begun.
- That the wearer heard the others, or that they were near. Other voices are annotator labels and may be several whales.
- That nobody called. A coda missing from the table turns an answered call into an unanswered one and weakens `F`.

## What to keep and what to try

Keep the backward run. Here a contrast of 13.7% against 6.2% with p = .011 would have looked like turn-taking without it. Any claim that one whale's silence or call changes when another stops can be put through the same check.

A better test needs synchronized tags on both whales, with the pauses checked in the audio. By the spread above, detecting a 10% reaction in four studies of five would take roughly 2.5 times as many unanswered codas, an estimate from square-root scaling. Related: [matched reply](matched-reply.md), [omnibus voices](omnibus-voices.md), [crowd pause](crowd-pause.md), [who calls next after a pause](../current/shared-pause.md).

*Added 24 December 2026 by @NikitaZhidkov in [#2637](https://github.com/DenisSergeevitch/whales2human/pull/2637): whether she then gives the **same type** of coda again was asked in [T-2637](same-call-again.md). About as often as after an answered one, 81% against 80%.*
