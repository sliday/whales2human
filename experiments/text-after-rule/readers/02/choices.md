# Choices · packet 02 (scan or gaze, the speed)

Written before any window, slope or tag count of the plan was computed. Looked at before: column names, sample rates, missing values, depth jumps, sign conventions of the angles, the match of listed click depth and `p`, the first and last click of each tag. **(!)** marks points I expect to move a count or a score.

"P1" is `linked/experiments__scan-step__plan.md`, "T" is `linked/theories__current__scan-step.md`.

## Windows (handed over to T-1894)

1. **(!) "The windows of 20 s of T-1894 on the 20 tags of its first plan".** No text lists the 20 tags. The data folder has 24 posture files. sw14_106b, 114b and 119b are named as left out. sw16_133b has no clicks in the table (and a faulty compass). That leaves 20: 106a, 114a, 119a, 061b, 061c, 078a, 078b, 078c, 085a, 090a, 090b, 091a, 091b, 097a, 100a, 100b, 103a, 115b, 133a, 134a. These lie on 14 dates, while P1 prints 13 dates, so my list may not be the author's (the release has 27 files, three are not in the folder). I start from these 20.
2. **(!) "a tag 40 windows" (P1 notes).** Readings: applies here too as a rule of the windows of T-1894, or only the 25 of this plan counts. I apply 40 search windows first, since a tag below it could not be one of the 20 tags of the first plan.
3. **"with the right clicks for sw16_134a".** The text does not say which. `sources.md` says: join 134a with `sw16_134ad`. Taken.
4. **Dive:** "a stretch below 200 m". Depth `p` at whole seconds, run of seconds with p > 200, no joining of runs. A run cut by the end of the record counts.
5. **Bottom part:** first to last second deeper than 70% of the greatest depth of that dive, "must have 300 s": last minus first >= 300 s.
6. **Windows** start at the first second of the bottom part and follow without gaps. A window must end by the last second of the bottom part.
7. **(!) "left out if a gap below 0.25 s or above 4 s lies in them or within 20 s of them".** Any gap between two successive clicks of which some part lies between 20 s before the start and 20 s after the end. Time before the first and after the last click of a tag counts as a pause. Other reading: only gaps whose clicks lie wholly inside that stretch.
8. **"A window needs 8 clicks":** clicks with start <= time < start + 20. Median gap: median of the differences between these clicks.
9. **(!) Clock errors.** `sources.md` says that clicks of sw15_091a after 6,432 s run 11.23 s ahead of the posture and that sw15_078c skips 9 to 17 s at 16,346 s. Neither plan names a correction, though this plan names the one for 134a. I use the times as listed. A run with 091a moved is shown beside it.
10. Duplicate or unsorted clicks: none found.

## Turning

11. **(!) "the turning sideways"** has no formula in the plan. T says: "In true degrees of the sphere, with the tilt of the body taken out". P1: angle through which the nose moves in a second, from acceleration and compass smoothed below 0.08 Hz, mean over 20 s. I take: smooth the whale-frame acceleration `Aw` and field `Mw`, work out tilt and heading, and per second |change of heading| x cos(tilt). Mean over the 20 seconds. Other reading: turning about the back-to-belly axis of the body.
12. **The filter** is not named. Butterworth low-pass of order 4 at 0.08 Hz, run forward and backward (no delay). The few missing samples (078b, 115b, 134a) are bridged by a straight line. They lie outside the time with clicks.
13. The posture is taken at whole seconds (nearest straight line between samples, 134a has 12.5 Hz).

## Speed

14. **"the tilt of the nose"**: mean over the seconds of the smoothed tilt of the window (or half). Speed = -(change of depth)/(seconds)/sin(mean tilt), signed, so that a whale that sinks with its nose up gets a negative speed and falls out by the limits. Depth change: raw `p` at the last minus at the first second of the window (20 s apart), halves 10 s each.
15. **"more than 20 degrees up or down in the window and in both its halves"**: the size of the mean tilt, in each of the three. Not every second.
16. **(!) "and the speed comes out between 0.3 and 5 m/s"**: could mean the speed of the window only or also those of the halves. I take the window only, since only one speed is defined in that sentence. The trust needs logarithms of both halves, so it uses the windows where both half speeds lie in the same limits. The other reading is shown beside.
17. **"Dives with 4 such windows, tags with 25"**: at least 4 windows in a dive, then at least 25 left in the tag.

## Fit

18. **(!) "Within dives, depth, place in the dive and tilt (signed, size, square) taken out ... in one fit for each tag".** Ordinary least squares per tag: one constant per dive, mean depth, place, place squared, tilt, |tilt|, tilt squared, log gap, log speed. Slopes shared by all dives of the tag. The plan says only "place in the dive". P1 says "straight and squared", which I take over for the place and not for depth.
19. **"Place in the dive"**: middle of the window as a share of the dive (the stretch below 200 m). Other reading: share of the bottom part.
20. **"Tags weighted by the root of their windows"**: weight = square root of the number of windows in the fit.
21. **"Interval over dates"**: whole dates drawn with replacement, 20,000 draws, weighted mean over the tags drawn, 2.5 and 97.5 percentiles.
22. **(!) "divided by the trust of the speed, which comes from the two halves".** No formula. I take: correlation r of the log speeds of the two halves after the same things as in the fit (dive constants, depth, place, tilt, gap) are taken out in each tag, pooled over tags, stepped up to the whole window by Spearman-Brown, 2r/(1+r). One number for all tags. Other readings: only the dive means taken out, r not stepped up, one trust per tag. The slope and both ends of the interval are divided by the same number, whose own error is not added.
23. **Scatter within dives** (24% in the plan): standard deviation of log speed about the dive mean. Shown only for description.

## Vote and checks

24. **The vote** read literally. "Lies below 1 and reaches below 0": upper end < 1 and lower end < 0. "Lies above 0 and holds 1": lower end > 0 and upper end >= 1 (lower end <= 1). Between: lower end > 0 and upper end < 1. All else undecided.
25. **Steeper windows (30, 40 degrees):** same rules with the limit changed in window and halves, same minimum numbers, trust worked out anew. For 40 degrees few tags may stay.
26. **Rival (b), "speeds before and after the window":** no rule given. I take the mean of the log speeds of the 20 s before and of the 20 s after (same tilt and speed limits) in place of the speed of the window. A check, no vote.
27. The power run, the second program with pairs and the size of the step are side analyses and are skipped, as `rules.md` says.

## After the first count

No reading and no line of the main run was changed after the first count. Added afterwards, as side runs only:

- The other reading of choice 7 (a gap counts only if both its clicks lie within the 60 s) is run beside the main one. It moves the counts most: 3,371 search windows instead of 1,742, 19 tags instead of 9 in the fit, slope −0.14 (−0.28 to −0.00) instead of −0.44 (−0.67 to −0.15). Same verdict. I saw that neither reading gives the 2,674 windows printed in P1, and that a count of "only too few clicks" above zero, as P1 prints (548), is impossible under my main reading. That speaks for a rule of the author that sees only the clicks inside the stretch. The rules forbid a change of reading for that reason, so the main run stays.
- A check of the program: the slope of the sideways turning on the gap alone, over all search windows, is −1.03 in my main windows and −0.96 in the other reading (T prints −0.94), and the median step is 0.42 to 0.43 degrees. So turning, gap and fit are likely as meant.
- With my main reading the check at 30 degrees keeps one tag, at 40 degrees none, and the speeds before and after leave none. They can be read only in the side run.
