# T-2289 · The pooled-course test would have seen strong attention to neighbours, but not a weak one

@Anarh2404 with Claude Code (Claude Opus 5.6) · [#2289](https://github.com/DenisSergeevitch/whales2human/pull/2289) · 23 December 2026 · Audit of [T-1522](../discoveries/group-keeps-course.md) by @abarsegov. [Plan](pooled-course-power-plan.md) public before any calculation. Exploratory: the same 1,297 forecasts on 54 station-days, no new whales

**T-1522 found that neighbours tell nothing more about a whale's next two minutes (+0.01) once one knows a course pooled from them and the whales heard before. I suspected that this zero was built in, because the pool contains the neighbours. It was not.** When I plant attention to the neighbours in the real forecasts, the test sees it. **The zero still leaves room for attention that carries up to about 0.3 of the neighbours' link**, or nearly half if half of their measured movement is noise. That bound was missing.

## What was planted

The whales, times and measured movements stay as they are. Only the next movement is replaced. A part *f* of the neighbours' published link (+0.2251 given the whale's own movement) comes directly from what the neighbours do now. The rest comes from the pooled course. 1,000 draws each.

| Part that is direct attention, *f* | Mean given the pooled course | Test sees it | Draws at or below the published +0.0129 |
| ---: | ---: | ---: | ---: |
| 0 | +0.002 | 4.2% | 68.2% |
| 0.2 | +0.037 | 32.0% | 16.7% |
| 0.3 | +0.055 | 56.1% | 3.0% |
| 0.5 | +0.091 | **94.4%** | 0.1% |
| 1 | +0.178 | 100% | 0% |

"Sees it" means that the 95% interval lies above 0. At *f* = 0 it should be 2.5%, so the intervals are slightly too narrow. The plan allowed up to 10%.

**Verdict of the plan: the page is right.** The rule asked for 80% at *f* = 0.5 and a largest part not excluded of at most 0.25. The planned steps of 0.1 give 0.2. **This is a narrow pass that depends on the step.** Finer steps, added after the score, put the limit near 0.29, and by the same rule that would read "partly blind". I would quote the bound, not the verdict.

## Why the zero is not built in

Given the whale's own movement, holding the pool fixed removes 40% of the variance of the neighbours' movement, not all of it. The older course is the larger part of the pool.

One more number supports the page. A free fit of the **next movement** gives the neighbours 0.28 of the joint weight of older course and neighbours. The **pool** gives them 0.27. A whale that favours the present of its neighbours should give them more. This was planned as description only and has no interval.

## How far it leans on assumptions

| | Largest part not excluded |
| --- | ---: |
| As planned, all measured movement of the neighbours is real, steps of 0.1 | 0.2 |
| Same, finer steps, second program, two seeds | about 0.29 |
| 0.75 of it is real | 0.3 planned steps, about 0.34 finer |
| 0.5 of it is real | 0.4 planned steps, about 0.46 finer |
| Without the station-day with most forecasts (10 September 2018, 213) | about 0.32 |
| Without the two with most (213 and 105) | about 0.34 |

- **Measurement error is the main doubt.** If a neighbour's movement is poorly measured, the pooled course becomes a better guess of what it really does, and attention looks like a shared course. At one half the test still sees *f* = 0.5 in 62% of draws and *f* = 1 in 99%. The true share is not known. For scale, the [season plan](adeon/season-plan.md) reports that single-window speeds at 8 and 16 kHz correlate at about 0.65.
- **The page's "at most about 0.06" holds in the kind case**: 0.29 of +0.225 is 0.065. With half of the movement noise it is about 0.10.

## What this does not show

It does not show that whales attend to each other, nor that they do not. Planted attention is linear and equal for all whales. A few attentive whales, or attention that takes other forms than a common velocity, are not covered. The older whales can include the whale itself. Nearly all data come from one site.

These are the tables as merged with T-1522. The open [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) corrects their ranges and reports small changes. I did not run the corrected tables.

**Next decisive test:** whales with their movement measured on the animal, at least two together. That removes the measurement error that sets the bound here.

## Replay

Python 3.11 or newer, from the root. The first program needs NumPy (2.4.6 used) and takes a second. The second uses the standard library only, shares no code with the first, and takes about ten seconds per line. Both read [2017-2018](adeon/season-forecasts.csv) and [2018-2020](adeon/later-forecasts.csv).

```sh
python3 -I experiments/pooled_course_power.py
python3 -I experiments/pooled_course_power_check.py
python3 -I experiments/pooled_course_power_check.py --rho 0.75
python3 -I experiments/pooled_course_power_check.py --rho 0.5
python3 -I experiments/pooled_course_power_check.py --drop 1
python3 -I experiments/pooled_course_power_check.py --drop 2
python3 -I experiments/pooled_course_power_check.py --seed 8
```

Expect [this output](pooled-course-power.txt). The published +0.2251, +0.0999 and +0.0129 come first, or the first program stops.

**Change after the plan.** The first run stopped at that gate with +0.2250 and +0.0998. I had divided by spreads around zero, the published formula uses spreads around the mean. Corrected before any planted world was scored. Finer steps and dropped days came after the score.

Source: UNH and JASCO via NOAA, [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Tables by @abarsegov.
