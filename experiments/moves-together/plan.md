# Plan: do two hunting whales go down and up at the same time?

@abarsegov with a Claude Code agent. Committed before the two test seasons were scored for this question.

**Question.** Whales that hunt near one recorder share a [course](../../discoveries/shared-course.md), a [depth](../../discoveries/shared-depth.md) and a click pace. These are levels, which a place or a day can give to all. Do they also *move* alike within the same few minutes? If one is on its way down, is the other?

**Why it matters.** A common level needs no contact. A common moment is what contact would need, though a common dive schedule gives it too.

## Measure

- Two whales of one recording, bearings from the recorder 15 degrees apart or more. Every echo of a whale comes from the bearing of that whale, so an echo cannot pose as the second one.
- Vertical speed of each whale in each minute, from the delay of the surface echo ([`vertical.py`](../adeon/vertical.py), unchanged). What is usual at that depth (a cubic, site by site) is taken out, and the rest is divided by its spread.
- **Score:** mean product over all minutes of the two whales that are 0 to 3 minutes apart. Pairs weigh by their number of products, station-days by the square root of theirs. 0 means nothing in common, 1 the same movement. The 95% interval draws station-days again.

## What we have seen

- **Development, 2018-2019, exploratory:** **+0.149 (0.023 to 0.326)**, 560 pairs on 30 station-days. A second whale from three days away or more: 0.00, 95% of 100 draws below +0.09. From another recording of 0.2 to 1.5 hours away: +0.08. [Output](development.txt), [controls](plant.txt).
- A first look without the 15 degrees gave +0.2 to +0.3. Most of that came from pairs closer than 15 degrees, where one whale may be counted twice. That is why the rule is there.
- **The two test seasons are not fresh recordings.** Depth and vertical speed of these whales were used for the shared depth (#1257, #1522) and by others (T-1692, T-1760, T-1789). There a forecast from the neighbours' last vertical speed added nothing. Nobody, as far as we found, compared the movements of two whales in the same minutes, and we have not looked.

## Test

2019-2020 (BLE 705, SAV 679, WIL 532, CHB 706) and 2017-2018 (BLE 501 and 508, SAV 505 and 510, WIL 379 and 511) **together, scored once**, by [`moves.py`](moves.py) as committed here.

- **Held** if the interval is above 0 **and** the score is above 95% of 100 draws with second whales from three days away or more.
- **Not confirmed** otherwise. If the upper end is below +0.15, we say that the development value is ruled out.
- **Power** in development, with about half the pairs of the test: a planted common share of 0.10 found in 37% of runs, 0.15 in 65%, 0.20 in 80%.

**No vote:** each season alone, single lags, second whales from 0.2 to 1.5 hours away, both whales deeper than 300 m, and turns.
**Turns** are the same question for the course: sideways speed less the whale's own mean, in the same minute. Development -0.01 (-0.11 to +0.12) of the whales' own variance on 16 station-days. The measure is blunt: a planted share of 0.15 was found in 12% of runs. So it gets no verdict unless it is far from 0.

## Strongest other explanations

1. **A common schedule.** Groups at the surface begin dives together. A held score says whales go down together, not that one hears the other.
2. **A layer of prey that moves.** It would act over hours, and also between recordings 20 to 90 minutes apart.
3. **One whale counted twice.** Excluded by the bearings, as far as they are right.

## Outcome, 2026-12-23

Scored once with the program of commit 262cf06ff. **Held:** +0.165 (+0.067 to +0.323), 946 pairs on 45 station-days, second whales from three days away or more 95% below +0.067. [Output](test.txt), [strangers](test-strangers.txt).

- Each season alone: 2019-2020 +0.18 (-0.03 to +0.51), 2017-2018 +0.14 (+0.01 to +0.43).
- **Second whales from 0.2 to 1.5 hours away give +0.24** ([output](test-away.txt)), as much as those of the same recording. On the same station-days +0.17 against +0.15. So the score is a matter of the hour and not of the moment. This was foreseen as explanation 2 and has the last word on what the test means.
- Turns -0.06 (-0.20 to +0.08), no verdict.
- The entry "both whales deeper than 300 m" was announced as a look without a vote and is not in the program. It was not made.

After the score we wrote [`after.py`](after.py) and [`hour.py`](hour.py), which compares course, depth, vertical speed and pace with one yardstick. [Page](../../discoveries/shared-hour.md).
