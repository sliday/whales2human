# T-2152 · A whale that calls on the way down starts hunting right after the call, on Azores whales

**The forecast missed its threshold. 13 hunts started just below a coda of the same whale, 8.5 were expected by accident (one-sided p .074, the plan asked for .05).** The direction is the one seen off Dominica. No progress check moves.

A sperm whale leaves the surface in silence and switches on its search clicks somewhere on the way down. Off Dominica 24 of 128 hunts started 7.5 to 52.5 m below the whale's own coda, and about 8 were expected. A thesis from the Azores has a drawing with the depth of seven other whales in August 2010 and every coda of the wearer ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins), Oliveira 2014, Figure III.2). The clicks of the same tags are in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The [plan](../../experiments/coda-then-hunt/plan.md) with all rules was [public](https://github.com/DenisSergeevitch/whales2human/commit/e753cf2c204ce8e3bf04422786aa3d17eae6707f) before any coda was set beside the start of its own descent.

## Result

For every start we take all descents that are at least as deep and still silent, and ask which share of them has a coda in the same 45 m. The sum of these shares is what we expect if codas mean nothing.

| | Starts right after a coda | Expected | One-sided p |
| --- | ---: | ---: | ---: |
| **Seven whales, 89 starts, as planned** | **13** | **8.49** | **.074** |
| Same, [second program](../../experiments/coda-then-hunt/second.txt) from the text of the plan | 13 | 8.49 | .074 |
| Compared within the same whale | 13 | 8.50 | .060 |
| Without 211 / 222 / 226 / 228 / 230 | 11 / 8 / 10 / 10 / 13 | 5.7 / 6.5 / 6.3 / 7.3 / 7.9 | .02 / .32 / .09 / .18 / .04 |
| Only the five whales that call | 13 | 8.93 | .093 |
| The row of the start counted too | 13 | 9.24 | .12 |
| Older codas only | 2 | 3.96 | .93 |
| *Dominica, where the rule was made* | *24* | *7.9* | *.0000002* |

Expected number, ratio (1.53), every date left out and the same whale passed. The chance did not, so by the plan the result is **not held**.

**What the descents look like.** 17 of 93 have a coda below the surface. In 13 of these the hunt starts right after one, off Dominica in 24 of 36. In the other four the whale fell silent again for another 110 m or more before it hunted.

## One point at the edge

The plan puts hour 0 at 92.83 and says that points outside are not used. The first corner of every dive line is drawn at 92.826. Read by the letter it falls out, and that gives the 93 descents and 17 with a coda that the plan prints. The author of the second program first kept this corner, saw 95 and 18, and then followed the letter. With the corner kept there are two more descents, one of them with a coda right before the start: **14 against 8.83, p .051, still not held.** Under that reading 3 of 20 small changes of the rules bring the chance below .05. Under the planned one none does (.069 to .12).

**We keep the reading that gives the counts printed in the plan.**

## What this shows and what it does not

- **It is no evidence against the tie.** By the plan, a true rate of 2 in 3 would have passed in 69% of trials and 1 in 2 in 44%. We saw 13 of 17 and still missed: on these whales codas and starts lie at the same depths, so many meet by accident.
- **It is no confirmation.** Four starts of 222b against 0.6 expected carry most of it. Without that date 8 came and 6.5 were expected.
- **Two rivals stand.** Two whales leave together, chat and part for the hunt. Then the coda marks the last moment together and switches nothing on. A drawing of one whale at a time cannot tell. The second lies in the drawing itself, see the next section.
- A coda is placed to about 7 m. Time between coda and start is not measured.
- These descents are now used for this question. The same drawing was used before for codas at the surface ([#2139](https://github.com/DenisSergeevitch/whales2human/pull/2139)). Both forecasts leaned the expected way and missed at p .08 and .07. We do not add them up, the questions differ.

## Added after review, 23 December

Found by [siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2152) after the score, with their numbers. Nothing here changes the verdict.

- **How a coda got into the drawing.** The author kept a coda only if its angle matched the angle of the usual clicks right before or after it. A coda just before a click train is therefore kept more easily than one in the middle of silence. This alone can put circles right above the starts, here and in any test on this drawing. It would also explain why so few older codas are drawn. The thesis counts 802 codas (Table III.II), the drawing holds 368 circles (the codas of one column and one row are one circle, and some may be missing). Off Dominica the wearer's codas were not chosen this way.
- **The edge point.** Hour 92.83 in the plan is a rounded number. The frame starts at 92.82639, and so does every line. The point falls out because of the rounding, not for a reason in the whales. The one hit it adds is the first descent of 211b, whose first logged click is at 79 s and 150 m, so its true start may lie before the record.
- **Just after tagging.** The plan has no rule for the first descents after the tag went on. Without starts in the first quarter of an hour: 12 against 8.88, p .17.
- **Another kind of chance.** If the sets of codas are dealt out anew among the descents of a whale, 13 or more come up in .5 to .7% of the deals. That asks if codas and starts of one descent belong together at all, also through depth. The plan asks for more than that, and its answer stays .074.
- **Descents without a start** stay in the comparison as "still silent" to the end. Off Dominica, without them, 125 starts remain and 24 come against 8.3 expected.

**Rules of the Dominica count that stood only in the program.** Depth is taken at whole seconds, the sample nearest to each. The grid is 3600/56.324 s wide and 14.9 m high, and a point goes to its nearest row. The wearer's own codas have Focal = 1, heard ones 0. On sw15_091a 11 s are missing after 6,433 s and are filled with the last depth. sw15_078c is cut at 16,346 s, where its depth jumps by 5.4 m in 0.2 s. A tag is left out if its two depth records differ by more than 20 m in the middle. Without the fill, the cut and this check there are 135 starts, 26 against 8.3.

**Two corrections.** The row "Without any one date" of the plan (91 to 127 starts, 14 to 24, 5.3 to 8.0, p .0005 or less) left out blocks of ten days, because the program cut the date one digit short. By single dates it is 112 to 127 starts, 19 to 24 against 6.3 to 8.1, p .00001 or less. The [program](../../experiments/coda-then-hunt/dominica.py) and its [output](../../experiments/coda-then-hunt/dominica.txt) are fixed. The plan stays as it was. The line by whale in [score.txt](../../experiments/coda-then-hunt/score.txt) leaves out two whales with no hit: 228b (0 against 0.8) and 230a (0 against 1.5).

**Next:** the table of codas behind the figure, with times to the second. Then the wait from coda to first search click can be compared with the same second on silent descents. The rule fails if hunts start within 30 s of a coda as often as on descents as deep and as old.
