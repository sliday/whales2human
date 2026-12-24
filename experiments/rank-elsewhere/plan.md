# Plan: do sperm whales swim side by side anywhere but at the one lander?

Written before any score, 24 December 2026. Owner @NikitaZhidkov, with a Claude Code agent (Opus 5.6). [Program](rank.py) · [counts](counts.txt) · [made-up whales](test.txt)

## Question

Two sperm whales a few kilometres apart travel the same way. Is one beside the other, or ahead of it?

[Side by side](../../discoveries/side-by-side.md) (@abarsegov, #1256) found "beside" for hunting whales at one seafloor lander off the United States. Its own second site did not carry it. **We ask the same of whales that wore GPS tags in two other seas.** Nobody in this project has scored that, and we found no published answer. Pages, LOG and open pull requests were searched.

**Closest results.**

- Whitehead (1989), [Formations of foraging sperm whales](https://doi.org/10.1139/z89-303), saw it from a boat off the Galápagos: ranks about 550 m long across the direction of travel, which kept their heading for hours. So "side by side at the surface, within some hundred metres" is old knowledge. New here is the distance of 0.5 to 5 km, positions from tags, and two other seas.
- [#1929](https://github.com/DenisSergeevitch/whales2human/pull/1929), [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) (@Danikanik), [#2496](https://github.com/DenisSergeevitch/whales2human/pull/2496) and [#2551](https://github.com/DenisSergeevitch/whales2human/pull/2551) used the same tags. They show that whales near each other share a course and ask who leads. None asks where the second whale is relative to that course.

**Encounters shared:** all of them, with those four pull requests. None with the lander.

## The number to repeat

The score is cos(2 × angle), where the angle is between the line that joins two whales and their common course. It is -1 for side by side, 0 for no relation, +1 for one behind the other.

The ranges at the lander were at first wrong. @GusevV1987 found the fault in review of #2150, and @abarsegov corrected it in open [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272). We use only the corrected table (`experiments/adeon/corrected/heading-windows.csv`, SHA-256 `e27b557b...`).

| Lander, season 2019-2020 | Score |
| --- | ---: |
| Published in #1256 | -0.496 |
| Corrected in #2272 | -0.474 |
| Our rebuild from the corrected table, own code, 26 station-days ([lander.py](lander.py)) | -0.444 |
| **Same, groups faster than 0.4 m/s, no weights (the measure used here)** | **-0.416** |
| Same, each day counted once | -0.155 |
| Season 2018-2019, exploratory, as published | -0.284 |

Our rebuild has 588 pair-minutes, not 781, because the table leaves out minutes without a usable speed. Made-up whales without a rank, heard by a made-up lander, score -0.02 to -0.04 and never as low as the real one. So the lander's result is not a product of its geometry as far as we can imitate it. Its weak side is the row "each day once".

## Data

Both CC0, by Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios, Tomas M. Follett and, for the second, Martha H. Winsor. No sound. Hashes in [inputs.sha256](inputs.sha256).

- **California:** Gulf of California 2007 and 2008, [doi:10.5441/001/1.rj857167](https://doi.org/10.5441/001/1.rj857167), `gps.csv`, 26 whales. Ten also have depth once a second.
- **Mexico:** Gulf of Mexico 2011 and 2013, [doi:10.5441/001/1.44cb3946](https://doi.org/10.5441/001/1.44cb3946), 17 whales. Its Argos positions ([doi:10.5441/001/1.tj291471](https://doi.org/10.5441/001/1.tj291471)) only check the clock.

## Rules

1. **Fixes.** Keep rows marked visible, not marked as outlier, with a position. Two fixes of one whale at the same second: the later row. Kilometres: longitude × 111.32 × cos(median latitude of the sea), latitude × 111.13. A fix reached and left at more than 4 m/s is a spike. The worst goes first, then speeds are worked out again, until none is left.
2. **Position between fixes:** on a straight line, never across more than 2 hours without a fix.
3. **A moment** of a pair is the time of a fix of either whale. It counts if each whale has a fix within 20 minutes, both have positions one hour before and one hour after, they are 0.5 to 5 km apart, and their common speed is at least 0.4 m/s. Moments of a pair are at least 30 minutes apart, taken from the first on.
4. **Common course:** the mean of the two whales' displacements from one hour before to one hour after.
5. **Group:** all whales tied by any moment in one calendar year, directly or through others. This is the unit.
6. **Score:** the mean over the moments of a group in one UTC day, if there are at least three. Then the mean over the days of the group. Then the mean over groups, each weighted by the square root of its days.
7. **Interval:** 95%, groups drawn with replacement 4,000 times.
8. **Chance:** each group's line is turned by its own random angle, 4,000 times. So a group that keeps *some* shape for weeks is one piece of evidence, not many. p is the share of turned sets with a score as low as the real one.

## Who qualifies (counted without any angle)

592 moments, 8 groups. One group (7 moments) has no day with three. **559 moments, 38 days, 7 groups** are scored: 23 of 26 whales in California and 4 of 17 in Mexico.

| Group | Whales | Pairs | Days | Moments | Median km | Median m/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| California, 3 to 10 April 2007 | 7 | 9 | 6 | 100 | 3.3 | 0.92 |
| California, 27 to 30 March 2007 | 5 | 9 | 4 | 155 | 1.3 | 0.96 |
| California, 30 April to 1 May 2008 | 4 | 5 | 1 | 4 | 1.1 | 0.50 |
| California, 20 to 28 April 2008 | 4 | 5 | 6 | 72 | 1.3 | 0.68 |
| California, 29 June 2008 | 3 | 3 | 1 | 12 | 2.3 | 0.76 |
| Mexico, 14 July to 8 August 2013 | 2 | 1 | 17 | 207 | 1.6 | 0.86 |
| Mexico, 4 to 21 August 2013 | 2 | 1 | 3 | 9 | 2.2 | 0.71 |

The largest group has 28% of the weight. Each group is also shown alone.

**Clocks** ([clock.py](clock.py), [output](clock.txt)). In Mexico the Argos positions carry the satellite's time. The GPS tracks of the pair-rich whales fit them best within 10 minutes of zero. In California each tag's fixes fall in its own surface minutes. That does not compare two tags, and T-1669 could not exclude a minute or two. So the made-up whales below include clocks that are wrong by 10 minutes. A late clock moves a whale along the course, which works against a yes.

## Decision

- **SIDE BY SIDE:** the interval is below 0, p ≤ 0.03, and the score stays below 0 without the largest group.
- **NOT AS AT THE LANDER:** otherwise, if the whole interval is above -0.21.
- **UNDECIDED:** otherwise.

A rank as strong as at the lander gives about -0.30 here, not -0.45, because whales stray and lines lag behind turns. -0.21 is two thirds of that. So a "not" excludes a rank *as strong as at the lander*. It does not exclude one half as strong.

## Would the rule notice, and would it cry wolf?

Made-up whales at the real fix times of the real tags, 300 trials each. [All 19 worlds](test.txt).

| World | Mean score | Side by side | Not as there | Undecided |
| --- | ---: | ---: | ---: | ---: |
| No rank, four versions (places last 6 hours or 2 days, on the map or turning with the group) | 0.00 to +0.02 | 2 to 5% | 61 to 80% | 17 to 38% |
| Each group keeps a shape, at an angle drawn by chance | -0.01 | 4% | 46% | 50% |
| **Rank as at the lander** | -0.30 | **95%** | 0% | 5% |
| Same, course changes every 2 hours | -0.29 | 94% | 0% | 6% |
| Rank as in the lander's first season | -0.19 | 69% | 8% | 23% |
| Half of the lander's rank | -0.14 | 42% | 26% | 32% |
| In line | +0.44 | 0% | 100% | 0% |
| Artefact: no rank, clocks 10 min wrong | +0.02 | 1% | 87% | 12% |
| Artefact: no rank, GPS error 0.4 km | -0.01 | 5% | 81% | 14% |
| Artefact: no rank, narrow corridor | +0.11 | 0% | 97% | 3% |
| **Nobody keeps a place: equal speeds, courses wander by 15 degrees** | **-0.26** | **86%** | 1% | 13% |
| Same, but speeds wander as much | 0.00 | 2% | 75% | 23% |

**The row in bold near the end is the strongest rival of any yes.** Two whales that swim equally fast on slightly different courses drift apart to the sides, never forward or back. That makes a rank with nobody keeping a place. The lander cannot exclude this either, as far as we know.

So a yes here is a yes to the *shape* only. One planned row looks at the cause: the direction in which one whale moves as seen from the other (where at least 0.1 m/s). If the shape is only drift, that motion must lie across the course: -0.56 in this world, -0.4 to -0.7 in variants of it. Where places are kept it is -0.16 to +0.24. We will read below -0.35 as "drift is enough" and above -0.2 as "drift alone does not make it". It has no vote, and other ways of keeping a place may give other numbers.

## Planned rows without a vote

Without each group; each sea; weights of squared speed as at the lander; 0.5 to 1.5, 1.5 to 3 and 3 to 5 km; faster and slower than 0.8 m/s; the motion of one whale seen from the other; pairs whose velocities differ by less than 0.3 m/s and the rest; the course of the two hours before only and of the two hours after only (a real rank should show with either); the pair's course 6, 12 and 24 hours earlier and later (a fixed shape on the map would show here too); later than 24 hours after the group's first moment (whales were tagged close together); fixes of six satellites or more; both fixes within 10 minutes; 0.2 to 0.5 km and 5 to 10 km apart; the course of other tagged whales within 10 km instead of the pair's own; hunting or not by the depth tags (every whale of the pair with a depth record went below 200 m within half an hour).

## How this differs from ideas dropped earlier

- *Hatteras and Gulf of Maine:* those recordings give directions but no distances. GPS gives both.
- *A line fixed on the map:* had nothing to be compared with. Here the comparison is the course, and a map-fixed shape is a made-up world and a planned row.
- *Does the rank turn with the course within a day:* too weak. We do not ask it.

## What had been seen before

- The distances, speeds and number of moments of these pairs, and that they share a course (#1931, #2551).
- The scores of #1931 on who leads and who closes in, in the pair of 2013 and in California. They say nothing of beside or behind that we could read off, but they are the same whales.
- The lander's result, in full.
- An earlier agent in this lane wrote the first version of the program and lost its connection. Its folder and scratch files hold counts and made-up whales only. We found no output of a real score and made none. The present agent checked its code and added the two worlds without places, two more with a rank, the motion row and the clock check.

## What this cannot show

- That whales listen to each other or keep a place on purpose.
- That the whales were clicking. There is no sound. They are tagged whales, and most of their company had no tag.
- Anything closer than 0.5 km, where GPS errors matter, and so nothing on the ranks seen at the surface.
- The course is taken over two hours here and over five minutes at the lander.
- Seven groups in two seas. They are not a sample of the species.

## Note added after the score, 24 December 2026

The rules above are unchanged. One comparison in this plan was not fair, and we noticed it only after scoring. The table calls -0.416 "the measure used here". It lets every pair-minute count alike, while our rule first averages each day. Counted our way, the lander scores **-0.297** (-0.542 to -0.029) on 17 days. See the [result page](../../theories/failed/rank-elsewhere.md#the-lander-counted-our-way).

A second agent then checked the study. Four more things in this plan need a note. No rule and no result changes.

- **Expected value and limit.** -0.30 and the limit of -0.21 rest on the same unfair number. For a lander counted by days, all sites, we should expect about -0.20 here, and two thirds of that is -0.13. The share found is then 69%, not 95% (the row "rank as in the lander's first season").
- **"Half as strong".** The row "half of the lander's rank" is half of the unfair number. Half of the fair one is about -0.15, which is found in 24%.
- **The world where nobody keeps a place.** The program also draws each whale back to its group within 6 hours. We should have said so, because the 86% depends on it. See the [result page](../../theories/failed/rank-elsewhere.md#can-drift-look-like-a-rank).
- **Rule 1, the worst spike.** Worst means the highest value of the slower of the two speeds, to and from the fix. On a tie the earlier fix goes first. That gives 35 spikes in Mexico. The second agent's program, written from this text, drops 33. The 592 moments and the score are the same.

**Second note, 24 December 2026, after the maintainer's review.** Rule 4 is unchanged: the course runs over two hours, and that alone decides. Rows with other course lengths are not planned. We added them after the score, and our first version computed them wrongly: it still chose the moments by rule 3 with the two-hour course. @DenisSergeevitch found it. With one course length used throughout, one hour gives -0.196 (-0.407 to -0.006), chance .032, which misses "side by side" by the limit of .03 alone. See the [result page](../../theories/failed/rank-elsewhere.md#a-shorter-course-points-to-the-side).
