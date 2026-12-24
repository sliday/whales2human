# Plan: two broad listener tests again, with each date weighted by what it can tell

Owner @sergey-nechaev, with Claude Code. 2026-12-23. Committed before either program saw the real pairing
of calls and answers. **Exploratory:** all 14 dates have been scored in this repository many times.

Two tests asked the widest questions about a listener. [T-866](../../theories/failed/omnibus-voices.md):
do the other voices tell when the wearer calls next? [T-1079](../../theories/failed/same-call.md):
does the coda heard tell how the listener moves next? Both came out negative, and both gave every
date one vote. In T-866 a date with 23 gaps counts as much as one with 376. In T-1079 a date with 20 codas counts as
much as one with 852.

1. Do the answers change when a date counts by how much it can tell?
2. **How large a reaction could both tests have missed?**

## What stays and what changes

Codas, movement, forecasts, features and thresholds are those of the two pages. Their programs are imported, not
copied. Two things change: how dates are put together, and one question is added to both tests, the
**reaction to each kind of coda**. A kind is the name in the column `guy_coda_type` of
[S19A](../../SOURCES.md#s19a-retagged-deployment).

Why the added question: on made-up reactions it found far more than the scores of the pages (table below).
We chose it there, before looking at the real pairing.

## Putting dates together

A date has an estimate g and a standard error s. Its weight is 1 / (s² + τ²). τ is how much dates truly differ, by
restricted maximum likelihood. If dates agree, τ is 0 and large dates count more. If they differ, the weights
become equal. The interval is that of Hartung and Knapp: standard error √(H / sum of weights), with
H the weighted squared deviation from the mean divided by k − 1, at least 1, and t with k − 1 degrees of freedom for k dates.
For a new date the squared error grows by τ².

**One noise level for all dates.** Our first idea was to take each date's own spread over broken pairings.
On a wrong clock this gave a date with 20 codas 55% of the weight. Its forecast is always near zero, so it
never varies, and it knows nothing. So s² is one common factor divided by how much a date can tell.
[pool.py](pool.py) does this and can be used for any table of dates.

## Part 1: when the wearer calls next (T-866)

Gaps, quarter-second bins, models M0 to M3 and the gain in bits per gap are those of the
[frozen plan](../omnibus-granger-plan.md). Always one date left out.

- **Five questions of the page:** everything (M3 − M0), timing (M2 − M1), form (M3 − M2), "another voice started in the last
  0.5 s" added to M1, and the rest of the timing after that.
- **Error of a date:** N / its number of gaps. N is the sum over recordings (tag and REC) of the squared sum of
  deviations from the date's mean, divided by the number of gaps, times R / (R − D) for R recordings and D dates.
- **Rule of T-866**, with the weighted mean in place of the equal one: at least 0.02 bits, above zero on 5 of 7 dates, above
  95% of 200 broken pairings, above zero without 2015-03-02. It fails if the first or third step fails. It is
  inconclusive if another one does. Broken pairings: the others' calls shifted by 25 to 75% of a recording, or
  click count and duration shuffled within a recording for the form. We add shifts by any share of the recording.
- **Size of a reaction to timing:** on each date the log odds of a call are the forecast learned on the other dates plus a
  level and a slope of that date. Standard errors take recordings as units and one factor for all dates, at least 1.
  Dates with information of 1 or less are left out. Forecast M1 for "just started", M1 with it for "calling now" and
  the time since the end of the last coda, M2 with it for twice the clicks and twice the duration.
- **Reaction to each kind:** in the bins where a coda ended less than 30 s ago, the slope for "the last coda heard is of this kind"
  on top of M2 with "just started" and a level of its own for the date. A kind counts on a date if at least five
  different codas of it were the last one heard in some bin and its information is above 2 on average over broken pairings.
  It needs three dates. To break the link, the kinds of the other voices' codas in a recording are turned by a random
  step, 2,000 times. Runs of one kind survive, and all times stay. The score is that of part 2, with one measure. For it a slope is taken in one
  step from zero, score divided by information (at least a quarter of its average). The printed size is the full fit, as for timing.
- **Sets:** the seven dates of T-866 without the codas that the table credits to both tagged whales (**primary**, 915 gaps).
  Such a coda has the same date and click count on two tags, every gap within 2 ms, and both tags call it the wearer's.
  The [data rules](../README.md#which-recordings-count) leave them out, and
  [T-1419](../../theories/current/human-control.md) has shown what they do. Next to it: the 991 gaps of the page, one tag
  per date (the one with most gaps, 857), and all fourteen dates without disputed codas (1,154).

## Part 2: how the listener moves next (T-1079)

Codas, exchanges, the five measures and the forecast from the listener's own past are those of the
[plan of T-1079](../same-call/plan.md).

- **Reaction to each kind (primary):** what the own past does not explain, in natural units, limited to four spreads,
  without the mean and straight-line drift of each exchange. "This coda is of this kind" as 0 or 1 is treated
  the same way. The reaction is the slope of the first on the second: the movement in the five seconds after this kind
  against that after the other codas of the same exchange. A kind counts on a date if heard five times among the
  scored codas and the squares of the second sum to more than 2. It needs three dates.
- **Error:** factor × mean square of the movement on that date / that sum of squares. The factor is common
  to all kinds and dates, one for each measure: the mean over kinds and dates, weighted by that sum of squares, of how
  much the slope varies over broken pairings against a series without memory.
- **Broken pairing:** the movement of every exchange turned by a random number of codas, 2,000 times.
- **Score:** for each measure the pooled reaction to each kind in units of its spread over broken pairings,
  squared and summed over kinds.

**Rule.** The three steps of T-1079, and one more:

1. the largest of the five measures has p ≤ .01;
2. its excess over the five seconds *before* the coda has p ≤ .05;
3. without 2015-03-02 that measure alone has p ≤ .05;
4. at most 5% of 110 wrong clocks give a p as small. The movement record is moved by 6 to 60 whole minutes either way.

All four: supported on reused recordings. Step 1 above .05: not supported. Anything else: inconclusive.
**Primary set:** without tag sw133b, which never says who called (sw133a takes its date). We also
report the 14 tags of the page. A result that needs one of the two sets is inconclusive.

**Secondary:** the forecast table of the page with dates weighted, as it is and without each exchange's mean and drift. The page
names its vertical speed (+1.7%, p .001) "the best hint against our answer". Its largest gains come from
dates with 20 to 40 codas, so weights decide what is left of it.

## Known answers

Made-up data only, [full output](calibration.txt). "Found" means p ≤ .05, or a gain that 5% of studies without an effect reach.

**Part 1.** Every gap of the page is continued to 30 s. The fitted forecast then decides when the wearer calls, with a push
that we choose. 200 studies without a push, 60 for each size.

| Made-up reaction | Asked by | Found, equal dates | Found, weighted | Passes the rule of T-866, equal / weighted |
| --- | --- | ---: | ---: | ---: |
| Odds of a call × 1.25, 1.5, 2 just after another voice starts | just started | 27, 72, 97% | 30, 88, 100% | 0, 2, 50% / 2, 2, 65% |
| The same from 1 to 2 s after its coda ends | timing | 23, 65, 97% | 32, 85, 100% | 0, 10, 82% / 0, 2, 82% |
| × 1.15, 1.3, 1.6 for twice the clicks | form | 13, 68, 100% | 13, 73, 100% | 2, 5, 47% / 2, 7, 50% |
| × or ÷ 1.15, 1.3, 1.6 by kind of coda | form | 13, 30, 60% | 7, 30, 57% | 0, 2, 10% / 0, 0, 7% |
| The same | by kind | 17, 32, 67% | 20, 38, 73% | |

So weights help a little. **The minimum of 0.02 bits is what blinds T-866.** A reaction that raises the odds by half is there to be
found in 65 to 88% of studies and passes the rule in 2 to 10%. The rule needs a doubling. If the push differs between
dates by as much as its own size, all shares fall and weights help less. The 95% interval holds the planted size in 90 to 100%.

**Part 2.** The movement is first turned inside each exchange. Then each kind of coda pushes the listener one way or the other. The push ends with the next coda, or lasts 20 s.
Four measures, two durations, 40 studies for each size.

| Found, mean over measures and durations | Score of T-1079 | Its forecast, equal dates | weighted | By kind, equal dates | **By kind, weighted** |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.025 m/s, 0.025 nose up, 0.05 belly down, 0.05 activity | 28% | 8% | 18% | 63% | **71%** |
| Twice that | 67% | 42% | 50% | 92% | **96%** |
| Twice that on average, but only half of the dates react | 53% | 7% | 8% | 88% | **89%** |
| Nothing there: 110 wrong clocks, the primary set | 5% | 5% | 3% | 8% | **11%** |
| Nothing there: the 14 tags of the page | 1% | 6% | 5% | 10% | **9%** |

Asking by kind finds far more than the score of the page. Weights add a little. The wrong clocks show that p is somewhat too small here,
which is why the rule has step 4. The intervals are cautious: on wrong clocks 0.4 to 0.5% of them leave out zero, not 5%.

## How we will read it

- **The verdict of a page changes** only if its own rule gives another word with weighted dates.
- **What could have been missed** is the far end of the 95% interval of the mean reaction. We give it for each kind
  and measure and for each piece of timing. A kind heard on few dates will have a wide one. That is a result too.
- **Timing is an upper limit, not a reply.** T-1419 found that one wrong caller label in ten makes a gain as large as that of the
  whales. A call credited to the wrong whale looks like an answer or a pause. The kinds of coda suffer less: turning them
  keeps every time and every label.
- For the reaction to each kind in part 1 we use steps 1 and 3 of the rule of part 2.
- A test that passes is a lead for new recordings, not a finding. The rule for them would name the kind, the measure and
  the direction.
- We always say how much 2015-03-02 weighs and what is left without it.
- "Turn" needs the compass. The tags of the three 2014 dates in part 2 have a
  [wrong axis](../../discoveries/compass-repair.md). If turn is the largest measure, we repeat the test without those dates (`--score compass`).

## Already seen, and earlier work

Both pages with their tables by date. @solucas1 already gave the gain of T-866 weighted by the number of gaps in
[T-1419](../../theories/current/human-control.md): +0.048 for everything, +0.056 without disputed codas, and the odds of a call by what the other
voice is doing, without intervals. By hand from the table of T-866: about +0.066 for timing and +0.002 for form. So we know that
"everything" will clear 0.02 bits, and that on the page only four of seven dates are positive. Single kinds were tried before:
[1+1+3 brings no sooner answer](../../theories/failed/identity-reply.md) (T-189), and
[no kind silences the listener](../../theories/failed/closing-word.md) (T-1661). From T-1079: the p of every measure, and that a
quieter body after 1+1+3 was its steadiest sign (10 of 11 dates). Three dates of T-1079 have one listener, Fork.

## Run it

```sh
P=(uv run --no-project --with numpy==2.5.5 --with scipy==1.18.1 python -I)
E=experiments/date-weights; T="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
(cd "$D" && shasum -a 256 -c -) < experiments/same-call/inputs.sha256
"${P[@]}" $E/pool.py --self-check
for k in "just started" answer form kinds; do "${P[@]}" $E/replies.py "$T" --calibrate "$k"; done
for k in clocks replaced lasting; do "${P[@]}" $E/moves.py "$D" --calibrate $k; done
for k in once page "one tag" all; do "${P[@]}" $E/replies.py "$T" --score "$k"; done
for k in labelled all; do "${P[@]}" $E/moves.py "$D" --score $k; done
```

## Notes after the score, 2026-12-23

The plan above, both programs and the calibration stay as they were [before the score](https://github.com/sergey-nechaev/whales2human/commit/02d94a26fe8bf2b162305a9be40a74204e2f143a).

- **A mistake in the plan.** Two of the three 2014 tags of part 2 have the wrong compass axis (sw114b and sw119b), not all three. For
  2014-04-16 the rule takes sw106a, which is sound. Our dry runs used a clock moved by 30 minutes, and there it took sw106b. Only "turn" could
  suffer, and it was never the largest measure in a planned score.
- **Something the plan should have said.** T-1079 had already found that belly-down share leads once sw133b is left out (p .042 by its
  own score). We had read that before we made this set primary. The rule that a result must hold in both sets covers it.
- **Added after the score:** [check.py](check.py), a second count with other code and other solvers, and [after.py](after.py), attempts to
  break the one lead. Neither decides anything.

```sh
Q=(uv run --no-project --with numpy==2.5.5 --with scipy==1.18.1 --with pandas==3.1.2 python -I)
"${Q[@]}" $E/check.py "$D"
"${P[@]}" $E/after.py "$D"
```

## Notes after the reviews, 2026-12-24

@siriusfreak and @crimeacs recounted the results [in #2251](https://github.com/DenisSergeevitch/whales2human/pull/2251). The numbers hold. These points of the plan do not:

- **"The verdict of a page changes only if its own rule gives another word with weighted dates."** Withdrawn. We chose the weights when the gains of T-866 by date were public,
  and this plan already says that the first step would pass. T-866 keeps its verdict.
- **Step 3 of T-866 is easy.** Broken pairings make the forecast worse. With weights 95% of them lie below −0.003 bits on 915 gaps, so even a gain of zero passes.
- **"Credited to both tagged whales"** says more than the rule checks. It has no limit on time. Of 58 pairs 45 start within 10 s, 8 an hour apart (2015-03-31, one clock is an
  hour off) and 5 hours apart (2015-04-01, all 5R1). With a limit 1,161 gaps in place of 1,154 give +0.0712 in place of +0.0717.
- **Tags.** The output counts sw114a, which has no gap. 12 of the 13 tags and 21 of the 22 have one.
- **Wrong clocks** are shifts of one record and overlap. With 500 turns their smallest possible p is .001996, just under the .0020 of the primary score.
- **When.** GitHub [logged](https://github.com/sergey-nechaev/whales2human/activity?ref=research/date-weights) the push of this plan at 16:33:12 UTC and that of the results at 16:49:08. The scores
  ran side by side and ended at 16:41. The pull request was opened after that, at 16:44.
- **Added:** [sensitivity.py](sensitivity.py) with its [output](sensitivity-output.txt), the checks asked for in the reviews. It decides nothing.

```sh
for k in lead time once page all; do "${P[@]}" $E/sensitivity.py "$D" $k; done
```
