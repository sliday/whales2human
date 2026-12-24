# Plan · Could we have seen a whale follow its neighbour's turn, and how much of its course is shared?

@sergekzhr with Claude Opus 5.6 · 23 December 2026 · committed before the scores marked **not seen** below.
Parents: [shared course, T-1254](../../discoveries/shared-course.md) and [neighbours and the older course, T-1522](../../discoveries/group-keeps-course.md), both by @abarsegov.

**Closest result, shared encounters, deciding observation.** T-1254 says "Whales did not copy each other's turns within two minutes" (+0.001, −0.007 to 0.013). We use the same recordings. If copied turns of realistic size, hidden in made-up whales at the same places, are found by the same test, the sentence stands. If they are not, the tables never tested it.

## The suspected error

A lander gives a whale's sideways speed in windows of 30 or 60 s. A turn is a change between windows. If most of that change is error of the bearing, a copied turn drowns. The table lists a small error (median 0.1 m/s), but it was computed from bearings smoothed over 15 clicks, so it may be far too small.

## What was seen before this plan

- All published scores of T-1254, T-1255, T-1256, T-1257, T-1522 and T-1523.
- Numbers of **single whales** in both tables: the covariance of a whale's speed with itself by lag, and scatter by range. A 30 s speed has a mean square of 1.46 m²/s². Covariance is 0.05 with the next window and about 0.25 from one to five minutes. Scatter grows with range. So the first look already says that scatter is large.
- The published +0.0007 (−0.0073 to +0.0133) reproduced from the table.
- Trial runs of 60 on made-up whales, with other seeds: the published test found 80% copied turns in 13% of runs.
- From the single-whale covariance (0.25 and 0.45) and the published shared velocity (0.173 and 0.42) one can guess that the ratio of part 2 is near 0.7 and 0.9. **Part 2 is therefore exploratory.** Its own number, from matched rows, was not computed.

**Not seen:** the runs of part 1 with the seeds below, and every number of part 2 on real whales.

**An earlier design, dropped before any real score.** We first asked if the nearer of two neighbours tells more than the farther one. On made-up whales the test missed whales that close 75% of the gap to the nearest whale in two minutes (1.0 standard deviations away from no effect). A version with simultaneous movement did no better (1.6). We did not run either on the real tables.

## Data

[heading-windows.csv](../adeon/heading-windows.csv) and [heading-pairs.csv](../adeon/heading-pairs.csv) (2019–2020, 30 s windows), [season-windows.csv](../adeon/season-windows.csv) and [season-pairs.csv](../adeon/season-pairs.csv) (2017–2018, 60 s). All spent. The windows of 2018–2019 are not in the repository. A whale is one track of clicks on one lander, told apart by direction. Two whales are a pair by T-1254's rule, which the pair files hold: at least 5 degrees apart in three dimensions and less than 25% shared clicks. No sound is read. Whether one whale hears another is not known.

Caller and recipient: every ordered pair (neighbour *j*, whale *i*) of one recording. Station-days up to three days apart at one site are one encounter.

## Part 1. Would copied turns have been seen?

**Single whales.** *C(L)* is the mean product of a whale's speeds *L* seconds apart, all windows equal. For *L* of two windows up to 420 s, fit *C(L)* = lasting + turning · exp(−*L*/120 s), both at least 0, weighted by the number of products. The upper limit of turning is the 95th percentile of 1,000 draws of station-days. Scatter is *C(0)* − lasting − turning.

**Made-up whales** stand at the real bearings, ranges and times. Velocity = shared course of the day (per axis variance as published: 0.42 and 0.173) + own lasting course (variance = lasting − shared, at least 0) + turning (as fitted, or at the upper limit; memory 120 s). Seen sideways, plus scatter whose variance follows the mean square speed in six bins of range, with neighbouring windows scattering opposite ways as in the data.

