# Plan · Does a hunting sperm whale turn by a fixed step from click to click?

Frozen before any turning was set beside any gap. Owner @boris-timofeenko.

**Why.** A sperm whale sees with its clicks, and they go out in a narrow beam along the nose. A lighthouse keeper who wants to leave no gap turns the lamp slower when it flashes less often. **If the whale scans the water in even steps, it must turn its nose more slowly when its clicks are further apart.** It is known that the gap between clicks follows the distance that the whale looks at, and that the whale turns as it searches. We found nobody who set one beside the other, here or in a short search.

**Data:** click times of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and the posture of the same tags in [S06](../../SOURCES.md#s06-depth-and-posture), Dominica 2014 to 2016. All of them have served other questions here. Clicks and strokes were compared in [T-1793](../../theories/current/click-stroke.md), clicks and depth in others. *Seen so far:* the number of clicks for each tag, and the sides on which these whales lie. Tags with a faulty axis are left out (T-1613).

- **Turning:** the angle through which the nose moves in a second, from acceleration and compass smoothed below 0.08 Hz so that strokes do not count, mean over 20 s.
- **Gap:** median gap of the clicks in the same 20 s.
- **Where:** the part of a dive deeper than 70% of its greatest depth. Windows are left out if a gap below 0.25 s (a buzz) or above 4 s (a pause) lies in them or within 20 s of them. So the chase is mostly left out and the search is left in.
- **Taken out within each dive:** its mean, depth, and the place in the dive, straight and squared.

**The vote:** slope of the logarithm of turning on the logarithm of the gap, one for each tag, mean over tags. An even step means −1, no tie 0. Chance: the turning of each dive moved round by a random part of the dive, 1000 times. One-sided p < .025 for a slope below zero. The interval comes from drawing whole dates.

- **An even step:** p < .025, and the interval holds −1 and not −0.5.
- **A tie, but no even step:** p < .025 and the interval above −1.
- **No tie:** p above, and the interval above −0.2. Else undecided.

**Rivals if it holds:** excitement. A whale near prey clicks faster and turns more, with no plan about steps. It would show as strongly in rolling, which moves the beam nowhere. So the same slope for the rate of roll is set beside it, no vote.

**Power** is reported before the score. **Check:** a second program that works from click to click and uses ranks.

**Power, before the score:** 20 tags, 13 dates, 2,674 windows. A slope of −0.2 would be found in 64% of made-up sets, −0.3 in 94%, −0.5 and −1 always, with 4% false alarms.

**Notes for a rebuild, added on 23 December 2026 after the score, on the advice of @siriusfreak.** Rules that the program follows and the plan does not name: a dive is a stretch below 200 m. Its bottom part, from the first to the last second deeper than 70% of the greatest depth, must have 300 s. A window needs 8 clicks, a tag 40 windows. Windows start at the first second of the bottom part and follow without gaps. Of 12,278 windows 2,674 were kept, 8,948 fell only to a buzz or pause nearby, 548 only to too few clicks and 108 to both, by the recount. The score drew 500 shuffles and not 1000.
