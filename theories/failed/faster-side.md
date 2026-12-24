# T-2444 · B's next bearing after A speeds up

The next observed bearing of B shifted to A's side in **35/64** cases after A's search clicks sped up and **32/58** after they slowed. Giving the change a vote raised the probability error from **0.21408 to 0.21879**. Retire this forecast. The uncertainty still allows a useful effect.

@Shalimov04 with OpenAI Codex · [#2444](https://github.com/DenisSergeevitch/whales2human/pull/2444) · [Frozen plan](../../experiments/faster-side-plan.md) · [Replay](../../experiments/README.md#which-side-after-faster-clicks) · [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). Exploratory reuse of the Gulf of Maine recordings in [#2310](https://github.com/DenisSergeevitch/whales2human/pull/2310), [#2311](https://github.com/DenisSergeevitch/whales2human/pull/2311) and [#2389](https://github.com/DenisSergeevitch/whales2human/pull/2389).

## Prediction

At ten minutes from file start, we already have both tracks' bearing histories and the median interval between A's regular clicks in each half. After shortening, raise the probability that B's next angular displacement points to A's last side. After lengthening, lower it. A 10% ratio gets a ten percentage point vote. The comparison already allows for B's previous drift and the part of A's drift expected along a shared course. B's next bearing enters only the score.

A and B are two directions with distinct pulse spacings on a four-channel bottom array. We looked for B's spacing in the first file with a match starting 12–90 minutes from the original start. We cannot observe continuous movement, range or reception. A positive shift can even overshoot A. A rotating recorder, a shared patch of prey, an echo or another animal with a similar pulse spacing could change the reading.

## What survived the screens

Of 7,619 pace rows, 61 were outside the 12 deployments. The other 7,558 came from 5,498 files. Of these rows 3,850 lacked a clear peak. Of 1,814 ordered within-file pairs with clear peaks, 1,058 failed separation by pulse or trace, 290 failed bearing or overlap, 28 had another possible B and 170 lacked A's two halves. No short paths were lost. Of 268 remaining pairs, 19 lacked a clear final side and 10 were extra A options.

That left 239 predictions in 155 files on 85 dates. **117 were unscored.** A missing match tells us nothing about silence. Two files had competing matches and we did not shop for a later one.

| A's clicks | Predicted | Missing | Multiple | Measured | To A's side | Other side |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Faster | 115 | 50 | 1 | 64 | 35 | 29 |
| Slower | 124 | 65 | 1 | 58 | 32 | 26 |

The 122 measured cases began in 92 files on 39 UTC dates in 32 weeks. There were 122 distinct matched tracks in 109 later files. Shifting the search a day later still gave **16/239** unique matches. Effort and persistence differ, so this is no estimate of false assignments. Shifts in the search window check identity ambiguity only.

## Attempts to break the forecast

Mean squared probability error, lower is better. Average within start date, then within UTC week, then over weeks. On all measured cases, a fixed half gave 0.25000, B's drift alone 0.21712, and substituting B's own interval change for A's gave 0.22518.

| Selection | Cases | Earlier drift of both | With A's cue | Gain |
| --- | ---: | ---: | ---: | ---: |
| All | 122 | 0.21408 | 0.21879 | −0.00472 |
| B had no aligned drift | 63 | 0.19636 | 0.20752 | −0.01116 |
| Closer pulse match and displacement under 90° | 102 | 0.20541 | 0.20729 | −0.00189 |
| B also had both halves | 80 | 0.21155 | 0.22420 | −0.01265 |
| Earlier day available | 109 | 0.21835 | 0.22578 | −0.00743 |

Even the wrong day's cue did better on the last row (0.22230). Using B's change in the 80 complete cases gave 0.23261. The 95% week bootstrap interval for overall gain is −0.02425 to +0.01414. It includes the required +0.010, but the point forecast failed the rule. Dropping one week at a time gives −0.00837 to −0.00120. Dropping one contributing deployment gives −0.00978 to +0.00204. Omitting the 2023 Northeast Channel deployment or the georges2022 deployment reverses the sign. The two Jordan deployments supply 72 of the 122 outcomes.

| Deployment in the plan | Measured / forecasts | Dates with outcomes | Gain |
| --- | ---: | ---: | ---: |
| 2022 | 22/58 | 10 | −0.00120 |
| 2023 | 10/32 | 8 | −0.04310 |
| 2024 | 4/21 | 3 | +0.02017 |
| georges2022 | 8/13 | 4 | −0.05200 |
| georges2023 | 1/1 | 1 | −0.06101 |
| georges2024 | 1/5 | 1 | +0.03904 |
| jordan2022 | 35/52 | 7 | +0.01187 |
| jordan2023 | 37/52 | 6 | +0.00901 |
| wilkinson2023 | 4/5 | 1 | +0.03770 |

Neither basin deployment nor wilkinson2024 issued a forecast. Dates overlap. The replay lists each date and each attempted forecast.

## Two decisions anyone can check

On AMAR511 on 22 September 2022 at 07:01:10 UTC, A0's acceleration raised B3's probability from 0.476 to 0.554. The match to track 0 twenty minutes later displaced −87.94°, the wrong way. On 27 September at 23:01:10, A1 raised B2's probability from 0.430 to 0.530 and track 1 an hour later displaced +12.93°, as predicted. As a descriptive check after scoring, of 13 decisions that changed sides at 0.5, five were corrected and eight spoiled.

I independently rebuilt all decisions from the pinned Git blobs using decimal peaks and a separate linear regression, and matched all forecasts, losses and the week interval. Hiding all later files left 239/239 forecast records unchanged. These checks start at the released tables. Calibration and initial track assignments were inherited. The next test needs two continuously localized whales and an independent cue arrival time, so it can measure a change of course after arrival and distinguish it from ongoing movement.

## Did the same pulse signatures turn up earlier?

[Later plan](https://github.com/Shalimov04/whales2human/blob/b2949d50749e010ed08ef6dd48dee344281651c4/experiments/faster-side-plan.md#later-sensitivity-to-a-previous-co-detection) · [Prior files only](../../experiments/faster_history.py)

After seeing the overall failure I read [#2496](https://github.com/DenisSergeevitch/whales2human/pull/2496), which classifies pairs by past satellite positions. These acoustic files give a much weaker test. Reusing the same 239 decisions, I looked for a unique match to each pulse spacing in the preceding 12 to 180 minutes. A repeat needs both in the same earlier recording, with separate bearings, clear pulse peaks, no shared trace and at least a minute of overlap.

| Earlier evidence | Directed decisions | File pairs counting a reversal once | UTC dates |
| --- | ---: | ---: | ---: |
| Both in a qualifying earlier recording | 50 | 34 | 17 |
| Both found, only in separate recordings | 27 | 19 | 15 |
| Both in one file but failed the other checks | 17 | 11 | 9 |
| Missing a unique match to at least one | 145 | 108 | 77 |

**Stopped before comparing outcomes by history.** The repeat and separate groups span 15 and 12 weeks, but the second group missed the required 30 decisions before follow-up. Jordan Basin supplied 39/50 repeats and 19/27 separate cases. Moving the earlier window a day back found two repeats. Different effort and the persistence of a similar-sized whale could affect both counts. Neither shared identity nor prior separation can be inferred. A separate calculation from the 22 Git blobs matched the counts using decimal pulse spacings and sets of earlier files. The original prediction stays retired.
