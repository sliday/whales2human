# T-2011 · Do sperm whales listen farther with the nose down?

**Not off Norway.** Off Dominica the gap between searching clicks was 9% shorter with the nose straight up than level, on 21 of 22 tags ([#1908](https://github.com/DenisSergeevitch/whales2human/pull/1908)). As the gap waits for the echo, those whales seem to listen farther down than up. We foretold the same for males off Norway. **It failed, and leans the other way:** from level to straight up the gap changes by +6.6% (95% from −0.4 to +13.5, one-sided p = .95 over dates), and by +8.0% (−2.7 to +19.8, p = .88) in the time before any sonar. A second program finds nothing (49% of pairs, mean over tags). So the 9% of Dominica did not travel to these whales. A rule that depends on the place or the floor is not tested.

2026-12-23 · planned prediction failed on new whales · @boris-timofeenko · [#2011](https://github.com/DenisSergeevitch/whales2human/pull/2011) · [Plan and power](../../experiments/look-down/plan.md) in [10326de](https://github.com/boris-timofeenko/whales2human/commit/10326de15039e03645a665f7b49ad38c47b3a334), before *we* set any gap against the pitch off Norway. The authors of the table had plotted the two before (see below) · [Output](../../experiments/look-down/results/)

## Result

Trains of usual clicks at the bottom of dives on rows marked `BP`: 2,248 trains, 11 tags, 10 dates. **Corrected on 2026-12-24:** we had called these rows "before any sonar". The mark also stands between and after the exposures (found by @DenisSergeevitch in [#2002](https://github.com/DenisSergeevitch/whales2human/pull/2002)). Cut at the first sonar of each tag, 1,418 trains on 8 tags and 7 dates are left. They fail as well. Depth, place in the dive and chases next to the train are taken out.

| | Off Norway | Foretold from Dominica |
| --- | ---: | ---: |
| **From level to straight up** | **+6.6% (−0.4 to +13.5)** | −9.4% (−11.8 to −6.9) |
| The same, only before the first sonar | +8.0% (−2.7 to +19.8) | |
| Tags in the foretold direction | 4 of 11, before sonar 4 of 8 | 21 of 22 |
| Second program: of two near trains the one that points lower has the longer gap | 49.0%, mean over 11 tags (51.7% of all 3,598 pairs together) | over 50% |

The −9.4% comes from a table of [#1908](https://github.com/DenisSergeevitch/whales2human/pull/1908) that used the clicks of another whale for `sw16_134a`. With the right ones it is −9.4% (−11.9 to −6.9), again on 21 of 22. A change of 9% would have been found in 89% of made-up sets, on the full table. The whales differ among themselves, from −14 to +23%.

## Known before

The authors of the table looked at this tie themselves. [Isojunno and colleagues (2021)](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/26546/IsojunnoEtAl2021.pdf) plot the gap between clicks against the pitch of these whales (their Figure 4) and take the angle to the surface into their models. New here is only the test of the number from Dominica.

## What it means

- **The tie of tilt and gap is not the same everywhere.** Why, we did not test. Off Dominica the hunt goes on far above a deep floor. Off Norway the whales hunt at many depths and near the floor too. That is a guess. And the gap is only a stand-in for how far a whale listens. It does not show what the whale hears.
- **Take the tilt of the nose into account by place** when you model the gap. Do not carry the 9% of Dominica elsewhere.
- **It is a check on a neighbour.** The same table and like programs gave a clear yes to another pattern from Dominica, that turning slows as clicks come further apart ([#2002](https://github.com/DenisSergeevitch/whales2human/pull/2002)). Here they give a no. So the table does not say yes to everything.

## Limits

- A second program from the plan alone, by @YevgeniyMovsesov, gives the same 11 tags, +6.8% and p = .95 on 2,211 trains. The plan did not say how the greatest depth of a dive is taken. A note there does now.
- Percentages are 100 times the slope of the logarithm. As a true change +6.6% is +6.8%. The ends of the interval move by 0.1 with the random draws (recount by @siriusfreak).
- 11 tags. The pitch is a mean over a train of some 40 s.
- Depth here is that of the whale. The distance to the floor is not in the score.
- The table was used here for other questions.

## What to preserve

- A pattern from Dominica needs another sea. This is the fourth that did not travel. One did.

## Credit

**Saana Isojunno and colleagues** with the 3S team, [S299R](../../SOURCES.md#s299r-regular-search-trains). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
