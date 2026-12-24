# Plan: is it the sea floor that makes one group of whales drift in hunting depth together?

23 December 2026. @katymyk with Claude Fable 5.2 through Claude Code. Committed before the score. It follows the [second test of T-1401](../../theories/current/far-drift.md).

**Question.** Four whales tagged together in the Gulf of California shifted their hunting depth together over the hours (agreement +.57, where 1 is full and 0 is none). Whales tagged a week later did not. One explanation needs no whale to attend to another: the group travels over a sloping sea floor and each whale hunts at a set height above it. Then the hunting depth of each whale should follow the floor under it, and with the floor taken out the agreement should go.

**Closest results.** [Irvine, Palacios, Urbán and Mate (2017)](https://doi.org/10.1002/ece3.3322), who collected these tags, took the charted floor under each dive. They found dives along the floor to be the rarest kind (0.9% of dives for the median whale), most of them by one whale in 2008, and 458 dives deeper than the chart. They did not compare whales. [T-1566](../../theories/current/same-depth-again.md) and [T-1603](../../theories/failed/far-depth.md) by @Danikanik name the floor as the next test for the same dive. Here it is asked of the drift over hours.
The whales and dates are those of T-1566, [T-1540](../../theories/failed/dive-in-turns.md), [T-1565](../../theories/failed/together-again.md) and our second test: no new sample, one new measurement on used recordings. What would tell the explanations apart: does a whale hunt deeper when the floor under it is deeper, and is the agreement gone once that is taken out?

**Data.** Irvine, Mate, Palacios and Follett (2019), [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), CC0: depth once a second and GPS, times in UTC, no sound. Files `accessory.csv.zip` and `gps.csv`, hashes in [`goc.py`](../far-drift/goc.py).

**Chart.** NOAA National Centers for Environmental Information (2022), [ETOPO 2022 15 Arc-Second Global Relief Model](https://doi.org/10.25921/fd45-gt74), not subject to copyright. Tile `ETOPO_2022_v1_15s_N30W120_surface.nc`, rows 2928 to 3335 and columns 1728 to 2279: cell centres from 27.2021 to 28.8979° N and from 112.7979 to 110.5021° W, 408 by 552 cells of 15 seconds of arc, about 460 m. Height in metres, so depth is its negative. Fetched as text, 2,112,656 bytes, SHA-256 `27dfad7627c1a9ec72cd6abd71628fee4282e00a280698710f3bf374d6dc437c`:

```sh
curl -o etopo2022-goc.txt 'https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/15s/15s_surface_elev_netcdf/ETOPO_2022_v1_15s_N30W120_surface.nc.ascii?z%5B2928:1:3335%5D%5B1728:1:2279%5D'
```

**Whales and time**, as in the [plan of the second test](../far-drift/plan.md): 4400837, 4405841, 4405843 and 4405963, tagged on 27 March 2007, from 27 March 21:50 UTC to the end of each record.

**Hunt**, copied from that plan. A dive runs from the first to the last second at 10 m or deeper. It counts if it reaches 200 m, does not begin in the first 60 samples of the record and ends before the record does. The hunt is the time from its first to its last second at 200 m or deeper, at least 10 minutes. Hunting depth is the median of the depths deeper than 80% of the greatest depth of the dive, in metres. The unit is one whale on one local date (UTC-7), by the middle of the hunt.

**The agreement to explain**, copied from that plan. A match is two hunts of two whales on one local date that overlap by at least 5 minutes. The distance between the whales is taken at the middle of the overlap, on a straight line between GPS fixes at most four hours apart. Here only matches at under 3 km between two of the four whales count. A pair counts on a date if both whales have three matched hunts. For each match multiply how far each hunt is from its own whale's mean depth of the date. Sum, and divide by the sum over pairs of the root of the product of the two weighted sums of squares ([`shared_layer.py`](../shared-layer/shared_layer.py), unchanged).

| Pairs and dates | Dates | Matches | Whales and dates | Hunts | With a floor |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 3 | 182 | 10 | 226 | 219 |

**Floor under a hunt.** The place of a whale at the middle of the hunt, on a straight line between its GPS fixes at most four hours apart. The depth of the chart there, weighted between the four nearest cell centres. A hunt without such a place has no floor and is left out, and the whale's mean of the date is taken over the hunts that have one. Half of the hunts are within 16 minutes of a fix.

**Four numbers**, on the hunts of the 10 whales and dates above.

- **Room**, to describe: the charted floor less the greatest depth of the dive. A hunt is "at the floor" if this is under 100 m.
- **Follow:** the same score as the agreement, with the floor under the whale in the place of the partner. Per whale and date, how far each hunt and each floor is from its mean of the date. Sum of the products, divided by the sum over whales and dates of the root of the product of the two sums of squares. A whale and date needs three hunts with a floor.
- **Slope:** the same sum of products divided by the sum of the squares of the floor. Metres of hunting depth per metre of floor, one slope for the group.
- **Floor out:** from each hunt's distance to its mean, take the slope times the floor's distance to its mean. The agreement is counted again on what is left, on the same matches. A pair counts if both whales still have three matched hunts.

**Chance.** Any smooth curve shared by companions would take out some of a slow shared drift. So the floor is compared with itself at another hour: each hunt gets the floor under its own whale's track at a shifted time. One shift for all whales of a date, drawn evenly between zero and the span from the first to the last middle of a hunt of the group on that date. Times past the end turn round to the start. A hunt with no place at the shifted time is left out of that draw. 9,999 draws, seed 20261222, one-sided: p is the share of draws with a follow at least as large, and with a drop in agreement at least as large.

**Rule.**

- **The sea floor** if follow has p at most .05, the floor takes out at least half of the agreement, and that drop has p at most .05.
- **Not the sea floor** if the floor takes out less than a quarter of the agreement.
- **Undecided** otherwise. **Nothing to explain** if the agreement on the hunts with a floor does not have p at most .05 by the chance of T-1401.

**Power**, on made-up depths at the real hunt times and tracks, on the real chart ([all rows](power.txt)). The common part is .6 of the variance. In a sea of the floor, depth is the floor at the true place less 100 m plus each whale's own drift. The true place is off from ours by 0.5 or 1 km, and the true floor may differ from the chart by an error that all whales share.

| Made-up sea | Rule says, memory of 1 h and 3 h |
| --- | --- |
| Company only, nothing from the floor | not the sea floor in 100% and 99% |
| The floor, place off by 0.5 km | the sea floor in 100% and 99% |
| The floor, place off by 0.5 km, chart wrong by 50 m | the sea floor in 98% |
| The floor, place off by 1 km, chart wrong by 100 m | the sea floor in 66%, undecided in 32%, not the sea floor in 2% |
| Half from the floor, half from company | undecided in 60% and 48%, not the sea floor in 25% and 27% |

So "not the sea floor" can also come from a sea where half is the floor. There the follow score is about +.6, against +.01 with company only. It will be read beside the verdict.

**Checks without a vote.** Follow with the chance of T-1401, each whale's depths turned round. A slope for each whale and date. The greatest depth in place of the hunting depth. The floor at the fix before and at the fix after the hunt. Only fixes at most an hour apart. Without the hunts at the floor. Without each whale, and each date alone. The April whales under 3 km, all pairs under 3 km, and the March group at 3 to 20 km. A second chart, if its server answers. A second program that shares no code.

**Known before the score.** The agreement of this group (+.57) and all hunting depths, from the second test. That companions are nearer in depth in the same dive ([T-1566](../../theories/current/same-depth-again.md)). From the paper: dives along the floor are rare in 2007, and 4405963 made more of them than its companions. So I expect "not the sea floor".
The power program read the chart under the tracks and printed only what is in [power.txt](power.txt). I have seen no depth of the floor under any whale and have not compared a hunting depth with the floor.

**Limits known in advance.** One group, three dates. The authors found the chart wrong by more than 200 m under 30 dives. Whales under 3 km apart are over nearly the same floor, so this can show that the floor is enough, or that it is not. It cannot show that whales attend to each other. A patch of food that is not tied to the floor stays possible. No sound.
