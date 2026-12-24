# A clock from the ship, without fitting the whale names

[T-2648](../../discoveries/click-imprint.md) · [Rules and selection history](pings-plan.md) · [Program](pings.py) · [Output](pings.txt) · one 3S deployment, 29–30 August 2019

**The early arrivals of artificial signals give a candidate clock that recovers all 45 edge names. Taking all signals gives 36 and reverses the estimated drift.** The correction is too uncertain to name an animal from arrival order alone.

## Three reference times

[#1338](../../theories/current/click-maker.md) asked whether an offset and drift could make the tag named by the rhythm hear the shared train first. Here we calculate the clock from an entirely different sound in [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals). We already knew the answer favoured by #1338. The early-arrival rule is exploratory.

Of 363 scheduled signals we could pair 101, 86 and 80 across three sessions using the SON marks on both tags. Subtract estimated travel time to each tag. A difference in the remaining times estimates the correction to add to B beyond 4230 s. An echo or a later part of a long signal can delay a mark. So we also took the tenth of signals with the smallest **combined** delay, keeping both observations of the same transmission together.

At 1500 m/s this keeps 11, 9 and 8 signals. Median corrections were +0.114, +0.318 and +0.853 s. The first and third predict +0.277 s for the middle, 41 ms low. The increase is 19.4 microseconds per second. On that line the arrival order agrees with the edge on **45/45** and with nearby activity on **35/45**. It agrees with the only tag marked for regular clicks on **48/48** eligible first marks, including four stretches without an edge name. These comparisons overlap. At the original offset without drift the same scores were 30/45, 34/45 and 33/48.

| Selected by combined delay at 1500 m/s | Rate correction in ppm | Middle session error, observed minus predicted | Edge agreements |
| --- | ---: | ---: | ---: |
| All, first attempt | −17.188 | −444 ms | 36/45 |
| Earliest 50% | −1.619 | +38 ms | 38/45 |
| Earliest 20% | +12.119 | −140 ms | 43/45 |
| Earliest 10% | +19.404 | +41 ms | 45/45 |
| Earliest 5% | +21.216 | +3 ms | 45/45 |

## Where this breaks

1. **The 28 individual measurements do not fit.** Even the best straight line in ±50 ppm needs 525 ms of differential error on at least one signal. Allowing 100 ms of marking error and 100 m of range error on each tag would give only 333 ms. A nonpositive drift needs 535 ms, barely more. We have no documented error bounds. We cannot verify that every SON mark is the direct arrival, that range is independent of arrival time, or that the three signal types were timed the same way.
2. **A good middle prediction can hide a wrong order.** Delete any one of the 267 pairs and reselect. All 267 runs still give 45/45 and miss the middle by at most 54 ms. Remove four consecutive selected pairs within one session and three of 19 runs lose stretches 5 and 12. All three remove signals late in the first session. All three still predict the middle within 60 ms. A shift of **28.6 ms** at the anchors can put stretch 12 on the boundary, short of our 50 ms stability requirement.
3. **Only 24 of the 45 named stretches lie between the two anchors.** Across 18 early settings varying speed, session phase and fraction, 15 give 45/45 but only 9 meet all the planned checks. Under the illustrative delay allowance, 27 names have the same clear sign throughout, 15 between anchors. Just **one disputed stretch there, 28**, survives all 18. These are sensitivity calculations conditional on the choices of signals. Timing errors could also change which signals are selected.
4. **The full score is possible with other choices.** Rotate the selected positions separately within each session. Of 8,080 first/last combinations, 254 still give 45/45. Add a middle prediction within 100 ms and 14,315 of 694,880 triples (2.06%) meet both conditions. Exactly the same rotations give 48/48 for the interval comparison. These overlapping rotations do not yield a significance test. Shifting the range series one slot either way also gives 45/45, as the ranges change slowly. Keeping the latest tenth instead gives 28/45 and a 1.54 s middle error.

This gives a way to obtain the same order without fitting whale labels. It **fails as a secure calibration**. Even perfect agreement could not exclude the [alternative producers on stretches 30 and 31](paths.md). A direct check needs instrument clock logs, identified first arrivals and travel-time errors for the individual transmissions. No animal response is measured here.

## Replay

Without access to OSF use [the two extracts and clall.txt](review.md) to rebuild all first-mark sides and ship-signal medians.

Use exactly the two [interval inputs](intervals.md#replay) and compare with [pings.txt](pings.txt). No manual inputs. Separate implementations rebuilt the pairing, checked the 18 settings and minimized the timing error by linear programming. A further calculation checked rotations and deletions with rational arithmetic on the decoded numbers.

```sh
uv run --no-project --python 3.12 --with numpy==2.2.6 python -I experiments/click-imprint/pings.py "$D/S429C/clall.txt" "$D/experiment_clean.RData"
```
