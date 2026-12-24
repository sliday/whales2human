# Plan: do hunting sperm whales pause after air-gun shots, or click a few ms later or sooner?

@lemonleks with omp (Claude Opus 5.6). Written on 24 December 2026, **before any recording that counts was opened**. Program: [air_gun_pause.py](air_gun_pause.py). Another model has [attacked an earlier version](#what-another-model-broke) with made-up data.

## Question

A hunting sperm whale clicks about twice a second. Ships that look for oil fire air guns about every ten seconds, for weeks. **Do the whale's clicks keep step with the shots: does it click a few ms later or sooner after a shot, or fall silent for a moment?**

[T-2184](../../theories/current/air-gun-beat.md) asked this in recordings of one minute, with about six shots each. It ruled out a delay of 20 ms after every shot. For pauses it could not decide. The same recorders also made recordings of eleven minutes, with about 55 shots each. Nobody here has opened those of the test stations.

- **Yes:** the clicks keep step with the shots. Before we call it a reaction, it has to pass [one more check](#if-the-answer-is-yes). Then the same measure is worth using between two whales.
- **No:** hunting clicks keep their beat within a limit at least twice as tight as before.

**We expect a no**, because T-2184 found no reaction to the same ships.

**Not independent of T-2184.** Stations, days and probably whales are the same. The minutes are others: a long recording ends just before the next one-minute recording begins.

## What is different from T-2184

| | T-2184 | here |
| --- | --- | --- |
| Shots in one recording | about 6 | about 55, at least 20 |
| Zero line | other whales under the same shots, and shot intervals 13 to 37% off | the same whale at intervals 2 to 5 shots off over the stretch, mostly 4 to 10% |
| Smallest delay of interest | 20 ms | 8 ms, about 1.5% of an interval |
| Parts of the shot cycle in the delay score | 8 | 24, each about as long as an interval |
| Smallest pause of interest | after 1 shot in 10 | after 1 shot in 20 |
| Check for shots in the click band | also dropped 60% of whales where no shots are heard | drops 0 to 2.4% of them, more if the whale is loud |
| Errors from leaving out | station days | calendar weeks, at all stations at once |

What is worse: the long recordings hold only sound up to 4 kHz. We use the click between 2 and 3.8 kHz. Fewer clicks stand out, and a planted pause is found again in only about a third of cases. The planted reactions go through the same search, so the rule knows this.

## Recordings

The 2015 to 2017 recordings of JASCO Applied Sciences for the Environmental Studies Research Fund off eastern Canada, open in [NOAA's archive](https://doi.org/10.25921/sbnr-8505), as in T-2184. Here we take the ones of 11 min 18 s at 8,000 Hz, one every 20 minutes.

- **Test:** stations 13, 15, 17 and 19. All 79,871 long recordings of the 1,111 station days on which the authors found sperm whales, in the same seasons as T-2184. We have listed their names and opened none.
- **Development:** stations 14 and 16, 24,192 long recordings. The clicks of a whale are **never compared with the shots of its own recording**, only with shots of other days.
- **Not used:** stations 4, 5, 6 and 8. The authors [report](https://www.esrfunds.org/sites/esrf/files/2023-03/esrf215_delarue_j_et_al.pdf) few seismic sounds at 5 and 6 and little use of 4.

## What is counted

We do not know how far the whale is, so we do not know when a shot reaches it. In eleven minutes this moment can move by about a second. So we ask only whether something happens **at the same moment of the shot cycle again and again, whichever moment that is**.

- **Delay score.** Each interval between clicks is compared with its neighbours. The shot cycle is cut into 24 parts of about half a second. The score says how much the intervals differ between the parts, against how much they differ within them. Later and sooner count the same.
- **Pause score.** Do pauses begin at the same moment of the cycle? Every recording has the same weight, however many pauses it has.
- **Neighbouring intervals.** From both scores we subtract what we get with 2, 3, 4 and 5 shots more or fewer over the same stretch. A whale's own rhythm looks nearly the same there. A reaction does not.

## Compared with what

1. **Nothing.** Without a reaction both scores are zero on average.
2. **Deaf whales.** Click trains from recordings without shots are laid into real recordings with shots in which no whale was found. Those whales cannot have reacted to these shots. If the sound of the shots disturbs our click finder, they show it.
3. **A planted reaction** in the whales that heard shots, on top of whatever is there. It is the smallest we care about: after every shot the next click and all later ones come 8 ms later, or the whale falls silent for 1.5 to 5 s after one shot in 20. It comes at a random moment of the cycle that moves by up to 1.2 s. The whale's echoes move and fall silent with it, other whales do not. Then everything is searched again. What it adds is the difference of the scores within the same recording, with the weight the recording had before. Where the whale is not found again, the reaction adds zero.

## Rule

For each score. Every error comes from leaving out each calendar week in turn, at all stations at once, wherever it takes part. Two questions, so each has a one-sided limit of 1.25% (2.24 errors), together 2.5%.

- **Yes:** whales that heard shots exceed zero and the deaf whales, both by more than 2.24 errors, and they exceed the mean of all deaf whales at more than half of the stations with at least 100 recordings.
- **No:** the planted reaction adds more than the real shots did, by more than 2.24 errors. What the real shots did is the score of the whales that heard them, once over zero and once over the deaf whales. Both must hold. The planted reaction must also add something by more than 2.24 errors, and the whales that heard shots must not be below zero by more than 2.24 errors. That would mean a rhythm of their own near the pace of the shots, and it could hide a reaction.
- **Both:** in step with the shots, but less than the planted reaction. It counts as a yes and is reported as such.
- **Undecided** otherwise.

**Verdict:** yes if either score says yes, no if both say no, otherwise undecided. No verdict with fewer than 500 recordings, or if fewer than 20 calendar weeks have something to count among the whales that heard shots, the deaf ones or the planted reactions. The scores are made once, after the scan is complete.

**Also reported, decides nothing:** the same comparison for the louder half of the shots and for the recordings in which the shots are heard in the click band.

### Which recordings count

*Added on 24 December, 12:30 UTC, after [a review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2565#pullrequestreview-6496172105). The first three points have been in the program since the plan was public. This page said the first one only in passing.*

*What was known at 12:30 (corrected after [a review by the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2565#pullrequestreview-6497379297)): our program printed its verdict at 12:40:56. The second program's answers already stood in public logs, on our shots and clicks since 12:11:30 and on its own scan since 12:18:43. At 12:14 we saw that the first of these runs had finished. We had read none of the three answers and opened them at 12:42. Whether anyone else read the logs we cannot say.*

- **Only recordings in which the shots are not heard in the click band count**, that is up to 0.1 dB ([how it is measured](#every-step)). This holds for whales that heard shots and for the recordings into which deaf whales are laid.
- **The louder half** is taken from these recordings. Its limit is the median of the whales that heard shots.
- **This can hide a reaction.** The check fires more often with loud whales, so a loud whale that clicks in step with the shots could drop out. The planted reactions do not test this: they move peaks and leave the sound as it is.
- **New, decides nothing:** after the score we report how often peaks outside the whale's chain come in each tenth of a second up to 1.5 s after a shot, against 3 to 6 s after it. Every tenth that is off by more than 5% is named. The check above looks at loudness, and a shift of clicks by a few ms would pass it.

### If the answer is yes

*Made exact on 24 December, 08:14 UTC, after [a review by the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2565#pullrequestreview-6493014587). Corrected at 09:49 UTC, after [his second one](https://github.com/DenisSergeevitch/whales2human/pull/2565#pullrequestreview-6493628480): step 1 is new. By then the scan was done and the scores were being computed. None was finished, and nobody had seen one. Corrected again at 11:53 UTC, after [his third](https://github.com/DenisSergeevitch/whales2human/pull/2565#pullrequestreview-6495599324): steps 1 and 2 now allow for the real error of the listed shot times. By then 16 of the 20 score jobs were done. There was no verdict, and we had not looked at a score. The table of the trial below followed at 12:16, when [one answer stood in a public log](#which-recordings-count) that we had not read. Question, rule and program of the test are as they were.*

A yes could also mean that the shots hide or add clicks at one moment of the cycle in a way that the deaf whales do not show, because those are laid into other recordings. So a yes has to pass one more comparison, in the very recordings it comes from ([check_yes.py](check_yes.py)).

1. **What the shots add.** No whale clicks at the same lag after shot upon shot. Peaks that do were made by the shots, and we take them out. We look at the peaks of all pieces, also those without a whale. The lag is counted from the last shot or from the one before it, and it may change evenly, by up to 2.5 ms per second. The listed times of the shots are off by up to about 20 ms, so the peaks may lie within 45 ms of each other. There must be more of them than chance would give, by a fifth of the number of shots and by five times the root of the chance number. This is repeated up to 20 times. Then the whale is searched again in the pieces that had one.
2. **What the shots hide.** Every recording that counts, up to 10,000 drawn at random, also gets one whale that heard no shots, with all its clicks, usually several hundred. No whale comes twice before all were used. First the clicks of the recording's own whale and their echoes are taken out: from 5 ms before to 30 ms after each the background stands in its place. The new clicks are as loud as the old ones, by the median. Everything else in the recording stays, also what the shots made. Then peaks are searched again, and the deaf whale goes through step 1 too.
3. **Measure.** The delay score and the pause score, as in the test.
4. **Limit.** The whales that heard shots must exceed the deaf whales in the same recordings by more than 2.24 errors, in the score that said yes. Otherwise that yes does not count. If no yes is left, the verdict is undecided.

**The first version** ([commit 7f406ea92](https://github.com/lemonleks/whales2human/blob/7f406ea9217c95288c604b4f8e68d742a8677b97/experiments/air-gun-pause/check_yes.py)) had no step 1. It took out what the shots had added together with the whale's clicks, so the deaf whale could not show it. If the answer is yes, we run this version as well and report what it says. A yes counts only if it passes both. We report the verdict of the rule as frozen in commit 26975304c beside what the check leaves of it. Then another model writes the check once more from this text, before we call it a yes.

In a [trial](check_yes_trial.txt) ([program](check_yes_trial.py)) we changed the sound of some 90 recordings of stations 14 and 16, with the shots of other days. What the shots do comes at the listed times with an error as large as the real one ([measured](timing.txt)):

| What we did | The test said | The check |
|---|---|---|
| Noise hid clicks after one shot in six. No whale reacted. | pause: yes, 4.2 errors | does not count, 0.7 errors |
| Every shot added eight pulses that were taken for clicks. No whale reacted. | delay: yes, 6.4 errors; pause: yes, 5.7 errors | neither counts, -0.1 and -1.3 errors. The first version let both stand, by 6.3 and 5.8 errors. |
| The whales' clicks came 20 ms later after every shot. | delay: yes, 3.3 errors | stays, 2.66 errors |
| The whales fell silent after one shot in six. | pause: yes, 2.6 errors | stays, 2.28 errors |
| Nothing | no yes | nothing to check |

So the check catches false answers of both kinds and keeps true ones. It compares two groups of whales, so its error is larger than that of the test, and a true yes close to the limit can be lost.

- **Pulses after few of the shots** can stay in: after less than a fifth of them, or less than about a third in the recordings with the most peaks. This way to a false yes stays open.
- With 90 recordings only strong reactions show. A true delay of 8 ms was not tried.

## Development

All 24,190 long recordings of stations 14 and 16 of at least 600 s ([table of shots and clicks](https://github.com/lemonleks/whales2human/tree/data/air-gun-pause/development), [numbers](development.txt), [program](development.py)). 5,687 have shots, 15,178 have none, 3,325 are unclear. A whale is found in 11,128. 2,993 have both, and in 490 of these the shots are heard in the click band. In 1,778 of the other 2,503, on 164 station days, there is enough of both to count. We looked at pictures of shots and of whales, never of one recording together.

| Seen on stations 14 and 16 | Choice |
| --- | --- |
| Of planted pauses the search of T-2184 found 11% again. It crossed them on noise peaks and on the whale's own echoes, which would fall silent too | a peak is worth its height above 5 dB, and the echoes fall silent with the whale: 31% |
| A delay of 5 ms stood out by 2.0 errors with the 8 parts of T-2184, and by 6.1 with 24 parts and limited outliers | 24 parts, y limited to twice its typical size |
| A few recordings with many pauses held most of the pairs of pauses | every recording counts the same |
| In quick studies of the size of the test the rule excludes 8 ms by 4.6 errors on average if nothing happens, 6 ms by 2.7. A pause after 1 shot in 20 by 4.1, after 1 in 25 by 2.7 | the smallest reactions of interest are 8 ms and 1 shot in 20 |
| At made-up shot times the new check of the click band fires in 0 to 2.4% of recordings, more often with loud whales. The check of T-2184 fired in 60% | limit 0.1 dB |
| A second whale clicks in 23% of the pieces, 3 dB lower in the middle. Two equally loud whales that both react add 0.75 (delay) and 0.63 (pauses) times what we plant | one whale at a time, see the limits |
| After a new search a delay of 8 ms still adds as much as 7.8 ms | the quick studies below are careful and keep only 0.8 of it |

## What it can find

**45 quick studies of each kind**, about the size of the test. Real whales of stations 14 and 16 get the shots of other days, so none of them can have reacted. We move or remove clicks as if they had. The share in % in which the rule says yes or no, the rest is undecided ([rule.txt](rule.txt), [program](rule.py)):

| What the whales do | Delay yes | no | Pause yes | no | Verdict yes | no |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nothing | 0 | 100 | 0 | 98 | 0 | 98 |
| 4 ms later after every shot | 20 | 78 | 2 | 98 | 22 | 76 |
| 8 ms later | 100 | 0 | 2 | 98 | 100 | 0 |
| 8 ms sooner | 100 | 0 | 0 | 100 | 100 | 0 |
| 16 ms later | 100 | 0 | 0 | 98 | 100 | 0 |
| 8 ms later, two whales take turns | 76 | 22 | 0 | 100 | 76 | 22 |
| A pause after 1 shot in 40 | 0 | 96 | 9 | 87 | 9 | 82 |
| A pause after 1 shot in 20 | 0 | 91 | 100 | 0 | 100 | 0 |
| A pause after 1 shot in 10 | 0 | 98 | 100 | 0 | 100 | 0 |
| A pause after 1 shot in 20, two whales take turns | 0 | 98 | 31 | 29 | 31 | 29 |
| One whale in ten pauses after 1 shot in 6 | 0 | 91 | 87 | 0 | 87 | 0 |
| A rhythm of their own every 8 to 14 s | 0 | 100 | 0 | 87 | 0 | 87 |
| A rhythm of their own at the pace of the shots | 0 | 100 | 20 | 33 | 20 | 33 |

- No yes in 45 studies without a reaction still allows false ones in up to about 8% of cases. Each study uses every whale five times, with shots drawn anew, so its errors may be too small. @siriusfreak [repeated them](https://github.com/DenisSergeevitch/whales2human/pull/2565#pullrequestreview-6496172105) with a program of their own and 150 studies of each kind: no yes without a reaction (at most about 2.5%), yes in 100% with 8 ms and in 99.3% with a pause after 1 shot in 20.
- In the last two rows the whales follow a clock of their own, which wanders by a tenth of its pace at every beat. At exactly the pace of the shots it can fool the pause score. This stays a limit.
- If two whales take turns every minute, a reaction of both can be missed.

**One rehearsal with the complete search**, on 1,896 scores of whales that heard shots and 2,904 of deaf ones. Each whale is in it up to twice, with other shots, and each recording for a deaf whale up to three times. That is a fraction of the test. With 8 ms the delay score says yes, with a pause after one shot in 20 the pause score says yes. With nothing planted the pause score says no and the delay score is still undecided (1.7 errors, 2.24 needed). The test should have several times as many whales.

## What another model broke

GPT-6.3 Astra attacked two earlier versions ([first](https://github.com/lemonleks/whales2human/tree/e73aeca/air-gun-pause), [second](https://github.com/lemonleks/whales2human/tree/a30ed52/air-gun-pause)) with made-up reactions, rhythms and disturbances and invented shots. Its worlds are worse than anything we expect.

| What it showed | What we changed |
| --- | --- |
| Clicks lost in step with the shots look like pauses: 48 of 48 yes. Lost only in the deaf whales they hide a real reaction: 24 of 48 no | a no must also hold over zero, and a yes has to pass the check above |
| If neighbouring days are alike, errors from days are too small: 10% false yes. If all stations hear the same ship, so are errors from weeks at one station | calendar weeks, at all stations at once |
| Recordings that drop out after planting can fake a no | differences within the same recording, a lost one counts as zero |
| Pauses were drawn anew in every piece, and echoes stayed where they were | one draw for a recording, and echoes move with their click |
| Four whales that take turns: 10% false no. A moment that moves by 4 s: 33% false no | [modelled](development.txt) for ships 5 to 150 km away and whales within 6 km of the recorder: it moves by more than 1.2 s in 6 to 9% of cases. We plant up to 1.2 s, so these are not covered. See [development](#development) for the second whale |
| One pause in a whole recording: 15% false no | not seen by this test, see the limits |
| A clock of the whale's own at exactly the pace of the shots: 17% false yes | not told apart by this test, see the limits |
| A rhythm of the whales' own near the pace of the shots can hide a reaction: 25 of 48 no | no answer no if the score is clearly below zero |
| Missing or double lines, a cut-off line and a beat without wobble went unnoticed | checked |

## Limits

- **Only whales that click.** A whale that falls silent for more than 10 s, or leaves, is not seen.
- **Only what comes again.** A reaction that comes once in eleven minutes is not seen. The planted pauses follow each shot with the same chance.
- **Same moment of the cycle.** A reaction that comes now after 1 s, now after 6 s, is not seen.
- **An average.** A few whales that react strongly count as much as many that react a little. A reaction at one station only can be missed.
- **One whale at a time.** If the search goes from one whale to another every minute, a reaction of both is weaker than the planted one.
- **A clock of the whale's own** that runs at the pace of the shots to within about 1% for minutes could look like a reaction.
- **We cannot prove that a whale hears a shot.** Far shots are mostly below 200 Hz, and nobody has measured how well a grown sperm whale hears there.
- **Shots go on for weeks.** Whales may have grown used to them. This is not a test of the first shot.
- **Two ships at once.** The program follows one.
- **Which whale?** Nobody saw the whales. One whale can be in many recordings, and a chain can stray onto a second whale.
- **Within one recording nothing tells a reaction from a sound of the shots that changes in step with them.** The neighbouring intervals keep both, and the deaf whales lie in other recordings. An answer rests on the check of the click band and on the deaf whales.
- **Development is not fully independent.** Stations 14 and 16 share days and ships with the test stations, and perhaps whales.
- **What a yes would mean.** It would be a reaction to a sound, not to another whale, and would say nothing about meaning.

*The points on one recording and on development, and the tail of the moving moment, were added on 24 December, 12:31 UTC, after [a review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2565#pullrequestreview-6496172105). [What was known then](#which-recordings-count).*

## Second count

Another model wrote its own program from this page alone, before the numbers of [what it can find](#what-it-can-find) were in it. It runs on all recordings. It also computes the scores and the rule from the shots and clicks that our program kept. If a verdict differs, both are published. On 200 recordings of stations 14 and 16 all 47 in which ours found shots had them in theirs too, and three more that ours calls unclear. Of our clicks 94% were in theirs. On 500 whales with the shots of other days both give the same scores to five decimals ([sample](second/sample.txt)). [Its author's notes](second/notes.md) name every place where the plan could be read in two ways.

## From the sound

After the score we publish address and SHA-256 of a sample of recordings, with a program that makes their rows again from the sound. The rule for the sample is fixed now: at each station the two recordings of whales that heard shots whose names have the smallest SHA-256, and the three deaf pairs whose shot recordings have the smallest.

## Every step

**Bands.** The mean is removed and the recording is filled up with zeros to a length that is fast to transform. From its spectrum we cut 40 to 160 Hz and 2,000 to 3,800 Hz, each with a Tukey window (0.1), and take the size of the analytic signal. It is averaged as root mean square over about 20 ms (here 20.9) in the first band and about 0.25 ms (here 0.33) in the second. The first 1.0 s and the last 0.5 s are left out. Recordings shorter than 600 s and files that cannot be read are left out.

**Shots.** We take the natural logarithm of the first band and smooth it over five steps. We subtract the middle level of blocks of 30 s, joined by lines, and limit the rest to -1 to 3.

1. The interval is the highest point of the autocorrelation from 6 to 16 s, each lag divided by its number of pairs. If the best point within 15 steps of half of it, but not under 6 s, reaches more than 0.8 of its height, we take that.
2. We begin where three cycles in a row are most alike: the sum of the correlations of the first with the second and the second with the third, at places a quarter of a cycle apart. Their mean is the first model cycle.
3. From there we go forwards, then backwards. The next cycle is the place within 25 steps of the expected one that is most like the model. It counts if the correlation is at least 0.40. Then the model becomes nine tenths of itself and a tenth of the new cycle, and the interval moves by a fifth of the difference, unless the cycle before was missed. After three misses in a row we stop.
4. Each cycle is placed once more, within 10 steps, against the mean of all. The moment of a shot is the steepest rise of the mean cycle.

A recording **has shots** if at least 20 cycles are found, nine of ten from the first to the last, if the middle correlation with the mean cycle is at least 0.65, and if the mean cycle rises by 3 dB within 15 steps. It has **none** if fewer than 8 are found. The rest is unclear and not used.

**Loudness.** The 98th percentile of the first band over its 10th, in dB. The louder half are the recordings at or above the median of the whales that heard shots, and the deaf ones laid into shots as loud.

**Shots in the click band.** We take the median of the second band in blocks of 50 ms, in dB, minus the median of every 600 blocks (30 s), joined by lines, limited to 3 dB up or down, between the first and the last shot. We average it in twenty parts of the shot cycle and take the largest distance of a part from the median part. From this we subtract the mean of the same with the eight neighbouring intervals. Above 0.1 dB the shots are heard in the click band.

**Clicks.** As in T-2184, in as many full pieces of 61.4 s as fit, eleven here. The level is smoothed over 1 ms and given in dB over the median of blocks of 2 s, joined by lines. Peaks are at least 7 dB high and 30 ms apart, at most the 400 highest of a piece. Times are kept to 0.1 ms, heights to 0.1 dB.

**The whale.** In each piece the best chain of peaks, as in T-2184, with one change: a peak of h dB counts as 1.5 x (h - 5) dB. So a chain does not cross a pause on weak peaks.

- Each peak earns its height divided by 15, at most 2.
- The next click comes after 0.35 to 2.2 s. The first two clicks of a stretch cost 1. After that, if the logarithm of the interval changes by d, that costs (d / 0.1)² / 2, at most 4. One missed click halves the interval and costs 1.5 more. If the height changes by h dB, that costs (h / 5)² / 2, at most 3.
- After a pause of 2.2 to 10 s the chain can go on with a new stretch. That costs 4.
- For each pair of clicks only the best way into it is kept.
- A chain counts if it has at least 25 clicks over more than 20 s, if the median change of the logarithm of the interval from one to the next is between 0.004 and 0.15, and if it is worth more than 1.5 times the best chain after all peaks were moved by up to 0.5 s, five times.

**Scores.** The usual interval is the median, in logarithms, of the three before and the three after, or as many as there are in the piece. The logarithm of an interval minus the usual one is y. Intervals with y of 0.45 or more up or down are left out of the delay score. An interval more than 2.5 times the usual one is a pause. Interval and pause stand at the click that begins them. A chain with fewer than eight clicks gives nothing.

- The place of a click is counted in shots, by straight lines between the shots, only from the first to the last. A recording counts if at least 100 intervals are left, if they span at least 20 shots, and if the median size of y is not zero.
- **Delay score:** y is limited to twice its typical size (1.4826 times the median of its absolute values). Then the variance between the 24 parts of the cycle over the variance within them, with the usual degrees of freedom for the parts that are not empty. Its weight is the number of intervals. A recording without any spread within the parts is left out.
- **Pause score:** for n pauses, the sum of the cosine of the distance over all pairs, divided by n. With fewer than two pauses it is zero. Every recording has the weight 1.
- **Neighbouring intervals:** the place is multiplied by 1 + k / stretch, for k = -5, -4, -3, -2, 2, 3, 4, 5. The stretch is the number of shots spanned by the intervals. The score is the value at the true interval minus the mean of these eight.

**Planted reaction.** The shots reach the whale at a random moment of the cycle, which moves evenly by up to 1.2 s, up or down, over the recording. Two shots before the first and one after the last are added. In whales that heard shots each reaction is planted twice, at two such moments.

- An echo is a peak that follows a click by 4 ms to 2 s with a lag that changes evenly, by up to 2.5 ms a second. We look for up to four such lags, each 12 ms wide, among the last four clicks before each peak. A lag counts if the number of peaks it holds exceeds chance by at least a fifth of the number of clicks. Chance is the number of clicks times 12 ms times the number of peaks a second that are left.
- Peaks of the whale and its echoes are moved or removed. Of two peaks that are then closer than 30 ms the lower one goes. Then the chain is searched again.

**Deaf whales.** Recordings with fewer than 8 shots in which a whale is found from its first to its last click over more than four minutes, and recordings with shots in which none is found, are paired at random. Each is used once, up to 10,000 pairs. Each click is added to the power of the click band for 1 ms, as much as gives its own height over the median background of the piece. Then peaks and chain are searched again. The planted reactions are laid in the same way, once each.

**Errors.** A mean is the sum of value times weight over the sum of the weights. For a sum of means of several groups, each calendar week is left out in turn, in all groups, at all stations, and as the week of the shots or of the whale. The error is the root of (n - 1) / n times the sum of squares around their mean, for n weeks. Weeks begin on Sunday.

### Spelled out later

Added on 24 December 2026, 10:18 UTC, while the scores were being computed and before any was finished, so that every row can be rebuilt from this page alone. This is what the program does. **Nothing in it was changed.** L, k, p and so on are whole or broken numbers of steps as named, "rounded" means to the nearest whole number, a half to the even one, and a correlation is the usual coefficient (means removed).

- **Steps.** A recording has N samples at rate r. Samples, spectrum and amplitudes are 32-bit numbers, the transforms scipy's rfft and ifft. It is filled up to N', the next length whose only prime factors are 2, 3 and 5 (5,467,500 for 5,429,970). A band has the lines int(low x N' / r) up to, but not including, int(high x N' / r) of the spectrum, times a Tukey window with 0.1. They are put at the start of a row of M values, the rest is zero, and transformed back. M is the smallest power of two that is at least twice the number of lines and gives at least one value every 20 ms (0.25 ms). The amplitude is 2 M / N' times the size of these values. We average w of them as root mean square, 8 in the first band and 2 in the second, which makes steps of 20.857 ms and 0.3259 ms. Step j stands at (j w + (w - 1) / 2) times the spacing of the values. Steps before 1.0 s, or later than 0.5 s before the end of the recording itself, are dropped.
- **Middle line.** The median of every L values, from the first on. A last block counts if more than half of it is there. The median of block b = 0, 1, 2 and so on stands (b + 0.5) L steps after the first, also when the last block is not full. The medians are joined by lines, and level beyond the first and last. For the shots L is 30 s in steps, rounded, for the click band 600 blocks of 50 ms, for the background of the clicks 2 s in steps, rounded.
- **Shots, interval.** The curve y is the natural logarithm of the amplitude, averaged over five steps (the first and last value repeated), minus the middle line, cut at -1 and 3. Let it have n steps. For the autocorrelation its mean is removed. Lags run from int(6 s / step) to int(16 s / step) - 1. If half of the best lag, rounded, is not below the first lag, we look from 15 steps below to 15 above it, not below the first lag. If the best value there exceeds 0.8 of the first, that lag is taken. This is k.
- **Shots, beginning.** The places 0, int(k / 4), twice that and so on are tried, as long as they are below n - 3 k. The first model is the mean of the three cycles there. The first of the three counts as found, the other two have to be found again.
- **Shots, following.** Forwards from the beginning, then backwards from the beginning again, each time with the first model and the first interval k, and until three misses in a row. A cycle stays k steps long, also when the interval changes. The next place is expected one interval on. Tried are the places from 25 steps before to 25 after it, each rounded, that leave a whole cycle inside y. If there is none, we stop. If the best correlation with the model is at least 0.40, the cycle counts there. Then the interval changes by a fifth of (distance from the last place minus the interval), unless the last cycle was missed, and the model becomes 0.9 of itself plus 0.1 of the new cycle. Otherwise the expected place is kept as the last one, and the cycle is missed.
- **Shots, times.** If fewer than three cycles were found, there are no shots. Otherwise all of them, the beginning among them, are averaged. Each is placed once more where it is most like this mean, up to 10 steps away. Then they are averaged again. In this last mean the moment of a shot is the place whose next place is highest above it, the first place following the last. The likeness is the median correlation of the cycles with it. The rise is the largest difference between a place and the one 15 steps before it, taken as a ring, times 8.686 for dB. Shots are counted from 0 on, with a number for each missed cycle. Nine of ten means: at least 0.9 times the last number plus one. The times are kept to 0.01 s, the likeness to 0.001, the rise to 0.01 dB. These rounded numbers decide whether there are shots, and the scores use the rounded times.
- **Loudness.** 20 log10 of the 98th percentile of the amplitude in the first band over its 10th, kept to 0.1 dB.
- **Shots in the click band.** A block is 50 ms in steps, rounded, from the first step on. Its level is the median amplitude in dB (20 log10), minus the middle line. It stands at the time of its first step plus 25 ms. Only full blocks from the first to the last shot count, cut at -3 and 3 dB, and here the exact times of the shots are used. Their place is counted in shots by straight lines between the shots. The part is int(20 x the fraction of the place). Of the means of the twenty parts we take the largest distance from their median. The neighbouring intervals are made as for the scores, with the distance between the first and last of these blocks, in shots, as the stretch. The result is kept to 0.001 dB. The middle line is made from all full blocks of the recording.
- **Pieces.** The first begins at the first step of the second band, each next one 61.4 s later, as long as the whole piece fits before the last step. The end belongs to the next piece. Averages and background begin anew in each.
- **Clicks and chain.** As [spelled out for T-2184](../air-gun-beat/plan.md#spelled-out-later), but the level is averaged over 1 ms in steps, rounded: 3, the one before, the step and the one after. Beyond the ends of a piece the power is zero. 30 ms are 92 steps here, rounded, and two peaks 92 steps apart both stay. Times are rounded to 0.1 ms and heights to 0.1 dB before the search. All heights in the chain are 1.5 x (h - 5). The random shifts are those of T-2184, but from `default_rng([20261223, c + i])`, with c the crc32 of the file's name modulo 2^31 and i the number of the piece from 0.
