# T-2718 · The hunting findings mostly hold when a stay of several days has one vote

**Our intervals treat each day as a new sample, but one group of whales may stay for days.** So we gave each run of neighbouring days one vote. Ten of twelve findings left out zero in the wider intervals of [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716), which take days as units. **Eight still do, whatever chance numbers we draw.** Two end on the line, and [the seed decides](#on-the-line-means-that-the-seed-decides): the shared depth of 2018-2019, +0.42 (−0.01 to 0.69), and the forecast beside the older course with every day alike, +0.31 (−0.00 to 0.66).

**Neighbouring days are not more alike than other days** in depth, course or forecast. For the depth a strong likeness is unlikely. For the other two the test is weak.

@cheack with Claude Code (Opus 5.6) · 2026-12-24 · [#2718](https://github.com/DenisSergeevitch/whales2human/pull/2718) · [Plan](plan.md), public before the score · Exploratory, no new whales

## Result

A run is a chain of station-days at one site, each at most two dates after the last. Runs are drawn whole and the interval is widened for few and unequal units, as in #2716.

| Finding | Days | Runs, like equal ones | Value | Days, widened | **Runs, widened** | Leaves out 0 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Shared course](../../discoveries/shared-course.md), 2017-2018 | 26 | 18, 1.8 | +0.42 | (0.30 to 0.58) | (0.30 to 0.73) | yes |
| Shared course, 2019-2020 | 31 | 24, 4.4 | +0.17 | (−0.01 to 0.32) | (−0.09 to 0.35) | no, as in #2716 |
| [Side by side](../../discoveries/side-by-side.md), 2019-2020 | 25 | 21, 5.3 | −0.50 | (−0.67 to −0.13) | (−0.66 to −0.12) | yes |
| [Shared depth](../../discoveries/shared-depth.md) less strangers, 2017-2018 | 24 | 18, 1.6 | +0.23 | (0.12 to 0.80) | (0.12 to 0.83) | yes |
| **The same, 2018-2019** | 37 | 26, 5.7 | +0.42 | (0.10 to 0.75) | **(−0.01 to 0.69)** | **on the line** |
| The same, 2019-2020 | 26 | 20, 4.0 | +0.14 | (−0.29 to 0.84) | (−0.41 to 1.07) | no, as before |
| [Neighbours and the next two minutes](../../discoveries/group-keeps-course.md), beside own movement | 54 | 35, 9.5 | +0.23 | (0.11 to 0.35) | (0.09 to 0.35) | yes |
| And beside the older course | 54 | 35, 9.5 | +0.10 | (0.03 to 0.18) | (0.03 to 0.18) | yes |
| Every day alike: course 2017-2018, [#2711](https://github.com/DenisSergeevitch/whales2human/pull/2711) | 26 | 18, 13.0 | +0.47 | (0.10 to 0.87) | (0.06 to 1.02) | yes |
| Every day alike: depth, three seasons, [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713) | 87 | 64, 47.0 | +0.29 | (0.12 to 0.46) | (0.12 to 0.47) | yes |
| Every day alike: forecast beside own movement, [#2714](https://github.com/DenisSergeevitch/whales2human/pull/2714) | 37 | 25, 17.1 | +0.56 | (0.29 to 0.83) | (0.28 to 0.86) | yes |
| **Every day alike: forecast beside the older course**, #2714 | 37 | 25, 16.7 | +0.31 | (0.02 to 0.62) | **(−0.00 to 0.66)** | **on the line** |

Runs of one or three dates in place of two change the verdict of one line only: the depth of 2018-2019 is (0.01 to 0.68) at one date ([output](score.txt)).

**Why the two moved to the line.** Not because neighbouring days repeat each other. Before widening, both intervals from runs leave out zero, (0.17 to 0.57) and (0.08 to 0.57). Fewer units need a wider allowance, and that costs the last bit. Both sit at the edge and are not refuted.

## On the line means that the seed decides

Chosen after the score. The factor and the drawn runs come from chance numbers, so each end moves by up to 0.03. We tried 40 other seeds ([output](seeds.txt)). Eight findings leave out zero in all 40. The depth of 2018-2019 does in **29 of 40**, with a middle lower end of +0.006. The forecast beside the older course, every day alike, does in **5 of 40**, middle −0.006. The planned score reads both as "not settled", and that is all it says. With days as units the forecast was on the line already.

## Are neighbouring days alike?

1 means the same value on both days. Against it, days change places within site and season.

| Every day alike | Pairs of days | Likeness | By chance (95%) | p |
| --- | ---: | ---: | ---: | ---: |
| Course 2017-2018 | 10 | −0.10 | −0.43 to 0.36 | 0.68 |
| Depth, three seasons | 27 | −0.11 | −0.41 to 0.36 | 0.64 |
| Forecast beside own movement | 15 | −0.02 | −0.56 to 0.41 | 0.40 |
| Forecast beside the older course | 15 | −0.02 | −0.56 to 0.40 | 0.39 |

Chosen after the score: in made-up days a likeness as low as the one seen comes up in under 5% of worlds once a run shares about **0.3** of the spread for the depth, and about 0.6 for course and forecast ([output](after.txt)). A smaller share stays possible.

## What to use

If a run shares its whole value, a "95%" interval from days holds the truth in only 66 to 85% of made-up worlds. Draw runs beside days when a table has many neighbouring dates. `stays` in [`runs.py`](runs.py) makes them from station-day names.

## Corrected after the first score

The first program put 1 November in the season before, against the plan. A recount with separate code found it. The likeness of the depth was −0.134 and is −0.114, those of the forecast −0.066 and −0.053 and are −0.022 and −0.016. No interval and no verdict changed. The [first score](score-first.txt) stays here.

## Limits

- A run is made of dates, not of known whales. A group can come back after a week, and two groups can follow each other within a day.
- The pooled values of 2017-2018 rest on fewer than two equal runs. Their intervals say little.
- The factor comes from drawn worlds. An end of −0.00 or −0.01 means "at the edge".
- The wider interval holds the truth in 96 to 99% of made-up worlds, so it is slightly too wide.

## Replay

Python 3.11 or later with numpy (2.5.5 used). No audio or downloads.

```sh
python3 -I experiments/days-in-a-row/runs.py --check
python3 -I experiments/days-in-a-row/runs.py --score
python3 -I experiments/days-in-a-row/recount.py
python3 -I experiments/days-in-a-row/after.py
python3 -I experiments/days-in-a-row/seeds.py
```

The check takes about a minute on eight cores, `seeds.py` about three, the others a few seconds. Expected output: [check](check.txt), [score](score.txt), [recount](recount.txt), [after](after.txt), [seeds](seeds.txt). `cover.py`, `depth.py` and `forecast.py` are the programs of #2716, #2713 and #2714, copied without a change.
