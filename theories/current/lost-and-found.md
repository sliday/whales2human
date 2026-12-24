# T-2418 · When tagged whales drift more than 40 km apart, do they meet again more often than by accident?

**Undecided.** Pairs of tagged sperm whales that had been together and then drifted more than 40 km apart came back within 16 km of each other 38 times. Accident alone gives about 27, and anything from 11 to 47 would be ordinary (p = .15). We cannot say that they find each other, nor that they do not.

**Two weaknesses of the test, both found after the score:**

- **It was blunt.** Even twice as many meetings as by accident would have given a "yes" in only about 30% of tries.
- **It hangs on one setting.** Chance comes from moving the whales' clocks in steps of 12 days. With steps of 8, 16 or 24 days the same rule would have said "no, by accident".

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2418](https://github.com/DenisSergeevitch/whales2human/pull/2418) · 23 December 2026 · [plan, public before the score](../../experiments/lost-and-found/plan.md) · [output](../../experiments/lost-and-found/output.txt) · [review](../../experiments/lost-and-found/check.txt) · [replay](../../experiments/README.md#t-2418-lost-and-found)

## Why this question

A whale's hunting clicks can be heard by another whale at about [16 km](https://doi.org/10.1007/s00265-002-0548-1), its codas at about [4 km](https://doi.org/10.1242/jeb.246442). If these sounds are all that holds companions together, the tie is cut beyond that, and they meet again only because they use the same waters. If they still find each other, they have another way, and two whales acting together is no sign that one listens to the other.

One sound may reach further. **Slow clicks**, known mostly from large males, may be heard up to [60 km](https://doi.org/10.1007/s00265-002-0548-1) away. Counting only losses beyond 60 km gives 30 meetings against 20.4 by accident (p = .13), beyond 80 km 21 against 13.7 (p = .16). Both variants were planned, and both are undecided too.

**What was known.** The team that tagged the whales of 2002 to 2005 had already described single reunions in its [report of 2008](../../SOURCES.md#s2418g-satellite-tagged-whales-of-the-gulf-of-mexico) (section 4.5.3). One whale left its group, went up to 368 km away and met it again 26 days later. Two males met again 90 and 130 days after tagging. A [later paper](https://doi.org/10.1111/j.1365-294X.2011.05274.x) uses the same whales. New here is the comparison with accident. Meetings of these whales are among the 38. The second case was read before the plan, the first was found by the review, after the score.

## Result

Positions from satellite tags in the northern Gulf of Mexico: 51 whales of 2002 to 2005 and 17 of 2011 and 2013 ([sources](../../SOURCES.md#s2418g-satellite-tagged-whales-of-the-gulf-of-mexico)). For chance, each whale's clock is moved by up to 72 days, so the whales go to the same places at the wrong times.

| | Losses | Meetings within 60 days | By accident | p |
| --- | ---: | ---: | ---: | ---: |
| **All losses (decides)** | 117 | **38** | **27.3** (10.6 to 47.3) | **.15** |
| Losses that lasted two weeks or more | 53 | 13 | 11.4 (0 to 27.5) | .37 |

- **"Yes"** needed p of .025 or less in the first row and .05 or less in the second. **"No"** needed at most 1.25 times chance in the first row. It is 1.39 times.
- The planned variants (8.3 km, 60 or 80 km, 4 hours, 30 or 120 days) give p from .11 to .34.
- **38 counts pairs.** A whale that rejoins three tagged companions counts three times. The 38 come from about 28 separate reunions.

## The answer depends on how chance is made

All of this was chosen after the score, and nothing here is a claim.

**1. Seasons.** The plan put all seasons in one pot, though they differ a lot. Taken season by season, accident gives 18.7 instead of 27.3 ([after.txt](../../experiments/lost-and-found/after.txt)). This looks firmer than it is, because of 2002. That year has 7 of the 38 meetings and none with moved clocks. But the moved clocks left only 173 watched days there, too few to measure a rare event. Up to about 5 meetings by accident would still fit. The p of .001 for 2002 in the output is not usable.

**2. The size of the step.** Meetings by accident, against the 38 seen:

| Clocks moved in steps of | One pot, as planned | Ratio | p | Season by season | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8 days | 35.7 | 1.07 | .42 | 31.1 | .29 |
| 10 days | 26.8 | 1.42 | .21 | 23.0 | .20 |
| **12 days (plan)** | **27.3** | **1.39** | **.15** | 18.7 | .07 |
| 14 days | 26.2 | 1.45 | .21 | 20.4 | .12 |
| 16 days | 34.6 | 1.10 | .40 | 34.1 | .36 |
| 20 days | 25.8 | 1.47 | .23 | 25.4 | .25 |
| 24 days | 33.1 | 1.15 | .33 | 16.6 | .04 |

With 12-day steps and seasons apart this leans towards "they find each other". With 16-day steps the surplus is almost gone. In the planned form no step comes near the .025 that a "yes" needs.

**3. The same pairs in the same weeks.** Take each true loss and move only the other whale's track, by 12 to 72 days. That gives about 20 meetings against the 38, and about 8 against the 13 after lasting losses. For 2002 it gives about 4 against 7. This also shows a surplus, but the moved copies are not independent, so there is no p.

## What else the checks show

- **The surplus sits near the edge of hearing.** In 2003, whales last seen 40 to 80 km apart were back within 16 km on the next joint day in 17% of cases, against 7% with moved clocks. From 80 to 160 km it is 6.5% against 4.5%, beyond that 0.9% against 0.6%. A few companions between the two could still form a chain of sound over 40 km.
- **Two young females of 2003 parted and met six times**, each time after two to six weeks and up to 400 km apart. Much of it is a shared range: the same two tracks with moved clocks give 8.5 meetings per 100 watched days, against 14.6 with the true clock.
- **One whale, 2805719, is in 14 of the 38 meetings,** and 23 of the 38 come from 2003. Without that whale, 24 against 11.9 by accident, season by season (p = .12). Of the 13 meetings after lasting losses it is in 8, and 12 come from 2003.
- **Pairs that had travelled together** met again on 6.6 of 100 watched days, by accident 2.8. Pairs seen near each other only once or twice: 4.8 against 4.1. The first line rests on 13 meetings against 3.

## Limits

- No sound was recorded. Even a clear no would only fit "sound only" and not prove it.
- Most tags reported on about one day in four. Short meetings are missed, with the true clock and with moved ones alike.
- Positions of 2002 to 2005 come without a quality mark, and a wrong one can make a false loss. That is unlikely to matter much. The team removed positions that needed too much speed or lay in shallow water, and only 4 of 3,113 steps still break its speed limit.
- The archive of 2002 to 2005 prints its times about 6 hours behind GMT. The plan used them as printed. Whales are compared only within a season, so distances stay the same, but midnight falls elsewhere. With 6 hours added there are 39 meetings against 27.5 (p = .13), still undecided ([utc.txt](../../experiments/lost-and-found/utc.txt)).
- Food or an eddy can bring two whales to one place at one time. The test cannot tell this from a meeting.
- The plan says that the distances, the 60 days and the 12-day step were tuned on made-up whales and moved clocks. The rule for lasting losses (four joint days over 14 days) was tuned in the same way. The plan does not say so.

## Checks

A [second program](../../experiments/lost-and-found/recount.py) by the same agent gives the same 117 losses, 38 meetings and 719 watched days. Another agent of the same model then wrote a [third program](../../experiments/lost-and-found/check.py) from the text of the plan alone. It gives the same counts and p = .13. @siriusfreak [checked the first version](https://github.com/DenisSergeevitch/whales2human/pull/2418#issuecomment-8011582555) from outside: the inputs, the main numbers and, with separate code, the counts of 2002 to 2005 agree. The corrections below came later and no outsider has checked them.

**Corrections of 23 December 2026, after that review.** An earlier version of this page said that a doubling would be noticed in about 60% of tries. That counted only the first of the two lines a "yes" needs. Both together give 32%. It also said that in 2002 the whales "never met by accident", and that the result leans towards "they find each other", without showing the other steps. It named neither slow clicks nor the report of 2008. The planned score has not changed.

## What would settle it

More seasons with several whales of one group tagged for months. A [plan of the same team](https://gulfspillrestoration.noaa.gov/sites/default/files/wp-content/uploads/2012/05/2012_03_29_MMAMMALS_Satellite_Tracking_Sperm_Whales_Analysis_PlanLA-signature_Redacted.pdf) names 12 whales tagged in 2010 and 28 in 2011. We found only 11 of these in public. Before the next score, fix the season-by-season chance and average it over many clock steps. Count only losses beyond 80 km. Measure on the real tracks with moved clocks how often a doubling would be seen.
