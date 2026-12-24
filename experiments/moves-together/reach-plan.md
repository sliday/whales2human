# Plan: how far apart may two hunting whales be and still be alike?

Written 2026-12-23, 13:20 UTC, before any likeness was sorted by the distance between whales in the two test seasons. Owner @abarsegov, with a Claude Code agent.

**Question.** Whales heard within an hour or two [share a course, a depth and a click pace](../../discoveries/shared-hour.md). Is that a matter of close companions, or does it hold for whales kilometres apart?

**Why it matters.** If only neighbours are alike, contact between them could be the reason. If whales 3 km apart are as alike as whales 1 km apart, the reason lies in something wider: the water, the prey, or a whole group spread over kilometres.

**Measure, in [reach.py](reach.py).** Two whales of one recording, 15 degrees apart or more, so surely two. Likeness of course and of pace, from 0 (none) to 1 (the same). Far: 3 km apart or more. Near: less than 1.5 km. Course is compared along the line of sight only. What distance from the recorder explains was taken out of pace before. Depth is left out: it is measured with the distance and could share its errors.

**Development, 2018-2019** ([output](reach-development.txt)), 97.5% intervals:

| | Near | Far | Near less far |
| --- | --- | --- | --- |
| Pace | +0.18 (+0.05 to +0.34) | +0.21 (+0.07 to +0.35) | -0.03 (-0.20 to +0.16) |
| Course | +0.32 (+0.08 to +0.67) | +0.39 (-0.02 to +0.91) | -0.07 (-0.68 to +0.45) |

Whales of other days at the same distances: 0.00 to +0.02. [Planted](reach-planted.txt), a likeness of close whales only gives near less far +0.45 for pace (+0.14 to +0.82) and nothing at 3 km. For course the test can see that whales 3 km apart are alike, but hardly that closer ones are more alike.

**Test.** 2017-2018 and 2019-2020, [test-whales.csv](test-whales.csv), scored once.

- **Reaches 3 km:** the 97.5% interval of the likeness of far whales lies above 0. For each measure on its own.
- **Closer is more alike:** the 97.5% interval of near less far lies above 0.
- Anything else is "not shown".

**Prediction.** Both measures reach 3 km. Closer whales are not more alike.

**Known before.** Course, pace and their likeness in these seasons were scored for other questions, over all distances. Whales more than 2.4 km apart were found alike in [#2097](https://github.com/DenisSergeevitch/whales2human/pull/2097) in course (+0.53), pace (+0.28), so for course and pace "reaches 3 km" is likely. New is the comparison with close whales.

**Limits known now.** Nearly all data are from one site, Blake Escarpment. A distance beyond about 5 km is rough. Whales closer than 15 degrees as seen from the recorder are missing, which thins out the closest pairs.

## Outcome

Scored once on 2026-12-23, 13:15 UTC, nothing changed ([output](reach-test.txt)). **Both measures reach 3 km**: course +0.96 (+0.24 to +1.76), pace +0.41 (+0.15 to +0.92). **Closer whales are not shown to be more alike**: near less far -0.50 (-1.32 to +0.26) and -0.05 (-0.46 to +0.25). As predicted.
