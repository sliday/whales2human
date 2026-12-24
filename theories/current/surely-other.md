# T-2671 · Is the "other" whale only the same whale, read wrongly? Undecided, and the seasons disagree

At the entrance of the Gulf of Maine an earlier whale foretells the pace of clicks of a later, different one a little: +0.30 (0.15 to 0.43), where 1 is a perfect forecast. We tried to explain this away: perhaps the two are one whale, read as two. **We can neither refute the link nor clear it of this doubt.**

- **By our plan the answer is "undecided".** How much of the +0.30 misread whales make we cannot say. The lower estimate of our plan has no footing, because our test and the way the whales were tracked get in each other's way ([below](#the-tracker-gets-in-the-way)). By the upper one it is +0.12, up to +0.17, and +0.14, up to +0.19, with a stricter anchor, which pushes it up by its own rule.
- **Where the other whale was heard as well, the link is clear only in 2022,** the season in which the rule was developed: +0.42. In 2023 it is +0.02, in 2024 +0.49, both on too few pairs to be sure. Over all it is +0.37 (0.14 to 0.57), and two thirds of these pairs come from 2022.
- **Found on the way, after the score: hour of the day and loudness go with part of the link.** With both taken out +0.18 (0.03 to 0.33) is left.

Owner @solucas1, with Claude Code agents. [#2671](https://github.com/DenisSergeevitch/whales2human/pull/2671). This is an audit of [#2310](https://github.com/DenisSergeevitch/whales2human/pull/2310) and [#2311](https://github.com/DenisSergeevitch/whales2human/pull/2311) by @abarsegov, on their tables. Same recordings, no new whales. A separate agent (Fable 5.2) recounted the main numbers with its own program from the plan and corrected this page before it was published. [Plan](../../experiments/surely-other/plan.md), its second version in 7e2f7014b before the score. The commit with the results follows 1 min 48 s later and already holds this page, so the commits cannot prove the order. It is our statement. [Program](../../experiments/surely-other/other.py), [output](../../experiments/surely-other/score.txt).

## The doubt

A click of a sperm whale is a series of pulses. Their spacing grows with the body, so #2310 takes two spacings for two whales. By that rule another whale's pace 12 to 90 minutes earlier foretells a whale's pace by itself, +0.30 where 1 is a perfect forecast. Its own earlier pace gives +0.68, and beside it no gain from the other whale is seen (a share up to about 0.15 stays possible, says #2310). We do not question that.

But a whale might show one spacing from the front and another from the side. Then one whale that turned would count as two, and its own steady pace would look like a link between whales. Both pages name this doubt and leave it open. Since then @abarsegov has tested it within one track ([below](#a-test-by-the-author-of-2310-one-track-cut-in-two)). The closest checks: reading a track from every other click gives the same spacing in 99.8% (#2310, which says that this does not test a turned whale), and inside the Gulf surely different whales of one recording share a course (#2311). That is about course and not pace.

## The test

Take an earlier whale A and a later whale B. If A's spacing is heard again beside B, or B's spacing beside A, then most likely both were there and B is not A read wrongly. We call such a pair **anchored**. A misread whale can hide only among the others. It would betray itself there by its direction, since a whale heard again is mostly still on nearly the same bearing.

| | Anchored, both spacings heard | Not anchored |
| --- | ---: | ---: |
| Pairs | 510 | 1,005 |
| Less than 12 degrees apart | 17.5% (12.0 to 22.2) | 24.3% (20.6 to 28.1) |
| **Earlier whale foretells the pace** | **+0.37 (0.14 to 0.57)** | **+0.25 (0.11 to 0.37)** |

For comparison, 15.8% of whales one to three days apart are that close, and about 84% of true returns of one whale.

- **The pairs without an anchor are closer in direction, by 7 points.** Read by the plan, 10 to 12% of them would be one whale, 18% by the upper ends, and this would make +0.10 to +0.12 of the +0.30, up to +0.17. The next section shows why the 7 points must not be read so.
- **If misreading made the link, it would sit in the pairs without an anchor.** Over all seasons they have 0.12 less, not more, but the interval is wide (-0.33 to +0.09), and 2023 goes the other way.

**By the plan:** *refuted* needed at least half of the +0.30 from misreading, by the lower end (it is +0.03). *Survives* needed at most a quarter, by the upper end (it is +0.17). Neither holds, so *undecided*, also without the date with most anchored pairs.

## The tracker gets in the way

@siriusfreak recounted all of this with own code and found what we had missed ([review](https://github.com/DenisSergeevitch/whales2human/pull/2671#pullrequestreview-6499128165), [our output](../../experiments/surely-other/bands.txt)). All of this section came after the score.

| Degrees apart | Anchored | Not anchored | Whales 1 to 3 days apart | One spacing |
| --- | ---: | ---: | ---: | ---: |
| 0 to 3 | 3.3% | 6.9% | 4.3% | 22.5% |
| 3 to 6 | 3.1% | 6.3% | 4.0% | 16.2% |
| 6 to 12 | 11.0% | 11.1% | 7.5% | 20.5% |

**The whole gap lies under 6 degrees:** +6.7 points (2.7 to 10.0). From 6 to 12 degrees it is +0.2 (-3.7 to +5.0). The tracker never shows two whales at the same time less than 3 degrees apart (0 of 1,340 pairs of tracks that share a minute), and seldom less than 6 (42). Most anchors are such a track, heard at the same time as its partner. So anchored pairs are rarely close, whatever the whales do: 6.5% are under 6 degrees apart, no more than among whales of different days (8.3%). Where an anchor was possible, a pair under 6 degrees has one in 34% of cases, a pair further apart in 49%.

- **So "at least" falls.** Our lower estimate took anchored pairs as the measure of how close different whales keep. It is too high by an unknown amount, and it may be 0. The made-up worlds do not have this fault of the tracker in them. They also draw misread whales with our own estimate of how often a whale returns to its bearing. So they tested the method only under its own assumptions and could not warn us.
- **"At most" stands.** The same fault makes it too high, not too low, since two whales on one bearing seldom get an anchor and are counted among the pairs without one.
- **It is no all-clear either.** Misread whales should also show from 6 to 12 degrees, where true returns are frequent. Against anchored pairs no excess is seen there, but the interval is wide. Against whales of other days both kinds of pairs have one, about 3.5 points.
- **The bracket can turn over.** With the anchor 12 degrees or more from its partner "at least" is +0.18 (0.11 to 0.26) and "at most" +0.14 (0.09 to 0.19). A lower end above the upper one shows that the two assumptions do not hold together. This rule makes the fault worse: the 94 pairs that lose their anchor by it are less than 12 degrees apart in 44%. By the rule of the plan this version is undecided as well.

**The seasons disagree.** We had put 2023 and 2024 together. Apart they say different things (numbers from `bands.txt`):

| | 2022 | 2023 | 2024 to 2025 |
| --- | ---: | ---: | ---: |
| Anchored pairs, dates | 346 on 37 | 107 on 26 | 57 on 16 |
| Under 12 degrees, anchored | 15.6% | 20.6% | 22.8% |
| Under 12 degrees, not anchored | 16.7% | 34.5% | 19.2% |
| Link, anchored | +0.42 (0.21 to 0.61) | **+0.02** (-0.36 to +0.94) | +0.49 (-0.30 to +0.84) |
| Link, not anchored | +0.30 (0.05 to 0.48) | **+0.28** (-0.03 to +0.52) | +0.20 (-0.05 to +0.40) |

**In 2023 the closeness is what misreading would give.** The pairs without an anchor are much closer in direction, also from 6 to 12 degrees, where the tracker interferes less (+7.5 points over whales of other days, 3.5 to 11.7). By the upper estimate misreading makes +0.17 (0.11 to 0.23) of the +0.23 (-0.04 to +0.56) of this season, **so in 2023 it may be all of the link.** Whales that keep close company would look the same. The share of true returns comes out at 114% in this season, so these values are too low if anything. The slopes point the same way, but their difference, +0.26 (-0.72 to +0.69), is far from sure.

With the stricter anchor the lower end of "at least" is +0.13 in 2023, below the mark of the plan for "refuted", +0.15. In the count of @siriusfreak it passes on all dates and fails without the largest. We get that too if the mark is half of 2023's own link. But this is the version with the largest fault, and one of several looks after the score. In 2022 the pairs without an anchor are under 12 degrees hardly more often than the anchored ones (16.7% against 15.6%), but more often than whales of other days (12.6%). In 2024 they are so less often than either (19.2% against 22.8% and 19.6%).

## A test by the author of #2310: one track cut in two

After this page @abarsegov [tested](https://github.com/DenisSergeevitch/whales2human/pull/2671#issuecomment-8042761453) the turn itself. The track of one whale is cut in two, and the parts are judged as if they were two tracks. The [plan](https://github.com/abarsegov/whales2human/blob/475cec12403/experiments/turned/plan.md) is theirs. We counted again from their table with our own program ([output](../../experiments/surely-other/parts.txt)) and get the same counts. The intervals in this table differ by 0.1 at most.

The tracks that could be judged are in the branch as [a table](../../experiments/surely-other/judged.csv), 833 tracks. @abarsegov made these data: the peaks of both parts are copied unchanged from their two files, whose checksums are in [turned.sha256](../../experiments/surely-other/turned.sha256). From it alone `parts.py` judges and counts the cut tracks again. The count of whole tracks 20 minutes apart, below, needs the older tables of `fetch.sh` as well. The choice of these tracks among all 3,309, and the making of the peaks from sound, still rest on the files of @abarsegov.

| | Read as one | Read as two | Two for each one |
| --- | ---: | ---: | ---: |
| First and last third of a track | 231 | 9 | 3.9% (1.6 to 6.6) |
| the same, entrance only | 127 | 7 | 5.5% (1.7 to 10.3) |
| Quietest and loudest third | 242 | 2 | 0.8% (0.0 to 2.2) |
| the same, entrance only | 136 | 1 | 0.7% (0.0 to 2.5) |

By their count a quarter of the link needs 9.9%, half of it 19.6%. **So a spacing that changes within minutes does not make half of the link.** At the entrance alone a quarter is only just not excluded by time (upper end 10.3%), and excluded by loudness.

**It does not clear the link, and they say so too.** The parts lie 3.3 minutes apart, 6.2 at most. The pairs of the link lie 12 to 90 minutes apart, and in that time a whale can turn much further. Their own output has the nearest thing to it: lone whales on nearly the same bearing in the next recording, 20 minutes later. Under 6 degrees 125 pairs are read as one and 21 as two, 17%. Some of the 21 are second whales. From 12 to 25 degrees, where most pairs are other whales and which their plan takes for comparison, 24 are read as two in a band twice as wide. From 6 to 12 degrees, a band as wide as the first, it is 16. So roughly 5 to 10 of the 21 may be one whale read as two, 4% to 8% with a wide margin, against the mark of 9.9%. Of the 21, 16 are less than 3 degrees apart (against 85 read as one) and 5 from 3 to 6 (against 40). That fits one whale read as two, and just as well two whales that keep together. At 20 minutes the question stays open.

## Tried to break it

After the score, no vote ([output](../../experiments/surely-other/after.txt)):

- **One whale heard as two at the same time**, on two bearings, would make a false anchor. With the anchor 12 degrees or more from its partner the link is +0.30 (0.05 to 0.53). With A and B themselves 12 degrees or more apart it is +0.34 (0.10 to 0.56).
- **No single date** carries the anchored link: +0.33 to +0.44 with one left out.
- **The worst case for the finding.** If one whale returns to its bearing only as often as all pairs of one spacing (59%), misreading makes at most +0.18, up to +0.26. With all of +0.18 taken off, +0.12 (-0.05 to +0.27) is left, no longer sure.

**The hour of the day, a second rival that we had not planned.** Whales one to three days apart are a little alike in pace at the same time of day, +0.09 (-0.02 to +0.19), and unlike at opposite times, -0.23 (-0.34 to -0.12). So the pace has a daily rhythm here, and two whales within 90 minutes share the hour.

| Slope on another whale's earlier pace | Anchored | All |
| --- | ---: | ---: |
| As planned | +0.37 (0.14 to 0.57) | +0.30 (0.15 to 0.43) |
| Without the mean of each 3 hours of the day | +0.32 (0.06 to 0.55) | +0.26 (0.10 to 0.41) |
| Without loudness and noise | +0.24 (0.00 to 0.45) | +0.22 (0.07 to 0.36) |
| Without both | +0.19 (-0.08 to +0.42) | +0.18 (0.03 to 0.33) |
| Whales of other days, same time of day, in A's place | +0.14, real +0.40 on these pairs | +0.08, real +0.33 on these pairs |

In 4,000 draws whales of other days never came up to the real ones. So the hour is a part and not all. The anchored pairs without both no longer exclude 0. This weakens the statement of #2310 that another whale foretells the pace, not the one that the own past tells more. #2310 had shown the part of loudness for all pairs. Most of the drop comes with loudness, and a whale that clicks slowly may also click louder. So taking loudness out may take too much.

Named in the plan, no vote:

- 6 degrees, other lags, stricter spacing or anchors, one pair for each whale, only pairs that could have an anchor, later seasons: by the plan 7 to 20% of the pairs without an anchor may be one whale, 29% by the highest upper end. The lower estimates share the fault above. With 6 degrees and at 0.8 to 3 hours the bracket turns over too.
- **Inside the Gulf** another whale foretells nothing, as #2310 found: anchored +0.02 and +0.02 in the two sets of recorders, not anchored -0.13 and +0.06.
- With 25 degrees, inside the Gulf and in the later seasons alone the share of true returns comes out above 100% (103 to 135%). The formula is too rough there. The shares with 25 degrees and inside the Gulf should not be used, those of the later seasons only with care.

**A whale lost and found.** In 72 cases a track ended and another began a minute or more later on nearly the same bearing. 55 have one spacing, 7 have two, 10 cannot be told. Of 24 such cases at 6 to 25 degrees, mostly other whales, none has one spacing. The 7 are about as many as second whales on the same bearing would give. So over minutes the reading looks steady. With a silence of 30 s or less 4 of 7 are read as two, but such tracks may be two whales on one bearing. All this says nothing about a whale that has turned.

## What it does not show

- **How the test can fail.** On made-up worlds it finds misreading in 99% if that makes three quarters of the finding, but in 35% if it makes half. If a third of the anchored companions also keep close, it finds none. A true finding is cleared in only 45%, and with no link at all the answer is "undecided" in 99.9% ([output](../../experiments/surely-other/gates.txt)). So "undecided" was the likely answer whatever is true.
- **The conversion leans towards misreading.** It supposes that whales that are not misread have no link at all.
- **An anchor is not a name.** At one to three days 7% of pairs have one by chance, against 34% here. So about a fifth of the anchors may be a third whale with a like spacing.
- **No contact.** Two whales that hunt in one place at one hour may click alike without hearing each other.
- **The course of #2311** was not scored.

**What would decide it:** one male followed while it turns, over 12 to 90 minutes and not only within one track, by a tag or on a recorder that runs without gaps, with the spacing read from each side. A test by direction would need a tracker that can keep two whales on one bearing. For the link itself: a new season at the entrance, with the hour of the day and loudness taken out by a rule written first.

[Commands](../../experiments/README.md#surely-another-whale) · [Sources](../../SOURCES.md#s-aeon-aeon-recordings)
