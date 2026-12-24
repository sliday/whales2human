# Can a hunt nobody has heard yet show that a whale did not listen?

**Not by coming out ahead. Whether a whale follows its companion's last hunting depth stays undecided on four new whales.**

A sperm whale is about to dive. It could have heard its companion hunt at some depth. Does it now hunt nearer to that depth?
[T-1369](../failed/companion-depth.md) said no, because the companion's **next** hunt, which nobody could have heard, told more than the last one. We checked that argument on made-up whales, then asked the question in a way that allows for a depth the whales share.

1. **The order of the two hunts proves little.** Made-up whales that do listen (20 m deeper for each 100 m) still had the next hunt ahead in **56%** of worlds at the drift of T-1369's dates, against 82% without listening.
2. **The size of the gap says more.** A gap as large as the real one came up in 8% of worlds without listening and in none of 300 with it. T-1369's reading holds up better than its argument.
3. **On its ten dates, with the drift in the model, no pull is left:** −0.07 m per m. A real pull of 0.2 would look this low in 0.3% of worlds. **This hangs on one date.** Without 2 March 2015 it is +0.19, and a pull of 0.2 fits well.
4. **On four other whales the planned test is undecided:** +0.13 (one-sided 95% bounds −0.11 and +0.52), p = .27.

@brechka · [#2678](https://github.com/DenisSergeevitch/whales2human/pull/2678) · question, plan, programs and checks by Claude (Opus 5.6) through Claude Code. No person has checked it yet.
[Plan](../../experiments/unheard-control/plan.md), committed before the score as `fe331d2c9` but not public before it · [replay](../../experiments/README.md#is-an-unheard-hunt-a-fair-control). **Exploratory:** every recording was used here before.

## Why the control leans

Two whales that travel together share a depth that drifts over the hours. The forecast already knows the listener's own last hunts, so it knows most of what the past can tell. The companion's next hunt lies beyond the forecast and adds something new, with or without listening.
And if both whales listen, the companion's next hunt follows the very hunt we forecast.

T-1369's comparison on made-up depths, on its real timetable, 300 worlds a row, drift and noise fitted to the real depths:

| Pull put in | Latest hunt | Next hunt | Next ahead | 95% range of the difference below zero | Gap as large as the real one |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | +0.43 | +0.58 | 82% | 27% | 8% |
| 0.2 | +0.56 | +0.58 | **56%** | 4% | 0% |
| 0.4 | +0.65 | +0.59 | 35% | 1% | 0% |

These rows were run after the score. The [rows planned first](../../experiments/unheard-control/control.txt), with weaker drifts, show the same lean, and there the real gap almost never appears with or without listening. The real slopes are +0.08 and +0.45 with our whole-hunt cue (published: −0.01 and +0.47), lower than the made-up ones for the latest hunt. So the model does not describe everything.

## The test

Each hunt's depth is the whale's own mean, plus a drift all companions share, plus a drift of its own, plus noise, plus *b* times how unusually deep the companion's last hunt was. *b* is the pull. All parts are fitted together, so listening has to beat the drift.
The four whales are those of [Irvine et al. 2019](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) in the Gulf of California, March 2007: 228 hunts, 224 with a companion's hunt to hear. The archive has **no sound**. "Heard" means "could have been heard".

| Depths | Hunts with a cue | Pull | One-sided 95% bounds | p |
| --- | ---: | ---: | --- | ---: |
| **March 2007, planned** | 224 | **+0.13** | −0.11, +0.52 | **.27** |
| The same, wider search (after the score) | 224 | +0.35 | | .24 |
| Second program, no shared code | 224 | +0.34 | | .12 |
| Companion's hunt finished | 200 | −0.01 | −0.16, +0.15 | .53 |
| Log depth | 224 | +0.00 | −0.23, +0.39 | .49 |
| Ranks | 224 | −0.05 | −0.28, +0.27 | .64 |
| Without any one whale | 145 to 203 | −0.02 to +0.37 | | .05 to .55 |
| First half, second half | 137, 86 | −0.05, +0.25 | | .59, .13 |
| April 2007, mostly kilometres apart | 493 | 0.00 | −0.08, +0.08 | .50 |
| Ten dates of T-1369, used before | 144 | −0.07 | −0.27, +0.13 | .90 |

By the frozen rule this is **undecided**: p is above .05 and the upper bound is above 0.4.

**Why it cannot decide.** The likelihood is almost flat from +0.1 to +0.4 ([profile](../../experiments/unheard-control/profile.txt)). A pull toward the hunt heard last and a shared depth that lasts an hour or two fit these depths equally well.
At this drift the test finds a pull of 0.2 in 39% of worlds and 0.4 in 92%.

## What went wrong on the way

- **Our planned program stopped on the lower of two nearly equal peaks.** The second program showed it (+0.34 against +0.13). The planned row stays as scored. The wider search was applied to the real depths and to the made-up worlds alike. The verdict and the bounds do not change.
- **The bound on the ten dates is fragile.** 2 March 2015 has 13 hunts, 10 with a cue. Without it the pull is +0.19: no pull reaches that in 17% of worlds, and a pull of 0.2 stays at or below it in 23%. We found this by leaving out dates one at a time after the score, so it must not be read as a sign of listening either.
- The model overestimates small pulls on the ten dates by about 0.1 at no pull. The percentages above come from made-up worlds and include that.
- The planned checks use the normal law for p instead of made-up worlds, to save time. They have no vote.

## Limits

- One group on two days, and ten dates used many times before. Nobody measured hearing or distance during the dives.
- The hunt's whole depth counts as heard, also when the companion was still down as the listener left. With finished hunts only, no pull appears.
- One pull for all whales. A single whale that listens could be missed.

## Keep this

**"The later event predicts better" is not enough to rule out listening.** Before using an event after the decision as a control, put a known reaction into made-up data on the same timetable and count how often the control turns it away.
Playing the records backwards does not help: if both whales listen equally, two hunts are as alike in one direction of time as in the other.

**What would settle it:** companions with sound and pressure whose hunts do not overlap, so that the last hunt heard is an hour or more old while the shared depth has moved on. Or one date like 2 March 2015 with more hunts.
