# Plan: slow clicks after the last hunting click say that the caller's dive is over

**Result, 23 December 2026: [failed](../../theories/failed/slow-click-surfacing.md).** The text below is the plan as it stood before the score. Two things changed afterwards: this line was added, and the time in the [note on the wording of the added section](#added-after-review-on-23-december-2026-before-any-test-date-was-scored) was corrected from 05:45 to 05:41 UTC.

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii). Written and pushed before any recording of the test dates was opened. The programs were written by Claude Code (Opus 5.6), which also chose the question and the rules.

## Question

A male sperm whale hunts with a steady train of clicks. When the train stops, the whale may only be pausing, or it may have finished the dive. Males also make **slow clicks**: loud, low clicks 4 to 10 seconds apart. Unlike the hunting train they are not thought to be sonar for prey. [Oliveira and colleagues (2013)](../../SOURCES.md#s378o-male-slow-clicks) found them on tagged males at the surface (52%), on the way up (37%) and at the bottom (11%), and never on the way down. They and [Videsen and colleagues (2026)](https://doi.org/10.1111/nyas.70289) read them as calls to other whales far away.

So: **a whale stops hunting. If it then makes slow clicks, does it stay away from hunting for the next ten minutes more often than a whale that has been silent just as long?** This is a claim about the caller. It says nothing about a listener.

**Nearest results.** [T-1420](../../theories/failed/caller-ascent.md) had no checked slow clicks (it used long gaps in a table of clicks), found nothing and named checked male slow clicks as the next test. [#378](../../theories/failed/slow-ascent.md) asked about the depth of another whale. [T-397](../../theories/failed/adrift-hours.md) forecast hours, not dives. No other page uses the sound of these dates around a stop. [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651) and [#1673](https://github.com/DenisSergeevitch/whales2human/pull/1673) use click times from the same hydrophone and years for other questions (hourly pace, day and night).

**Strongest rivals.** (1) Silence itself: the longer a whale has been silent, the more likely the dive is over. (2) The time since the last long silence. (3) A faint whale that is only out of hearing. (4) Another whale nearby makes the slow clicks. The comparisons below hold the first three equal. The echo test is about the fourth.

## Data

- [Pacific Ocean Sound Recordings](../../SOURCES.md#s470m-monterey-recordings) of MBARI, CC BY 4.0: one hydrophone on the sea floor off Monterey, 891 m deep, day files of 16,000 samples a second. [files.csv](files.csv) lists all files used with their size and version mark (ETag).
- **Seen: 76 dates.** [dates-dev.txt](dates-dev.txt): every second date from 1 November 2015 to 31 March 2016, and five more: 4 December 2015, 16 April 2016, 11 October 2016, 18 March 2017, 10 October 2018. Five of the 81 dates have no file. All rules and limits below were chosen here, after looking at the outcomes.
- **Test: 532 dates.** [dates-test.txt](dates-test.txt): every second date from 1 November to 31 March in the seven winters 2016-17 to 2022-23. Five have no file. Only sizes and ETags were read. No date is in both sets, and no other recorder of the same event is used here.
- **Screen.** Two minutes of every hour (minute 10 to 12) are searched for hunting trains (step 3), with [screen.py](screen.py). A piece with over 2,000 pulses is a dropout and counts as no train. A date with at least one train is fetched whole. All other dates are left out. On the seen dates this kept 24 of 71 systematic dates and every date with a case.

## Rules

Everything is counted in UTC. Programs: [detect.py](detect.py) (steps 1 and 2), [score.py](score.py) (steps 3 to 8), [echo.py](echo.py) (step 9).

**1. Pulses.** Each file is read ten minutes at a time with one second to spare on each side (none before the start of an hour's piece, which begins 5 s early and ends 5 s late). The sound is filtered forwards and backwards with a Butterworth band filter of order 4. Energy is the mean square over 6 ms. The floor is the running median over 5 s of the energy at every tenth millisecond. A pulse is a sample with the largest energy within 40 ms on either side and above a multiple of the floor. Its level is energy over floor in dB. Its width is the time, from 10 ms before to 50 ms after the peak, with energy above a quarter of the peak. Spectra use 512 samples around the peak and a Hann window.

| Table | Filter | Multiple | Also kept |
| --- | --- | --- | --- |
| Wide | 1.5–7.8 kHz | 6 | tilt: dB of the mean powers of 0.5–1.5, 1.5–2.5 and 2.5–3.5 kHz summed, over those of 3.5–5, 5–6.5 and 6.5–7.8 kHz |
| Low | 1.2–3.4 kHz | 4 | peak band: the largest gain over noise in dB of 1.5–2, 2–2.5, 2.5–3 and 3–3.5 kHz. High band: the larger gain of 5–6.5 and 6.5–7.8 kHz. Noise: the mean of the two spectra 124 to 92 ms and 92 to 60 ms before the peak |

**2. Faults.** The files contain dropouts, stretches of equal samples, which make very many false pulses. An hour with over 60,000 pulses in either table counts as not recorded. A piece of ten minutes is cut at 60,001.

**3. Hunting trains.** Chains in the wide table, searched from the earliest unused pulse *i*. Second pulse *j*: 0.35 to 1.7 s later. Third: after the same gap ±10%. Each must be within 5 dB in level and tilt of the one before. Then the chain grows: the next pulse is due after the median of its last five gaps, ±14%. If none is there, up to three missed pulses are allowed, and the limit grows by 35% of itself with each. The new pulse is the one nearest to its time, within 7 dB in level and tilt. The gap kept is the gap per missed step. The first chain of at least eight pulses is taken and its pulses are used up. A chain is a hunting train if its median level is at least 9 dB, its median gap 0.4 to 1.7 s and the spread of its gaps (standard deviation over median, each gap divided by the number of steps it spans) at most 0.12.

**4. A stop of hunting** is the latest end of all trains so far, if no train starts in the next 60 s. Record: the unbroken run of recorded hours around the stop, within one block of consecutive dates (test dates stand alone). The record must begin at least 60 minutes before the stop and last at least 60 s after it. In the hour before the stop, sampled every 5 s, at least 10% of the points must lie in a train (`hunting`) and at most 15% in two or more at once (`overlap`), so that mostly one whale is heard.

**5. A slow click** is a pulse of the low table with level at least 8.5 dB, width at most 25 ms, peak band at least 9 dB and a high band of at most 6 dB or the peak band minus 7 dB, whichever is larger. **A slow run** is four slow clicks with

- gaps of 4 to 10 s, each within 6% of their median and within 13% of the gap before,
- each level within 8 dB of the first, all four within 8 dB of each other, median level at least 10 dB,
- at most one other slow click above the first one's level minus 6 dB from 30 s to 1 s before the first click, and at most one between the clicks. Within 0.6 s after a click of the run it counts as an echo and is ignored.

The run used is the one whose fourth click comes first, among runs that start after the stop and end within 5 minutes of it and before hunting returns.

**6. A case and its outcome.** The forecast is made at the fourth slow click, or 60 s after the stop if that is later. By then hunting must not have returned. **Outcome: no hunting train starts in the next 10 minutes.** Second outcome: hunting starts again between 10 and 35 minutes after the forecast, as after a rest at the surface. A case whose record ends too early to tell is left out of that outcome.

**7. Comparisons.** Peers are other stops under step 4 that are still silent after the same time and have had no slow run by then.

- **Matched** (main): peers of other dates with a level within 3 dB and the same class of time since the last silence of 10 minutes or more ended: under 15 minutes, 15 to 60, over 60, not known (no such silence in this record yet). With fewer than ten such peers the time class is dropped. Level is the median of the train levels in the last 10 minutes.
- **Same date:** peers of the same date.
- **Model:** a logistic forecast from the silence so far (log), the time since that silence ended (up to 60 minutes, and whether over 60; 30 if not known), level, `hunting` and `overlap`. Fitted on the seen dates only, with a ridge of 1: [baseline.json](baseline.json).

**8. The test.** For each case, its outcome minus the mean outcome of its peers (or the model's chance). These are averaged within a date, then over dates. p is one-sided and is the larger of two: the signs of the date means turned at random, and outcomes drawn at random from the peers' share, with one random number for all cases of a date. 

**9. The same caller?** One hydrophone hears each click and then its echoes from the surface and the sea floor. Their delays depend on where the caller is. For cases whose first slow click comes within 90 s of the stop we compare the echoes of the last hunting clicks (the chain that ends at the stop, its last 60 s) with those of the four slow clicks. The level in dB over the floor, 0 to 25, is lined up at the click (the largest value within 10 ms) and averaged over the clicks, and its running median over 122 ms is taken away. An echo is a peak 30 to 600 ms after the click, the largest within 16 ms, at least 0.5 dB and at least six robust deviations high. The two sounds match if the strongest echo of the slow clicks is within 20 ms of one of the three strongest of the hunting clicks. Share of matches, averaged over dates, against the hunting echoes of a random case of another date (20,000 draws). Cases without an echo in either sound, or within about 200 s of midnight, are left out.

## Wording added on 23 December 2026, before any test date was scored

A second agent wrote its own program from the steps above without opening ours, and ran it on the seen dates. The tables of step 1 came out the same. The later steps left room for other readings: it found 19 cases where we have 21, with the same direction and nearly the same size (matched +0.52 against +0.54). With the wording below it finds the same 21 cases, the same chances to the third decimal and the same echoes. No rule and no program is changed here. The programs frozen with this plan do the following, and this decides where the steps are unclear.

- **Step 1.** Spectra are taken from the unfiltered sound. The floor is interpolated linearly between the tenth milliseconds.
- **Step 3, order of the search.** For an unused pulse *i*, all second pulses *j* are tried in time order, and for each all third pulses in time order. Every start is grown to its end, and the first that reaches eight pulses is taken. A pulse without such a chain is skipped. Chains that are not hunting trains use up their pulses too.
- **Step 3, limits.** 14% is a share of one median gap, not of the whole wait. With *m* missed pulses the limit is 14% × (1 + 0.35 *m*) of one gap. The new pulse is the nearest among the unused pulses within 7 dB of the last pulse of the chain. The first *m* with such a pulse is used.
- **Step 3, the test for a train.** Here a gap is the plain interval between neighbouring pulses of the chain, also where pulses are missing. The median gap *g* is the median of these. For the spread, each interval is divided by the nearest whole number to interval/*g* (at least 1). The standard deviation of the results (dividing by n) is divided by *g*. A chain in which most intervals span a missing pulse therefore fails. The literal other reading, with the gap per missed step, lets more trains in.
- **Step 4.** The sampled points are stop − 3600 s, then every 5 s, without the stop itself. A point lies in a train from its first pulse up to but not including its last.
- **Step 5.** At most one other slow click in total between the first and the fourth, with the same level limit. If two runs share the fourth click, the one with the earliest first click is used.
- **Step 7.** A silence counts for the clock only if it follows a hunting train of the same record. The time since it ended is taken at the stop. The level uses all trains that end in the last 10 minutes or later. A peer is counted among the ten if its record reaches the forecast time, for both outcomes. Peers with an unknown outcome are then left out of the mean.
- **Step 7, model.** The numbers in baseline.json belong to: a constant, the natural log of the silence so far in minutes, the clock up to 60 minutes divided by 30, clock over 60 (0 or 1), (level − 11)/3, `hunting`, `overlap`.
- **Step 8.** All sign patterns up to 16 dates, 200,000 random ones above that, and 20,000 draws of outcomes. One is added above and below the line of each share.
- **Dates.** A date without all 24 hours of tables is left out whole.
- **Step 9.** The hunting clicks are stacked in the wide band and the slow clicks in the low band, in steps of 2 ms. The hunting chain is the one with the latest end among chains from 150 s before to 1 s after the stop. "Largest within 16 ms" is on either side. A robust deviation is 1.4826 times the median absolute deviation at delays of 30 to 600 ms. Cases whose outcome is unknown are used too. Left out are stops in the first 200 s or the last 400 s of a day. For chance, one other date and one case of it are drawn for all cases of a date.
- **The reader of spectrograms.** Each run becomes a strip of 60 s with its four clicks marked, in random order. Two kinds of false strips are mixed in, taken after other stops: marks on other low pulses with similar gaps (a third as many as the runs, at least 5), and marks at random times (a sixth, at least 5). The reader knows only that some marks are false and answers for each strip: slow clicks of a sperm whale, something else, or unclear. Only "something else" is taken out for the second result.

## What counts as held

The first two rows became stricter [after review](#added-after-review-on-23-december-2026-before-any-test-date-was-scored).

| Result on the test dates | Reading |
| --- | --- |
| At least 12 cases on 8 dates. Matched: difference at least 0.25 and p ≤ .01. Same date and model: difference above 0 and p ≤ .05 each | **The forecast held** |
| That, and at least 8 cases with echoes on 5 dates with p ≤ .05 | **It held, and the caller is the whale that had been hunting.** We then propose the check *held* for CALLER |
| Forecast held, echo test not passed or too few | We say "hunting stays silent after slow clicks" and leave the bar to the maintainer |
| Enough cases, any limit of the first row missed | **Failed.** The page goes to failed theories |
| Fewer cases or dates | Undecided |

If the second outcome (back in 10 to 35 minutes) also beats the matched peers with p ≤ .05, we may say that the whale comes back to hunt after a gap the length of a rest at the surface. Otherwise we say only "no hunting". It cannot rescue a failure.

Also printed, deciding nothing: without the date with most cases, any overlap, overlap up to 5%, horizons of 5, 15 and 20 minutes, each winter, and the number of runs found when every slow click is moved by up to 8 s. A reader who does not know the outcomes will look at spectrograms of all runs and mark those that are not slow clicks. The result without them is shown beside the main one.

## Added after review on 23 December 2026, before any test date was scored

The maintainer read the plan and [asked for five points](https://github.com/DenisSergeevitch/whales2human/pull/1870). Nothing above is made easier. [score.py](score.py), [echo.py](echo.py) and [detect.py](detect.py) stay as they were. The new checks are in [checks.py](checks.py), were tried on the seen dates only ([numbers](dev-checks.txt), [echo pairs](dev-same-date.csv)), and are now **required**.

**1. The echo test against the same date.** A second whale nearby on the same date is the rival, and other dates cannot speak to it. So the strongest echo of the slow clicks is also compared with the three strongest hunting echoes of every other stop in the table of that date (step 4 with at most 15% overlap), found as in step 9. Stops in the first 200 s or last 400 s of a day and stops without an echo are left out. For each case: fits its own stop (0 or 1) minus the share of the other stops it fits. Averaged and tested as in step 8. A case without another stop on its date is left out. On the seen dates 6 of 9 cases fit their own stop against 16% of the others (mean of dates +0.66, p .061, the least that five dates allow, so the test needs six). Against the other *cases* of the date only, which is the count in the review, it is 3 of 6 against 28% on two dates, which settles nothing. We print that count too.

**2. Peers under the quiet rule.** A peer must now also be quiet in the way a run must be, at the same silence: at most one slow click from 30 s to 1 s before the time after the stop at which the case's run began, and at most one from there to the time of its fourth click. The level limit is that of the case, 6 dB under its first click. Then the peers are chosen as in step 7. On the seen dates they stay silent in 28% instead of 26% (difference +0.52, p .031, seven dates).

**3. Prior use of the test dates.**
- 164 of the 532 test dates lie in the visits of December 2018 to 2022 that [#1670](https://github.com/DenisSergeevitch/whales2human/pull/1670) reserved for later plans: [dates-shared.txt](dates-shared.txt). [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651) and [#1673](https://github.com/DenisSergeevitch/whales2human/pull/1673) have used most of them, for the hourly pace of clicks and for day against night. They work from the released click table and say nothing about slow clicks or stops. Their results are public and we have read them. We print the score on these dates and on the others.
- 17 and 19 March 2017 are next to a seen date, 18 March 2017. The score is also given without them.

**4. The count of ten peers.** Text and program agree since [3556a741d](https://github.com/DenisSergeevitch/whales2human/commit/3556a741d): a peer is counted among the ten if its record reaches the forecast time. Peers with an unknown outcome then drop out of the mean only.

**5. What had been opened, in UTC on 23 December.** The plan was pushed at 04:48. The screen of the test dates ran from 04:48 to 05:08. It fetched two minutes of every hour and wrote one number per date, the hours with a train. The first wording section was committed at 05:00, during the screen. The last change to it was committed at 05:08, when the tables of step 1 had just begun to be built. They are still being built while this is written. So test sound has been fetched and searched by the program since 04:48. Of its output we have looked at the list of dates kept (174 of the 527 with a file), how many hours with a train each had, and how many hours of tables were done. Nobody has opened a table, a stop, a slow click or an outcome of a test date, and score.py has not been run on them.

**Wording, settled after a second program was written from this section alone (committed at 05:41 UTC, before any test date was scored; this line first said 05:45, which was wrong).** It gives the same verdicts on the seen dates (quiet peers 27.7%, difference +0.52. Echo 6 of 9 against 15.8%, mean of dates +0.68, p .061). Its author asked what four phrases mean. They mean what `checks.py` does:
- "Without 17 and 19 March 2017" takes these dates out of the cases **and** out of the peers.
- The scores on the shared dates and on the others each use only their own dates, for cases and for peers.
- "Every other stop in the table" is a stop that passes both limits of step 4, hunting in at least 10% of the hour before it and overlap at most 15%, whether or not a run followed.
- "The other cases" are the other cases of the echo test, those with a run that began within 90 s and echoes in both sounds.

**What counts as held, now.** The table above changes in two rows:

| Result on the test dates | Reading |
| --- | --- |
| At least 12 cases on 8 dates. Matched: difference at least 0.25 and p ≤ .01, **with the peers of step 7 and also with the peers under the quiet rule, and both again without 17 and 19 March 2017**. Same date and model: difference above 0 and p ≤ .05 each | **The forecast held** |
| That, and at least 8 cases with echoes on 5 dates with p ≤ .05 **against other dates and also against the other stops of the same date** | **It held, and the caller is the whale that had been hunting.** We then propose the check *held* for CALLER |

## What the seen dates showed (exploratory)

| 76 dates | Cases | No hunting for 10 min | Peers |
| --- | ---: | ---: | ---: |
| Matched | 20 on 7 dates | 14 (70%) | 26% |
| Same date | | | 21% |
| Model | | | 25% |
| Without 4 December 2015 | 12 on 6 dates | 11 (92%) | 20% |

The mean difference by date is +0.54 (p .031 with seven dates). The strongest echo matched in 6 of 9 cases, by date 80% against 13% with other dates. Moving the slow clicks left 1 run instead of 21. All six misses are on 1 December (one) and 4 December 2015 (five). On 4 December several whales were near, so another whale's hunting can end the silence. On 1 December the run looks like noise. [All numbers](dev.txt), [each stop](dev.csv), [echoes](dev-echo.csv).

At this rate the test dates should give about 90 cases on 35 to 40 dates.

**Tried and dropped on the seen dates:** looser and tighter limits for the trains and slow clicks (the difference stayed between 0.2 and 0.5 in all), a first version whose forecast could come before the 60 s of silence were over (it leaked, corrected), and runs without the quiet 30 s before (more ship noise).

## What it cannot show

A silent hydrophone is not a silent whale: a whale may hunt out of hearing. Peers have the same problem, and slow clicks show at least that the caller can still be heard. A train is recognised only at its eighth click, so "60 s of silence" can be known up to about ten seconds later, for cases and peers alike. We cannot name whales, and one whale may return on several dates. That slow clicks are made around the surface was known from tags. New here would be a forecast of what the caller does next. It would not show what the call means or that anyone answers.

## Replay

```sh
python3 -I screen.py dates-test.txt screen.csv 24
awk -F, '$2 + 0 > 0 {print $1}' screen.csv > active.txt      # "no file" and 0 drop out
python3 -I detect.py active.txt tables 14                # about 4 GB per date, nothing kept but the tables
python3 -I score.py tables test
python3 -I echo.py tables test.csv test-echo.csv
python3 -I checks.py tables test.csv test-echo.csv test-same-date.csv
```

Needs Python 3 with NumPy and SciPy, and curl. No sound is redistributed.