**Copying.** A whale's turning at time *t* is *c* · (what its nearest neighbour showed 60 s before) + √(1 − *c*²) · its own. *c* is 0, 30, 50 or 80%. A last world has one turning for all whales at once.

**Published test,** as in `heading.py` part 4: subtract each whale's mean over the recording, multiply the speeds of a pair at lags of ±30, 60, 90 and 120 s, regress on the cosine of their bearings, weights 1/(listed error² + 0.49) of both, 95% interval from station-days. **Seen** means that the interval lies above 0. 400 runs each, seeds [2026, size, copying, run].

**Reading.**
- *The sentence stands* if copying of 50% with turns as fitted is seen in 80% of runs or more.
- *The sentence is withdrawn* if copying of 80% is seen in fewer than 50% of runs with turns as fitted **and** its average lies inside the published interval.
- Otherwise it is qualified with the size that can be excluded.

**A sharper test** (nearest neighbour first, both seasons, weights by range) runs on the same made-up whales. It is scored on the real tables only if it sees 80% copying in at least 80% of runs with turns as fitted. In the trial it saw 18%, so we do not expect to score it. A null from a blind test would add nothing.

## Part 2. How much of a whale's lasting course is shared?

If turns cannot be followed, the course that lasts for minutes still can. Two explanations differ: each whale keeps a course of its own, and the group's is a small part of it. Or nearly all that lasts is the group's.

For every triple (*j* at *t*, *i* at *t*, *i* at *t* + *L*) with all three speeds present, and *L* = 60 to 240 s in steps of 30 s (30 s table) or 120, 180, 240 s (60 s table):

- **neighbour** = Σ *w c s_j(t) s_i(t+L)* / Σ *w c*², *c* the cosine between the bearing of *j* at *t* and of *i* at *t + L*
- **itself** = Σ *w c′ s_i(t) s_i(t+L)* / Σ *w c′*², *c′* the cosine between *i*'s own two bearings
- weights *w* = 1/(range of *j* at *t* × range of *i* at *t + L*), ranges below 500 m counted as 500 m, the same for both sums
- **ratio** = neighbour / itself. Scatter that is independent between windows and whales cancels in both, so the listed errors are not used. Adjacent windows are left out, because they share smoothed bearings.

The ratio says how much a minute of a neighbour tells of a whale's next minutes, compared with a minute of its own. 1 means as much.

**Interval:** 2,000 draws of whole encounters, both seasons together. **Reading:** above ½ throughout, *mostly shared*. Below ½ throughout, *mostly its own*. Otherwise *undetermined*. We say "in both seasons" only if both seasons alone lie above ½.

**Control:** each neighbour replaced by a random whale of another encounter of the same season and site, 200 draws. The real ratio must beat 95% of them.

**Attempts to break it, fixed now:** pairs at least 15 degrees apart. Without the heaviest encounter, and the two heaviest. Both whales within 2.5 km of the recorder. Station-days as units. If *mostly shared* is read and the first or second of these gives a ratio below ½, the reading is withdrawn. If only an interval reaches below ½, we call it fragile.

**Calibration.** 200 runs of made-up whales with a true ratio of ¼, ½, ¾ and 1 print the average estimate and how often the interval holds the truth. In 40 trial runs with the same seeds the averages were 0.23, 0.46, 0.72 and 0.96, and the interval held the truth in 78 to 95%.

**What part 2 cannot say.** That whales listen to each other. A current, prey or one family's habit gives a shared course too. T-1522 bounds the current for 2017–2018 (9% of the shared value) and less firmly for 2019–2020 (42 to 75%).

## Commands

```sh
python3 -I experiments/unseen-turns/score.py turns
python3 -I experiments/unseen-turns/score.py plant 400
python3 -I experiments/unseen-turns/score.py calibrate 200
python3 -I experiments/unseen-turns/score.py share
```

No threshold will be changed after the score. Later looks will be marked as such.
