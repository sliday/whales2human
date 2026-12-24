# T-1229 · When one whale falls silent, does the other stop hunting sooner?

**Perhaps by about a minute, and we do not count it as shown.** Two sperm whales hunt at depth
and one stops clicking. On seven dates the other then ended its own clicking 1.3 minutes sooner
than it did with the companion's clock moved. That passed the rule we had written down (p = .038).

**Part of that gain is our own doing.** Whales often begin a dive together. So one tends to fall silent late in the other's
dive, where our forecast runs too long. With the clock moved the stop falls earlier in the dive, where it does not.
We shuffled each whale's own dives over its real dive starts, so that nobody could respond, and the test still showed
0.3 minutes. Two fairer comparisons leave 0.8 to 1.2 minutes, which could be chance (p = .08 to .15).

*Added 2026-12-24:* [four whales of another sea](companion-done.md) also ended a hunt sooner once a near companion had finished, by 1.4 minutes in the band below (p = .004), 0.5 to 1.1 with stricter chances. The band was not special there, and there was no sound.

**There is a lead for new recordings.** The gain sits in dives the two whales began 3 to 15 minutes apart. There the listener
ended almost 6 minutes sooner than in its other dives. Closer or further apart we see nothing. We found this split after the score, in 12 cases,
and whales that like to come up together would do the same without listening for a silence.

*Added 2026-12-24:* [three more pairs](three-more-pairs.md) with this band named in advance ended a hunt 2.6 minutes sooner (p = .038), in five cases. Leave out one case and p runs from .03 to .12. No whale stopped within seven minutes of the silence.

**Follow-up.** [Silence or a shared schedule?](silence-or-schedule.md) scored the 3 to 15 minute band before and after the stop, with one new date. Unclear. Some dive starts in the click table may be the other whale's clicks, and the answer depends on them.
[Does a whale wait at the surface?](../failed/companion-wait.md) No. Its stay is not longer while the companion still clicks below.

