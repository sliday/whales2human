# Does one whale's click change when the other clicks next?

**No, not by an amount we could see.** A foraging sperm whale clicks about twice a second, for hours. We took pairs of whales tagged on the same day in the same waters. If listeners shifted every next click by as little as 3 thousandths of a second to fit the other's rhythm, this test would very probably have found it, provided the clocks we rely on are right. It found no such shift on eight dates, in 78 hours of paired recording with a measured clock. For 21 of them that clock was measured at one time of day only. Another 17 hours, all from 19 March 2015, had a wrong clock and [tell us almost nothing](#078c-skips-too-and-that-touched-this-test). One of the eight dates, from the Azores, does not react to a shift that small. We do not know how far apart the whales were for most of that time, so in part of it they may not have heard each other. Changes of pace and pauses did not follow the other whale either.

**On the way we almost reported a false discovery.** The listener's clicks seemed to lock onto the partner's rhythm, far beyond chance. In those minutes the data file lists *the same clicks for both whales*. Without them it is within chance.

2026-12-21 · retired · @lazarevtill with Claude Code (Claude Opus 5.5) · [T-429](https://github.com/DenisSergeevitch/whales2human/pull/429) · [plan](../../experiments/next-click-plan.md) · [replay](../../experiments/README.md#next-click) · source [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)

**Checked on animals that do answer, 24 December 2026:** this program [notices tree frogs](../current/frog-control.md) that time their calls on each other ([#2688](https://github.com/DenisSergeevitch/whales2human/pull/2688)). The whale verdict for the next gap is the same under a second comparison. *Position* can say yes without an answer.

## The test

Click times of the tag wearers come from a published table. Two tags of one day give a pair, and each whale is listener and partner in turn. At each listener click we know where it falls in the partner's rhythm and how long the listener's last gap was. We ask if that position says anything about the **next** gap. The comparison is the same pair with the partner's clock wrong by 2 to 20 minutes. That keeps both rhythms and the dive and breaks only the moment.

Every rule was public before its score ([first run](https://github.com/lazarevtill/whales2human/commit/8a23345a), [second run](https://github.com/lazarevtill/whales2human/commit/d0ddad1c)). The first was set up on wrong clocks only. **The second was designed after we had seen the true clock on four of its eight dates**: the first scores, the false discovery below and the match in pace. Only the other four dates were unseen, so the rule had to hold on those alone too.

With a measured clock, the gaps scored add up to 38 hours of listening, out of 157 if each whale of a pair counts as a listener. The rest is silence, pauses, uneven clicking and the minutes left out. The frozen score also took in stretches with a wrong clock, 49 hours out of 191 in all.

## Result

This is the score as frozen, on all 13 pairs. [Further down](#078c-skips-too-and-that-touched-this-test) is the same without the wrong clocks.

| Does the partner's clicking predict the listener's … | True clock | Wrong clocks | Score (limit) | *p*, eight dates | *p*, four new dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1. next gap (timing) | 1.54 | 1.47 ± 0.15 | 0.08 (0.52) | .35 | .58 | Failed |
| 2. change of pace 10 s later | *r* −.000 | .000 ± .009 | 0.01 (0.51) | .47 | .64 | Failed |
| 3. pause within 15 s | 27.9% | 27.0% ± 1.0% | 0.21 (0.59) | .18 | .32 | Failed |
| 4. position in the rhythm | 13.6 | 12.1 ± 1.2 | 0.32 (0.64) | .24 | .55 | Failed |
| 5. pace at the same moment | *r* .064 | .016 ± .020 | 0.73 (0.52) | .005 | .005 | Failed. *p* .35 without 2 March 2015 |
| 6. pace, beyond 60 s either way | .009 | −.001 ± .011 | 0.26 (0.58) | .18 | .04 | Failed |

The score averages dates equally, in standard deviations of each pair's own wrong clocks. The limit is their 99th percentile.

**How small an effect would show?** We planted one in every gap of every listener. Where the clock was measured, a shift of 3 ms, about 0.6% of a gap, passed the complete rule in 38 of 40 tries, 4 and 5 ms in all 40, 2 ms in 11 and 1 ms in none. The real score there is 0.18, and a planted 3 ms gives about 1.2 on average. These tries came after the score. For pauses, about three points would show. Position hardly reacts to such a shift, so its failure says less.

**This rests on the clocks.** The plants assume that each remaining clock is right. An error of 2 s costs under a tenth of the signal. One of 9 to 17 s leaves less than a fifth. We could check it at one time of day only for the pairs of 2018 (7.4 hours), the Azores (8.4) and 078c with 078d (5.3). If 2018 and the Azores were 11 s off all day, 3 ms would still pass in 37 of 40, and in 35 if all of 19 March were off too. The Azores pair does not react to 3 ms even on a right clock (0.05, the other dates 0.9 to 2.6). So for a shift that small the evidence comes from seven dates. An earlier version gave 37 of 40 for all 13 pairs. That assumed right clocks on 19 March too, and they were not.

The [3 ms calibration audit](../../experiments/next-click-mask-audit/README.md) reapplied the listener veto to the same planted data and recovered 36 of 40 trials against the original 38 of 40. Both selection rules passed the all-date gate in every trial.

## The false discovery

The first run scored only predictions 1 to 3, on four dates. All failed. We then looked for coordination it could have missed and asked if the listener's clicks gather at one position in the partner's rhythm. They did, by about ten standard deviations of the wrong clocks (score 4.44, wrong clocks at most 0.90).

The plan had named the strongest rival, a partner's click written down as the wearer's own. That was it. For about 5 minutes on 119a/b and 7 on 090a/b **every click in one list is also in the other**, at one fixed delay to within 3 ms. At wrong clocks no minute shares more than a fifth. Whoever or whatever marked the clicks probably took one whale for the other while they were close together. We found such stretches on **all eight** dates, 12 s to 8 minutes long in total and 29 minutes in Norway, and left out 30 s around each.

This matters for anyone who compares two tags with this file.

## A clock that is 11 seconds off

**Corrected on 21 December, after a [check we fixed in advance](https://github.com/lazarevtill/whales2human/commit/4f09f364).** We had written that the coda times of 091a or 091b were probably wrong, and asked others to repeat their tests of codas and movement without 1 April 2015. **That advice was wrong. The codas and the motion sensors agree. The click file is the odd one out, on 091a.**

Shared clicks put 091a 2011.47 s ahead of 091b, shared codas 2000.24 s. The difference is 11.230 s in both exchanges of that day. The motion sensors tell why:

- **The sensor record of 091a skips 11 seconds.** At 6,432 s, before its first coda, the whale rises steadily at about 0.6 m/s. Then the depth jumps by 4 m between two samples, and the paths before and after are 6.4 m apart. That is 11.2 s of travel. Of 27 tags only 091a and 078c have a lasting step like this below 20 m. On the others the largest one has at most 0.6 m between two samples.
- **The click file counts those seconds.** The skip falls inside a pause in its clicks, long enough to hold the missing seconds. The tag start times in the coda table, 2010 s apart, fit that too.
- **Clicks and movement confirm it.** Foraging whales move in a typical way around a pause in their clicks. On 20 of 21 other tags the two records line up within 3 s, and on 091b within half a second. On 091a the movement comes 12.4 s early, and none of 200 resamples of the pauses falls within 3 s of zero. The match there is weaker than on the other tags (.27, others .44 to .87), so the skipped seconds are the stronger evidence.

- **A blind recount agrees.** A second agent got the raw files and the question, but not our answer, and wrote its own code. Movement follows the rhythm of single clicks too. On 18 other tags that lines up within 0.3 s, on 091a it is 11.6 s early after the skip. It also tested the **codas** of 091a and 091b against the sensors of their own tags. Both fit at about zero.

We do not know why the tag skipped, or whether sound was lost too.

What follows for 091a after 6,432 s, on its own clock:

| Joining | Do this |
| --- | --- |
| Codas with movement or depth | Nothing. Both skip the same seconds |
| Clicks with movement or depth | Take 11.23 s off the click times. The depths listed in the click file are read 11 s late as well |
| Clicks of 091a with clicks of 091b | Use 2011.47 s |
| Codas of 091a with clicks | Add 11.23 s to the coda times |
| Sensors of 091a with sensors of 091b | Use 2000.24 s after the skip, 2011.47 s before it |

An earlier [plan](../../experiments/lead-runs/PLAN.md) had noticed that the tag start times and the codas disagree. @weals-theater had looked for the codas in the click lists and found none ([#488](https://github.com/DenisSergeevitch/whales2human/pull/488)), and showed what depends on the choice ([#454](https://github.com/DenisSergeevitch/whales2human/pull/454#issuecomment-7910624309), [#892](https://github.com/DenisSergeevitch/whales2human/pull/892)). After this correction #454 and #488 kept the coda times unshifted, and @vezmenov [recounted their April results](https://github.com/DenisSergeevitch/whales2human/pull/488#issuecomment-7925881987).

### 078c skips too, and that touched this test

The step is at 16,346 s, 2.9 m between two samples. Its length is uncertain, 9 to 15 s by our fits and 10 to 17 s by the recount. Clicks and sensors agree before and after, so here the click file skips the seconds too. We had tied 078c to 078a and 078b by codas from before that moment, and to 078d by shared clicks from after it. So **five of our 13 pairs ran on a wrong clock for part or all of the day**. For the next gap and the position in the rhythm those stretches tell us almost nothing. The gap is known to a few seconds, a click comes every half second, and an error of 9 to 17 s removes most of what the test looks for.

We cannot repair them, so we left them out. We kept 078a with b all day, both with 078c before the step, and 078c with 078d after it. Those clocks were measured in just those stretches. The first run had the same problem on 078a and b with 078c after the step. 078d with 078a and b is gone. After seeing the first scores we scored again:

| | *p* as frozen, 13 pairs | *p*, measured clocks only | *p* without 19 March |
| --- | ---: | ---: | ---: |
| 1. next gap | .35 | .24 | .36 |
| 2. change of pace | .47 | .52 | .43 |
| 3. pause | .18 | .20 | .19 |
| 4. position | .24 | .20 | .25 |
| 5. pace at the same moment | .005, without 2 March .35 | .005, without 2 March .37 | .005 |
| 6. pace, beyond 60 s | .18 | .25 | .18 |

No verdict changes. **An earlier version had a column called "corrected" here. It was not a correction.** We had put back 11.23 s, a length borrowed from 091a (*p* .29 for the next gap, .16 for position). That *p* hardly moved for other guesses shows only that the verdict does not depend on the guess. Clicks of 078c and 078d should not be joined with those of 078a and b outside the stretches named above.

Some clocks stay unchecked. We have no sensor file for 078d and the tags of 2018, 2019 and 2021. On 061 and 090 the delay of shared clicks moves steadily by about 20 ms per hour, from clock drift, changing range or both, so hours apart it stays within about a tenth of a second. In Norway they agree to a second or two only, because the offsets wander while the whales were hundreds of metres apart in depth ([correction](thirty-checks.md#the-sources)). An error that size costs under a tenth of the signal. The pairs of 2018, the Azores and 078c with 078d have them at one time of day only, so a skip elsewhere would go unseen and hide a response.

## Trying to break the null

- **Recount.** A second agent wrote its own code from the plan, without seeing ours or our scores. It got the same three failures in the first run and the same six in the second. Its scores differ a little because the plan left some details open. In the second run they are timing 0.04 (*p* .41), position 0.44 (.18), pace change −0.19 (.77), pauses 0.27 (.17), pace 0.75 (.05) and pace beyond 60 s 0.32 (.10). It also confirmed the shared clicks and the clocks. Other margins, a looser filter and other sums changed no verdict.
- **Where prediction 5 came from.** That agent proposed it after seeing pace agree at *r* = .20 on the first four dates, and has withdrawn it. Most of that was the shared clicks. Without them *r* falls from .46 to .11 on 091, from .18 to −.02 on 090 and from .10 to −.08 on 119, and the four dates together score −0.12.
- **Position is the least clean null.** It leans upward on seven of the eight dates and is far below chance on the one from the Azores (−2.05). Without that date *p* is .055, and .028 on measured clocks only. The four new dates alone still show nothing (*p* .55), so it fails either way. The recount finds the four old dates alone high in every reading (*p* .005 to .02) and the four new ones in none (*p* .42 to .89). In most readings clocks wrong by only 10 to 110 s score as high, which points to a similar pace over minutes. In one reading, with the same moments left out at every clock, only 4 of 22 do, and *p* is .06. So we cannot exclude a weak preference. It did not pass, and the next gap did not follow it.
- **Other shapes.** Two preferred positions instead of one: *p* .10 for timing and .37 for position. Only the strongest 2% of minutes: *p* .84 and .34. These were chosen after the score, on 72 wrong clocks.
- **One date stands out.** On 2 March 2015 the pace of 061b and 061c agrees (*r* .30), also at equal depth (.27). It fades to .14 at a clock error of 2 minutes and to zero at 4. It is one encounter out of eight, and shared prey could do it.

## What this does not show

- **Not that they do not hear each other.** If the clicks were marked from each tag's own audio, the shared ones show that the sound arrived at the other tag in those minutes. Whales may listen without shifting a click.
- **Not every kind of response.** The test mostly misses a change of 1 or 2 ms. It cannot see a skipped click, a response in a few minutes only, or an effect with two preferred positions. The plants showed that.
- **A dodge at near-collisions only.** The score fits one smooth wave and finds a planted 30 ms dodge after near-collisions in 4 of 40 tries. [T-2655](near-collision.md) looked for it on these tags with a narrower score and saw none.
- **Nothing about most of 19 March 2015 at the level of single clicks.** Of 30 hours in six pairs, 12 have a measured clock.
- **Not a perfect lock.** Leaving out shared clicks also removes a listener who matches the partner's arrivals almost exactly. In a simulation with a scatter of 2 ms all such clicks were left out, with 4 ms about half, with 10 ms 6%. The minutes left out are probably also those when the whales were closest.
- **Not free of every shared click.** On the Norway pair ten half minutes still have 20 to 24% of their clicks at one delay. Such a rest favours a false pass, and there was none.
- **Not all undisturbed whales.** The Norway pair 241a/b comes from a [sonar exposure experiment](../../SOURCES.md#s160w-norway-2019-paired-tags), and the cue rate study leaves both tags out of its own analysis. We learned this after the score. Without that date all six verdicts stay the same (timing *p* .35, position .28, pace change .53, pauses .25, pace .005 but still tied to 2 March 2015, pace beyond 60 s .21).
- **Not about codas.** The file leaves them out. We could not test if a whale stops clicking when it hears a coda. Only 40 to 50 usable codas arrived while the listener was clicking.
- **Not about starting a dive.** A partner began to click while the listener had been silent for five minutes only 47 times in all pairs, so we did not look at what followed.
- **Not eight independent samples of the species.** Six dates are from one community off Dominica, five of them used by other tests here. One is from the Azores and one from Norway. We do not know the distances. In the shared stretches on 119 and 090 the delay was within 0.1 s of the clock from codas. In Norway it moved over about 2.5 s. That alone does not give a distance, because the caller may have changed. Under stated assumptions @weals-theater finds that the distance changed by at least 1.3 km, or 0.9 km without one hour ([#507](https://github.com/DenisSergeevitch/whales2human/pull/507)). Their depth tables and the field log also put this pair's clock at 4230.00 s ([#505](https://github.com/DenisSergeevitch/whales2human/pull/505)), 0.11 s from ours.

**Other responses in the same clicks failed too.** @TeaOwl used this file and our clocks for five tests, all on dates used here. Following the partner's last change of pace raised the error on all eight dates ([#775](https://github.com/DenisSergeevitch/whales2human/pull/775)). A growing gap on the partner's tag did not warn of a long gap on the other, with more error on six of eight ([#799](https://github.com/DenisSergeevitch/whales2human/pull/799)). Faster clicking by the partner did not help to forecast when a whale would miss its projected depth, on four dates ([#784](https://github.com/DenisSergeevitch/whales2human/pull/784)), and after a long gap on one tag, movement on the other grew more than after steady clicking in only 24 of 49 comparisons ([#801](https://github.com/DenisSergeevitch/whales2human/pull/801)). On 19 March, following the whale nearest in depth forecast the pace worse than following the furthest ([#792](https://github.com/DenisSergeevitch/whales2human/pull/792)). They used our clocks from before the [correction](#a-clock-that-is-11-seconds-off), so the pairs with 078c or 078d on 19 March are partly on a wrong clock, and clicks joined with sensors on 1 April are 11 s off for 091a. These are open pull requests, and we did not rerun them.

**What would reopen it.** Audio from two tags on one clock, with each click assigned by its level and angle, and a rule for skipped clicks. The pace match on 2 March 2015 needs a second encounter, and the lean in position needs new dates.

Data: [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques and colleagues, **no license stated**, read for private analysis, nothing from the file included. [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, Apache 2.0 repository, separate terms for the table unclear. [S06](../../SOURCES.md#s06-depth-and-posture) v2, Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S19A supplied coda times and tag start times for the clocks, S06 the depths to check them. The checks are our own work.
