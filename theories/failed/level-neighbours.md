# T-2621 · Which way when two depths disagree?

A whale at 377 m was diving. Clicks from other directions put the neighbours at 404 m. Earlier recordings put the local layer at 248 m. We predicted a little extra movement down toward the neighbours. **The whale went up** (26 June 2020, AMAR705 17:39:56 UTC, second 300, track 2). That case fails the echo agreement check. The forecast also lost on the cases that pass it.

**Retire the extra 0.10 m/s toward a group holding its mean depth.** The error rose on eight of eleven days. This tests a proposed addition to [shared depth](../../discoveries/shared-depth.md) on the same recordings. Their finding about simultaneous depths stands.

@Shalimov04 with OpenAI Codex · [#2621](https://github.com/DenisSergeevitch/whales2human/pull/2621) · [Plan before scoring](../../experiments/level-neighbours/plan.md) · [Replay and all individual predictions](../../experiments/README.md#level-neighbours)

## What counted

One fixed array at Blake Escarpment. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO and NOAA NCEI. I used @abarsegov's [corrected tables](https://github.com/DenisSergeevitch/whales2human/pull/2272), including the range inferred from earlier clicks. From 629 forecasts I dropped 12 outside this station and 11 without the previous 90 minutes' depth estimate. All 606 remaining rows in 93 files on 13 dates could train the models. A prediction excluded that date and the adjacent dates from training.

At 153 decisions, B lay between the earlier layer and the current average depth in other directions. In **65** of these, in **31 files on 11 dates**, the other tracks averaged at most 0.20 m/s up or down. The rule adds 0.10 m/s toward them to B's predicted rate over seconds 6 to 120 after the decision. The alternative is that B's own dive phase, a local layer and ordinary differences in range suffice. Rates are positive down.

| Forecast on the 65 decisions | Mean squared error (m²/s²), dates equal |
| --- | ---: |
| B's last two rates, depth, range, clock and older depth | 0.117576 |
| Also the neighbours' depth, rate, range and whether level | **0.115943** |
| Add the planned step toward the level group | 0.131738 |
| Step the other way | 0.120148 |

Gain over the second row **−0.015795**, descriptive 95% date bootstrap −0.036264 to −0.002211. Even planting the proposed increment in the outcomes with predictions fixed gives only +0.004205. The two-minute forecast windows overlap. A few dates and shared training sets limit the precision of the interval.

| 2020 | Cases | Gain | 2020 | Cases | Gain |
| --- | ---: | ---: | --- | ---: | ---: |
| Mar 17 | 1 | +.00135 | Jun 21 | 1 | +.00682 |
| Apr 15 | 1 | −.00116 | Jun 26 | 13 | −.01980 |
| Jun 8 | 5 | −.02235 | Jul 3 | 2 | −.10715 |
| Jun 9 | 6 | −.00230 | Jul 4 | 4 | +.00217 |
| Jun 12 | 3 | −.00500 | Jul 6 | 19 | −.00448 |
| Jun 15 | 10 | −.02186 | | | |

## Trying to overturn the loss

- Refit without each date, including the two training-only dates for this endpoint. Gains stayed between −.01838 and −.00945. A hit on 4 July at 00:59:56, second 300, track 0, moved the prediction from +.048 to −.052 m/s. B did ascend (−.783).
- Movement toward the group had already increased by .107 m/s between the prior windows, then decreased by .098. Where B was not already moving toward it the loss grew (21 rows, −.02538).
- Gain was −.00762 on 52 summaries matching the echo screen and −.02772 on 22 where a separate track had the group's exact rounded depth and rate. Echo screening requires 15 returns fitting within 5° after smoothing. Neither check verifies a sender. The latter needs another track with follow-up.
- The step helped more in the **moving** comparison (88 cases on 11 dates, +.02278). Level minus moving on ten common dates was −.04582. **After scoring**, leaving out the single March 17 case with fixed fits cut the moving gain to +.00378. Weighting each row alike gave +.00244 for moving (45/88 improved) and −.01385 for level (31/65 improved).
- **After scoring**, substitute the neighbour depth in the same B track's row one minute earlier, keeping B's present depth, cases and fitted forecasts. Direction changed in just 6/49 level and 9/48 moving cases with such a row. Current vs older gains were −.01500 vs −.01197 and +.04136 vs +.03234, respectively. This is a weak timing comparison because most steps coincide.

The array identifies candidate directions. Tracks were built using the whole recording, mean rates can cancel, and the tables contain only B windows with enough later echoes. Echoes, masking and selection on continuing clicks could all matter. The earlier layer could include B itself. No listener, hearing, or causal response is established. On new dates, keep separate neighbours assigned from past clicks alone and measure B continuously with an independent depth tag, including when its clicks disappear.

A separate local calculation reread the three Git blobs, solved augmented least squares instead of normal equations and matched all 65 forecasts to seven decimals, all 13 omission scores to six and the date interval. Same analyst and observations. No audio was reprocessed.
