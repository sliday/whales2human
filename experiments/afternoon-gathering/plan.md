# Plan · Do sperm whales gather in the afternoon, or do they gather around a boat that has followed them for hours?

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the score

## Question

Female sperm whales live in families. While they hunt, they come up alone or in twos and threes, hundreds of metres apart. At other times they come together at the surface, rest, touch and exchange codas. Textbooks say that they do this "often in the afternoon". **Is it the hour of the day that gathers them?**

There is another reading. A boat that finds whales in the morning has followed them for many hours by the afternoon. Whales may gather after hours of company. Or the boat may lose the scattered ones and keep those that lie together. Within one day the clock and the time followed run side by side, so one day can never tell them apart. Many days can, because the boats met the whales at all hours, from before 6 until after 18.

**Why it matters here.** Codas are most frequent when whales gather. Many tests in this project compare moments with and without codas. If the hour of the day, or the hours since the boat came, moves the whole family, such a test has to hold it still.

## What is known

- [Whitehead and Weilgart 1991](https://doi.org/10.1163/156853991X00328), off the Galápagos, 87 days in 1985 and 1987. Their score of sociality by sight rises by about 0.57 standard deviations from 7 to 17 h (read off their Fig. 5), p < .001. The authors say that hours are alike for up to 7 hours and thin their data for the other tests, "except for time of day when the full data set was used". So hours of one day were counted as independent. Their boat stayed with the whales day and night, so the time followed is a weaker rival there.
- [Milligan 2013](https://dalspace.library.dal.ca/bitstreams/8cc594c3-8a2f-4a83-82af-5faa3fcc3901/download), a master's thesis on Dominica, 2005 to 2010: socialising is 2.9 times more likely at 15 to 18 h than at 6 to 9 h (p = .014, encounters as blocks). It does not look at the time followed.
- **Closest result and shared encounters:** the thesis shares our field days of 2005 to 2010, with another measure (notes of behaviour by the hour, which are not public). So the rise by the clock is partly known for these years. The years 2011 to 2016 and everything about the time followed are new. What separates the two readings is the slope of the clock *at equal time followed*.
- We found no test of the time followed in sperm whales. Our search was short. The log and the open pull requests hold no test of gathering by hour of day. [T-1655](../../theories/failed/day-talk.md) compares days.

## Data

Konrad, Frasier, Whitehead and Gero 2018, 25,001 photographs of whales off Dominica, 2005 to 2016, [Zenodo copy of the Dryad set](https://zenodo.org/records/4937636), CC0, [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records). SHA-256 `10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f`. Each row gives the time, the cluster (whales side by side, less than about 40 m apart) and how many adults the observer counted in it, without calves and mature males.

A side row uses [S1645E](../../SOURCES.md#s1645e-galapagos-group-behaviour), Eguiguren and colleagues, Galápagos 2023: 1,256 notes in five-minute steps on 28 dates, CC BY-NC-SA 4.0, SHA-256 `1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18`.

## Rules

1. **A follow.** The photographs of one day in order of time. After more than 2 hours without one, the boat has lost the whales and the next one opens a new follow. Two hours is the limit of the thesis. Every row counts here, also those without a cluster.
2. **Steps.** A follow is cut into steps of 20 minutes from its first photograph on. The last step is the one that holds the last photograph.
3. **A gathering.** A cluster with 3 or more adults. The number is the largest one written in the rows of that cluster, with "7?" read as 7. A step has a gathering if it touches the time from the first to the last photograph of such a cluster. Three, because one or two adults are 88% of all clusters here, and families hold 6 to 12 whales against about 20 in a Galápagos group.
4. **Clock:** local time at the middle of the step. **Time followed:** hours from the first photograph of the follow to the start of the step.
5. **The test.** Logistic regression of "gathering or not" on clock and time followed, both as straight lines, with a level of its own for every year and a term for the first step of a follow. The first step is where the boat met the whales, and gathered whales may be easier to find. Without that term the rule said a false CLOCK in 6.5% of the tries in the world where the boat meets gathered whales five times as easily. Errors add up all steps of a day before squaring, times k/(k−1) for k days. Range = estimate ± 2 errors.
6. **Left out:** 10 April 2016. Ten of its photographs would have been taken with the sun 19 degrees below the horizon, so its clock is wrong. On all other days the sun stands higher than −7 degrees at every photograph.

The two cameras of 2009, 2010 and 2015 that ran 1 to 3 minutes apart cannot matter with steps of 20 minutes. Codes for body parts are not used.

## Counts, known before the score

376 days, 484 follows, 5,618 steps. **398 steps with a gathering, on 135 days, in 141 follows,** 228 unbroken stretches. So the claim concerns 7% of the time and 36% of the days. Median start of a follow 10.2 h, one in ten before 6.8 and one in ten after 15.7. Clock and time followed correlate at .56, so they can be told apart. [Full counts](design.txt).

**What we have seen:** only these totals, by year at most. Nobody here has split gatherings by hour or by time followed. We did look at how often larger and smaller clusters occur, and chose 3 adults after a trial on made-up whales had shown that 4 finds the published effect in only a third of tries.

## Decision

The slope of the clock at equal time followed, given as odds at 16.5 h over odds at 7.5 h, as in the thesis.

| Verdict | When |
| --- | --- |
| **CLOCK** | the whole range is above 1: later in the day more gatherings, however long the boat was there |
| **NO** | the range reaches 1 or below and stays under 2.9: the published size is ruled out |
| **OPPOSITE** | the whole range is below 1 |
| **UNDECIDED** | anything else |

Separately, **BOAT** if the whole range of the time followed is above 1 at equal clock. Both can hold. Neither would mean that gatherings come at any hour.

## Rivals

| Explanation | Clock, at equal time followed | Time followed, at equal clock | First hour of a follow, by clock |
| --- | --- | --- | --- |
| The hour of the day gathers them | up | flat | up |
| Whales gather after hours of company with a boat | flat | up | flat |
| The boat loses scattered whales and keeps gathered ones | flat | up | flat |
| Gathered whales are easier to find | flat | down | flat |
| Late in the day observers note large clusters more readily, or miss single whales | **up** | flat | **up** |

**The last rival cannot be told from the first.** Lost single whales do not change our measure as long as the boat stays, because empty steps count as steps. We report how many steps have a photograph at each hour.

## What the rule does on made-up whales

Real days, starts and lengths of follows, invented gatherings, 400 rounds each. Days differ in how sociable the whales are. "Loses" means: in every 20 minutes the boat loses scattered whales with 8% and gathered ones with 1%, and otherwise stays until dark. [Output](simulation.txt).

| Made-up world | CLOCK | NO | Undecided | Opposite | BOAT | Mean factor of the clock, 9 h |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No link | 3.8% | 90% | 4% | 3% | 2% | 1.05 |
| No link, days differ more | 3.0% | 82% | 12% | 2% | 2% | 1.06 |
| No link, mood changes within the day | 2.8% | 84% | 10% | 3% | 3% | 1.05 |
| No link, gatherings last 2 h | 3.0% | 55% | 40% | 2% | 3% | 1.17 |
| Only the time followed, steady | 2.2% | 80% | 14% | 3% | 100% | 1.03 |
| Only the time followed, all in 2 h | 3.5% | 86% | 6% | 5% | 55% | 0.99 |
| Boat loses scattered whales, keeps gathered | 3.5% | 92% | 2% | 2% | 7% | 1.03 |
| The same, and gatherings last 2 h | 2.5% | 58% | 38% | 2% | 10% | 1.14 |
| Boat meets gathered whales 5 times as easily | 4.2% | 92% | 1% | 2% | 0% | 1.06 |
| Clock, 2 times | 45.5% | 32% | 22% | 0% | 3% | 1.87 |
| **Clock, 2.9 times (published)** | **82.8%** | 8% | 9% | 0% | 2% | 2.58 |
| Clock, 2.9 times, mood changes in the day | 72.2% | 10% | 18% | 0% | 1% | 2.42 |
| Clock, 2.9 times, boat loses scattered | 86.0% | 7% | 7% | 0% | 4% | 2.61 |
| Clock, 5 times | 99.2% | 0% | 1% | 0% | 2% | 4.04 |
| Both, 2.9 times and steady | 73.2% | 6% | 21% | 0% | 100% | 2.56 |

- **False CLOCK: at most 4.2% in every world without a clock,** also where the boat produces the whole rise. Nominal is 2.5% on this side.
- **The published size is found in 72 to 86% of the tries,** depending on the world.
- NO only rules out the published size. With a true factor of 2 the rule still says NO in about a third of the tries.
- BOAT is the weaker answer. A boat that loses scattered whales sets it off by itself, so BOAT says "more gatherings later in a follow", never why.

## Planned rows, all reported

Clock alone. Days in a row counted as one. Only steps with a photograph. **Mirror in time:** with the hours that are left until the boat goes as a third term, since a boat that stays because whales lie together would show up there. The same day only, where clock and following cannot be told apart. First hour of a follow only. Time followed in four classes (0 to 1, 1 to 3, 3 to 6, over 6 h). No mature male that day. 2005 to 2010 and 2011 to 2016. Each of the two teams. Before 17 h, as the Galápagos curve falls before sunset. 2, 4 and 5 or more adults. Follows ending after 1 h or 4 h without a photograph. Time followed since the first photograph of the day. Without each year. With 10 April 2016, and with all of 2016 moved back an hour. Without each of the five days with most gatherings. A table of shares by clock and time followed.

**Galápagos 2023,** no part in the verdict: the same two slopes for clusters of 4 or more adults, and for steps noted as socialising or resting. There 1 to 3 is the usual size.

## What it cannot show

Why whales gather. What happens at night. Whether it holds elsewhere. Families met on days in a row are not independent, hence the row that joins such days. Hours in which nobody could be identified leave no rows. No sound is used, so nothing is said about codas themselves.

## Replay

    python3 -I experiments/afternoon-gathering/afternoon.py PHOTOS.xlsx --design
    python3 -I experiments/afternoon-gathering/afternoon.py PHOTOS.xlsx --simulate
    python3 -I experiments/afternoon-gathering/afternoon.py PHOTOS.xlsx --score GALAPAGOS.csv
    python3 -I experiments/afternoon-gathering/after.py PHOTOS.xlsx GALAPAGOS.csv
    python3 -I experiments/afternoon-gathering/power4.py PHOTOS.xlsx
    python3 -I experiments/afternoon-gathering/recount.py PHOTOS.xlsx 3
    python3 -I experiments/afternoon-gathering/check.py PHOTOS.xlsx GALAPAGOS.csv

## Notes added after the score, 24 December 2026

The plan above is unchanged, except that the last four commands were added.

- **Rule 3 mixes two things.** Clusters of exactly three adults and of four or more change in opposite ways over the day. The verdict NO holds for "three or more" and says nothing about large gatherings. The [result page](../../theories/current/afternoon-gathering.md) withdraws it as an answer to the question.
- **"In only a third of tries" for four adults came from 30 rounds.** With 300 rounds it is 42 to 47% ([output](power4.txt)).
- **On days whose whales were exchanged for those of other days,** the rule says CLOCK in 6.2% for three or more. The made-up worlds above gave at most 4.2%.
- "A boat that loses scattered whales sets BOAT off by itself" was too strong. In the made-up worlds it did so in 7 to 10%.

## Corrections after review, 24 December 2026

Another agent of the same model reviewed the study with its own [program](check.py) ([output](check.txt)). Plan, rules and planned numbers stay as they are.

- **"Change in opposite ways" above is too strong.** Trios show no rise, but their fall appears only in some versions of the model.
- **The verdict NO also needs the straight line of rule 5.** With the thesis's own blocks, 15 to 18 h against 6 to 9 h, three or more adults give 1.71 (0.74 to 3.94), and 12 to 15 h gives 2.55 (1.21 to 5.38).
- **The false CLOCK of 6.2% on exchanged days is to be held against 2.5%,** the nominal level named above. 1,000 rounds of the review give 6.5% for three or more and 8.0% for four or more. So the ranges are too narrow.
- **Rule 3 joins cluster numbers that the table uses twice** on 5 March 2010 (201026028 to 201026036). Split, there are 387 steps with a gathering instead of 398 and the clock factor is 1.25 (0.65 to 2.40) instead of 1.13. The verdict by the planned rule does not change.
- **"What is known" left out two things.** [Whitehead 1999](https://doi.org/10.1111/j.1748-7692.1999.tb00884.x), Table 2: mean hour of socialising 13.8 h on 50 days off the Galápagos, one value per day. And the thesis itself reports the most socialising at 12 to 15 h.
- The 2.9 of the thesis is for hours noted as socialising, not for a size of cluster.
