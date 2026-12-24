# T-1514 · Two tags on one whale read lags of seconds, where the truth is zero

**By our planned rule a constant of seconds is seen on both whales, so a lag of a few seconds between two tagged whales needs a caveat.** At the 10 m line the second tag ran **2.5 s** ahead on one whale and **5.2 s** behind on the other.

**We do not trust the size of the second number.** It passed our planned rule, but a check after the score shows that most of it comes from our method. On the same dives, a finer reading gives 1.3 s, with the opposite sign.
This is **two whales from Norway**. No pair of tags on one whale from Dominica is public.

@yesetsissenov with Claude Opus 5.6 · [#1514](https://github.com/DenisSergeevitch/whales2human/pull/1514) · [plan, public before the score](../../experiments/two-tags-one-whale/plan.md)
· [output](../../experiments/two-tags-one-whale/output.txt) · [replay](../../experiments/README.md#two-tags-one-lag). A check of measuring error. It says nothing about whales talking.

## Which lags need a caveat

State on 22 December 2026: only T-1442 is merged. T-1384, T-1428, T-1405 and #1274 are open pull requests, so their numbers may still change. The plan calls all of them published, which was wrong.

| Lag used in | Seconds | Planned rule, error 8.4 s | Caveat? |
| --- | ---: | --- | --- |
| [T-1428](https://github.com/DenisSergeevitch/whales2human/pull/1428) (open), second whale below 2 m after the first, by pressure, a median | 4.0 | below | **Yes** for a single lag. For the median [see below](#the-dominica-departures-with-this-error) |
| T-1428 (open), its limit for "at once" | 3 | below | **Yes** |
| [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) (open), "within 10 s" | 10 | near | **Yes, for the exact count.** T-1384 now gives 4 to 8 dives with tag errors, instead of 8 |
| T-1384 (open), "within 60 s" | 60 | above | No |
| [T-1405](https://github.com/DenisSergeevitch/whales2human/pull/1405) (open), last minute | 60 | above | No |
| [T-1442](https://github.com/DenisSergeevitch/whales2human/pull/1442) (merged), two minutes | 120 | above | No. Its own estimate of the departure is the larger error |
| [T-1229 in #1274](https://github.com/DenisSergeevitch/whales2human/pull/1274) (open), silence | 180 | above | No |

- **The error counts as 8.4 s** by the plan: the larger constant, 5.2 s, plus twice the spread between dives of 248, 1.6 s. With 248 alone it is 5.7 s, and 3.4 s without that whale's one odd departure. Then 4.0 s is "near" instead of "below".
  Both words are the plan's labels for **one single lag**: a single lag of 4.0 s cannot be told from two whales leaving at once. They do not cover the median of the 12 departures, which is judged [further down](#the-dominica-departures-with-this-error). The 10 s limit moves from near to above only at 3.4 s. Lags of a minute or more are above every time.
- **T-1428's main number, 4.3 s, is not tested here.** It comes from pitch, which hardly depends on where a tag sits. No pitch is public for these four tags.
- **[T-1182](https://github.com/DenisSergeevitch/whales2human/pull/1182) is not affected.** It compares two codas on one tag.

## The score

| Tag b minus tag a, leaving the surface | Departures | Median | 95% range | From, to |
| --- | ---: | ---: | --- | --- |
| 248a/b, 5 September 2019 | 6 | **−2.5 s** | −4.9 to −2.4 | −6.5, −2.4 |
| 250a/b, 7 and 8 September 2019 | 23 | **+5.2 s** | +2.8 to +7.9 | −12.2, +20.1 |

The first three departures of 248 were read before the plan (−2.0 s) and are left out. Setting each tag to its own zero changes nothing (−2.4 and +5.2 s).
A second program sharing no code gives −2.5 and +5.2 s.

## Why the 5 seconds are doubtful

The public depths of 250b come once a minute, out of step with 250a. The plan drew the moment of leaving back from the first two deeper minutes. Chosen after the score:

- **The same 21 descents, two ways.** Drawn back: +4.9 s. With 250a's depth at each click, and no drawing back: **−1.3 s** above 400 m (middle half −1.7 to −0.5).
- **One tag does not agree with itself.** Drawn back from one minute deeper, the moment moves by a median of 9 to 16 s on each of the four tags. A descent is not a straight line. On 248 both tags are sampled in the same second, so most of this cancels. On 250 it does not.
- **Our test of the method missed it.** It used Dominica whales, and gave a chance of 79% to see 2 s. Perhaps these males start their dives differently. We have no fast depth of theirs to check.

- **Coming up, the finer reading of 250 is not small:** +5.7 s at 200 to 400 m and +5.3 s at 400 to 800 m.

So 248 supports an error of two to three seconds on leaving the surface. For 250 the finer reading gives one to two, not five. Deeper, both reach about six.

## What makes the error

- **The clock.** The time stamps of 248b are .83 s off the clicks both tags hear. We corrected that. Without the clicks nobody would have seen it. 250b has no click list, so an error like this may remain.
- **The depth sensors.** On 248 the lag is −5.7 s going down through 300 m, −3.1 s down through 900 m and 0.0 s coming up through 900 m. If only the clock were off, it would be the same each time.
- **The place on the body.** Whales leave the surface steeply. At 10 m each metre between two tags along the body makes .73 s (101 departures of single Dominica whales). This would explain 248 with about three metres, but nobody recorded it in the files we have, and a slip between sound and sensor would look the same.

## The Dominica departures with this error

Twelve pairs of departures within a minute of each other, on four dates: 29 April 2014, 2 March, 31 March and 1 April 2015.

**Dates and encounters** (*added 2026-12-22 in [#1744](https://github.com/DenisSergeevitch/whales2human/pull/1744)*). The four dates need not be four separate meetings. With dates less than 4 days apart joined, 31 March and 1 April count as one, which leaves three. This is a cautious rule on the calendar, not a record of who was met: on 31 March the [S01](../../SOURCES.md#s01-dominica-dialogues) catalogue names units F and U, on 1 April unit S. No number on this page counts dates.

| | Above 10 m | Above 2 m |
| --- | ---: | ---: |
| Median lag as published data give it | 3.6 s | 4.1 s |
| With the error added, 90% of draws | 2.8 to 7.5 s | 2.8 to 7.6 s |
| Within 10 s, of 12 | 10, then 7 to 10 | 9, then 8 to 10 |
| The error alone gives a median this large | 19% | 9% |
| The same with 5 m between tags (3.65 s) instead of 5.2 s | 1.6% | .24% |
| The same with 248 alone (2.5 s), *added in review* | .03% | under .01% |

- **Whether the medians alone exclude "they left at once" depends on the constant we assume.** Not excluded if it can reach about 5 s. Unlikely if it stays within 2.5 to 3.65 s. The 5.2 s is the number we doubt, and the 2.5 s rests on one whale. All rows take the 1.6 s from dive to dive of 248.
- **The lags do vary from dive to dive.** A clock error adds the same constant to each departure of a pair and cannot cause this. Inside one pair the lags spread by 7 s on 061b/c and 12 s on 091a/b (standard deviation), more than four times the 1.6 s on one whale. On 090a/b they do not (1.7 to 2.3 s).
  That comes from 4, 3 and 4 departures.
- **A tag's place is not quite a constant** (corrected in review, a point by [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1514#issuecomment-7959575228)). It acts through pitch and speed, so it shifts each dive a little differently. With each tag moved by up to 2.5 m along the body, the spreads stay at 6.7 to 7.6 s on 061b/c and 11.8 to 12.9 s on 091a/b, so they hold.
  Who left first does not always hold: it is the same at every position in only 7 of the 12 departures.
- **That companions leave close together stands.** In 8 of T-1384's 23 dives the companion left within 10 s, where luck gives .2, or 1.6 by its stricter count. An error of seconds moves some of them past 10 s but cannot bring them together.

**The Dominica clocks look good where we can check them.** Codas on both lists, some credited to each wearer, give the clock free of travel time. It differs from the clocks in use by 16 ms on 119a/b, 28 ms on 090a/b and 40 ms on 091a/b, if the credits are right.
So on those dates the clock is not the weak point. The place of the tag and its sensor are. 061 and 078 have no such codas.

## Changed in review, 22 December 2026

After [@DenisSergeevitch's review](https://github.com/DenisSergeevitch/whales2human/pull/1514#pullrequestreview-6464527285): the row for 248 alone, the bold line under it, the note on the word "near", and which of the pull requests are merged. After @abarsegov's comment: the bullet on a tag's place.
Both checks are in [review.py](../../experiments/two-tags-one-whale/review.py), chosen after the score. Plan, scorer and planned numbers are unchanged. `power.py` now checks its files against the hashes first, with the same output.

## Limits

- **Two whales**, one season, one team, large males. Two pairs fix the spread between pairs only to a factor of .5 to 6.3.
- **250 rests on the field report** for being one whale. 248 also has the same clicks and matching depths.
- Buzzes and codas could not be timed on these tags.
- The scoring mode ran once before the score as a crash test, with its output thrown away.

## What would settle it

One pair of tags on one whale with depth ten times a second. If they agree within .5 s at 10 m over several dives, this note is wrong. Until then, give a lag of under ten seconds between two tags with this error beside it, or compare lags inside one pair of tags.

**Sources.** [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) and [S164F](../../SOURCES.md#s164f-double-deployments) (Wensveen, Kvadsheim and the 3S teams), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques et al. and the tag teams, no licence: counts, clocks and medians only),
[S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., CC BY 4.0), [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag et al.). Earlier checks on the same two whales: [two tags](../failed/two-tags.md), [T-554](../failed/two-depth.md), [T-429](../failed/thirty-checks.md).