@gulldan with Claude · [plan and definitions](../../experiments/companion-stop/plan.md)
· [first commit, before any score](https://github.com/gulldan/whales2human/commit/501328b834e310cae4205494d6cbaaa953444ef5)
· [full output](../../experiments/companion-stop/output.txt).
Exploratory. Every date had been used in this repository before.

## The bet

A hunting whale clicks about twice a second, and a whale in range can hear those clicks end.
[#180](../failed/gulf-click-clock.md) had looked at three such moments. Check D3 of
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) looked at the next two minutes only
and had 19 cases where it needed 20. We asked about the whole rest of the hunt.

A stop is the last click of a companion's hunting dive, at 100 m or deeper, followed by eight silent minutes.
The listener is the other tagged whale, at least five minutes into its own hunting dive, deep and not climbing.
We forecast how long its dive will last from its earlier dives and one average dive of 44 whales tagged alone.
Then we ask if the real end comes sooner.

## What happened

Minutes from the forecast end of the dive to the real one. Negative means sooner.

| Date | Cases | True clock | Moved clocks | Difference | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2002-09-11 Gulf of Mexico | 8 | −0.8 | +3.5 | −4.3 | .056 |
| 2014-04-29 Dominica | 6 | +0.7 | +1.5 | −0.8 | .37 |
| 2015-03-02 Dominica | 3 | −3.2 | −0.9 | −2.3 | .055 |
| 2015-03-19 Dominica | 10 | +0.2 | −0.2 | +0.5 | .64 |
| 2015-04-01 Dominica | 5 | +0.2 | −0.5 | +0.7 | .75 |
| 2018-05-20 Dominica | 5 | −2.4 | +0.6 | −2.9 | .023 |
| 2021-08-03 Azores | 6 | −2.1 | −2.4 | +0.2 | .56 |
| **Mean of these seven, which decide** | **43** | **−1.0** | **+0.2** | **−1.3** | **.038** |
| 2010-08-10 Azores, clock known to a minute | 5 | +0.3 | −0.9 | +1.2 | .73 |
| 2010-08-16 Azores, clock known to a minute | 7 | −1.5 | −1.5 | 0.0 | .49 |

| Step of the [frozen rule](../../experiments/companion-stop/plan.md#decision) | Result | |
| --- | --- | --- |
| Sooner on measured clocks, p ≤ .05 | −1.3 min, p = .038 | passed |
| The three dates D3 did not score lean the same way | −1.0 min, p = .17 | passed |
| Dives begun three minutes apart, p ≤ .10 | −1.6 min, p = .025 | passed |
| Sooner without any one date | −0.8 to −1.6 min | passed |

By the plan this reads "supported on reused recordings". We hold it lower than that, for the reasons below.
**The second step was weaker than it looks.** 2002-09-11 sits in both sets, and it carries that step alone.
The two dates that only that step adds show nothing.

## Trying to break the answer

Everything here was [chosen after the score](../../experiments/companion-stop/checks.py).

- **Shuffled dives.** Each whale keeps its real dive starts, and its own complete dives come in a random order. What the two whales
  share in timing stays, and nobody can answer anybody. The real listeners ended 0.8 minutes sooner than the shuffled ones (p = .10), and
  1.1 minutes sooner in dives begun three minutes apart (p = .13). The plan's own test gave p ≤ .05 in 7.5% of 2,000 such worlds.
  It passed all four steps in 4% of them and did as well as our result in 6%.
- **Where the tilt comes from.** With the clock moved, listeners up to 25 minutes into a dive outlast the forecast by 0.8 minutes, and those
  past 35 minutes fall 1.6 short of it. The late ones are 23% of the real cases and 7% of the moved ones.
- **Same whale, same minute.** No clocks moved. We take all dives of the listener that were still going at the minute
  the companion stopped, and ask if the one with the stop ended sooner than the others. It did, by 1.2 minutes (p = .08, 40 cases), and by 1.0
  with each dive set against its own forecast (p = .15). With the two nominal clocks added, 1.0 and 0.7 (p = .10 and .20).
  The version with forecasts finds a planted reaction in 39% of trials if one listener in ten follows, 70% for two in ten and 90% for three.
  **So a strong habit of following is unlikely, a weak one stays possible.**
  Our first version wrongly left out three cases and gave 1.0 and 0.7 minutes (p = .12 and .23).
  "All dives" here means only those that pass the exclusions for cases, such as doubtful clicks and air-gun hours. With every complete dive still going, the
  [maintainer's recount](https://github.com/DenisSergeevitch/whales2human/pull/1229#pullrequestreview-6457760304) gives 0.8 minutes (p = .17), and 4.7 (p = .005) for the lead below.
- **No rush to stop.** Three of 36 listeners ended within about two minutes of the companion. Their other dives predict 4.6.
  The plan's side count looks better, 12% against 3% with moved clocks (p = .02), because real stops come later in the dive.
- **Another moment gives as much.** When the companion *begins* a dive, the listener goes on 1.5 minutes longer than with moved clocks.
  A gap of this size needs no silence.
- **A few dives carry it.** 23 of 43 listeners ended sooner than forecast, no more than with moved clocks.
  With each case capped at five minutes p is .059. Without 2002-09-11 it is .14. Taking out one case lifts it above .05 for 9 of the 43.
- **How we count.** Other weights, a silence of 5 or 12 minutes, starting ten minutes into the dive or a minute of error in the 2002 clocks
  give p from .022 to .048. An average dive over whales and not over dives gives .060, every case weighing the same .059.
  Letting moved clocks with one or two cases in gives .090. Keeping only those with nearly the true number of cases gives .003.
  All nine dates together give .072.
- **Recount.** A second agent wrote its own [program](../../experiments/companion-stop/recount.py) from the plan, without seeing our code or numbers. It finds
  the same 43 cases, the same score on every date and p = .040. It also found the tilt described above.
- **One whale on both lists.** A companion's list could hold the listener's own clicks. On the dates without shared-click clocks we find at most
  5 matching runs at one offset, against 11 to 542 where it does happen. Where it happens, we left out a minute on either side.
- **Slips in the frozen plan.** They change no number. The clocks of tags a, b and c on 2015-03-19 come from codas both tags recorded, not from shared clicks.
  Nine codas on a and c and four on b and c in [S19A](../../SOURCES.md#s19a-retagged-deployment) give the same offsets to 0.01 s. Four of the five listeners "beside a doubtful click" are in fact
  on the wrong side of the clock jump that day. The forecast error runs from −0.78 to +0.24 minutes over all minutes of the dive, and the plan quotes nine of them.

## The lead

| The two dives began | Against the listener's other dives | p | Against shuffled dives | p |
| --- | ---: | ---: | ---: | ---: |
| under 3 minutes apart | +0.5 min, 12 cases | .68 | −0.5 min, 13 cases | .34 |
| **3 to 15 minutes apart** | **−5.7 min, 12 cases** | **.003** | **−3.6 min, 13 cases** | **.014** |
| 15 minutes apart or more | −0.1 min, 16 cases | .46 | −0.3 min, 17 cases | .38 |

Seven of the 12 listeners in the middle row were on the shortest of all their dives that had lasted to that minute. Chance gives 2.9 (p = .01).
No single date carries the row, and borders anywhere from 1 to 5 and from 10 to 20 minutes leave 2 to 6 minutes.
The companion's own dive was of its usual length.

It is a lead and no more. The border at 3 minutes was in the plan, the one at 15 was not. With three rows to choose from,
8% of the shuffled worlds have one that does as well. With the planned border alone, dives begun 3 minutes apart or more give 2.9 minutes
against the listener's other dives (p = .01) and 1.8 against shuffled ones (p = .04). A single case on 2015-03-02 is the whole difference
between that 1.8 and the 1.1 above, where a date needs three cases.

One guess would fit. A whale that went down a little later may cut its dive short to be at the surface with its companion. If they went down together there
is nothing to cut, and after 15 minutes the gap is too wide. Whether it goes by the silence, by codas or by habit, this table cannot tell.

## What this does not say

- Nothing about shared prey. Both whales may leave a patch when it is spent.
- Nothing about Norway. On the 2019 pairs whales click almost up to the surface, so there was no silence at depth to test.
- Nothing about whether the listener heard the stop. We know sound passed between the whales on each of the seven deciding dates, not at that moment.
- The 2002 clocks are a [fit made after its own accuracy test had failed](../failed/gulf-tag-depth-clock.md). It still puts each tag's depth within
  2–4 m on the half of the day it was not fitted to.
- A stop is known only after eight minutes of silence. This is a link, not a live forecast.

## What would settle it

New paired tags on one measured clock. Score each listener against its own other dives at the same minute, not against moved clocks.
Name dives begun 3 to 15 minutes apart in advance and keep the others as the control. Scaled from the shuffled dives, roughly 10 new paired dates
would show the lead four times out of five if it is as strong as it looks, and about 35 if it is half as strong.
More tests on these ten dates will not help.

Data: [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques and colleagues, no licence stated, read for local
analysis, no rows included. The clocks come from @lazarevtill's [#429](https://github.com/DenisSergeevitch/whales2human/pull/429),
[#996](../failed/gulf-tag-depth-clock.md) and [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins).
