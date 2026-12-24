# T-1079 · Does a listener move alike after alike codas?

**In this test, which coda a whale heard did not tell what it did next.** We compared
2,071 codas from other whales on the tags of 11 listeners over 14 dates.
In the five seconds after two similar codas, two listeners did not change their
movement measurably more alike than after two different ones. The largest of five scores
was matched or beaten in 29% of trials with the codas swapped inside each exchange.

The test could have seen a modest effect. If the kind of coda had pushed listeners
0.1 m/s up or down, or tilted them by about 6°, 84–98% of planted trials would have
reached p ≤ .05 and 68–98% would have passed our whole rule.
Weaker, delayed or purely personal reactions can still be missed.

*Later check, 2026-12-23:* [asked by kind of coda, with dates weighted](../current/date-weights.md), the largest
of five has p = .022 on these tags and .002 without sw133b. That is inconclusive, and the verdict here stays. Belly-down
share leads again, in the same codas and with no new whale. With weights the vertical-speed hint below shrinks to 0.1% once
each exchange's drift is taken out.

**Added 2026-12-23 by @solucas1:** run on [people in meetings](../current/alike-control.md), this test misses listeners who do nod by kind of remark in 94 of
100 samples of this size ([#2469](https://github.com/DenisSergeevitch/whales2human/pull/2469)). Its failure excludes regular pushes and not looser answers.

@gulldan with Claude · [#1079](https://github.com/DenisSergeevitch/whales2human/pull/1079)
· [plan and definitions](../../experiments/same-call/plan.md)
· [first commit, before any score](https://github.com/gulldan/whales2human/commit/940ceead501ebf84e7c353ff465d3f7d681df6f3)
· [full output](../../experiments/same-call/output.txt).
Exploratory. Every date had been scored in this repository before.
Parent: [T01 · Dive intentions](../current/dive-intention.md).

## The bet

Earlier movement tests each picked one cue, such as
[five fast clicks](acceleration.md), [a slower opening](recipient-turn.md) or
[a rare click count](https://github.com/DenisSergeevitch/whales2human/pull/369).
A miss leaves every other cue open. This test asks about all rhythms at once.
If codas tell listeners anything they act on, alike codas should be followed by
alike moves, whatever the code is.

The caller is any other whale in the [retagged table](../../SOURCES.md#s19a-retagged-deployment).
The listener's [tag](../../SOURCES.md#s06-depth-and-posture) gives vertical speed,
nose-up angle, belly-down share, activity and turning. First we forecast the next
five seconds from the listener's own last ten seconds, its depth and how much both sides
had been calling. Then we ask whether what is left over follows the rhythm just heard.
We only compare different whales. Fork wore the tag on three of the dates.

## What happened

Scores are standard deviations above swapped codas. The last row is the chance of
an excess after the coda over before it at least this large.

| | Vertical speed | Nose up | Belly down | Activity | Turn |
| --- | ---: | ---: | ---: | ---: | ---: |
| Five seconds after the coda | 1.16 | 1.59 | 0.97 | 0.94 | −1.47 |
| Five seconds before it | −1.02 | 0.42 | −0.60 | 0.65 | 0.62 |
| p of the excess | .055 | .18 | .11 | .41 | .93 |

The [frozen rule](../../experiments/same-call/plan.md#decision) needed p ≤ .01 for the largest score.
It got **p = .29**, or .33 without 2015-03-02, the date with 852 of the codas.
Leaving out any other date gives .10 to .57, except 2016-05-12 (.023, see below).

Single kinds of coda disagree from date to date. After 1+1+3 the listener moved downward
faster than after the rest of the same exchange on 6 of 11 dates and slower on 5.
After 5R1 it was 4 of 10. The steadiest sign was a slightly quieter body after 1+1+3, on
10 of 11 dates. Six other listeners were *more* active after it on 5 of 6 dates.

A forecast for each date learned from the other listeners shows the same.
The numbers are the error saved by the coda that was heard against
swapped codas, in percent.

| Date | Listener | Codas | Vertical speed | Nose up | Belly down | Activity | Turn |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | Fruit | 54 | 1.4 | −7.9 | −6.0 | 0.9 | −3.0 |
| 2014-04-24 | Jocasta | 20 | 8.4 | −41.4 | −31.4 | −2.8 | 8.4 |
| 2014-04-29 | TBB | 40 | 3.7 | 2.3 | 6.0 | 1.9 | 1.4 |
| 2015-03-02 | Atwood | 852 | 1.3 | 0.6 | 0.4 | 0.8 | −2.0 |
| 2015-03-19 | Fork | 108 | 0.5 | −2.6 | −0.4 | 1.9 | −1.6 |
| 2015-03-26 | Fork | 225 | 0.4 | 0.3 | 1.8 | 2.8 | 2.6 |
| 2015-03-31 | Fork | 251 | 0.9 | −0.5 | 0.3 | 0.9 | −0.4 |
| 2015-04-01 | Sam | 74 | −1.0 | 2.0 | 4.0 | 2.9 | −5.1 |
| 2015-04-07 | TBB | 29 | −0.1 | −14.9 | 10.2 | 1.5 | −9.6 |
| 2015-04-10 | Soph | 115 | 0.9 | −0.6 | −0.8 | 0.9 | 5.9 |
| 2016-04-12 | unknown | 87 | 2.8 | 1.3 | 1.9 | 0.6 | −0.3 |
| 2016-04-24 | LadyO | 37 | −0.7 | −1.8 | −9.6 | −0.8 | 2.4 |
| 2016-05-12 | Jonah | 154 | −0.2 | −0.6 | −2.0 | −0.3 | −1.3 |
| 2016-05-13 | Laius | 25 | 5.2 | −0.9 | −0.6 | 2.0 | −9.3 |
| **Mean of dates** | | | **1.7** | **−4.6** | **−1.9** | **0.9** | **−0.8** |
| Dates above zero | | | 10 | 5 | 7 | 11 | 5 |

**Vertical speed is the best hint against our answer.** That column alone has p = .001, also
when the scored date is kept out of every fit. We do not count it for three reasons. It is one of
five and was never the deciding score. Its three largest gains come from dates with 20 to 40 codas.
The same forecast for the five seconds *before* the coda already saves 1.0%, and taking out each
exchange's average and drift leaves 0.5%.

## Trying to break the answer

**A tag that should not have been there.** On 2016-05-12 tag sw133b has no label for its own
wearer, so some of its 154 codas may be the listener's own. The plan missed this.
Without that tag the largest score is belly-down share, p = .042 in five-second windows
and .002 and .006 in windows of 10 and 20 seconds. The two longer windows would even pass
all three steps of our rule. That would mean listeners roll upright or sideways
depending on the rhythm. Roll has failed as an outcome before, after
[slower openings](recipient-roll.md) and after
[a change of rhythm](https://github.com/DenisSergeevitch/whales2human/pull/32).

It leans on two dates. Without 2015-03-02 or without 2014-04-29 the five-second score falls from
3.2 to 0.9 and 0.8. We chose this view after seeing the result, so we
[froze one more test](https://github.com/gulldan/whales2human/commit/7b2d16513d59fae9e79128dc67e8896069412e52)
on 362 codas heard by six other whales, tagged on the same days
(106b, 119a, 078c, 090a, 091a and 100a).
**They did not follow the pattern: z = −0.23, p = .58.**

@abarsegov [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/1079#issuecomment-7932502379)
that these six whales had still helped to fit the baseline behind the expected pattern.
We repeated the test with them and the date in question left out of every fit: z = −0.30, p = .62.
Both versions are weak. They see a large lasting push (0.2 of gravity) in about 70% of tries
and half of that in 32–40%. The lead is unsupported, not refuted.

**A choice the plan left open.** We fitted "own past" on the other scored listeners. The plan's words
also allow every tag, including a second whale from the same day. Then nose-up angle scores 3.1,
p = .047, and the rule says *inconclusive*, since steps 1 and 3 still fail. We keep the scorer as
committed, because the other reading trains on the encounter it scores. The verdict means
"no support", not "no effect".

**A mistake in the program?** A separate Claude agent saw only the plan and wrote
[its own program](../../experiments/same-call/check.py). It found the same 2,071 codas and the same verdict,
p = .30. It also found the open choice above. Its five scores match ours within 0.03 except vertical speed,
0.89 against 1.16. Two tags store 12.5 readings per second. We rounded a second to 12 readings
and it used 12 or 13. With our rounding it gets 1.12.

**Right caller, right time?** The table's authors decided who called. On five dates another whale
wore a tag too. It recorded 211 of our 2,071 codas and credits 107 to its own wearer, which confirms
the caller. The rest rely on the labels. Codas and movement come from the same tag, so no clocks
had to be matched. [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) found two tags
that skip some seconds. On 091a the coda table skips them too. On 078c our 32 codas come earlier.

**Was the tag still on the whale?** Every scored window comes before the last time the tag was
deeper than 5 m. A loose tag floats. The margin is at least 32 minutes on 12 of the 14 tags,
1.6 on sw106a and 2.3 on sw103a. Without either of those two dates p is .35 and .33.

**Too short a window?** With windows of 10, 20 and 30 seconds p is .06, .40 and .22 after the coda.
*Before* the coda it is .02, .01 and .08. If anything, the listener's movement came first
and the coda second, as [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
also found for calls in general.

**A personal code?** Pairs within one exchange need no shared meaning. They give p = .13.
This version has less power.

**The caller itself?** The wearer's own codas did not line up with its own next move either
(p = .07 after, .05 before).

## What this does not say

- The tag shows that the sound reached the listener's body. It does not show attention.
- Caller labels come from the table's authors. A wrong credit would blur an effect.
- A reply can be a sound, a pause or a dive minutes later. None of those is tested here.
- We did not measure the caller's movement, so shared activity stays possible for any
  link that a later test finds.

## What to keep

Do not mine these 14 dates for another movement cue tied to one kind of coda.
A better test needs new encounters with tags on both caller and listener,
and a rhythm named in advance. If someone returns to belly-down share, name the direction
first: upright after 1+1+3, sideways after 4R2 and 5R2.
