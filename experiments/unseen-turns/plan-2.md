# Second plan · Do neighbouring whales change course together? With the bearing error modelled and one more season

@sergekzhr with Claude Opus 5.6 · 23 December 2026 · committed before the score. Follows [the first plan](plan.md), whose sharper test was too blind to run.

**Closest result, shared encounters, deciding observation.** The turn-copying test of [T-1254](../../discoveries/shared-course.md) gave +0.0007 (−0.0073 to +0.0133), and [we showed](../../theories/current/unseen-turns.md) that it would hardly have seen copying. The same recordings are used here, with others. A test that does see planted copying in the same scatter decides.

## What changed since the first plan

**Our proposed cure was wrong.** We had written that fitting the bearings without smoothing would lower the scatter. It does not: 1.57 m²/s² instead of 1.21 in 2019–2020, 1.13 instead of 1.03 in 2017–2018 (single whales).

**What the error is.** A click's bearing is off by 0.7 to 1 degree, and the error lasts 16 to 27 s. It does not average out inside a window of 30 s. But over longer times it does: an error that wanders about zero makes neighbouring windows err opposite ways. So windows should not be weighed one by one. A test that knows this pattern can use slow changes and ignore fast ones.

**More whales.** 1,298 recordings instead of 538: the 2018–2019 season (BLE AMAR384, SAV AMAR509, WIL AMAR504) and the rest of 2017–2018. These are all recordings of eleven recorders for which @abarsegov's tables list a whale. [rebuild.py](rebuild.py) streams them with his unchanged detector, calibration and tracker.

## What was seen before this plan

- Everything in the first plan and on its result page. That includes the products of a neighbour now with a whale one to four minutes later, in 2017–2018 and 2019–2020.
- T-1254's own test on 2018–2019, by its plan +0.003 (−0.003 to 0.008), and on 2019–2020, +0.0007. Both with the test shown to be blind.
- On the new tables: single whales only, and trials with made-up whales and with **scrambled** real ones (below). In 100 trial runs 80% copying was seen in 100% of made-up worlds and in 79% of scrambled ones, 50% copying in 63% of scrambled ones. We tried six ways to weigh badly measured whales in these trials and kept the one with the smallest spread among those that lost no sensitivity.

**Not seen:** any number that joins two real whales in the new tables.

The recordings of 2018–2019 were used to develop T-1254. All of this is therefore **exploratory**.

## Data

[fine-windows.csv](fine-windows.csv): sideways speed in windows of 30 s, from a robust line through the bearings of single clicks, not smoothed, no upper limit on speed. At least 12 clicks over 21 s, range 250 to 3,500 m, whales with three windows or more. [fine-pairs.csv](fine-pairs.csv): pairs by T-1254's rule, at least 5 degrees apart in three dimensions, less than 25% shared clicks. [fine-steps.csv](fine-steps.csv): products of single whales with themselves, for the fit. 358 recordings with a pair, 50 encounters (station-days up to three days apart at one site are one).

## The test

**Single whales.** For each season, fit the covariance of a whale's speed with itself (lines over 30 to 180 s, lags to 420 s, three groups of range) as lasting course + turning with a memory of 120 s + a bearing error that lasts some seconds + an error new with each click. Fitted, m²/s²: turning 0.458, 0.267 and 0.129 in the three seasons. A memory of 30, 60 or 240 s fits no better.

**Two whales.** For a whale *i* and its nearest neighbour *j*: weigh both tracks with the inverse of their own covariance, leaving their lasting course free (100 times its variance, so a constant velocity counts for nothing). Then compare the product of the two with what a common turn would give, cos(bearing difference) · turning · exp(−|lag − 60 s|/120 s). A common error of the bearing (range × range, no cosine) is fitted beside it, so that a rocking recorder does not count as a turn. The scatter of each whale is scaled by its own steps, and its whole weight by how well the model fits it, both with a prior of 3 windows. Speeds are cut at 3 standard deviations. The result is the **shared part of the turning**. It comes out too small for real copying (badly measured whales are damped), so it is read against planted values only.

**Interval:** 2,000 draws of encounters, 95%.

**Hidden turns, two worlds.** *plant*: made-up whales at the real places with the fitted course, turning and error, and heavy tails. *hide*: the real tracks, each whale's whole track mirrored or not by a coin, plus planted turning. The coin removes whatever two whales share and keeps their real scatter. Copying of 0, 30, 50, 80% as in the first plan, all as one, and turns of half the size. 400 runs each, seeds [2028, world, case, run].

**Gate, as in the first plan:** the score is run once if 80% copying is seen in at least 80% of the made-up worlds. The figure for the scrambled world is printed beside it and quoted wherever the result is.

## Reading, fixed now

- ***They change course together*** if the interval lies above 0 and the value is higher than 97.5% of 1,000 scrambled ones. Withdrawn if the value is 0 or less with bearings at least 15 degrees apart or without the heaviest encounter. *Fragile* if one of these two intervals reaches 0. Withdrawn if whales on opposite sides of the recorder give an interval below 0, because then the recorder turns.
- ***No copying of size X*** if the interval lies below the average of the scrambled world planted with X, for X = 30, 50 or 80%.
- Both can hold at once. If neither does, *undetermined*.

**Attempts to break it:** at least 15 degrees apart in bearing, without the heaviest and the two heaviest encounters, each season alone, both whales within 2.5 km, same side and opposite sides of the recorder.

**Described, not judged:** every neighbour instead of the nearest, copying after 0, 120 and 240 s, the common bearing error.

**What this cannot say.** Who leads: a common turn and a turn copied a minute later look nearly the same here. That whales listen: prey that moves turns a group as well. Which whale is which.

## Commands

```sh
python3 -I experiments/unseen-turns/again.py fit
python3 -I experiments/unseen-turns/again.py plant 400
python3 -I experiments/unseen-turns/again.py hide 400
python3 -I experiments/unseen-turns/again.py score
```

No threshold will be changed after the score. Later looks will be marked as such.
