# T-1816 · Plan: does hearing a coda help to forecast what a whale does next? One run, a lead at most

**These dates were already scored for movement. A yes here is a lead, not a confirmation. A confirmation needs 20 to 24 new dates.**

Nothing has been scored. The real pairing of heard codas and movement has never been computed, by these programs or by any earlier ones.

2026-12-23 · plan · @yesetsissenov with Claude (Opus 5.6, Claude Code) · [#1816](https://github.com/DenisSergeevitch/whales2human/pull/1816) · [scorer](listener.py) · [forecast](forecast.py) · [movement](movement.py) · [trials](power.py) · [test output](test.txt) · [replay](../README.md#listener-plan)

## Amended on 23 December 2026, before any run

After the [review of 23 December](https://github.com/DenisSergeevitch/whales2human/pull/1816) and the check by @lwroo there. No real score existed or exists. This text replaces the [first version](https://github.com/yesetsissenov/whales2human/blob/586c421711ff435f25b3fe65974ddde67d79de41/experiments/listener-plan/plan.md) in full. Dates, moments, cues, outcomes, displaced copies, seed and limits stay the same. The words for a "no" and the size of a confirmation follow the new trials.

| Point | Before | Now |
| --- | --- | --- |
| 1. Power | A table from a program that was not here, whose scorer differed in small things | Withdrawn. Every figure below comes from [power.py](power.py) with this scorer. Each trial is a line of [power.csv](power.csv) |
| 2. "A below K" | A from ten cues, K from the timing score | One ten-cue score in both windows (step 6), and trials with a planted shared state |
| 3. Filters | Activity minus a mean centred on the row, rotation against one second **ahead**. So the forecast read acceleration of the 5 s in which the codas are heard, and 1 s of rotation | Both look back only (step 1). The four outcomes are the same numbers as before. The forecast is trained again. Planted reactions go into the sensor rows, before every filter (step 8) |
| 4. T-1079 | Its closing advice was not mentioned | [Answered below](#why-these-dates-once-more) |

**Words changed once more on 23 December 2026, before any run.** After the [second review](https://github.com/DenisSergeevitch/whales2human/pull/1816#pullrequestreview-6472521391) and the [check by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1816#issuecomment-7977500331). No program, rule, date or result of ours changed.

- **A at most 50, B over 50.** Before: "Not shown. Rests on one date." That said too much. In our own trials with 1 coda in 5 answered on all dates (199 copies), 52 of the 167 tries that pass A fail B, because 41% of the moments are gone. The new words are in the [reading table](#reading-frozen). `listener.py` still prints the old words for this case, because no program is changed. The new ones are reported.
- **Forecast moments are not heard codas.** The trials with 20 and 24 new dates use 1,800 and 2,160 forecast moments. We had called these heard codas, with 2,160 rounded to 2,150, and likewise the 4,050 for 45 dates.
- **Two estimates kept apart:** how often the full rule finds a reaction, and how many tag hours it takes to get the dates. See [What a confirmation needs](#what-a-confirmation-needs).

## The question

We forecast the next 10 and 60 seconds of a tagged whale's movement from its own past. Then we ask if codas of other whales, heard in the last seconds, still say something about the part the forecast missed. One test covers any reaction, in depth, rotation or course, up or down.

**Nearest work.** [T-1667](../../theories/current/listener-map.md) asked nine sound cues, one at a time, on six dates with two or more tags, for whales at depth and for departures. [T-1577](../../theories/current/next-move.md) asked about deep dives after any coda, the whale's own included. [T-1272](../../theories/failed/overlap-turn.md) ran 65 single movement and reply tests, and [T-1079](../../theories/failed/same-call.md) five scores of alike moves after alike codas. [T-1331](../listener-days/README.md) counted the days a simple test would need. Here there is one score for all cues and outcomes, on 13 dates with one tag each, only for codas of other whales. All of these share our recordings. What would tell a reaction from a shared state is a score that the same whales do not give for codas displaced by minutes, nor for codas heard after the movement.

## Why these dates once more

[T-1079](../../theories/failed/same-call.md) ends: "Do not mine these 14 dates for another movement cue tied to one kind of coda." Our 13 dates are among them, and six of the ten cues use the kind of the last coda: four name it, two ask if it equals the one before. We would still make one run, for three reasons.

- **Another question.** T-1079 compared codas with each other inside an exchange. A reaction to any coda, whatever its kind, was invisible to it. That is the main thing asked here. The second score has no kind in it at all.
- **It cannot give what that page warns of.** The run prints whole scores over all cues and outcomes only. No cue, kind or outcome is shown alone, and we will not look for one. A yes names no kind and does not reopen T-1079.
- **What hangs on it.** The answer helps to decide if the new dates below are worth asking for. It cannot replace them.

The dates are not all apart: 31 March and 1 April 2015, 7 and 10 April 2015, and 12 and 13 May 2016 are at most three days from each other. With such dates joined there are 10 encounters. The scorer leaves out dates, not encounters.

## What it could find

A made-up "full" reaction lasts 10 s: 0.3 m/s downward, body movement 1.5 times as wide, a turn of 20 degrees. Measured afterwards, rotation rises about 1.6 times. We write it into the sensor rows after displaced codas, before any filter, with some codas missing from the table as in real tables. 200 tries a row with 199 displaced copies, so a share is good to about 7 points.

| Codas answered | A: p ≤ .05, 13 dates | B: same without 2 March 2015 | "A lead" (rule below) | Lost only because A is not below K |
| --- | ---: | ---: | ---: | ---: |
| 1 in 3 | 100% | 89% | **83%** | 7% |
| 1 in 5 | 84% | 59% | **55%** | 3% |
| 1 in 10 | 49% | 31% | 28% | 1% |
| 1 in 3, half as strong | 78% | 57% | 54% | 1% |
| 1 in 5, half as strong | 47% | 36% | 30% | 2% |
| 1 in 3, on half of the dates | 50% | 37% | 26% | 4% |
| 1 in 3, up in some whales and down in others | 36% | 27% | 19% | 0% |
| 1 in 5, every coda listed | 98% | 70% | 65% | 5% |
| 1 in 3, 999 copies as in the real run (100 tries) | 100% | 87% | **84%** | 3% |
| 1 in 5, 999 copies (100 tries) | 90% | 68% | **65%** | 2% |

**A planted shared state.** The same 10 s change, but it starts at a random moment around the coda, before it as often as after it. Nobody reacts.

| State around | A | K, control window, p ≤ .05 | "A lead" | Stopped only by K |
| --- | ---: | ---: | ---: | ---: |
| 1 coda in 3, within 30 s | 13% | 38% | 7% | 2% |
| every coda, within 30 s | 38% | 50% | **13%** | 7% |
| 1 coda in 3, within 120 s | 7% | 12% | 4% | 0% |
| every coda, within 120 s | 7% | 14% | 3% | 2% |

So the control window stops only 17 of the 57 short shared states that had passed A and B, and it costs 2 to 3 points of a real reaction with 999 copies. In the same trials the former K, the timing score, would have stopped 14 of the 57 and cost 1 to 3 points: one score in both windows is the cleaner comparison, not a much stronger one. **"A lead" cannot tell a reaction from a shared state that lasts seconds.** A state spread over minutes hardly passes the main score.

**False alarms at p ≤ .05, nothing planted** (400 tries each): codas from a whale of another date, so the listener never met the caller, **3.8%**. Displaced codas of the same date 6.3% with every coda listed, 4.8% with some missing. Displaced codas that mostly follow vigorous movement 5.5%. The whole rule for "a lead" fires in 1.3 to 2.8%.

All rows: [power.txt](power.txt). With codas missing, about one trial in seven keeps only 11 or 12 dates.

## Reading, frozen

1,000 streams of codas are scored: the real one and 999 displaced copies. A **place** is the number of streams, the real one included, whose score is at least as high. p = place / 1,000. All limits are whole numbers.

- **A** = place of the main score on all dates. **B** = the same without 2 March 2015 (41% of all moments). **K** = place of the control window on all dates.

Take the first row that fits.

| Case | Words allowed |
| --- | --- |
| Fewer than 11 dates have 999 copies | "Not run." |
| A over 50 | "Not shown." A shared, prompt, full reaction to 1 coda in 3 would have been found in nearly every try, one to 1 in 5 in more than eight of ten. Nothing is said about rarer, weaker or personal reactions, or about any reaction that depends on depth. |
| A at most 50, B over 50 | "Not shown. Not seen without 2 March 2015, which may only mean too few moments." |
| A and B at most 50, A not below K | "Not shown. Not separable from a shared state." |
| A and B at most 50, A below K | "A lead: heard codas go with later movement beyond the whale's own past, on dates already looked at." |

- One run, one seed, printed whole. No other outcome, cue, delay or subset. A change makes a new plan.
- The second score is reported beside the main one and decides nothing.
- This is one of about 20 listener tests we prepared together. A p between .0025 and .05 is reported with that sentence.
- No outcome says anything about meaning, or that the caller caused the movement.

## Strongest rivals, not removed

1. **Shared state.** A noise, food or a group about to dive moves caller and listener together. The forecast, the displaced copies and the control window cover this only in part. A made-up state within 30 s of every coda passed the whole rule in 13% of tries.
2. **Real moments differ from displaced ones.** Codas are heard while whales socialise. The forecast is fitted on the whole record, with shallow moments counted four times.
3. **The listener moved first.** The forecast now reads no movement of the 5 s before the moment, in which the coda was heard ([tested](power.py) by replacing the sensor rows after t − 5 with noise: 0 of 97 inputs of the main baseline changed at 39 moments). So a movement that began in those 5 s could have come before the coda, and the score would count it. Two things are read up to t: the wearer's own codas, in both baselines, and in the second score the depth of these 5 s, which says how well a tag lists codas.
4. **Codas missing from the table.** Near the surface [few are listed](../listing-share/README.md). A missed coda turns a moment with a call into a silent one.

## Two faults found on the way

- **Codas after the tag let go.** On 16 April 2014 the tag of sw106a seems to leave the whale at 30,598 s. 34 of its 54 heard codas and 27 of its 50 own ones are listed later. *Avoided:* only seconds on the whale count (step 3). This leaves 31 of 68 moments on that date. If the tag stayed on, we lose moments but gain no false ones.
- **More false alarms with more dates.** The main score gave 13.5% false alarms with 20 dates (200 tries), probably because the real stream lies nearer to the listening time than its copies do. *Avoided:* the main score is used on these 13 dates only. On new dates the second score decides (4% with 20 dates).

## What a confirmation needs

New dates that nobody has scored for movement, chosen before any coda is joined to movement.

- **For a full reaction to 1 coda in 5: 20 to 24 dates with at least 90 moments each**, that is 1,800 to 2,160 forecast moments, which are not counts of heard codas, and on average about 255 to 310 tag hours at the rate of these tags (seven of our 13 dates reach 90 moments, a tag stays on for 6.9 h). The first version said 12 to 16 dates, from the withdrawn table.
- For 1 coda in 10: about 45 dates, 4,050 forecast moments, on average 580 tag hours.

| New dates, 90 moments each | Answered | Second score, p ≤ .05 | and below its control window | Tries |
| --- | --- | ---: | ---: | ---: |
| 12 | 1 in 5 | 76% | 73% | 100 |
| 16 | 1 in 5 | 77% | 69% | 100 |
| 20 | 1 in 5 | 85% | 73% | 100 |
| 24 | 1 in 5 | 96% | 90% | 100 |
| 30 | 1 in 5 | 95% | 88% | 100 |
| 45 | 1 in 10 | 82% | 73% | 60 |

Two separate estimates by [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1816#issuecomment-7977500331), quoted as theirs, not taken over as ours:

- **Does the full rule find it, once the dates are there?** With the second score and its control window, a reaction to 1 coda in 5 is found in 73 of 100 tries at 20 dates (95% interval 64 to 81%) and 90 of 100 at 24 (83 to 94%). They counted this from our published trials, so it agrees with the table above and is no second test.
- **How many tag hours until the dates are there?** Our 255 to 310 hours are means, and reach the goal only about half the time (51 to 52% for 20 dates, 55 to 56% for 24). For an 80% chance they find about 282 hours for 20 dates and 336 for 24, if new tags are like these 13. Tags that fail are not counted.

An 80% chance of getting the dates is not an 80% chance of finding the reaction.

- Uncut sound, every coda marked by a person who does not see the movement, its loudness written down, the caller proven by a second tag or by bearings, and movement at 10 Hz or more. Loudness is known for only 106 heard codas of one present date, so it cannot be used here.

---

# The method, step by step

Written so that a reader with the source files and without our programs gets the same digits. "Second s" is index s of a series that starts at 0. "Seconds a to b" includes both. ln is the natural logarithm. SD divides by n. Real numbers are 64-bit.

## 1. Movement, one value a second

From the `prh` files of [S06 v2](../../SOURCES.md#s06-depth-and-posture) (zip SHA-256 `f624734b…9fd0`). `fs` is the sampling rate, 10 or 12.5 Hz.

- **Ten samples a second.** Sample i (from 0, while i is below the whole part of `length(p)/fs*10`) is the file's row round(i·fs/10), a half rounded to the even neighbour. Drop rows past the end, then drop samples that do not fill a whole second. Second s holds samples 10s to 10s+9. n = number of seconds.
- A sample is **bad** if p, pitch, roll or head is not finite. All four are then set to 0.
- **p** of a second = depth at its first sample. No smoothing, no correction of the zero.
- **Body axis** x = (cos pitch · cos head, cos pitch · sin head, sin pitch). **level** = mean over the ten samples of the first two parts, held as one complex number. **up** = mean of sin pitch.
- **rate**: the other two axes are y = (sin roll · sin pitch · cos head − cos roll · sin head, sin roll · sin pitch · sin head + cos roll · cos head, −sin roll · cos pitch) and z = (−cos roll · sin pitch · cos head − sin roll · sin head, −cos roll · sin pitch · sin head + sin roll · cos head, cos roll · cos pitch). For sample i, c = (x·x' + y·y' + z·z' − 1)/2 with the axes ten samples later. arccos(c) in degrees, c cut to −1…1, belongs to the **later** sample, i+10. The first ten samples of the record get 0. rate = mean of ten. So rate of second s compares it with second s−1.
- **fine**: second s is fine if 10 ≤ s ≤ n−12 and no sample of seconds s−10 to s+10 is bad.
- From the full-rate acceleration `Aw` (`A` if absent; missing values 0; divided by 9.81 if the median length of the vector exceeds 5), N rows, w = whole part of 10·fs: the running mean at row i covers row i and the rows before it, rows max(i−w+1, 0) to i, divided by their number. **odba** = |Aw − running mean| summed over the three axes. **jerk** = length of the step from the row before, times fs, 0 for the first row. **roll** = cos(roll), a missing angle taken as 0 (cosine 1). Row i belongs to second floor(i/fs). Each series is the mean over the rows of the second. Rows after second n−1 are dropped.
- **last deep** = last second with p > 5.
- **No value of second s uses a row after second s.** Any filter that the authors of the files applied before publishing stays in them.

## 2. Forecast from the whale's own past

[forecast.py](forecast.py). It reads no call file. h = t − 5. It uses the depth at the first sample of second h and otherwise only seconds up to h − 1. At 12.5 Hz that first sample can lie .04 s after t − 5. mean(v, a, b) is the mean of v over seconds h−b to h−a−1, cut at the start of the record (0 if nothing is left).

**Depth columns.** 1: p(h). 2: ln(1+max(p(h),0)). 3–11: (p(h) − p(h−s))/s for s = 3, 6, 10, 20, 40, 60, 120, 300, 900. 12: (p(h−10) − p(h−20))/10. 13: (p(h−20) − p(h−30))/10. An index below 0 becomes 0, the divisor stays. 14–17: mean of p over seconds h−s to h, cut at 0, for s = 60, 300, 1200, 3600. 18: seconds since the last p < 3, at most 3600. 19: seconds since the last p > 100, at most 7200. Second h itself counts as "last". If there was none, count from second −3600. A **dive** is a run of seconds with p > 20. 20: deepest p of the present dive up to h, 0 if p(h) ≤ 20. 21–23: of the last finished dive whose last second minus first second exceeds 60: its deepest p, last minus first second, and h minus its last second (at most 7200). Without one: 0, 0, 7200. The dive must have ended before h. 24: p(h) / (column 20 + 10).

**Body columns.** For v = rate, then odba, then jerk, eleven each (25–57): ln(mean(v,0,s)+.1) for s = 5, 10, 20, 60; mean(ln(v+.01),0,s) for s = 3, 10, 40, 120, 300, 900; ln(mean(v,10,20)+.1). 58–62: mean(up,0,s), s = 3, 10, 20, 60, 300. 63: mean(up,10,20). 64–67: root of max(mean(up²,0,s) − mean(up,0,s)², 0), s = 10, 20, 60, 300. 68–71: mean(roll,0,s), s = 5, 10, 60, 300. 72–76: length of the mean axis (level, up) over (0,s), s = 5, 10, 20, 60, 300. 77–83: ln(1+angle) between the mean axes of two windows: (0,3)(3,6); (0,5)(5,10); (0,10)(10,20); (10,20)(20,30); (0,30)(30,60); (0,3)(0,10); (0,60)(60,120). 84: the mean of ln(1+angle) between (s, s+10) and (s+15, s+25) over s = 0, 15, 30, … 105.

The **angle** of axes a and b is arccos(a·b / √(|a|²·|b|² + 10⁻¹²)) in degrees, the cosine cut to −1…1.

**Depth helpers.** Columns 85 and 86 are two forecasts from depth alone, learned from ten whales of the [Gulf of California](../../SOURCES.md#s1514g-gulf-of-california-depths) (Irvine et al. 2019): speed 0–10 s (85) and 0–60 s (86). Their input is columns 1–24 made from round(max(p,0)/2)·2, because those tags give depth in steps of 2 m (a half rounds to even). Rows without a depth are skipped, depth is made positive downward, a second listed twice keeps its first row, seconds never listed are missing. Moments: every 5 s from second 4,000 while t < n − 72, with depth present at t and no missing second in t−1200 to t+60 (from 0 on). At most 60,000 per whale: `choice(t, min(len(t), 60000), replace=False)` from one `numpy.random.default_rng(1)`, whales in order of their number, then sorted. Then missing depth becomes 0. Weight of a moment: 1/√(moments of the whale).

**Learner.** `HistGradientBoostingRegressor` of scikit-learn 1.10.0 with learning_rate .05, max_iter 300, max_leaf_nodes 31, min_samples_leaf 200, l2_regularization 5, max_features .4, no early stopping, on 32-bit columns in the order above. Seed 0 for the helpers, the mean of seeds 0 and 1 for the forecast. Train with `OMP_NUM_THREADS=1`. Trained twice this way, the forecasts on the 13 tags differed by less than 10⁻¹⁰.

**Training moments** of all 27 tags, codas or not: every 5 s from second 60 while t < min(n − 72, last − 60), seconds t−25 to t+59 fine. last = the smaller of *last deep* and the suspected release minus 30 (release: 106a 30655, 106b 32175, 114b 23390, 119a 33470, 119b 31620, 061b 26830, 078a 35600, 085a 34260, 090b 32485). Tags in order of year and name. Outcomes as in step 5, cut to their .5 and 99.5 percentiles over all 27 tags. Weight (4 if p(t−5) < 30, else 1)/√(moments of the tag).

**Held out.** Seven models. Each leaves out whole dates, together with every date known to share a wearer: {061}, {106}, {119, 091, 097}, {078, 085, 090}, {100, 114, 133, 134}, {103}, {115}. A date is forecast by the model that never saw it. When forecasting, columns stay 64-bit.

## 3. Codas and seconds on the whale

[S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605…9856`. Rows of sw133b and rows with an empty `Focal` are dropped. The table spells some months in Hebrew, so we take the day of the year from the tag name and the year from the last two characters of `Date`.

- `TsTo` counts seconds from the start of the record. start = `TsTo`, end = `TsTo` + the sum of `ICI1` to `ICI40` (empty = 0), added as decimals and only then rounded to whole microseconds, a half upward. **All later comparisons of coda times are between whole microseconds.**
- **Kind**: 0 if `guy_coda_type` begins with 1+1+3; else 1 if it begins with 5R; else 2 if `nClicks` is 4; else 3 if it is 6 or more; else 4. The name is compared as written: `1+31` is not 1+1+3.
- Per tag, sort all rows by start, end, `Focal`, kind. Drop a row that starts less than 10,000 µs after the row before it in this sorted list, dropped or not.
- `Focal` 0 is **heard**, 1 is the wearer's **own**.
- After that keep codas with start ≥ on and end < off. Codas are used as listed.

One tag a date, the one with most heard codas. 24 April 2014 (sw114b) has fewer than 16 moments and is left out.

**Added on 23 December 2026, before scoring:** 13 and 14 dates are both right: 13 dates are scored, while the tags cover 14, because 24 April 2014 only helps to train the movement forecast (its tag lists 22 heard codas, but none of its exchanges gives 16 moments, so it has 0). No rule or number changed.

| Date | Tag | on | off | Heard | Own | Moments |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 14_106a | 9925 | 30598 | 20 | 23 | 31 |
| 2014-04-29 | 14_119b | 0 | 31572 | 40 | 54 | 59 |
| 2015-03-02 | 15_061b | 0 | 26738 | 857 | 406 | 793 |
| 2015-03-19 | 15_078a | 0 | 35538 | 112 | 70 | 102 |
| 2015-03-26 | 15_085a | 0 | 34153 | 227 | 199 | 291 |
| 2015-03-31 | 15_090b | 0 | 32423 | 255 | 40 | 180 |
| 2015-04-01 | 15_091b | 5373 | 29500 | 74 | 54 | 103 |
| 2015-04-07 | 15_097a | 0 | 23060 | 29 | 15 | 41 |
| 2015-04-10 | 15_100b | 0 | 33917 | 115 | 55 | 96 |
| 2016-04-12 | 16_103a | 0 | 22118 | 87 | 47 | 132 |
| 2016-04-24 | 16_115b | 0 | 2908 | 37 | 7 | 38 |
| 2016-05-12 | 16_133a | 0 | 22222 | 20 | 30 | 27 |
| 2016-05-13 | 16_134a | 0 | 13194 | 25 | 17 | 30 |

on and off are the seconds on the whale of [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632), read from posture and pressure. **until** = the smaller of *last deep* and off − 5.

## 4. Moments

From one stream of heard codas and the wearer's own codas:

1. Sort the ends of heard and own codas together. Cut the list where the next end is more than 60 s later. Each piece is an **exchange**.
2. In an exchange with first end a and last end b, take t = floor(a)+5, then every 5 s while t < floor(b)+6 (a and b in seconds).
3. Keep t ≥ 40, t+60 < min(n − 12, until), and seconds t−25 to t+59 all fine.
4. Drop the exchange if fewer than 16 are left.
5. Put all exchanges together, lower each t to a multiple of 5, keep each value once, sort.
6. Keep t ≥ on+45 and t+65 < min(off, until). On 15_078a second 3999 has a false jump in depth: drop t with t−10 ≤ 3999 ≤ t+31.

The last column of the table is this count at the true times, 1,923 in all. It uses calls and coverage, no movement score. It is the **cap** of the date, everywhere below and in the tests too.

## 5. Outcomes and columns at a moment t

R(a,b) and Up(a,b) are the means of rate and up over seconds t+a to t+b−1. Since rate looks back one second, R(1,11) is the rotation from t to t+11 and the outcome uses that. The mean axis is the pair of the means of level and up, as in step 2. Counts "in [a,b)" are of codas with t+a ≤ time < t+b.

- **Outcomes:** (p(t+10) − p(t))/10; ln(R(1,11)+.1); ln(angle+1) between the mean axes over (−15,−5) and (0,10); (p(t+60) − p(t))/60. **Forecast:** the four numbers of step 2.
- **Past, 11 columns:** v = (p(t−5) − p(t−15))/10; (p(t−15) − p(t−25))/10; ln(R(−15,−5)+.1); ln(R(−25,−15)+.1); Up(−15,−5); D = ln(1+max(p(t−5),0)); D²; v·D; min(p(t−5)/50, 6); own ends in [−15,0); ln(1 + own ends in [−65,−5)).
- **Recent:** ln(1 + heard ends in [−65,−5)).
- **State, 15 columns:** E = ln(1+max(p(t−8),0)); E²; min(p(t−8)/50, 6); 1 if any own end in [−8,0); own ends in [−15,0); ln(1 + own ends in [−65,−5)); then from the layers of seconds t−5 to t−1: mean listed share, smallest listed share, share of the five seconds in layers 0–1, the same for 3–4; then the first five past columns.
- **Rate:** ln(1 + heard starts in [−30,0)).
- **Layers** by p: 0 below .5 m, 1 from .5, 2 from 2, 3 from 200, 4 from 400. **Listed shares**, rounded to four places, are .2250, .4668, .8151, .6585, .0824, except 14_119b .2250, .2131, .9709, .6585, .0824; 15_078a .2250, .4668, .8151, .6585, .0191; 15_090b .6561, .8138, .9908, .8656, .0405; 15_091b .0836, .4668, .9592, .8284, .0824; 16_133a .2250, .4668, .8151, .3196, .0108. They come from pairs of tags that hear the same whales and say how often a tag lists a coda at that depth.
- **Ten cues.** Heard codas sorted by end, then start. n = heard ends in [−5,0). L = the last coda with end < t, present only if n > 0. Columns: n > 0; max(n−1, 0); t − end of L in seconds; duration of L; kind of L is 0; is 1; is 2; is 3; kind of L equals that of the coda just before it in the list, however old (false if there is none); kind of L equals that of the last own coda (same order) with end < t−5 (false if none). Without L all ten are 0.
- **Ten cues of the control window:** the same ten with t replaced by T = t + 71 throughout: heard ends in [T−5, T), the last coda with end < T, the last own coda with end < T−5. The longest outcome is read off at t + 60, so these codas ended 6 to 11 s after it.
- **Five timing cues at a time T.** j = heard codas with end ≤ T, d = T − the latest such end (none: the last four columns are 0). Columns: more codas have start < T than end ≤ T; 0 ≤ d < 1; 1 ≤ d < 2; 2 ≤ d < 4; 4 ≤ d < 8. **Now** is T = t. In the **control window** T = t + 71: codas that ended 3 to 11 s after the longest outcome.

## 6. Scores of one stream

The dates stand below each other. m_d = moments of date d, **weight** w_d = min(1, 400/m_d). z(x) = (x − mean)/(SD + 10⁻⁹) of a column over all rows of this one stream, unweighted.

**Leftover**, for a baseline of columns A:

1. Cut each outcome to its 1st and 99th percentile over all rows (linear interpolation, numpy's default).
2. Design M = a column of ones, then z(A). For each date fit the outcomes on the other dates: solve (Σ w_d MᵀM + ridge) B = Σ w_d MᵀY, with ridge 10⁻⁶ for the ones and 1 for every other column. R = Y − M B on the date left out.
3. On each date and outcome: (R − mean R)/√(mean R²). The divisor uses R before its mean is taken off.
4. C = the 4×4 correlation matrix of all rows, unweighted, plus .05 on the diagonal. Multiply the rows from the right by the lower Cholesky factor of C⁻¹. This is r.

**Date sums**, for cues c and a small number q: c ← z(c), then c ← c − M·(MᵀWM + qI)⁻¹MᵀWc, W the diagonal of w_d, one entry a row. For each date, cue and outcome: U = Σ c·r, V = Σ c²·r². Then Z = (Σ_d w_d U)² / (Σ_d w_d² V + 10⁻⁹).

- **Main score.** Baseline: past, recent, forecast (16 columns). Cues: the ten. q = 10⁻⁹. Score = sum of Z over 10 cues and 4 outcomes.
- **Main score of the control window (K).** The same baseline, leftover, q and sum, with the ten cues of the control window.
- **Second score.** Baseline: state, rate, forecast (20 columns). Cues: the five timing cues now, and a sixth = the sum of the last four of them, taken before z. q = 10⁻⁶. Three parts: **sum** = Z over the first five cues and all outcomes; **on** = Z of the sixth over the outcomes; **ownon** = for the sixth cue, over dates and outcomes, the sum of the terms U²/(V + .01·V̄_d + 10⁻⁹), each single term cut to at most 25 before adding, V̄_d the mean of this V on that date over six cues and four outcomes.
- **Second score of the control window.** The same three parts with the timing cues of the control window.
- **Without 2 March 2015:** take the date out of every stream and do all of step 6 again.

**Places.** Each number is turned into whole millionths, floor(10⁶·x + ½). Place of the main score, now or in the control window = streams with a value ≥ the real one's. For the second score, now or in the control window, each stream gets its place in each of the three parts among all streams; multiply the three places; the place of the real stream is the number of streams whose product is ≤ its own.

## 7. Displaced copies

For each date one generator `numpy.random.default_rng([20270101, YYYYMMDD, 0])`. Draws in this order:

1. **Shift**, up to 200 draws: s = `integers(60000000, 600000001)` µs, then sign plus if `integers(0, 2)` is 1, else minus. Both are drawn at every try. Move every heard coda of the date by s. Keep those with start ≥ on and end < off. Accept if at least 3 are kept and 10 × kept ≥ 7 × all, all being the codas of the stream that is moved. In tests also: the copy must be at least 60 s from the true place. That is checked first, and a refused shift counts as one of the 200.
2. Find the moments (step 4) with the wearer's own codas where they are. If fewer than 16, go back to 1.
3. a = `integers(0, max(moments − cap, 0) + 1)`. Keep moments a to a + cap − 1.

Repeat until 999 copies stand, at most 6 rounds of 1 to 3 per copy wanted (5,994, or 594 for 99 copies). If 200 draws give no shift or the rounds run out, the date is left out of everything. The real stream keeps all its moments. Copy k is made of the k-th copies of all dates. We ran this step (`listener.py copies`): all 13 dates give 999 copies.

## 8. Tests without the real pairing

`power.py test` lets a displaced stream play the real one, every coda listed, with 99 copies and seed 1. Worlds 1 and 4 plant nothing, worlds 2 and 5 a reaction to 1 coda in 3, worlds 3 and 6 to 1 in 5. For each date one `default_rng([1, YYYYMMDD, world])`, world 1 to 6, for everything below in this order:

1. Shift of the played stream as in 7.1, then its moments; again if fewer than 16, at most 40 tries in all, else the date is left out. Then 7.3: here the played stream is cut to the cap too.
2. Its copies: 7.1 to 7.3, shifting the codas kept in the played stream. Both the played stream and every copy are at least 60 s from the true place.
3. If planting: `random(number of codas)`, one for each coda kept in the played stream, in the sorted order of step 3; a coda is answered if below the share (1/3 or .2). Of these keep end > on+20 and end < off−20, in seconds. Then `choice([-1, 1], number kept)` gives the side of each turn.

**A full reaction is written into the rows of the file, before any filter.** It starts at the first row z with z/fs ≥ end of the coda and lasts W = 10·fs rows (z to z+W−1, cut at the end of the record). Rows of overlapping or touching reactions form one **run**. On the rows of the file, N in all:

- **Depth** p gains g: g(0) = 0, g(i) = a(i−1) + e^(−1/(300·fs))·g(i−1), a = .3/fs inside runs, else 0. Once even where reactions overlap.
- **Rotation and effort.** In each run take pitch, roll and head (roll and head unwrapped with `numpy.unwrap` over the run) and the three axes of the acceleration of step 1 in g. For each draw the straight line through its first and last row and replace x by line + 1.5·(x − line). Pitch is then cut to ±90°. In a run with a missing angle this part is left out.
- **Turn.** For every reaction head gains ±20°, in equal parts over its first floor(fs) rows (row z has the first part), and keeps it. All reactions add up.

Angles are in radians. Then steps 1, 2 and 5 are done again from the altered rows, with the same trained forecast. *fine*, *until*, moments and copies stay.

## 9. How often does it find a planted reaction?

`power.py trials` works like step 8 with 199 copies and `default_rng([20261223, world, trial, date number])`, the date number counted from 0 in the order of the table, the world number in the order of `WORLDS` in [power.py](power.py). The number of trials was fixed before the first of them ran, except that the worlds with 20, 24 and 30 new dates and 1 coda in 5 were added when 16 dates had turned out too few. Two worlds were also run with 999 copies. Each trial is a line of [power.csv](power.csv). What differs from step 8:

- **Some codas missing** (every row of the tables that does not say "every coda listed"). Two displaced streams, each kept as in 7.1, are laid over each other and sorted by start, end, kind. These codas arrive and are answered. The table lists a part: codas are cut into groups where starts are more than 60 s apart; for every group and layer a share is drawn from a beta distribution with parameters 2r and 2(1−r), r the listed share of the layer (cut to .002 to .998); seven codas in ten are loud; a coda is listed with this share, times .99 if loud and .78 if faint. Only listed codas reach the scorer. In a copy every coda is at least 60 s from its own true place.
- **Half as strong:** .15 m/s, factor 1.25, 10°. **Up in some whales and down in others:** half of the dates, drawn anew each time, get −.3 m/s, factor 1/1.5 and no turn. **Half of the dates:** the others get nothing.
- **Shared state:** the same 10 s change does not follow the coda. It starts at its end plus a whole number of seconds drawn evenly from −30 to 30, or from −120 to 120.
- **Never met:** heard codas of another date with no known shared wearer (groups of step 2), moved by one random amount so that some of them fall on the whale, at least 12 within 60 draws. They keep the cap of their own date, and "without 2 March 2015" leaves out the date that got the codas of 2 March.
- **After vigorous movement:** of 40 streams with codas missing, the one whose listed codas follow the highest mean of ln(jerk + .01) over the 30 s before their ends.
- **New dates:** drawn with replacement from the seven present dates with 86 moments or more, each cut to 90, every coda listed. In step 6.2 all copies of the same tag are left out together. New whales are only imitated by this.

## Checked before freezing

- **From the words alone.** A second agent (Claude Opus) had the reading and the method of this text, the source files and the trained forecast, but none of our programs or outputs. Its scorer gave the same counts, all 96 scores of the six test worlds to the printed four decimals, and all 48 places, planted sensor rows included. It listed phrases that could be read in two ways. They are now settled in the text, without a change of the program. It did not train the forecast. The first version had passed the same check with its own rules.
- **The four outcomes** of the first version and of this one are equal to the last bit on 15_061b and 16_134a, so only the inputs of the forecast changed.
- **No look into the cue window.** `power.py past`, see rival 3. Replacing the rows from t − 6 on changes 74 to 86 inputs, so the check can fail.

## Guards

- `real` runs only with `--plan-commit` and the full hash of a commit that is on a remote branch and holds this plan and these four programs byte for byte. It refuses if a result exists.
- Every other command moves every coda by at least 60 s before any score, or takes codas of another date.
- **Before the real run, `power.py test` must print [test.txt](test.txt) again.** If a digit differs, do not run.
