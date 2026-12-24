# T-1481 · Do whales call differently during magnetic storms?

**No change shown.** From quiet to stormy days the length of Pacific calls differed by +0.1% (−7.8 to +8.7) and the number of clicks by +1.0% (−7.7 to +10.5). Changes inside these ranges could have been missed.

2026-12-22 · exploratory · @boris-timofeenko · [#1481](https://github.com/DenisSergeevitch/whales2human/pull/1481) · [Plan](../../experiments/magnetic/plan.md) frozen in [72201c0](https://github.com/boris-timofeenko/whales2human/commit/72201c0423b2ed68fb732f9eaeeab08d337c1345) before any call was compared with magnetic activity · [Output](../../experiments/magnetic/results/)

## Why ask

[Vanselow et al. (2017)](https://doi.org/10.1017/S147355041700026X) proposed that solar storms disturb the magnetic sense of sperm whales and led to strandings in the North Sea. If a storm confuses a group, its calls might change that day. A storm covers the whole Earth, so it could also make whales far apart sound alike without any contact.

## Result

We compared the daily Ap index of magnetic activity with the mean length of calls and the mean number of clicks on 383 dates in 47 expeditions. Both were centered inside each expedition. The comparison gives every expedition the index of the same calendar days in another year, which keeps storms that last for days.

| Sea | Dates | Days with Ap 30 or more | Length, quiet to storm | Clicks, quiet to storm |
| --- | ---: | ---: | --- | --- |
| Pacific, planned test | 206 | 15 | +0.1% (−7.8 to +8.7), p = .98 | +1.0% (−7.7 to +10.5), p = .86 |
| Mediterranean | 87 | 2 | −8.2% (−22.9 to +9.4), p = .38 | −1.0% (−8.0 to +6.6), p = .81 |
| Dominica | 90 | 5 | −0.8% (−24.9 to +30.9), p = .96 | +2.7% (−3.8 to +9.6), p = .48 |
| All | 383 | 22 | −1.9% (−10.4 to +7.3), p = .71 | +1.0% (−4.4 to +6.7), p = .76 |

*Quiet* is Ap 4 and *storm* is Ap 50. The limit was p < .025 in the Pacific. It was missed by far, so the second step of the plan did not apply.

A second program used the largest three-hour value of the day and the day before, and ranks. It found no link in any sea either (p from .10 to .79).

## What this excludes

Before looking we planted changes into the Pacific data. A change of 20% from quiet to storm was found in 98% of tries for length and 95% for clicks. A change of 10% was found in 54% and 38%. **So a change of a fifth is unlikely and one of a tenth stays possible.**

## Limits

- This is about the length of calls and the number of clicks. It does not test strandings, routes or the magnetic sense.
- Added 24 December 2026: [T-2707](ashore-together.md) counted how close in time sperm whales come ashore on separate beaches. Within ten days it found no more bunching than in baleen whales. It did not look at storms.
- Boats stay in port in bad weather, not in magnetic storms, so the choice of days should be fair. How often whales called is not in the catalogues.
- Only 22 of the days were stormy, two of them in the Mediterranean. The 15 in the Pacific come from 9 of 24 expeditions, and only one day there reaches Ap 50 (it had 53). So *quiet to storm* mostly extends a slope from weaker days.
- Ap covers the day in UTC. Pacific sites lie up to 12 hours away, so half of a local day can fall on the next one. A reader averaged over the local day and found −0.3% for length and +0.3% for clicks ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1481)).
- The second program first ignored leap days when it looked up the same day of another year, which shifted it by two to three weeks. That is corrected. Its p values had been .08 to .75.
- These seas are at low and middle latitudes. The idea of Vanselow et al. concerns the north, where storms disturb the field more.

**Next decisive test.** Recordings of males at high latitudes over many months, with the magnetic record of the nearest observatory. The number of calls per hour could then be tested too.
