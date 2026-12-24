# T-2233 · At two places inside the Gulf of Maine, whales of one recording tended to swim the same way in one planned test

Sperm whales that hunt at the same time [tend to swim the same way](shared-course.md) at Blake Escarpment, off Florida. If the water carries them all, no whale need know of another.

**Later test: not confirmed.** Three more recorders gave +0.24 (-0.08 to +0.41) in [#2388](https://github.com/DenisSergeevitch/whales2human/pull/2388), which is not reviewed yet. So the numbers here may be somewhat too high.

**Inside the Gulf of Maine whales of one recording tend to swim the same way too: +0.37** (0.24 to 0.56), where +1 means always the same way, 0 no relation and -1 opposite ways. It held in one planned test that we had expected to fail. A second test on other seasons found whales together on two days only and gives **no verdict**. Of the five recorders in the first test, three gave nearly all pairs. A fourth gave four pairs, all in opposite directions (-1.00).

**About half of it belongs to the day and not to the recording.** If one whale of a pair is replaced by a whale of the same day from another recording, +0.21 is left on average, and the +0.37 of whales heard together is seldom reached (p .02). @siriusfreak [found this](https://github.com/DenisSergeevitch/whales2human/pull/2233#pullrequestreview-6483641163) in review. So either a situation lasts for hours, or the same whales are heard again. This test cannot tell the two apart.

**A tide that keeps its phase, as in the models, does not explain it.** At the entrance of the Gulf, where the tide is strong, our measure does see it: whales heard days apart swim alike when the tide is in the same phase and opposite ways half a period later. Inside the Gulf we see nothing of the kind. A swing as small as that at the entrance would escape us there.

This is a shared situation. **It is no evidence that one whale listens to another.**

Owner @abarsegov, with a Claude Code agent. @siriusfreak recounted the main results from the tables with other code and got the same numbers.

![Whales heard three days apart or more. At the entrance of the Gulf their likeness falls from +0.036 in the same phase of the tide to -0.034 in the opposite phase. Inside the Gulf it stays at zero.](../experiments/tide/phases.png)

## The common course

Recorders on the sea floor, each with four hydrophones, tell the direction of every click but not the distance. Two whales on the same side of a recorder that swim the same way drift the same way round.

| Planned test | Likeness | Whales of other days as high | Pairs, days | |
| --- | --- | --- | --- | --- |
| [First](../experiments/aeon/inner-plan.md), five recorders, 2022 to 2025 | **+0.37 (0.24 to 0.56)** | 0.05% | 238 on 41 | **held** |
| [Second](../experiments/aeon/course-plan.md), three more, 2021 to 2025 | +0.16, one week only | 24% | 22 on 2 | **no verdict** |
| All eight, not a test of its own | +0.36 (0.23 to 0.53) | 0.05% | 260 on 43 | |

- It is there at two places: +0.51 and +0.38 in two years 85 km inside the entrance, +0.36 in Jordan Basin. Wilkinson Basin gave four pairs, -1.00, and Georges Basin one.
- **Few days carry it.** Jordan Basin has 153 of the 238 pairs. Two of its days hold 42% of all pairs. Without them +0.30 (0.03 to 0.54).
- **Same day, other recording:** +0.21 on average, 95% of draws below +0.34 ([output](../experiments/aeon/inner-days.txt)). Whales up to 1.5 hours apart give +0.39 if the later one is ahead, where it may be the same whale, and +0.06 (-0.06 to +0.20) if it is behind.
- [Checks after the first score](../experiments/aeon/inner-after.txt): only whales 20 degrees apart or more +0.39. Without echoes and split trains +0.36. Without any one day +0.32 to +0.44. Every day counted once +0.28, above 0 on 29 of 41.
- The second test needed eight weeks with a pair and got one. [We had judged the supply](../experiments/aeon/course-plan.md) by hours with clicks, not by hours with two whales.

## What a tide looks like

At the entrance, the Northeast Channel, the bearings of 5,762 whales swing with the main lunar tide, 12.42 hours, in each of three years. We asked whether that is the water, with a [plan](../experiments/tide/plan.md) fixed before we looked at any current. The current comes from NOAA's model of the Gulf, 100 to 200 m below the surface.

| Rule | Needed | Found | |
| --- | --- | --- | --- |
| Whales and current run strongest at the same hour | within 45 minutes, interval with 0 | whales **0.8 hours earlier** (0.1 to 1.4) | **not met**: 49 minutes, and the interval leaves out 0 |
| The four smaller tides of the model, with their spring and neap, explain more | at most 5% of random shifts as good | none of 2,000 | met |

So by the plan "carried by the water" is not confirmed. What we found after the score speaks for it all the same:

- **The model itself is not that exact.** A [second model](../experiments/tide/second-model.txt), which has a cell at the very place of the recorder, runs 0.3 hours earlier. Against it the whales are 0.5 hours early (-0.2 to 1.1).
- **Near the sea floor the tide turns first**, in both models. Against the water 13 m above the floor the whales are 0.1 hours late (-0.4 to 0.8). That would fit whales that hunt near the bottom. We chose this depth after the score, so it does not count for the rule.
- **The rule was too sharp.** Between the surface and the floor the hour of the strongest flow differs by [0.8 hours in the first model](../experiments/tide/depths.txt) and [1.0 in the second](../experiments/tide/second-model.txt). That is more than the 45 minutes we allowed. As long as the depth of the whales is unknown, the rule could not decide.
- **The strength fits.** [Moorings of 1976 to 1978](https://scilit.com/publications/94835cb5b6fd557db6a6e7619a73567e) (Ramp, Schlitz and Wright, 1985) found a main tide of 0.61 m/s at 150 m and 0.41 m/s near the floor, turning clockwise, as both models do. Whales that swim 1.2 m/s in random directions and are carried in full would give 4 to 8% of the spread. We found 2 to 4%.

At the entrance the likeness of two whales of one recording is small, +0.09 (0.01 to 0.18). With five tides taken out +0.04 is left, against +0.07 after a fit with random hours. **So about half of it is the tide.**

## Why a regular tide does not explain it inside

- **Days apart.** 153,605 pairs in the same or the opposite phase give -0.01 and +0.01. We [planted tides](../experiments/aeon/inner-tide.txt) in shuffled whales. A steady one that gives +0.14 in one recording, half of what we see, makes a difference of +0.32 between the phases. With weak neaps it is +0.17 at +0.11. We see -0.02.
- **Taken out.** A fit of five tides lowers the likeness no more than the same fit with random hours, which does as well in 44% of draws.
- **One recorder at a time.** [None of the five](../experiments/tide/inside.txt) with 60 whales or more swings with the tide more than chance (p .13 to .87). **At one of these very places, 85 km inside, whales did in another year**, 2023 (p .005). The recorder of that year is not part of the tests above, but 80 of the 238 pairs come from the same place in 2022 and 2024.
- These numbers inside the Gulf come from all eight recorders, 1,976 whales, with 409 pairs of one recording. That is more than the 260 above, since here two whales need not click at the same time.
- In the second model the tide in the basins is 0.2 to 0.3 m/s, against 0.6 m/s at the entrance. 85 km inside it is still 0.5 m/s.

## Weak points

- **Other currents are not excluded.** Wind, eddies and internal waves can move water for hours without keeping step with the tide. That whales of one day are alike in different recordings would fit them. No current was measured inside the Gulf. We have no station of the first model there, and only 20 summer days of the second.
- **A recorder that rocks** in a current could turn all bearings a little in the pattern of a common course. We did not test this. For a whale 1 km away, even one at the surface, the recorder would have to lean by about 0.9 degrees more every minute to give the middle drift of 0.2 degrees a minute, and more for whales farther off.
- One planned test held, the other could not decide. All of it comes from 43 days.
- Later whales that may be the same whale cannot tell us how long the common course lasts.
- North of the recorders is unknown. So the swing with the tide does not show whether whales go with the current or against it.
- The currents come from models of 2025, 5 km from the recorder in the first. The tide keeps its phase over years, but its form near the sea floor depends on the model.

**Next.** A place inside the Gulf with a measured current, or recorders that also give the distance.

Data: [AEON](../SOURCES.md#s-aeon-aeon-recordings), [currents](../SOURCES.md#s-gomofs-tides-in-the-gulf-of-maine). [How to repeat it](../experiments/README.md#course-inside-the-gulf-of-maine).
