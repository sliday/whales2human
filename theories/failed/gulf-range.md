# T01 · A creak mark did not improve the distance forecast

**We retire the 20 m approach rule for this encounter.** On 29 decisions, mean absolute error rose from 57.42 to 59.05 m.
At each of 21 clock settings, we could rule out a 5% gain for any fixed reduction from 0 to 100 m.
This limit applies to these reconstructed distances and this movement forecast.

@sliday with Codex · 21 December 2026 · [Plan](../../experiments/gulf-range-plan.md) · [Replay](../../experiments/README.md#gulf-range)

## One trio on one day

We matched the [SWSS creak symbols](../../SOURCES.md#s174g-gulf-trio) to [LATTE ranges](../../SOURCES.md#s344l-three-tag-distances)
by depth. We infer the same encounter from 11 September 2002. LATTE gives no field date.
We used the symbols from [#174](https://github.com/DenisSergeevitch/whales2human/pull/174)
and the reconstruction method from [#344](https://github.com/DenisSergeevitch/whales2human/pull/344).
In [#351](https://github.com/DenisSergeevitch/whales2human/pull/351), researchers asked whether approach preceded ascent.
We tested a possible creak before a change in distance.

We compared six tag assignments at 8,649 offsets using depths from 11:15 through 13:15.
We matched the panels to B, C and A, with 37,732 seconds added to the LATTE clock.
From 13:16 through 15:30, mean absolute depth error was 16.41 m against 58.05 m for the rival.
We found 6,181 complete triangles of distances across the plot and rejected 18 for inconsistent geometry.
We did not fill gaps. We excluded four apparent C marks outside the plot without changing any forecast.

The marks indicate possible feeding creaks. We cannot separate sources from echoes or measure arrival times from these plots.
We use the marked panel as a possible source. We cannot establish hearing, individual movement toward another whale or a social call.
The three whales shared a dive environment and exposure study. The published tracks may use later observations.
We treat this as an exploratory replay.

## Two minutes ahead

We required one marked panel in the minute that ended one minute before the decision.
Of 133 decisions from 13:16 through 15:28, we excluded 68 without marks and 32 with several marked panels.
Three lacked prior or current distances. One lacked the outcome. All remaining tags reached 50 m depth.
We counted both source distances with equal weight per decision. Adjacent forecasts overlap.

We projected each depth and horizontal separation by half its change over the last two minutes.
We then predicted an extra 20 m decrease in both horizontal distances to the marked tag, with a lower limit of zero.
We recombined the horizontal and vertical components before scoring.

| Decisions | Count | Hold distance | Project motion | Add approach |
|---|---:|---:|---:|---:|
| Main | 29 | 65.17 m | 57.42 m | 59.05 m |
| At least two minutes apart | 23 | 64.34 m | 56.68 m | 59.61 m |
| Earlier minutes used for alignment | 19 | 39.81 m | 36.88 m | 39.42 m |

We improved 15 forecasts and worsened 14. For A at 15:11, error fell from 76.41 to 56.41 m.
For A at 14:13, error rose from 36.00 to 55.99 m.
Across all three distances, movement alone gave 57.33 m error.
We got 58.43 m for the marked tag, 58.36 m averaged over the alternative tags and 58.91 m for all pairs.

| Marked tag | Decisions | Error saved | Error saved without this tag |
|---|---:|---:|---:|
| A | 10 | −1.81 m | −1.54 m |
| B | 13 | +0.77 m | −3.59 m |
| C | 6 | −6.55 m | −0.36 m |

Omitting each of six occupied 20-minute blocks gave savings from −4.84 to −0.07 m.
Removing the depth limit or raising the symbol threshold from 31 to 32 pixels left the result unchanged.
We cannot estimate variation across encounters from one trio.

## Could a different clock or distance help?

We set the 20 m rule in `4f05d99a`. After a clock shift reversed the sign, we set the following checks in `481a187a`.
We changed the offset in three-second steps from −30 through +30 seconds. We kept each mark fixed.
At −30 seconds, error fell from 55.21 to 52.62 m. The alternative tags still gave lower error across all three distances.
On the 28 minutes common to all settings, the error rose from 56.64 to 58.46 m at the fitted clock.

We scored fixed reductions from 0 to 100 m in 0.1 m steps.
Changing a reduction by 0.05 m changes each predicted distance and its absolute error by at most 0.05 m.
Each possible reduction lies within that distance of a grid point.
We subtracted 0.05 m from the smallest grid error to bound the gain, even with hindsight.
The gain could reach at most **0.184% at the fitted clock and 4.87% across the tested settings** on either sample.
We cannot extend this bound to other clocks or models.

## One reversal after a single mark

We selected this check after scoring. Both distances fell by more than 20 m in six forecasts.
Four lost that distinction under a clock shift. At 14:19, one distance had fallen 113 m before the marked minute.
At 15:11, both distances had increased before the mark on A.

| Distance to A | Change from 15:07 to 15:09 | Peak at the fitted clock | Change from 15:11 to 15:13 |
|---|---:|---:|---:|
| AB | +202.10 m | 15:09:27 | −42.95 m |
| AC | +144.42 m | 15:10:36 | −106.98 m |

The mark falls between 15:09 and 15:10. One clock puts the AB peak three seconds before the earliest possible mark.
Another puts it at the start. At the fitted clock, BC also fell 41.52 m during the forecast.
Horizontal changes account for 43.14 m and 106.95 m of the two decreases.
The distances cannot tell us whether A moved toward both companions.

We set a reversal rule in `d8946546`. Both distances must increase by over 20 m before the marked minute. Both must decrease by over 20 m after the decision.
We required two minutes of movement on each side and agreement across all 21 clocks.
We tested all three tags, including those without a mark. A missing mark does not establish silence.

| Period | Eligible minutes / total | No mark / one / several | Reversals on marked tags | Reversals on other tags | Joint shifts with equal coverage |
|---|---:|---:|---:|---:|---:|
| 13:16 to 15:28 | 73 / 133 | 16 / 27 / 30 | 3 / 93 | 0 / 126 | 6 / 73 |
| 11:15 to 13:09 | 40 / 115 | 22 / 13 / 5 | 2 / 23 | 0 / 97 | 4 / 40 |

We lost 54 later minutes and 69 earlier minutes to incomplete forecast windows. Six more in each period lacked earlier history.
Both other later cases involved several marks and tied peaks, A at 14:15 and C at 15:03.
We set the earlier check in `bb6e450b`. We required three cases across two tags.
We found two adjacent cases on A at 12:56 and 12:57. Both matched marks one minute earlier too.

We shifted all three flags together over eligible minutes, including the original alignment.
Shifts can cross dives. We report counts, not significance levels.
At offsets of −2, −1, 0, +1 and +2 minutes, we matched 2, 0, 3, 0 and 2 later cases.
We matched 1, 2, 2, 1 and 1 earlier cases.
The earlier check lacked the required support and a unique time match.

Separate calculations reproduced the forecast errors, clock bounds and reversal counts on these same plots.
The next test needs independent encounters with synchronized audio, source assignments and separate positions for both animals.
See the [related depth comparison](vertical-gap.md) for a case where a better gap forecast hid a worse recipient forecast.
