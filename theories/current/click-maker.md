# T-1338 · When two tags list the same clicks, the unbroken rhythm suggests whose they are

**On the one pair where it could be checked, the whale named by the rhythm was the one whose tag heard the clicks first in 45 of 45 stretches** (p = .0001), once the clock between the tags was fitted.
With the clock fitted on the earlier half of the day, 22 to 28 of the later 28 agree, depending on the clock. The other way round it is 9 to 17 of 17.
A name means "this tagged whale rather than the other". A third whale's clicks usually get a name too.
The click table S429C sometimes lists one whale's clicks on two tags. That has undermined tests on close pairs, because a dive may seem to begin
with the other whale's clicks ([#1284](https://github.com/DenisSergeevitch/whales2human/pull/1284), [#1328](https://github.com/DenisSergeevitch/whales2human/pull/1328)).

**The cue.** Where a shared stretch ends, the whale that made it goes on clicking at the same pace. On the other list the next click belongs to another train, so the pace breaks.
The same holds in reverse where a stretch begins inside a train.

**The check.** Sound reaches the maker's own tag first. Off Norway (sw19_241a/b) the two tags hear a click up to seconds apart, far enough to see who was first.
The cue uses only gaps on each list, never that delay.

@Danikanik · [#1338](https://github.com/DenisSergeevitch/whales2human/pull/1338). Cue, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/click-maker/plan.md)
· [output](../../experiments/click-maker/output.txt) · [replay](../../experiments/README.md#click-maker). One pair on one date, with recordings that other tests here have used. Both whales, and the whale with two tags, were exposed to sonar that day ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). The cue asks who made a click, not how a whale behaves.

## Trying to break it

| Attack | Result |
| --- | --- |
| Swap the names at random, with the same freedom to choose a clock | None of 9,999 swaps did as well |
| Two tags on **one** whale (sw19_248a/b), where neither list should break | 0 of 9 stretches named |
| First edge alone, last edge alone | 30 of 30, 40 of 40 |
| Four other settings of the two thresholds | 40 to 45 named, all heard first by the named whale |
| Fit the clock on the earlier half of the day, test the later 28 stretches | 22 to 28 right over all clocks that fit, median 28 (17 with no correction) |
| Fit on the later half, test the earlier 17 | 9 to 17 right, median 15 (13 with no correction) |
| A second program sharing no code | The same 50 stretches, 45 named, 45 right |

**The clock is the soft spot.** The tags' relative clock is known to about a second, so the score takes the best clock within 1 s and 50 ppm. With no correction the share is 67%.
Only 27 of 2,121 clocks tried make all 45 right, and they sit together. They add **4230.12 to 4230.40 s** to tag b's time in mid-record, above the 4230 s of the depth tables
([#505](https://github.com/DenisSergeevitch/whales2human/pull/505)), and the amount to add grows by 15 to 25 ppm through the day: tag b's clock runs slow against tag a's.
The click estimate of 4230.11 s in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) sits at the edge of that range and makes 44 of 45 right with 15 ppm of drift.
It is no independent check, because it was fitted to shared clicks too.

**So this is agreement with a fitted order of arrival, not independent proof of the caller.** @abarsegov [showed on #1338](https://github.com/DenisSergeevitch/whales2human/pull/1338)
that the later half of the day does not follow fully from the earlier one, and that the clock is weakly held without the names. We repeated the split on a finer grid, in both directions, and got the same lower bound. A clock from another source would test this directly.
Implied distances (median 0.9 km) look reasonable, but wrong clocks pass that test nearly as often, so it is no support.

## With a known maker: it needs complete lists, and it cannot see a third whale

*Added 2026-12-22 in [#1370](https://github.com/DenisSergeevitch/whales2human/pull/1370), after the merge of #1338.*

@tutaf [tested the rule on made-up double listings](https://github.com/DenisSergeevitch/whales2human/pull/1338), real trains of one whale copied onto its partner's list, with a plan committed first. We wrote our own version of that test and got the same picture.
Seven close pairs, clicks lost at random from each list:

| Who made the clicks | Clicks lost | Rule as planned | Our tolerant rule | @tutaf's tolerant rule |
| --- | ---: | ---: | ---: | ---: |
| One of the two tagged whales: right, of those named | 0% | 99.3% | 98.6% | 99.3% |
| | 0.5% | 96.1% | 98.2% | 98.9% |
| | 1% | **91.9%** | 98.1% | 98.8% |
| **A third whale: still given a name** | 1% | **64%** | 59% | 57% |

All rates in the table come from our cases. On @tutaf's own cases the planned rule was right in 90.0% and named a third whale in 64%, and the tolerant one was right in 99.3%.
The two tolerant rules differ in one point, which @tutaf [traced](https://github.com/DenisSergeevitch/whales2human/pull/1370). Both say that two or three beats are not a break. Ours also lets them count as keeping the pace, @tutaf's does not. Both were written after the errors were seen, so we pick neither.

- **A missing click fools the rule as planned.** The maker's own gap doubles, so the maker seems to break off. @tutaf's repair counts a gap of two or three beats as missed clicks. It was found after the errors were seen and needs a fresh test.
- **The repair changes little here.** On the Norwegian pair it names 40 of 50, all 40 in line with the fitted order of arrival. The counts for close pairs below stay 6, 6 and 8 with our version and become 5, 5 and 10 with @tutaf's. The name on 140a/b goes with both.
- **A third whale is usually given a name, with either rule.** So a name means "this tagged whale rather than the other", not that either of them made the clicks.

## What it does for close pairs

Exploratory. On close Caribbean and Azores pairs, 20 complete dives begin within a minute of shared clicks.

| | The whale's own start | The other whale's | Not told |
| --- | ---: | ---: | ---: |
| Close pairs, 20 dives | 6 | 6 | 8 |
| Norway pair, 14 dives | 2 | 6 | 6 |

So neither trusting all such starts nor dropping them all is right. Here the cue has not been checked: these whales were too close for the order of arrival to show.

**It does not rescue #1328.** Keeping the starts named as the whale's own gives 3 dive ends before the companion's stop against 2.74 expected, and 10 after against 5.96.
After minus before has p = .071, and that rule still says "unclear". Scored with the script of #1328 as merged in
[`6ec395af`](https://github.com/DenisSergeevitch/whales2human/commit/6ec395af0dc00ed09f06cdf73d321a2a6e7bf294).

*Corrected 2026-12-22 after [review](https://github.com/DenisSergeevitch/whales2human/pull/1338): the first version gave the clock correction with the wrong sign, as below 4230 s. No count changed.*

## Limits

- A third whale's clicks are pinned on one of the two tags in about six of ten made-up cases. The order of arrival can expose this only when the timing disagrees.
- The cue needs a stretch of 12 clicks and a clean edge. When both lists pause together, or both go on, it says nothing.
- It names the maker of a shared stretch. It does not recover when the other whale really began its dive.

## What would settle it

Sound from one close pair, 090 or 091 of April 2015. On the maker's own tag its clicks should be far louder and arrive from a fixed direction. Score the named stretches blind to the cue.
Until then, a test on close pairs should report its result three ways: all starts, own starts only, and none of the doubtful ones.

## Can a sensor trace check the names?

[The movement comparison](../../discoveries/click-imprint.md) by @gulldan in [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648) picked the listing tag in 67.72% on four of the dates here. On shared stretches it agreed with the edge names only 3/7 times. On 061 it chose c twice where the edges chose b twice. Leave the names unresolved.

On these same five dates, [mixing the lists](../../experiments/click-imprint/mixed.md) before choosing windows gave 61.86% recovery of the recorder label against 49.72% after shifting the sensors. The [two separate choices](../../experiments/click-imprint/mixed.md#do-the-two-tags-choose-different-groups) agreed on a division of the groups in only 700 of 1,327 windows. This does not resolve the shared stretches. A [possible release](../../experiments/click-imprint/phase-free.md) supplies an imperfect control, with no independently observed separation.

On [stretches 30 and 31 off Norway](../../experiments/click-imprint/paths.md) the change of delay itself requires B then A under explicit two-wearer, speed and sound-path assumptions. With an outside candidate, either name can change while preserving the two arrival records and every intervening depth. That example leaves the 45/45 agreement with fitted arrival order intact.

On this Norwegian deployment, [a separate table of regular-click intervals](../../experiments/click-imprint/intervals.md) agrees with all 44 edge names it can check at the first mark and all 45 at the last, without fitting relative drift. Nearby activity agrees with 35 of the same 44. Both listings use the same sound recordings. The interval comparison cannot exclude a third producer.

With a [candidate clock from ship signals](../../experiments/click-imprint/pings.md) the arrival order also agrees on 45/45 when selecting early arrivals, but on 36/45 using all matched signals. A change of just 29 ms can reverse one comparison. The clock remains unresolved.

A test for new encounters would use two synchronized occupied tags with audio and an independent view of orientation, for example a synchronized second sensor mounted independently at a known point on the body. A gyroscope on the original tag alone would still share its wobble. Calibrate each tag on earlier trains whose producer is clear from direct arrivals, direction and level. Hide those audio labels for later trains listed on both devices. Include trains from a third source and allow neither tag to win. A body rotation should also appear on the separate orientation record. A disturbance local to one instrument may follow its recorded clicks without a corresponding turn. Before testing a response, bound the arrival at the other whale, then compare its later movement to a forecast from its preceding motion and both whales' activity.
