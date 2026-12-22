# Does one whale's click change when another whale clicks next?

@lazarevtill with Claude Code (Claude Opus 5.5) · 2026-12-21 · each run frozen
with its sensitivity before its score

## Question

A foraging sperm whale clicks about twice a second for most of an hour, and
whales in the same group can hear one another do it. The smallest next move a
listener can make is its own next click. We ask on three time scales whether
the partner's clicking predicts the listener's, beyond the listener's own rhythm.

- **Prediction 1, timing.** The listener's next gap differs from its last gap
  according to where in the partner's rhythm the listener's click falls. An
  animal that avoids clicking over an arriving click, or falls in with it, does this.
- **Prediction 2, pace.** A change in the partner's pace over 10 s is followed
  by a change in the listener's pace over the next 10 s.
- **Prediction 3, pauses.** A pause of the partner is followed within 15 s by a
  pause of the listener more or less often than expected.

## Data and what we have seen

Click times of the tag wearer with depth, from the cue rate study by Marques and
colleagues ([S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). The
file holds usual clicks. Codas are left out of it. The four
Dominica dates are the ones where codas heard on both tags fix the clocks (29
April 2014, 19 and 31 March and 1 April 2015, nine tags, six pairs). The offsets
come from codas alone (77, 9, 5, 210 and 64 codas found on both tags, within 0.2 s of one
offset; 078a and 078b share none and are joined through 078c). They were in use here
before these click times were opened.

Before this page we looked at the number of clicks, overlap and gaps, at the
match of depths to the movement files, and at the three scores **on wrong clocks
only**. No score on a true clock was computed. We know the codas and movement of
the same tags well from [heard call](heard-call-plan.md) and
[stillness](stillness-plan.md). They do not contain the outcome here.

The file has 27 more days with two or more tags. Their clocks are not in it, and the
Norwegian pairs with published clocks were often many kilometres apart
([#401](https://github.com/DenisSergeevitch/whales2human/pull/401)). So there is no second
sample here. A prediction that holds stays a finding on four reused dates.

## Rules

*Ordinary clicking.* The three gaps before have a median of 0.25 to 1.5 s and lie
within 30% of it. The partner's last click must have arrived within 1.5 s, after a gap of
0.25 to 1.5 s that is within 30% of the one before.

*Timing.* At each listener click in ordinary clicking whose next gap is below 1.5
times that median, take next gap minus last gap, cut at ±50 ms and centred within the
minute. The position is the time since the partner's last arrived click divided by
the partner's last gap. **Both are known when the listener clicks.** Within each
minute, add up the products of the changes weighted by the cosine of the difference in
position. Any fixed preferred position counts, so the unknown distance between the
whales matters little. Average over assumed delays of −1 to 3 s in steps of 0.5 s.

*Pace.* Every 5 s, log median gap over 10 s minus the same 10 s earlier, at least
eight clicks in each. Correlate the partner's value with the listener's 10 s later.

*Pause.* A gap of 2.5 to 60 s that is at least three times the median of the five
before. Of the partner's pauses that begin while the listener has clicked five times in
5 s, count the share with a listener pause beginning in the next 15 s.

*Comparison.* The same pairs with the partner's clock wrong by ±120 to ±1,190 s in
steps of 10 s (216 wrong clocks). This keeps both rhythms, the dive and the hour, and
breaks only the moment. Express each direction in standard deviations of its own wrong
clocks. Average directions within a date, then dates.

*Decision.* Each prediction is tested on its own.

- Timing holds if the true clock beats at least 99% of wrong clocks (*p* ≤ .01) and
  *p* ≤ .05 with any one date left out.
- Pace and pauses hold in either direction, at *p* ≤ .005 on that side, with *p* ≤ .05
  without any one date. With 216 wrong clocks that means beating all of them.
- Pace counts as **following** only if its score 10 s later is further out than its score
  at the same moment. Pauses count as following only if the score for the 15 s after is
  further out than the score for 45 to 60 s after. Each score is against its own wrong
  clocks. Otherwise the two whales share a change, which is not a response.

Every tag is listener and partner in turn, so "before" and "after" are the same set of
moments here. None of the three can show who answers whom. A pass means coordination.

**Strongest rivals.** Timing: a click of the partner written down as the wearer's own.
It would sit at one exact delay, and we would look for that before any claim. Pace and
pauses: the same prey layer, seabed or dive stage at the same time.

## Sensitivity, measured on wrong clocks only

At a clock wrong by 200 s, 147,811 listener clicks fall in ordinary clicking within 1.5 s of
a partner click (142,655 by the full rule, corrected after the recount). Clicks on 19 March count once per partner.
The next gap differs from the last by 8 to 18 ms (robust standard deviation), with a
median gap near 0.5 s. We planted a sine-shaped adjustment to the partner's rhythm in every
listener gap, at a random wrong clock and with a delay drifting between 0.2 and 1.5 s.

| Planted change of the gap | Eight tries, timing score | Above all 216 wrong clocks |
| --- | --- | ---: |
| 1 ms | −0.06 to 0.77 | 0 of 8 |
| 2 ms | 0.23 to 0.99 | 0 of 8 |
| 3 ms | 0.95 to 2.24 | 7 of 8 |
| 5 ms | 3.66 to 4.75 | **8 of 8** |

The wrong clocks themselves have a standard deviation of 0.35, a 99th percentile of 0.88 and
a highest score of 1.35. So timing can see an adjustment of 3 ms, 0.6% of a gap, if it is
always there. It cannot see 1 or 2 ms, and a response in few clicks would be diluted.

For pace the correlation on wrong clocks is −0.0005 ± 0.013 (standard deviation), so about
± 0.035 is needed. For pauses 25.8% ± 1.4% of partner pauses are followed by a listener pause
by chance, so a change of about four points is needed.

## First run, and what was wrong with it

Scored once from commit `8a23345a`. **None of the three predictions held.** Timing
scored 0.34 (*p* .157), pace 0.08 (*p* .396) and pauses 0.46 (*p* .092, 27.8% against 25.8%).

Looking for coordination the score could miss, we asked afterwards if the listener's clicks gather at one position in the partner's rhythm. They did, 4.44 against at most
0.90 at wrong clocks (corrected after the second run, first given as 4.75 and 1.35 from an earlier version of the check). **It was an error in the data.** For about 5 minutes on
119a/b and 7 on 090a/b the lists of both tags hold the same clicks, one for one and to
3 ms, at the true clock only. One whale's clicks were written down for both.

The same runs show that **our clock for 091a/b was wrong**. They fix it five times at 2011.42 to 2011.48 s. The
codas in the table give 2000.20 s, also during the same minutes, and the tag start times printed
there differ by 2010 s. So the coda table is about 11.3 s off the click file on
one of the two tags. We cannot tell on which. (Later we could: [the click file is off, on 091a](#which-clock-is-off).) On 119a/b and 090a/b the two agree to
0.1 s. The first run is therefore void for 091 and mixed on 119 and 090.

## Second run, frozen before its score

Everything above stays, with these changes.

*Clocks.* From runs of at least eight identical gaps, 4 ms apart at most, between two tags
of one day. That gives clocks for four dates the first run could not use, 2 March 2015
(061b/c), 2018 (140a/b), 2019 in Norway (241a/b, the one pair there that
[#401](https://github.com/DenisSergeevitch/whales2human/pull/401) finds close together) and 2021 in the Azores
(215a/b), and one more tag on 19 March 2015 (078d). The runs that fix these clocks hold 20
to 893 matches each. No other offset collects more than 7. 078a, b and c share no run and keep the coda clock. We left out 248a/b, whose lists are mostly the same clicks.

*Shared clicks.* A click is doubtful if it belongs to four or more gaps that the other list
repeats to 2 ms within 2.5 s of the same moment. At the true clocks 0 to 2,319 clicks per pair
are doubtful, at wrong clocks 0 to 59 with a median of 5. Leave out every moment within 30 s of one, on both
tags, for the true and the wrong clocks alike.

*Buzzes.* Lists from 2018 on include buzz clicks. Drop clicks with a gap below 0.2 s on
either side, so that a buzz is a pause everywhere.

*Delays.* −2 to 4 s in steps of 1 s, because the pair in Norway was up to 1.5 s of sound apart.

- **Prediction 4, position.** The listener's clicks gather at one position in the
  partner's rhythm within a minute, more than at wrong clocks. The same sum as for
  timing, with 1 in place of the change. This is the measure that found the error. We
  have seen it at the true clock on 119, 078, 090 and 091 with the shared clicks in it, not on the new dates
  and not without the shared clicks.

- **Prediction 5, level.** The two whales' pace agrees at the same moment. Same score as
  for pace with the log median gap itself. A second agent, who recounted the first run from
  this page alone, proposed it. It had seen the match on the first four dates (*r* .20, above all wrong
  clocks) fading over some ten minutes. So we expect it to hold. A shared stage of the dive
  explains it as well as listening does.
- **Prediction 6, level beyond its surroundings.** The agreement at the moment exceeds the
  mean of the agreements 60 s before and after it. A shared stage of the dive changes too slowly for
  that. Nobody has seen this value.

*Decision.* Timing and position hold at *p* ≤ .01, pace, pauses and both levels at *p* ≤ .005 on one side. Each also
needs *p* ≤ .05 without any one of the eight dates **and *p* ≤ .05 on the four new dates
alone**. *p* is one plus the wrong clocks at least as far out, divided by 217. The rules on
following stay. Level alone (5) says nothing about hearing. If position holds we first look for shared clicks
that the filter missed, which would sit at one delay to within 3 ms.

*Readings the recount asked for.* Each minute counts on the listener's clock. Products of a click with itself are left out. Changes are
cut first, then centred on the clicks scored. The minute sums are added and divided by the root of
the summed squares of their own sums of squares. A pause starts at its last click. The slow measures assume 0.7 s
of delay. All this is as in the first run.

*Sensitivity, wrong clocks only.* The eight dates give 95 hours of paired recording, 30 of them on 19 March 2015 where four tags make six
pairs.

| Planted change of every gap | Timing score, eight tries | Above all wrong clocks |
| --- | --- | ---: |
| 1 ms | −0.05 to 0.33 | 0 of 8 |
| 2 ms | 0.45 to 1.06 | 4 of 8 |
| 3 ms | 0.95 to 1.78 | **8 of 8** |
| 5 ms | 2.92 to 3.90 | **8 of 8** |

Position hardly reacts to these (at 5 ms above all wrong clocks in 2 of 8). It needs the
clicks to lock for a while. Neither sees a response with two preferred positions, one in a few minutes, or a
skipped click. The recount showed that. On wrong clocks the standard deviation is 0.009 for
pace, 0.010 for pauses followed (27.0% on average), 0.020 for level and 0.011 for level beyond its surroundings.

## Run

```sh
python3 -m unittest experiments/test_next_click.py
python3 -I experiments/next_click.py "$D/clall.txt" --calibrate
python3 -I experiments/next_click.py "$D/clall.txt" --score
python3 -I experiments/next_click.py "$D/clall.txt" --calibrate exact
python3 -I experiments/next_click.py "$D/clall.txt" --score exact
```

Python 3.12 and NumPy. The file is read only, nothing is written.

## Which clock is off

Written on 21 December 2026 after the results above and before the check was run on
091a and 091b. On 1 April 2015 shared clicks put 091a 2011.47 s ahead of 091b, shared
codas 2000.24 s. The gap is 11.230 s in both exchanges, about two hours apart on the
091a clock. Three things could be wrong: the coda times of 091a, those of 091b, or the
click file.

*Edited on 22 December 2026 after the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/429#pullrequestreview-6453440371). Each exchange was
given as a span from its first shared coda to the end of its run of shared S429C clicks.
S429C has no license, so those times are withheld here. The frozen wording stays in this
file's history. Nothing else in the section changed.*

**Seen before.** The offsets, and the curves of the reference tags. An earlier
rough check, whether the wearer's own clicks fall inside its own codas, could not
decide. Hardly any coda comes close enough to the wearer's own clicks. For 091a and
091b no shift of 11.23 s in either direction makes them collide.

**Check.** The motion sensors are a third record. Foraging whales move in a typical
way around a pause in their clicks. [click_clock.py](click_clock.py) takes the change
in acceleration from 60 s before to 60 s after the last click before each pause of 4
to 30 s below 200 m, and the same for the first click after it. It compares the mean
curves of a tag with those of the other tags at lags up to 20 s.

**Reference.** 21 tags with at least 60 such pauses, without 091. 20 of them match
best within 3 s of zero, and all 21 match better at zero than at 11.23 s in either
direction. The exception is 061a, at 7.1 s.

**Rule.** If the codas are right on both tags, the click file must run 11.23 s late on
091a (movement at −11.23 s) or 11.23 s early on 091b (movement at +11.23 s).

- Both tags best within 3 s of zero, and fewer than 5% of 200 resamples of the pauses
  within 3 s of those two shifts: the click file is cleared, and the coda times of
  one of the two tags are off.
- One tag best within 3 s of its shift, and fewer than 5% of resamples within 3 s of
  zero: the click file is off on that tag, and the coda times stand.
- Anything else: undecided.

This cannot tell which of the two tags has the wrong coda times. We report the first
audio file and the later ones apart, because a slip can start at a file change.

**Outcome.** Scored once from commit `4f09f364`. 091b fits best at −0.4 s, with 99% of
resamples within 3 s of zero. 091a fits best at −12.4 s, with none within 3 s of zero
and 52% within 3 s of −11.23 s. By the rule the click file is off on 091a and the coda
times stand. The match on 091a at −11.23 s is .27, weaker than on the reference tags at
zero (.44 to .87). Only 27 pauses come before the first file change, too few to tell.

**After the score** we looked for the cause and found it. The sensor record of 091a
skips 11.2 s at 6,431.8 s (`--missing`). The same search showed a skip on
078c at 16,345.6 s, 9 to 15 s long depending on the fit. The clocks of 078a, b and c come from codas before it, those with
078d from shared clicks after it. We first put
11.23 s back on 078c and called the result corrected. It was not. That length is measured on
091a, on 078c it is only known to a few seconds, and timing and position need better than that.
`next_click.py --score known` leaves out the stretches without a measured clock instead. No
verdict of the second run changes. The sensitivity was measured again on the same stretches.

A second agent then answered the same question from the raw files with its own code and
without our answer. It found the same tag, moment, size and sign, and a skip of 10 to 17 s
on 078c. It also found that the codas of 091a and 091b fit the sensors of their own tags.
