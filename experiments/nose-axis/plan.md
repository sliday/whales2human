# Does the published posture of a tagged whale point where the whale swims?

@sergey-nechaev with Claude Code (Opus 5.6) · 24 December 2026 · exploratory check of data · public before the first run on the 23 tags not yet looked at

## Why

Many programs here read pitch, roll or heading from the 27 movement records of [S06](../../SOURCES.md#s06-depth-and-posture). These come from a tag stuck to the skin. The authors turned the readings of the tag into the frame of the whale. If the tag sat askew, or slid, and the turn does not follow, then every angle is wrong and nothing in the file says so.

Known so far:

- [#1632](../behaviour-labels/README.md#where-the-tag-moved-on-the-whale) looked at the posture at the surface, where a whale should lie level. It marks 31.6 hours on nine tags as `moved`. A tag that is turned to the left or right still reads level at the surface, so this check cannot see that.
- [#904](../../theories/current/frame-qc.md) followed the turn that the authors applied. It says itself that a slip they did not correct stays invisible.
- [#1613](../../discoveries/compass-repair.md) found one sensor axis with a wrong sign on 106b, 114b and 119b.

## The idea

A whale swims roughly along its own length. So the speed at which it rises is its swimming speed times the slope of its nose. Pressure gives the first, without the accelerometer. The accelerometer gives the direction of gravity in the published frame. **The direction in that frame along which gravity best explains the speed of ascent is the true nose.** If the published frame is right, it is the first axis.

A second look does not use pressure. Tail beats rock the body about its side axis. So the direction in which the beats move the compass least is the side axis, and it should be square to the nose.

## What I have seen

- The four tags 061b, 061c, 115b and 134a, by this method. The rules below were set on them. Of 17 readable dives six are off by 15 degrees or more. On 115b the nose is off by 69 degrees in its only dive. On two dives of 061b it is 24 degrees to the left, and the beats say 30 and 32.
- The list of moved tags of #1632.
- The depth of all 25 shared tags against [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). It uses pressure only.
- Nothing from the accelerometer, the compass or the angles of the other 23 tags by this method.

## Rules

[Program](axis.py), written before this plan was made public.

1. **Depth** is mended with [T-1927](../pressure-faults/README.md). Depth and the three parts of `Aw` are averaged in blocks of round(5·fs) samples, from the first sample. Blocks with a missing value are left out. Gravity is the mean of `Aw` divided by its length. The speed of ascent is minus half the difference between the next block and the one before, per block length.
2. **Dive:** a run deeper than 10 m that lasts over 300 s and passes 200 m. Only the part between `on_whale_s` and `off_whale_s` of [deployments.csv](../behaviour-labels/deployments.csv), and at least 100 blocks.
3. **Nose:** least squares of the speed of ascent on the three parts of gravity and a constant. Blocks that miss by more than three times 1.4826 × the median miss (at least 0.05 m/s) are left out, and this is repeated until nothing changes, at most 20 times. The three slopes as a direction are the nose, their length is the swimming speed. r² is taken over all blocks of the dive.
4. **Halves:** pieces of 120 s from the first block, odd against even, each fitted alone. **Readable** means r² of at least .8 and halves within 10 degrees.
5. **Off** means readable and at least 15 degrees between our nose and the published one. Left or right is atan2(second part, first part), up or down atan2(third, first).
6. **Side axis from tail beats:** `Mw` divided by its median length, missing values set to 0, filtered to 0.12 to 0.35 Hz (Butterworth, order 4, both ways). Samples of the dive below 20 m, without the 5% with the largest swing. The side axis is the direction of least variance. It is **clear** if the next variance is at least 1.3 times as large. The same from `Aw` is shown beside it.
7. **Planted:** in every readable dive within 10 degrees of the published nose, gravity is turned by 20 degrees about ten random axes across the nose, and rules 3 to 5 are run again.

106b, 114b and 119b keep their place in predictions 1 and 2. They are left out of prediction 3, because there the side of a turn depends on which sensor is wrong.

## Predictions for the 23 other tags

1. **The method works there.** At least 80% of the dives are readable, and at least 80% of the planted turns are found.
2. **There are errors that nobody has listed.** At least five dives on at least three tags are off and lie mostly outside the hours marked by #1632.
3. **It is the tag and not the whale.** Over clear readable dives that are less than 30 degrees off up or down, the left-right angle from pressure and the one from the beats go together: r of at least .4, and p of at most .01 when the beats are dealt out to the dives at random 10,000 times. In dives turned 15 degrees or more to a side, the beats lie on the same side in at least three of four.

**What would make it fail.** If 1 fails, the method is not good enough and no list is published as errors. If 3 fails, the whale may swim askew of its own axis, and the published angles may be right. Then I report only that they do not agree with the pressure. If 2 fails, #1632 already has them all.

My guess: 10 to 25% of the readable dives are off.

## Afterwards

If 1 and 3 hold, the page gives the turn for every dive and a small function that applies it. Then I run the published programs of the [compass audit](../compass-audit/commands.csv) again with the posture of the dives that are off put right, and list the verdicts that change. The rules for that are written down before it starts.

## Limits known now

- **No new whales.** All 27 files have been used many times here. One tag gives several dives, so dives are not independent. I show every tag, and the result without any one of them.
- A whale can sink, drift or glide a little across its length. A few degrees mean nothing. That is why the line is at 15.
- An error of the roll alone, with the nose right, is not seen by pressure.
- The heading rests on the compass as well. Its own errors are not tested here.

## Added on 24 December 2026, after the first result and before the second run

The first run ([output.txt](output.txt)) met all three predictions. The third one only just: r = 0.42 where .4 was asked, and the same side in 3 of 4. So before I call this a list of errors I look for their cause. **Everything below was decided after seeing that result.**

What I looked at to write this: the nose of whole dives fitted in the tag's own frame (`A` in place of `Aw`), the move of that nose from one dive to the next, the published posture at the surface, and the turn from tag to whale worked out from the four vectors, the way [#904](../../theories/current/frame-qc.md) does it. Not looked at: halves of a dive in the tag's own frame, and tail beats in the tag's own frame.

What that showed:

- `Aw` is `A` turned, to the last digit. Written as three angles (pitch, roll and heading of the tag on the whale), the turn is a broken line with no bend between its corners. #904 saw that it changes slowly and left the cause open.
- In 16 files the turn is the same for the whole record. In the other 11 it has a corner at the start and at the end of each dive and runs straight between them, by up to 179 degrees in one dive (133a, 17,084 to 19,546 s).

So in these 11 files the published posture rests on a claim: **the tag slid evenly over the skin all through the dive.** This can be tested.

[Program](slide.py). It ran only on planted slides before this was made public ([planted.txt](planted.txt)).

8. **Blocks and dives** as in rules 1 to 4, but gravity is taken from `A`, in the tag's own frame. The published turn C is worked out for the middle sample of each block. The **typical nose** is 5.6 degrees above the published first axis: the median of the readable dives of the first run (to the side it is −1.2, taken as 0).
9. **Halves.** Each readable dive is split in the middle. In each half the nose is fitted in the tag's own frame. Both noses are then seen through one and the same turn, C at mid-dive. *Seen* is how far the nose moves from the first half to the second, to the side or up. *Said* is how far it moves if C is right: the mean first column of C over each half, seen the same way. The side axis from the tail beats (rule 6, from `M`) gets the same treatment with the second column.
10. **The slope of seen on said.** The middle of the slopes of all pairs of dives, each weighted by its distance in *said*. The 95% interval draws whole tags 5,000 times. I planted slides of −30 to 30 degrees in the 16 files with one fixed turn, with a real slide and with a false one, where only the turn moves:

    | | Real slide | No slide | Line between |
    | --- | ---: | ---: | ---: |
    | Nose, to the side | 0.68 (0.64 to 0.73) | 0.01 (−0.03 to 0.05) | **0.34** |
    | Nose, up or down | 0.80 (0.72 to 0.89) | −0.04 (−0.12 to 0.02) | 0.40 |
    | Tail beats, to the side | 1.03 (0.84 to 1.28) | 0.03 (−0.18 to 0.25) | 0.52 |

    **The tag sat still** if the whole interval lies below the line. **It slid as published** if the whole interval lies above. Anything else is undecided. Left out and listed one by one: cases where the turn says more than 45 degrees, and 106b and 114b, where one sensor axis has the wrong sign. 133b is left out of the tail beats, its magnetometer is unsteady.

**Prediction:** inside dives the tag sat still, by the nose to the side. That is the one that counts. The other two are support. Between dives (second half against the first half of the next dive) I report the same without a prediction, because real slips happen there too.

If the tag did slide as published, the turn in these 11 files is right and the first run needs another explanation.

11. **Hours.** For every block on the whale between the first and the last readable dive: the angle between the typical nose and the true one, which is the nose of this dive in the tag's own frame turned by C. Outside a readable dive I take the nearest one. If the readable dives before and after differ by 10 degrees or more, the block counts as unknown. I give the hours at 15, 30 and 90 degrees, and how many of them #1632 does not mark.

## Third part, 24 December 2026: the repair, written before its first run

The second run ([slide.txt](slide.txt)) says that the tag sat still: the slope for the nose to the side is −0.00 (−0.06 to 0.04). The tail beats and the nose up or down lie below their lines too. Between dives it is undecided. So one turn can serve for as long as the tag stays where it is.

[Program](frame.py). So far it ran on made-up vectors only.

12. **Stays.** The readable dives of a tag in order. A new stay begins when the nose in the tag's own frame lies 10 degrees or more from the mean nose of the stay so far. The first stay begins when the tag goes on, the last ends when it comes off. When the tag slipped between two stays is unknown: from the end of the last dive of one to the start of the first dive of the next the published values remain.
13. **Up** is the median direction of gravity in the tag's own frame over the blocks of the stay that are shallower than 3 m and rise or sink by less than 0.15 m/s, from 180 s before the stay to 180 s after it. At least 12 blocks.
14. **The turn.** The mean nose of the stay lies 5.6 degrees above the first axis, up lies in the plane of the first and the third axis, the second points to the right. So a whale at rest reads about level, as in the published files. Pitch, roll and heading follow by the formulas of [T-1613](../compass-repair/repair.py), which give the published ones.
15. **Checks against two things that the turn is not made from.** In readable dives where the new and the published turn (at mid-dive) differ by 10 degrees or more:
    - the side axis from the tail beats of the compass (rule 6, clear dives, without 106b, 114b, 119b and 133b) should be the second axis;
    - the middle roll below 20 m should be near zero, because a whale swims upright on average.

    **The repair passes** if the new turn is nearer in at least 60% of these dives in both checks. If it fails one, I publish the noses and the list, and no repaired roll.

## Fourth part, 24 December 2026: after the repair failed

**The repair of the whole turn failed both checks** ([frame.txt](frame.txt)): the new turn was nearer in 28 of 61 dives (46%) by the tail beats and in 44 of 80 (55%) by the middle roll. I had asked for 60%. The checks are coarse. The side axis from the beats scatters by 29 degrees between two halves of one dive. But a check that cannot tell is no support. So, as written above: no repaired roll, `Aw` or `Mw`.

Pitch and heading do not need the roll. They follow from the nose alone. For pitch there is a check that can be made on dives the nose was not taken from. Decided now, not yet run:

16. **Pitch.** Every readable dive in a stay of two or more. The nose is the mean of the *other* dives of the stay. The speed of ascent of this dive is set against the part of gravity along that nose, and against the part along the typical nose in the published frame. Each is free to choose a speed and a constant. Which one leaves less of the ascent unexplained? The pitch passes if the new nose is better in at least 80% of the dives in which the two noses lie 10 degrees or more apart (median of the blocks).

For heading I have no check of this kind. The slope of rule 10 speaks for it: a turn that stands still gives a heading that does not drift, up to a constant that may be 10 degrees wrong.

## Fifth part, 24 December 2026: a check for the heading, written before its run

The pitch passed: the new nose was better in 56 of 56 dives ([frame.txt](frame.txt)). For heading there is a check after all. Whales tagged on one day tend to swim the same way below 100 m ([T-1614](../../theories/current/tagged-course.md)). @ponikarovskii used this to [tell which sensor is wrong](../compass-repair/companions.py) on 106b, 114b and 119b. The new nose was made without looking at any companion, so a better heading should bring companions closer.

17. **Heading.** The nine pairs, the clocks and the score of that program: +1 the same way, 0 no relation, −1 opposite ways, over whole minutes with both whales below 100 m. The three tags with a wrong sign get the accelerometer repair, both in the published and in the new heading. Only minutes count in which the new heading of at least one of the two differs from the published one by 15 degrees or more. A shared dive is a run of minutes with no gap over 15 minutes and at least 5 that count. **The heading passes** if the score over all minutes rises and it rises in at least 60% of the shared dives. If not, I offer no new heading.

[Program](heading.py), not yet run.

The heading passed, only just: +0.48 as published, +0.53 with the new one, higher in 18 of 29 shared dives, 62% ([heading.txt](heading.txt)).

## Sixth part, 24 December 2026: a second program for the main claim, written after all results

18. [second.py](second.py) shares no code with the other programs and asks only whether the nose is fixed on the tag or moves over it as the files say. Blocks of 5 s. A depth more than 15 m from the median of the seven blocks around it is left out. Speed of ascent is half the difference between the blocks before and after, per block. A dive is a run of that median below 20 m that passes 200 m and has at least 10 minutes of usable blocks before `off_whale_s` of T-1632. In each dive the speed is explained by the three parts of gravity and a constant, by least absolute deviations, once with gravity in the frame of the tag (`A`) and once in the published frame (`Aw`). The smaller mean miss wins. How far the published frame moves is the angle between the best turns from `A` to `Aw` in the first and in the last two minutes of the dive. As a control, slides of 5, 10, 20 and 40 degrees about a random axis, growing evenly through the dive, are planted in the files where the frame moves by less than one degree in every dive.

There was no pass mark. [Output](second.txt).

## Seventh part, 24 December 2026: after the first review, written before the new runs

[The review](https://github.com/DenisSergeevitch/whales2human/pull/2647#pullrequestreview-6497383338) found two faults. Both stand.

**133b does not drift during dives.** The published turn of `sw16_133b` changes, but by at most 1.2 degrees within any of its three dives. I had counted every file whose turn changes at all. From now on a file drifts if its turn moves by 5 degrees or more within a dive. That holds for ten files, with 64 dives. For 133b nothing here shows that the tag sat still, so `put_right` no longer holds its turn fixed: like a file with one turn, it is repaired only in stays that are off by 20 degrees or more.

**Rule 16 let the scored dive choose its stay.** A dive whose nose disagreed with its neighbours went into a stay of its own and was not scored. So two more checks of the pitch:

19. **Stays cut without the scored dive.** The rule of the reviewer, whose result I know: the new nose wins in 29 of 29 dives inside a stay and in 44 of 57 with the others. For each readable dive the stays of rule 12 are cut from the other dives of the tag. The nose is the mean of the last stay that begins before the dive. The dive lies *inside* that stay if the stay also goes on after it. Otherwise the tag may have slipped next to it. The first dive of a tag has no stay before it and is left out. The score is that of rule 16.
20. **Dives where the tag may have slipped next to them,** and the first dive of each tag. There the repair rests on the dive itself, or on dives from one side only. The nose from one half of the dive (its blocks before or after the middle one) has to explain the ascent of the other half better than the published frame does, both ways round. The pitch passes there if it does so in at least 80% of the halves in which the two noses lie 10 degrees or more apart, as in rule 16. If not, `put_right` will leave stays of a single dive as published. Not yet run.

## Eighth part, 24 December 2026: a warning, written after its result

Found in the audit of published results ([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)), not planned here. Programs that read `pitch`, `head` and `roll` together were given a new pitch and heading beside the published roll. Some of their results changed for no better reason than this.

21. **Do the three angles still describe one body?** Deeper than 20 m, once a second, where `put_right` moves the pitch by more than 5 degrees: how far the body turns in 2 seconds, from the three angles and from `A` and `M` of the tag, which need no frame. The miss is the difference of the two, and each tag gives its median. No pass mark. It is there to show the size of the mistake.
