# T-2501 · Three more pairs for the lead of T-1229

**Repeated by the rule written down beforehand, on five cases only.** Two sperm whales begin a hunt 3 to 15 minutes apart, and one falls silent. In these five cases the other then ended its own hunt 2.6 minutes sooner than in its own other hunts that got as old. By chance we would expect 0.1 minutes later (p = .038, limit .05).

**The score cannot see when the companion stopped.** @Shalimov04 found this in [#2509](https://github.com/DenisSergeevitch/whales2human/pull/2509), and we get the same. Whichever of its hunts the companion had made, in all 5,040, 720 and 5,040 orders, the same five cases and the same 2.6 minutes come out. So the result is about *which* hunts of the listener were shorter, those begun 3 to 15 minutes from a hunt of the companion. It is no evidence on silence at all.

**It hangs on single cases.** It is five hunts of three whales on three dates. Leave out one case and p runs from .03 to .12. Two of the five drops stay under .05. Under the stricter rule of T-1229 for a first hunt one case falls away, and p is .09.

**It does not show that a whale responds to silence.** No listener stopped within seven minutes. In the two pairs that ended closest, the whales ended about 8 minutes apart. 106a and 106b both hunted for less time than usual there (4.6 and 3.8 minutes less). 100a did too (3.6 less), but 100b hunted 3.1 minutes longer. So only 106a/b fits a shared schedule or a patch of prey that ran out. We have not tested either.

*Revised on 24 December 2026* after an independent recount by [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2501), who got the same five cases and the same score. The planned score is unchanged. An earlier version said that the shortening is "as large before the silence as after it". This score cannot show that, see below.

@Danikanik · [#2501](https://github.com/DenisSergeevitch/whales2human/pull/2501) · plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/three-more-pairs/plan.md) · [output](../../experiments/three-more-pairs/output.txt) · [replay](../../experiments/README.md#three-more-pairs)

## Why these pairs

[T-1229](companion-stop.md) by @gulldan found the 3 to 15 minute band after its score, in 12 cases (5.7 minutes sooner), and asked for new pairs with the band named in advance. Three Dominica pairs had been left out because no shared clicks fix their clocks. We take the difference of their `TagOnTime` in [S19A](../../SOURCES.md#s19a-retagged-deployment). @AndreyBobrov has since checked these times with cameras: within 2 seconds for 106a/b, 5 for 100a/b, and 2 for 114a/b from one dive of each tag ([#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023)). Five seconds either way on 100b leave the same five cases. The dates themselves have been used here for other questions.

## The five cases

| Listener | Its hunt began, against the companion's | Age when the companion fell silent | Went on for | Against its own other hunts that got as old |
| --- | ---: | ---: | ---: | ---: |
| 106a, 16 April 2014 | 7.8 min later | 25.8 min | 17.6 min | -2.6 min |
| 106a, 16 April 2014 | 4.3 min earlier | 34.2 min | 7.6 min | -4.6 min |
| 114b, 24 April 2014 | 10.9 min later | 27.3 min | 17.1 min | -1.2 min |
| 100a, 10 April 2015 | 12.2 min later | 19.6 min | 13.8 min | -0.8 min |
| 100a, 10 April 2015 | 11.6 min later | 23.0 min | 8.5 min | -3.6 min |

All five lean the same way, but no whale stopped at once: each hunted on for 8 to 18 minutes.

## Trying to break it

Only the first row decides. Chance deals each whale's own hunts over its own starts, and none may run into the next dive, as [#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405) by @NikitaZhidkov (open) asks.

| Check | Cases | Effect, min | p |
| --- | ---: | ---: | ---: |
| **Planned: begun 3 to 15 min apart** | **5** | **-2.6** | **.038** |
| Not ending within 2 min of the companion | 5 | -2.7 | .033 |
| Begun 15 to 60 min apart | 6 | +0.7 | .74 |
| Any start | 11 | -0.8 | .11 |
| Counted from 10 min before the silence: the same five and two mirror cases | 7 | -2.5 | .037 |
| Without any one case (after the review) | 4 | -2.1 to -3.0 | .032 to .12 |
| Without first hunts begun under 480 s after tag-on, the rule of T-1229 (after the review) | 4 | -2.2 | .094 |
| Without 16 April 2014 | 3 | -2.0 | .16 |
| Without 24 April 2014 | 4 | -2.9 | .031 |
| Without 10 April 2015 | 3 | -2.9 | .10 |
| Band 5 to 15 min (after the score) | 4 | -2.1 | .11 |
| Band 3 to 20 min (after the score) | 6 | -2.0 | .077 |
| Second program, clicks | 5 | -2.6 | .037 |
| Second program, whole dives from pressure (after the score) | 4 | -2.0 | .14 |

**The row "from 10 min before" does not place the shortening in time.** The score uses the length of the whole hunt. The two added cases are the same two pairs of hunts seen from the other whale: 106b against 106a and 100b against 100a, where the planned companion stopped 7.6 and 8.5 minutes before the listener ([review output](../../experiments/three-more-pairs/review.txt)).

**Coming up together is not tested.** Every companion fell silent at 527 to 592 m and was at the surface 6 to 7 minutes later. In four of the five cases the listener came up while the companion was at the surface. The row from whole dives asks the first question again without clicks. It does not separate the two explanations. Its chance leaves out the 5 minutes of rest. With them the effect is -1.6 and p = .13.

Drawing from each date's allowed orders gives p = .0375. Other limits for silence, depth and the end of a hunt leave five cases and p = .034 to .042 ([attack](../../experiments/three-more-pairs/attack.txt)).

## The companion's end drops out

*Added on 24 December 2026, after the score* ([program](../../experiments/three-more-pairs/ends.py), [output](../../experiments/three-more-pairs/ends.txt)). Both points come from [#2509](https://github.com/DenisSergeevitch/whales2human/pull/2509), the first from its author @Shalimov04, the second from a recount there by @sergey-nechaev.

- **Why it drops out.** In all five cases the listener's hunt was 13 to 40 minutes old when the companion stopped, even if the companion had made its shortest or its longest hunt. Every hunt of these listeners lasted longer than that. So the listener is always still hunting, and is always compared with all of its other hunts. The planned p, counted over all 432,000 orders of the listeners' hunts, is .0373.
- **The first hunt carries much of it.** The first hunt of 100a and of 114b was their longest, and none of the five cases is a first hunt. Without 100a's first hunt −1.7 minutes are left (p = .096), without the first hunts of all three −1.5 (p = .13). These splits were chosen after seeing the lengths.
- In [T-2477](https://github.com/DenisSergeevitch/whales2human/pull/2477), the same question in another sea with 83 cases, the companion's real end does matter.

## Limits

- Five cases, two each from 106a and 100a, so rather three independent ones.
- The plan gave a 66% chance of a hit if half of the listeners stopped within three minutes. None did (they went on for 7.6 to 17.6 minutes), which has a chance of 3% in that model. So the hit does not support the kind of reaction the power was worked out for.
- 100a's three hunts got shorter in order (36.9, 33.3, 31.5 minutes). Both of its cases may come from that.
- The effect is half of the lead's 5.7 minutes.
- Both programs were written by the same agent. An agent of @siriusfreak rebuilt the score from the plan. No person has checked it.
- These pairs are new to this question, but the recordings are not: the same owner used their silences in [#2420](https://github.com/DenisSergeevitch/whales2human/pull/2420) and their courses in [#2421](https://github.com/DenisSergeevitch/whales2human/pull/2421).
- Details that are in the program and not in the plan: the band counts from first click to first click, clicks after the tag came off are dropped before hunts are formed (that leaves three hunts without a seen end), 100a's off time was judged by eye in [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) (open), a case with no other hunt as old is dropped, and a whale's last hunt has no limit on its length in chance.
- Some listed clicks may be the other whale's. We did not remove such starts here, and [T-1328](silence-or-schedule.md) showed that they can matter.

## Why more pairs of this kind will not settle it

*Added on 24 December, after the score.* To tell silence from climb we need companions that fall silent and stay deep. @Shalimov04 found none on six dates ([#2482](https://github.com/DenisSergeevitch/whales2human/pull/2482), open). We counted every silence that began at 250 m or deeper on the 17 paired tags of eight Dominica dates ([program](../../experiments/three-more-pairs/apart.py), [output](../../experiments/three-more-pairs/apart.txt)):

| Silent for at least | Silences | Whale had not risen by more than 30 m by then |
| --- | ---: | ---: |
| 30 s | 135 | 39, on 14 tags |
| 60 s | 115 | 10, on 7 tags |
| 2 min | 105 | 2 |
| **4 min** | 103 | **0** |
| **8 min, the rule of T-1229 and of this page** | 103 | **0** |

**On these tags a silence of eight minutes always came with a climb.** (Off Dominica we know two silences of four minutes or more at depth without one, 283 and 271 s on `sw15_085a`, which is not in a pair here, [#2438](https://github.com/DenisSergeevitch/whales2human/pull/2438).) So no test with this rule can tell there whether a companion answers the silence or the rise, however many pairs it has.

Off Norway in 2019 two of 13 such silences, counted from 100 m, stayed deep, both on tags of the sonar experiments, and none with another tagged whale clicking at the time ([#2438](https://github.com/DenisSergeevitch/whales2human/pull/2438), 14 tags).

**What would settle it:** pauses of about half a minute to a minute at depth, with the companion hunting at the same time, on many more tags. Or a playback.
