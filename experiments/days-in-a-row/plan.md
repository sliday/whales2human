# Plan: is a day a fair unit when a group of whales may stay for several days?

Owner @cheack, with Claude Code. An audit of published intervals of [shared course](../../discoveries/shared-course.md) (T-1254), [side by side](../../discoveries/side-by-side.md) (T-1256), [shared depth](../../discoveries/shared-depth.md) (T-1257) and [neighbours and the older course](../../discoveries/group-keeps-course.md) (T-1522), all by @abarsegov, and of our own versions with every day alike in the open [#2711](https://github.com/DenisSergeevitch/whales2human/pull/2711), [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713) and [#2714](https://github.com/DenisSergeevitch/whales2human/pull/2714). Exploratory, no new whales. It can pass no check of the progress bar.

## Question

All these intervals draw whole station-days again, as if each day were a new sample. But 4 to 23 of the 24 to 87 days of a table follow another one at the same site within two days. If the same group stayed, these days are one sample. **Do the findings keep their sign when a run of days has one vote, and are neighbouring days in fact more alike?**

**Closest:** [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716) found the intervals too narrow because few days carry the weight, and names this question as its limit. The [tide test](../adeon/tide-plan.md) used runs of days as units for another question. We found no such check of these findings.

**Seen before this plan:** the published values and intervals, the values of many single days, and the made-up days below. Not seen: any interval from runs, and any likeness of neighbouring days.

## Method

[`runs.py`](runs.py), with [`cover.py`](cover.py), [`depth.py`](depth.py) and [`forecast.py`](forecast.py) copied unchanged from #2716, #2713 and #2714. Standard tables of the repository, SHA-256 pinned. Twelve known values come out again first.

- **Run.** Station-days with a value in that finding, at one site, sorted by date. A day joins the run of the day before it in this list if it is at most **2** dates later. 1 and 3 are shown beside it, without a vote.
- **Interval.** Each run gets the sum of the numerators and of the weights of its days. The estimate does not change. Whole runs are drawn again, 20,000 times, middle 95%. Both arms, from the estimate to each end, are multiplied by `factor` of #2716 for the weights of the runs. The factor was built there from made-up units and does not look at the values.
- **Likeness of neighbours**, for the four values with every day alike. What each day adds: its numerator less the estimate times its weight, less the mean of its site and season (from 1 November). The mean product over pairs at most 2 dates apart, over the mean square of all. 1 means the same value. Against it, 20,000 times, the days change places within site and season. p counts mixed values at least as high.

## What made-up days show

4,000 worlds for each line, true value 0, bell-shaped days, real dates and weights. A part s of the spread belongs to the run ([output](check.txt)).

| s | Days drawn, as published | Days, widened as in #2716 | Runs, widened |
| --- | ---: | ---: | ---: |
| 0 | 88 to 95% | 96 to 98% | 97 to 98% |
| 0.3 | 83 to 91% | 93 to 98% | 96 to 98% |
| 0.6 | 77 to 88% | 90 to 97% | 96 to 99% |
| 1 | **66 to 85%** | 85 to 96% | 96 to 98% |

The likeness is found at s = 0.6 in 82% of worlds for the depth, in 45 to 58% for course and forecast, and at 0.3 in 22 to 36%. **So no likeness found is not proof of independent days.**

## What we will read

1. A finding **keeps its sign** if the widened interval from runs (at most 2 dates apart) leaves out 0. If not, it is "not settled when a stay has one vote", not refuted.
2. Neighbouring days are **alike** in a measure if p ≤ 0.0125 (0.05 over four). Else open.
3. The case against us: the wider interval costs power even if days are independent. Each finding that falls while its neighbouring days show no likeness gets this said beside it.

No published verdict is reversed. The tests were planned with days.

## Limits known now

- A run is made of dates, not of known whales. One group can come back after a week, and two groups can follow each other within a day.
- For pooled values of 2017-2018 the runs are worth fewer than two equal ones. An interval from so few says little, however widened.

## Note after the score, 24 December 2026

The program put 1 November in the season before, against "from 1 November" above. A recount found it. Likeness values moved by 0.02 to 0.04, no interval and no verdict changed. The table above keeps the first check: its 45 to 58% stays 45 to 57%, its 82% becomes 83%. Details are on the [page](README.md).
