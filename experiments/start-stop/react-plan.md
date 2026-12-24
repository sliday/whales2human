# Third plan: does a whale change its clicks when another starts or stops?

Written 2026-12-23, 13:02 UTC, before any pace or loudness around a start or stop was read in the 31 test deployments. Owner @abarsegov, with a Claude Code agent.

**Question.** A hunting whale clicks on. Another one, 30 degrees away or more, starts or falls silent. Does the first change its click pace or its loudness in the next minute?

**Why this one.** The [first two tests](others-plan.md) asked only whether others start or stop too. [T-1760](../../theories/current/newcomer.md) asked about depth and leaving. A reaction could be subtler. A moment-locked change is one thing that food, water or time of day cannot fake.

**Measures, in [react.py](react.py).** Pace: median of the logarithm of the steady gaps. Loudness: median level of the clicks that would be heard in the noisiest second of both minutes. Change: the minute after less the minute before, less the mean change of the same whale at the other moments of the recording. **The score is the effect of company: half of (change after a start less change after a stop).**

**Development.** Northeast Channel 2023 and Blake Escarpment 2018-2019 ([output](react-development.txt)). Pace +0.26% (-0.42 to +1.22), loudness +0.02 dB (-0.04 to +0.08). [Planted reactions](react-planted.txt): 1% of pace comes out as +0.84% more, 1 dB of loudness as +0.34 dB more.

**A trap found there.** Without the common floor of loudness, whales seem 0.28 dB louder after a start and 0.18 dB fainter after a stop. The other whale's clicks raise the noise by 0.2 dB, and that hides faint clicks.

**Test.** All other deployments of [inputs.csv](inputs.csv): 2022, 2024-2025 and 29 more recorders. Scored once. Weeks at one place are drawn with replacement, 97.5% intervals because there are two measures.

| Verdict | Pace | Loudness, as measured |
| --- | --- | --- |
| No reaction beyond the limit | interval holds 0 and lies within 1% either way | interval holds 0 and lies within 0.2 dB either way |
| Reaction | interval without 0 | interval without 0 |
| Undecided | anything else | anything else |

**Prediction.** No reaction in both.

**A reaction would still need:** both kinds of event pointing in opposite directions, the same sign at most sites, and no effect of a whale planted in the sound of another recording.

**Known before.** The times of the starts and stops in all deployments, and that they are independent. In four of the test deployments (Blake Escarpment, Savannah and Wilmington 2019-2020, Charleston Bump 2019-2020) we had asked whether the next gap changes after single clicks of a neighbour ([T-1255](../../theories/failed/neighbour-clicks.md)), with no clear change. 55 starts at Blake Escarpment 2018-2019 were looked at early on.

**Limits known now.** Most starts are whales that turn towards the recorder and not whales that begin to click. That dilutes a reaction. Nobody knows whether the listener heard the other whale. A reaction shorter than about 30 seconds is diluted too.

## Outcome

Scored once on 2026-12-23, 13:06 UTC, nothing changed. **No reaction beyond the limit in both measures, as predicted.** Pace -0.02% (-0.65 to +0.57) from 4,576 cases, loudness +0.03 dB (-0.01 to +0.08) from 22,336 ([output](react-test.txt)). Planted in the test recordings, 1% of pace comes out as +0.85% more and 0.5 dB as +0.18 dB more, both found ([output](react-test-planted.txt)). At Wilmington loudness alone is -0.08 dB (-0.15 to -0.01), one of sixteen numbers by site.
