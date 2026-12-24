# T-2559 · Whales that hunt at the same time share a depth at two more places

At Blake Escarpment the depth of one hunting whale tells something about the depth of another ([shared depth](shared-depth.md)). All of that came from one place. **It now held at two others, Savannah Deep and Wilmington, in a test planned beforehand: two whales of one recording correlate at +0.43 (0.27 to 0.58) in depth.**

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/depth-elsewhere/plan.md) committed as `5826cfb4e` before the two places were scored by themselves. We expected it to hold. Whales of both had been in a [pooled count](https://github.com/DenisSergeevitch/whales2human/pull/2097) of all sites with some 12 to 14% of its weight, and the plan does not say so.

![Each whale against the mean depth of the others in its recording. The dots rise together at Blake Escarpment, Savannah Deep and Wilmington.](../experiments/depth-elsewhere/depth-elsewhere.png)

## Result

| Two whales heard at once | Correlation of their depths (95%) | Pairs, days |
| --- | --- | --- |
| **Savannah Deep and Wilmington, planned** | **+0.43 (0.27 to 0.58)** | 344 on 45 |
| **Less other whales at the same spot, planned** | **+0.37 (0.18 to 0.54)** | 318 on 43 |
| Savannah Deep | +0.52 (0.27 to 0.71) | 156 on 15 |
| Wilmington | +0.37 (0.17 to 0.59) | 188 on 30 |
| Blake Escarpment, the same measure | +0.44 (0.38 to 0.52) | 4,621 on 88 |
| Whales of other days, both new places | -0.01 (-0.02 to 0.00) | |

The depth is the middle depth of a whale after its way down, less what is usual for the recorder, the distance and the bearing. Two whales in one recording hunt 92 m apart at Savannah Deep and 58 m at Wilmington (middle values).

**One number carries over.** With the coefficient of Blake Escarpment, 0.44, a whale's depth named from another removes 19% of the squared error at the new places (4 to 32%).

## Another whale tells more than the whale's own body

Whales of one size could keep company and hunt at one depth for that reason. Size can be read from the clicks: the pulses inside a click stand further apart in a bigger whale. We asked this after the score, so it is exploratory. It needs pairs with both sizes known, and only Blake Escarpment, October 2018 to November 2020, has enough.

| What foretells the depth of a whale there | Squared error taken away (95%) |
| --- | --- |
| Its own size | 4% (-3 to 10) |
| **The depth of another whale heard at once** | **30% (14 to 44)** |
| Size beside the other whale's depth | 1% (-1 to 3) |

607 pairs on 43 days, each forecast fitted without its day. **Whales of different size share the depth as well as whales of one size:** +0.56 (0.39 to 0.69) if the spacing differs by 10% or more, +0.58 (0.37 to 0.73) otherwise. The new places have 17 such pairs, too few.

## Tried to break it

- **Do they only follow the same slope?** That was the strongest rival, so it is in the plan. Taking off the whales that hunted within 700 m of the spot on other days leaves +0.37.
- **One day?** Without the three heaviest days +0.47 (0.29 to 0.63). 34 of 45 days are above 0.
- **One whale counted twice?** A second track of the same whale would run at a steady delay behind the first. None of 347 pairs does ([output](../experiments/depth-elsewhere/twins.txt)). The same whale could also be heard again later in a recording. Pairs in which both whales click at the same time for 30 s or longer are surely two, and they give the same: +0.43 (0.25 to 0.60), 123 pairs on 29 days, +0.35 (0.15 to 0.52) less strangers at the spot ([output](../experiments/depth-by-distance/same_time.txt)).
- **Bent sound?** Layers of water shift the depths of a whole day, most of all for far whales. Nearer than 2 km it is +0.47 (0.27 to 0.65).
- **Bad echoes?** With [echoes that do not fit](https://github.com/DenisSergeevitch/whales2human/pull/2272) left in, +0.34 (0.17 to 0.50).

## What it does not show

- **No listening.** One layer of food that all whales visit would do the same.
- **It belongs to the hour, not to the day.** Whales in other recordings of the day, which can be the same whale again, are alike by only +0.12 (0.05 to 0.22).
- **How far it reaches is open.** At Blake Escarpment, 2018 to 2020, whales nearer than 2 km share the depth and whales more than 3 km apart hardly do. The planned test on the other seasons [did not confirm that](../theories/failed/depth-by-distance.md): on two days of September 2018 whales more than 3 km apart were as alike as near ones.
- **Not a forecast for the next whale.** The depth of those who hunt already [did not surely foretell](../theories/failed/newcomer-depth.md) where a whale on its way down stops, +0.17 (-0.11 to 0.51) in a planned test.
- **Not yet a forecast in time here.** The others before minute 4 say little that is certain about a whale after it: 11% of the squared error (-9 to 29%), 132 whales. For whales with a past of their own there are 24, too few. At Blake Escarpment another whale adds about [1 to 2%](https://github.com/DenisSergeevitch/whales2human/pull/2331) to a whale's own past.

## Weak points

- **Wilmington in 2019 to 2020 shows nothing by itself:** +0.08 (-0.21 to 0.23), 81 pairs. The two seasons before it carry the result there. We have no explanation.
- The recorder off Wilmington lies at 460 m, and our method cannot place a whale below its recorder. Deeper whales are missing.
- Savannah Deep had been looked at before, with 33 pair-minutes (+0.28, -0.26 to 0.94).
- All three places belong to one project off the southeastern United States. Whales may travel between them.

[Commands](../experiments/README.md#the-common-depth-at-other-places) · Outputs: [test](../experiments/depth-elsewhere/test.txt), [checks](../experiments/depth-elsewhere/after.txt), [forecast](../experiments/depth-elsewhere/next.txt), [size](../experiments/depth-elsewhere/size.txt) · [Every whale](../experiments/depth-elsewhere/elsewhere.csv) · [Source](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
