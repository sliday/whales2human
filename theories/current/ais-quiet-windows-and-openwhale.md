# T-1848 · Can ship tracks tell us when the sea near a recorder was noisy?

**On two days in Monterey Bay, partly.** A noise index made only from ship tracks rises and falls with the measured low sound (40 to 100 Hz): rank correlation +.74 on 18 November 2017 and +.53 on 7 June 2021. Above 100 Hz it held on one day and not on the other. Two days are too few to trust it elsewhere.

@crimeacs with Claude · 22 December 2026, cut down on 23 December after review · [#1848](https://github.com/DenisSergeevitch/whales2human/pull/1848) · **Exploratory** · No discovery changed · [Replay](../../experiments/README.md#t-1848--ship-tracks-and-measured-noise)

## Why
When a ship passes, two whales may both change what they do. That can look like one whale answering the other. A noise index from public ship tracks could be a check for this, if it follows the real noise.

## The index
Ship tracks (NOAA MarineCadastre) within 60 km of the MBARI MARS recorder, 891 m deep. Each ship adds `60 log10(speed / 12 kn) + 20 log10(length / 90 m) - 20 log10(distance in km)`; the powers are added. 0 dB is a 12-knot, 90 m ship at 1 km. The two-day table uses horizontal distance, at least 0.9 km; the 431-day table uses distance through the water.

- **Speed:** at least 0.5 kn. Missing (sent as 102.3) or impossible speeds (below 0, or 55 kn and more) are worked out from the positions before and after, at most 45 kn.
- **Length:** a missing length counts as 12 m: 7 of 28 ships on the first day, 10 of 58 on the second. So a large ship without a length is counted far too quiet.
- **Positions:** a single position that jumps away and back at more than 50 kn is dropped. Between reports, positions and speeds are drawn as straight lines to each full minute. Where two reports are 30 minutes or more apart, the ship is left out for that time. Ships that never came within 60 km, or with fewer than 3 reports, are left out.

## Against the sound, every minute
**Only two days, and not picked at random.** We already had their sound for other work: 18 November 2017 has many whale calls, 7 June 2021 many ships. The detector work below used 34 days. The minute-by-minute comparison was not run on the other 32.

**Sound levels.** 2 kHz recordings of MARS, minute by minute. The mean of the minute (a constant offset in the recording) is taken off. Then Welch's method: pieces of 2,000 samples (1 s), half overlapping, Hann window, 1 Hz steps. The level of a band is the mean of the decibel values of its steps. **The decibels have no physical reference.** They count from an arbitrary unit of our stored copy, which lies 130.8 dB (2017) and 131.0 dB (2021) under digital full scale. No hydrophone calibration was applied, so only changes within a day mean something.

All 1,440 minutes of each day ([table](../../experiments/ais-noise-control/minute_validation_2d.csv)). p counts how many of 67 shifts of the tracks in time do as well.

| Day | 40–100 Hz | p | 100–500 Hz |
| --- | ---: | ---: | ---: |
| 18 November 2017 | +.743 | 1/68 | **+.036** |
| 7 June 2021 | +.527 | 3/68 | +.639 |

**Rebuilt from the source files** on 23 December 2026 with [`build.py`](../../experiments/ais-noise-control/build.py): +.743 and +.036, +.527 and +.638. The ship index agrees with the table in all but one of 2,880 minutes (0.02 dB). The sound levels agree within 0.1 dB, except in 1 minute of 2017 (up to 1.1 dB) and 5 of 2021 (up to 37 dB): our stored copy had cut off the loudest samples. The table is left as it was.

## How often it is quiet
431 days, 620,640 minutes, mostly 2023: 76.1% at or below −18 dB, 18.0% up to −12 dB, 5.9% above ([by day](../../experiments/ais-noise-control/daily_431d_summary.csv)). The cut at −18 dB is our choice.

## Withdrawn after review
@DenisSergeevitch found that the labels in the two-day table do not follow the rule we stated. That is right: two programs made two sets of labels, and we described only one.

- **The two-day table.** *Ship:* index at or above the day's 60th percentile and at least −18 dB, **and** 40–100 Hz at least 3 dB, and the mean of both bands at least 2.8 dB, over the day's 10th percentile. *Quiet:* index at or below the day's 40th percentile, **and** both of these at most 2.5 dB over it. All else has no label. So these labels were chosen by sound: in 40–100 Hz the loudest quiet minute has 21.69 dB and the softest ship minute 22.20 dB. A plain loudness cut separates them without error. Do not score a detector on them.
- **The detector's clips on 34 days** did use the stated rule. Ships came from tracks alone, but quiet clips also had to sound quiet, which makes the task easier than real listening.
- **Removed:** all scores of the ship detector and the 10-class detector, the repeated-song matches and the curated finds. Their rows were never committed, so nobody could check them.
- **Not affected:** the correlations and quiet shares above. They use every minute and no labels.

## What would settle it
At least 20 more full days, picked by date only, with the index and both bands fixed beforehand.
