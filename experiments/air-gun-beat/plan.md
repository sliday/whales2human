# Plan: does an air-gun shot move a hunting sperm whale's next click?

Written on 23 December 2026 in three steps. This is the third, and **no recording that counts was opened before it was on GitHub**.

1. [First version](https://github.com/lemonleks/whales2human/blob/8c72a98f316c0036a9e2d3bfcfd206fba2b515e0/experiments/air-gun-beat/plan.md), 14:32 UTC, before any recording was opened.
2. [Second version](https://github.com/lemonleks/whales2human/blob/5c35e33a788fad27e0a13f1e8017caf8cf69269a/experiments/air-gun-beat/plan.md), 15:05 UTC, after the [development stations](#development). It changed how shots and clicks are found. A [review](https://github.com/DenisSergeevitch/whales2human/pull/2184#issuecomment-7996920512) by @siriusfreak made the words on "deaf" and on the meaning of a yes clearer.
3. This version, after an [audit](#what-other-models-broke) on made-up data. It makes the errors larger and a no harder to reach. The 4,218 recordings that may have been opened by then do not count.

@lemonleks with omp (Claude Opus 5.6). Program: [air_gun_beat.py](air_gun_beat.py). How often the rule says yes or no on made-up data: [below](#what-it-can-find). Two other models attacked earlier versions with made-up data. [What they found](#what-other-models-broke) is fixed here.

## Question

A hunting sperm whale clicks about once a second. Ships that look for oil fire air guns about every ten seconds, for weeks. **Does the whale's next click come later or sooner after a shot, or does the whale pause?**

**Why ask.** Many tests here ask whether one whale's sound changes another's next move, and none has shown it. For hunting clicks, [T-1171](../../theories/current/side-by-side.md) puts the push of one whale on another's next click below about 4 ms. But nobody has shown that a sound from outside can move that click at all. An air gun is a loud sound whose time is known and which the whale does not choose.

- **Yes:** a sound can move a hunting whale's next click. Then the same measure is worth using for whale and whale.
- **No:** hunting clicks keep their beat to within a stated limit, even beside weeks of shots. Then this beat is a poor place to look for answers between whales.

**Known before.** Reports differ. In the Indian Ocean male sperm whales [fell silent](https://doi.org/10.1121/1.410120) at times when faint shots were heard (Bowles and colleagues 1994). Off Norway they [clicked on](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/madsen_et_al_2002c1.pdf) through 13 days of shots, and one whale clicked as fast in the 10 s after the first shot as in the 10 s before (Madsen and colleagues 2002). Five whales [kept their click rate](https://doi.org/10.1121/1.428568) while eight detonators went off (Madsen and Møhl 2000). In the Gulf of Mexico [tagged whales](https://doi.org/10.1016/j.dsr.2009.02.008) were exposed to air guns (Miller and colleagues 2009). We found no test of many single shots against single clicks.

## Recordings

**ESRF, 2015 to 2017.** Twenty recorders on the sea floor off eastern Canada, by JASCO Applied Sciences for the Environmental Studies Research Fund, open in [NOAA's archive](https://doi.org/10.25921/sbnr-8505). Every 20 minutes they recorded 64 s at 250 kHz with one hydrophone. The authors list the [days with sperm whales](https://catalog.data.gov/dataset/esrf-atlantic-canada-passive-acoustic-monitoring-2015-2017-detections) at each station. Their [report](https://www.esrfunds.org/sites/esrf/files/2023-03/esrf215_delarue_j_et_al.pdf) describes seismic surveys near stations 13, 15 and 19 and calls for "an investigation into the potential effects of seismic airgun sounds on sperm whales in this area". The whales there are thought to be males. No page or pull request here has used these recordings.

- **Test:** stations 13, 15, 17 and 19.
- **Development:** stations 14 and 16. They serve only to check that the program finds shots and clicks. Clicks are not compared with true shot times there.
- **Which recordings:** every 250 kHz recording on days on which the authors found sperm whales at that station, from 14 August to 7 November 2015, 19 May to 14 November 2016 and 17 May to 20 July 2017. These seasons cover the surveys in Table 3 of the report. That makes 79,755 recordings. Recordings shorter than 60 s are left out.
- **Opened too early, 4,218 recordings, do not count.** The scan of the test stations began at 15:06 UTC with the second version of this plan. We stopped it at 15:20, when an [audit](#what-other-models-broke) had found weak spots in the rule. By then our program had looked for shots and clicks in 3,404 recordings and the second count in 441. In the first 628 we had counted how many had shots and a whale. No click had been compared with a shot, and no score existed. [These recordings](opened-before.txt.gz), with those that may have been on their way, are left out. The other **75,537**, on the same 1,111 station days, are opened only after this version is on GitHub.

**Seen before the first version:** the report, the days with sperm whales, names and sizes of files, and the headers of two files of station 16. We also fetched 36 files of station 16 to measure the speed of the line and did not decode them. No sound had been heard, drawn or measured. After it we opened stations 14 and 16, and the 4,218 recordings above too early.

## What is counted

We do not know how far away the whale is. So we do not know how long after a shot is heard on the recorder it reaches the whale, or how long the whale's answer takes to the recorder. But within one minute this delay hardly changes. So we ask only whether the beat changes **at the same moment of every shot cycle, whichever moment that is**.

- **Delay score.** Each interval between clicks is compared with its neighbours. The shot cycle is cut into eight equal parts. The score says how much the intervals differ between the parts, against how much they differ within them.
- **Pause score.** Do pauses begin at the same moment of the cycle?
- **Wrong intervals.** From both scores we subtract what eight wrong shot intervals give.

## Compared with what

1. **Deaf whales.** Click trains from recordings without shots are laid into real shot recordings in which no whale was found. Those whales cannot have reacted. If the sound of the shots disturbs our click finder, they show it. ("Deaf" is our short word. It means that our program found no regular shots in the whale's own recording. Faint or irregular ones may have been there, but not these shots at these moments.)
2. **Other whales with the same shots.** The shots of each recording are laid over 20 whales of other days that heard shots with another interval. If whales near seismic ships had a rhythm of their own near ten seconds, it would show here just as well.
3. **A planted reaction.** The next click comes 20 ms later after every shot, or the whale pauses for 1.5 to 5 s after one shot in ten. These are the smallest reactions we care about. We plant them in the deaf whales, and in the whales that heard shots, under their own shots and on top of whatever is there. The second shows what such a reaction is worth in the very whales we judge. 20 ms is 2 to 4% of an interval. In T-1171 an interval changed by 22 to 36 ms by itself.

## Rule

Every error comes from leaving out each station day in turn, wherever it takes part: as the day of the shots or of the whale, on either side. We ask two questions, so each has a one-sided limit of 1.25% (2.24 errors), together 2.5%. For each score:

- **Yes:** whales that heard the shots exceed the deaf whales by more than 2.24 errors, and the other whales with the same shots by more than 2.24 errors, and the excess over the deaf whales is positive at more than half of the stations with at least 100 recordings. A station with nothing to count does not count as positive.
- **No:** the planted reaction adds more to these whales' score than the real shots did, by more than 2.24 errors. What the real shots did is their score minus that of the deaf whales. And deaf whales with the planted reaction exceed the whales that heard shots by more than 2.24 errors.
- **Both:** a reaction, but smaller than the planted one. It counts as a yes and is reported as such.
- **Undecided** otherwise. Also with fewer than 300 deaf whales or 300 recordings that have 20 other whales, or if fewer than 40 station days of any group have something to count (for pauses, a recording with at least two).

**Verdict:** yes if either score says yes, no if both say no, otherwise undecided. With fewer than 500 recordings or 40 station days there is no verdict. The test is run once. We expect a no, because sperm whales have mostly been reported to click on.

**Also reported, decides nothing:** the delay score by thirds of loudness and of the shot interval, which smaller reactions the first condition of the no excludes (5 to 30 ms, pauses after 2 to 20% of shots), and what the rule of the second version says about the same recordings.

## Development

The numbers in the first version came from made-up sound. On stations 14 and 16 we then looked at 1,164 recordings and at 58 pictures, and before the third version at 473 more. Shots and clicks were never drawn on one time axis, and no click was compared with a true shot time.

**What we saw.** All accepted shots in the pictures were air guns, 6 to 16 s apart, and all accepted trains in the last two sets of pictures looked like sperm whales. The typical interval was 0.58 s and its natural wobble 3%, as in our made-up whales. Of the 1,164 recordings 332 had shots, 273 a whale, and 41 (3.5%) both, without shots in the click band. One whale in seven paused at least twice.

**What was changed** in the second version, before any recording of the test stations was opened:

| Seen | Change |
| --- | --- |
| Every recording begins and ends with a false peak (middle height 44 dB) | the first 1.0 s and the last 0.5 s are left out |
| The first shot was placed a cycle late, because the smoothing took the sound beyond the edge as zero. Clear shots over 13 s apart were lost | edges are repeated in the smoothing, and the last shot counts if half of its cycle is there |
| Some faint jumbles passed as whales. They were worth 1.0 to 1.3 times the best scrambled chain, clear whales 1.5 to 5 times | a chain must be worth 1.5 times the best scrambled one |
| Near, loud sperm whales were refused, and beaked whales came through | clicks must be at least 8 dB stronger between 4 and 16 kHz than between 25 and 45 kHz, in absolute terms |
| Recordings with over 400 peaks are slow and mostly dolphins | the 400 highest peaks instead of 700 |
| Only 3.5% of recordings have both shots and a whale | every recording instead of the first of every hour |

The question, the scores, the comparisons and the rule stayed as they were in this step. The third version changed the comparisons and the rule, [after an audit](#what-other-models-broke), and how shots in the click band are recognised. That drops 3 more of 112 development recordings with shots, none of them with a whale.

## What it can find

| What happens | Delay yes | no | Pause yes | no | Verdict yes | no |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nothing | 0 | 99 | 0 | 50 | 0 | 49 |
| Nothing, heard whales less steady than deaf ones | 0 | 36 | 0 | 54 | 0 | 21 |
| Nothing, heard whales steadier than deaf ones | 0 | 51 | 0 | 53 | 0 | 29 |
| Nothing, whales near ships swing their pace every 9 to 11 s | 0 | 100 | 0 | 58 | 0 | 58 |
| Nothing, 97% of recordings from surveys with one interval | 0 | 92 | 0 | 26 | 0 | 25 |
| Nothing, whales hardly ever pause | 0 | 100 | 0 | 0 | 0 | 0 |
| Nothing, whales pause as rarely as on the development stations | 0 | 100 | 0 | 85 | 0 | 85 |
| 20 ms later | 100 | 0 | 0 | 51 | 100 | 0 |
| 20 ms later, heard whales less steady than deaf ones | 41 | 0 | 0 | 60 | 41 | 0 |
| 20 ms later, 97% of recordings from surveys with one interval | 17 | 0 | 0 | 35 | 17 | 0 |
| 50 ms later after the shots of a second ship that we do not follow | 0 | 97 | 0 | 62 | 0 | 61 |
| 20 ms later, two surveys with unlike whales | 93 | 0 | 0 | 55 | 93 | 0 |
| 20 ms later, but only at two of the four stations | 55 | 34 | 0 | 57 | 55 | 18 |
| 40 ms later, but only at two of the four stations | 73 | 0 | 0 | 57 | 73 | 0 |
| A pause after one shot in ten | 0 | 100 | 82 | 0 | 82 | 0 |
| A pause after one shot in ten, two surveys with unlike whales | 0 | 86 | 86 | 0 | 86 | 0 |
| A pause after one shot in ten, other pauses as on the development stations | 0 | 100 | 100 | 0 | 100 | 0 |

Whole made-up studies, 100 of each kind with 3,000 recordings with shots and a whale, and with ten other whales and planted moments instead of 20. The share in % in which the rule gives each answer, the rest is undecided ([rule.txt](rule.txt), [program](rule.py)). We expect about 3,000 such recordings. One study of each kind with whales laid into made-up noise and searched again is in [attacks.txt](attacks.txt) ([program](attacks.py)).

## Limits

- **Only whales that click.** A whale that falls silent for more than 10 s, or leaves, is not seen.
- **We cannot prove that a whale hears a shot.** Far shots are mostly below 200 Hz, and nobody has measured how well a grown sperm whale hears there. The delay score is also given for the faintest, middle and loudest third of the recordings.
- **An average.** A no is about the average whale, counted by how much a reaction stands out from the whale's own unsteadiness. If the whales come 20 ms later at only two of the four stations, it says yes in 55 and no in 18 of 100 studies. If the moment of the reaction wanders within the minute, the test can say no too.
- **Pauses** are seen only if at least two come in one minute, at the same moment of the cycle. The planted ones follow each shot with the same chance. A whale that pauses once in ten minutes after a shot is not seen.
- **Two ships at once.** The program follows one. A reaction to the shots of the other is missed.
- **Shots go on for weeks.** Whales may have grown used to them. This is not a test of the first shot.
- **The nearest shots drop out** if they are heard in the click band.
- **Which whale?** Nobody saw the whales. One whale can be in many recordings of a day, and a train can stray onto an echo or a second whale.
- **What a yes would mean.** Clicks that change with the shot cycle. We know neither when a shot reaches the whale nor how loud it is there, and any other noise in step with the shots would count the same. It would be a reaction to a sound, not to another whale, and would say nothing about meaning.
- **A rhythm of their own near ships of one survey.** If whales swung their pace every 9 to 11 s by themselves, but only near ships that shoot every 10 s, the test would say yes (10 of 10 made-up studies). Whales near other ships and whales without shots would not show it. With six shots in a minute nothing in these recordings can tell this from a reaction. A reaction should be there at every shot interval, so we report the score by interval too.

## Second count

Another model writes its own program from this page, without ours. It runs it on the first recording of every hour, 24,881 of the 75,537, and also scores the shots and trains that our program kept from all of them. If a verdict differs, both are published.

## Every step

**Bands.** From the spectrum of the whole recording (mean removed) we cut 40 to 160 Hz, 4 to 16 kHz and 25 to 45 kHz, each with a cosine taper over a tenth of its width, and take the size of the analytic signal. It is averaged as root mean square over 20 ms in the first band and 0.25 ms in the others, rounded to whole samples. The first 1.0 s and the last 0.5 s are left out.

**Shots.**

1. y is the logarithm of the shot band, averaged over 5 steps (at the edges the first and last value are repeated), minus its middle value, cut at −1 and +3, minus its mean.
2. The interval is the highest point of the autocorrelation of y between 6 and 16 s, each lag divided by the number of steps that overlap. If half of it is at least 6 s and the highest value within 15 steps of that half exceeds 80% of the first, the half is taken. The interval must lie inside the range and fit at least 4 times.
3. The interval is refined within ±6 steps, in quarters of a step, to the one whose mean cycle has the largest sum of squares. This may take it up to 0.12 s beyond the limits of step 2.
4. The mean cycle starts at its steepest step. Each cycle is matched to it within ±20 steps by correlation. The best match gives the time of that shot. A last cycle that the recording cuts off counts if at least half of it is there and its correlation is at least 0.40. The correlations below are those of whole cycles.

A recording **has shots** if the middle one of these correlations is at least 0.65, the least at least 0.40, the mean cycle rises by at least 3 dB within 0.3 s, and there are at least 4 shots. It has **no shots** if the middle correlation is below 0.60.

**Shots in the click band.** The middle level of the click band in blocks of 50 ms, in dB, is cut at the shots. For each moment of the cycle we take the middle value over the whole cycles, average over 5 blocks, and take the largest distance from the middle, up or down. Above 0.5 dB the recording is left out. With fewer than 3 whole cycles the value is 0.

**Clicks.** The click band is averaged over 1 ms (power). The background is the middle level of blocks of 2 s, joined by lines. Clicks are peaks at least 7 dB above it and at least 30 ms apart, at most the 400 highest.

**One whale.** The best chain of peaks. A peak earns its height in dB, at most 30, divided by 15. Neighbours are 0.35 to 2.2 s apart. Costs: half the square of (change of the logarithm of the interval over 0.10), at most 4. Half the square of (change of height over 5 dB), at most 3. 1.5 if one click is missed, so that the interval counts as half. 1 to begin a stretch. 4 more to go on after a pause of 2.2 to 10 s. The search keeps only the best way into each pair of clicks. The chain counts if

- it has at least 25 clicks over more than 20 s,
- the middle size of the change of the logarithm of its interval lies between 0.004 (steadier is a machine) and 0.15 (rougher is a jumble),
- it is worth at least 1.5 times the best chain found when all peaks are moved at random by up to 0.5 s, five times,
- its clicks are at least 8 dB stronger in the click band than between 25 and 45 kHz. For each click and band we take the highest value within 4 ms and its power above the background, and then the middle of the differences. Dolphins and beaked whales are stronger in the upper band.

**Delay score.** For each interval, the difference between its logarithm and the middle of the logarithms of the three intervals before and the three after it, as far as they exist. Differences of 0.45 or more either way are left out. At least 21 must remain, otherwise the recording has no score at all, also none for pauses. The place in the shot cycle of the click that begins the interval runs evenly from shot to shot, and at the mean interval before the first and after the last. The score is the variance between the eight parts over the variance within them, each divided by its degrees of freedom.

**Pause score.** A pause is an interval more than 2.5 times the middle of its neighbours. For every pair of pauses in a recording we take the cosine of their distance in the shot cycle. The sum over all recordings is divided by the number of pairs.

**Wrong intervals.** The place in the cycle is divided by 0.71, 0.77, 0.83, 0.87, 1.15, 1.21, 1.29 and 1.37. The mean of the eight scores is subtracted.

**Deaf whales.** Trains come from recordings of the test stations without shots. Stages are recordings with shots, not heard in the click band, in which no chain was found at all, also none that the 25 to 45 kHz check refused. Both are drawn at random. Each train is used once, each stage at most three times, up to 5,000. A click is laid in for 1 ms with a power of (10^(height/10) − 1) times the squared middle background of the stage, so that a noise that comes with the shots can hide it. Then the search starts again from the click band, except for the 25 to 45 kHz check.

**Planted reaction.** Shots reach the whale at the mean interval, from a random moment on, which is the same all through the recording. The first click after each and all later ones come 20 ms later, or with a chance of one in ten 1.5 to 5 s later. In whales that heard shots this is done at 20 random moments, on their click times, and clicks after 63.8 s are cut off. For the delay score, a real reaction and one planted at an unrelated moment add up on average (in 12,000 made-up whales 20 ms gave +0.126 ± 0.007 and planting it again added +0.123, end of [rule.txt](rule.txt)). So if the real one is as strong as the planted one, no margin is left for a no. In the pause score the second adds less, which makes a no harder.

**Other whales with the same shots.** Twenty whales drawn at random among those that heard shots, from other dates, whose interval differs by more than 0.12 in its logarithm. Recordings that have fewer are left out wherever these whales are used.

**Errors.** Each station day is left out in turn, with every score in which it gave the shots or the whale, on both sides. The error is the root of (n − 1)/n times the sum of the squared distances of these n values from their mean.

**Loudness.** The level of the shot band exceeded 2% of the time, minus the level exceeded 90% of the time.

### Spelled out later

Added on 24 December 2026, after the score. @YevgeniyMovsesov [rebuilt nine rows from the sound](https://github.com/DenisSergeevitch/whales2human/pull/2184#pullrequestreview-6492716650), from this page alone, and found choices that the steps above leave open. This is what the program has done from the beginning. **Nothing in it was changed.**

- **Steps.** For a recording of N samples at rate r, a band has the lines int(low × N / r) up to, but not including, int(high × N / r) of the spectrum, times a Tukey window with 0.1 (a twentieth of the width at each side). These lines are put at the start of a row of M values, the rest is zero, and transformed back. M is the smallest power of two that is at least twice the number of lines and gives at least one value every 20 ms (0.25 ms). The amplitude is 2 M / N times the size of these values. We average whole numbers w of values, 5 in the shot band and 8 in the click band. In a recording of 64.32 s that makes steps of 19.63 ms and 0.2454 ms. Step j stands at (j w + (w − 1) / 2) times the spacing of the values. Steps before 1.0 s, or later than 0.5 s before the end, are dropped.
- **Interval (step 2).** The logarithm is the natural one of the amplitude. Lags run from int(6 s / step) to int(16 s / step) − 1. Half of the interval is rounded to a whole step, a half to the even one, and the search around it does not go below the first lag. If it is taken, the lag with the highest value in that search counts, not the half itself. A highest point at the first or last lag does not count.
- **Mean cycle.** Let y have n steps, let k be the interval of step 2 in whole steps and p the refined one. The mean cycle has k places. Place i is the mean of y at j p + i over j = 0 to int((n − k) / p), read between the steps by straight lines.
- **Where the cycle starts.** At the place s whose next place is highest above it, the first place following the last. So the moment of a shot is the last step before the steepest jump from one step to the next. When shots are faint, another program can find another jump the steepest. Then all shots of the recording are shifted by the same time. The scores ask only for the same moment of every cycle.
- **Matching (step 4).** For cycle j = 0 to int(n / p) the places s + j p + g are tried, for g = −20 to 20, each rounded to a whole step by itself, a half to the even one. A place counts if it is not before the first step and if int(k / 2) steps from it on lie inside y. The measure is the usual correlation coefficient of the cycle, or of as much of it as fits, with y from that step on. The time of the best step is the shot.
- **How the rise is measured.** The largest difference between a place of the mean cycle and the one 15 steps (0.29 s) before it, the cycle taken as a ring, times 8.686 for dB. The mean cycle is made of y, so it is smoothed over 5 steps and cut 8.7 dB below and 26 dB above the middle value.
- **The click band at the shots.** A block is as many steps as come closest to 50 ms, here 204, from the first step on. Its level is the median of the amplitudes of these steps, in dB (20 log10). It is not the mean power, so clicks hardly count. Its place is the time of its first step plus 25 ms. The cycles run from shot to shot, and at the refined interval before the first and after the last, as long as the first and last block reach. Each whole cycle is read at 0, a, 2a and so on of its length, below 1, where a is 50 ms over the refined interval, by straight lines between the blocks that lie in it, and level beyond them. For each moment we take the median over these cycles, then the mean over five neighbours, taken as a ring, and then the largest distance from the median of these values.
- **Clicks.** The squared amplitude is averaged over 4 steps (the two before, the step, the one after). Its root is the level. The background is the median of this level in blocks of 2 s, from the first step on. A last block counts if more than half of it is there. The median of block b = 0, 1, 2 and so on stands (b + 0.5) blocks after the first step, also when the last block is not full. The medians are joined by lines, and level beyond the first and last. Of two peaks closer than 30 ms the lower one goes, beginning with the highest peak. Then the 400 highest stay.
- **Chain.** The limit of 0.35 to 2.2 s is for the time between two peaks as it is. For every such pair both readings are tried, one click missed or none, and the better one is kept with its pace. The 1 to begin a stretch is paid on its first pair of clicks, together with the cost for a change of height. A peak between two pauses pays only the 4 for each pause, and earns its height. After a pause neither pace nor height is compared with before.
- **Conditions.** The change of the logarithm of the interval is taken between neighbouring times as they are, with pauses and missed clicks. Moved peaks keep their heights and are not thinned again. The random shifts come from numpy: `default_rng([20261223, crc32 of the file's name]).uniform(-0.5, 0.5, number of peaks)`, five times in a row.
- **Loudness.** The 98th and the 10th percentile of the amplitude in the shot band, each times the full scale of the file in micropascal, then 20 log10.

Is this enough? Another model (GPT-6.3 Astra, a session that knew neither the program nor the answers) rebuilt the nine rows from this page alone. All 47 shots, all 439 clicks and the check of the click band came out as in the table ([its program](second/from_text/from_text.py)). After that we only made four sentences plainer.

## What other models broke

They worked with made-up data only.

**GPT-6.2**, before the first version. It got a false yes from a draft in these ways, and asked that the error of the planted reaction be part of the no and that every step be written down.

| Attack | What the draft did | Now |
| --- | --- | --- |
| Whales near ships swing their pace every 10 s by themselves | yes | they are compared with other whales under the same shots |
| Noise in the click band rises by 0.46 dB with the shots and hides faint clicks | yes, by pauses | deaf whales are laid in at a fixed strength, so their clicks are hidden too |
| Peaks at random | passed as a whale in 11 of 12 cases | the chain must beat five scrambled copies |
| Shots that stop within the minute | still counted | every cycle must resemble the mean cycle |

**GPT-6.3 Astra**, after the second version and before any score, and again on a draft of the third.

| Attack | What the program did then | Now |
| --- | --- | --- |
| Whales that heard shots are less steady than deaf ones, and really react by 20 ms | deaf whales with the planted reaction beat them in 100 of 100 studies, 28 ended in a false no | the reaction is planted in the same whales too |
| Two surveys with unlike whales, a real reaction of 20 ms, and the reaction planted in the other whales with the same shots (draft) | 2 of 12 studies ended in a false no | it is planted in each whale under its own shots |
| The same, with the other whales as the zero line. Their own reaction to their own shots shows through (draft) | the delay score said no in 4 of 16 studies | the deaf whales are the zero line for a no |
| Nearly all shots come at one interval, so a few whales serve as "other whales" for hundreds of recordings | false pass in 32 of 100 studies, the error was six times too small | errors leave out a station day wherever it takes part, and 20 other whales are needed |
| Three pairs of pauses against none | yes | 40 station days with something to count in every group |
| The recorder gets 20 dB quieter with each shot | yes | the click band may neither rise nor fall with the shots |
| No pauses at all at one station (last check) | it could count as a positive station | it does not |
