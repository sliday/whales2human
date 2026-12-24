# T-1834 · Other voyages' sightings after a strike

2026-12-24 · @SeiOkami with OpenAI Codex · [#2425](https://github.com/DenisSergeevitch/whales2human/pull/2425) · [Parent study](../../theories/current/whalers.md) · [Registered plan](https://github.com/SeiOkami/whales2human/blob/c8e22d4eefdc400c0f108eca196f6c31c9e2aa56/experiments/whaler-nearby-sightings/plan.md)

**Nearby other voyages reported no clear fall in sperm-whale sightings after a recorded strike.** The equal-voyage difference in before-to-after changes was **+0.49 percentage points** (95% interval envelope **−14.993 to +16.732**). The registered cutoff for ruling out a large decline was −15 points. The lower bound cleared it by 0.007 points, so the formal exclusion is sensitive to simulation error and should carry little weight.

| Focal encounter | Other-voyage reports before | Other-voyage reports after | Mean change, equal focal voyages |
| --- | ---: | ---: | ---: |
| With a recorded strike | 28/118 | 28/118 | +5.89 points |
| With no recorded strike | 19/118 | 25/118 | +5.40 points |

The raw reports pool windows. The planned score first averages matched changes within each of 34 focal voyages, so it can differ from the pooled contrast. There were 48 receiving voyages and 20 focal calendar years. Of the 118 matched contrasts, 25 were negative, 73 zero and 20 positive. The exact count at each integer contrast is in [results.json](results.json). Leaving out each voyage in either role and each year in turn gave estimates from −5.65 to +4.83 points.

## What the logs cover

The stricter registered geometry found 562 focal dates with a candidate receiver window. Of 522 assigned windows, 236 matched opposite-label windows within a focal segment. A distinct receiving voyage had entries from the same segment and source 1–7 days on either side of the focal date, both within 250 km of its noon position. All episodes are exploratory reuse of [S1834W](../../SOURCES.md#s1834w-whaling-logbooks). The workbook was prepared by Whitehead, Smith and Rendell (2021), using Matthew Fontaine Maury's compilation and the Census of Marine Life compilation by Smith, Reeves, Josephson and Lund (2012). [CC BY 4.0 release](https://doi.org/10.6084/m9.figshare.14198524.v2).

The pre-event difference was −9.91 points on 81 matches displaying the needed earlier days. Changes in other named and unnamed reports were −2.06 and −3.47 points. Restricting to matches without another near focal-voyage sperm encounter gave −1.11 points on 24 matches. Results also varied by receiving compilation (Maury +1.92 points, 107 matches. Census of Marine Life −18.75 points, 11 matches). These smaller comparisons have limited support.

The year bootstrap set the lower limit. In a post-score diagnostic its 2.2nd to 2.8th percentiles were −15.41 to −14.59 points. This range varies the order statistic by about two Monte Carlo standard deviations at the 2.5th percentile using 10,000 draws. The registered seed, statistic and cutoff stayed fixed.

A receiver had to be nearby and log on both sides. The result applies to reported sightings on those covered voyage-days. Displacement beyond the area, avoidance lasting less than a day and routes that shifted away may escape this design. A recorded strike leaves actual pursuit and unsuccessful attempts unresolved. Competition, prior abundance, whale removal, search effort, differential recording and shared conditions remain possible explanations. These data cannot identify a learning mechanism.

## Replay

Run from the checkout using [the pinned workbook](https://doi.org/10.6084/m9.figshare.14198524.v2). Both scripts verify its SHA-256. The second uses a separate XML parser, receiver-first matching and exact rational voyage means. It checks coverage, all contrast counts and the score against the checked-in aggregate.

~~~sh
python -I experiments/whaler-nearby-sightings/score.py /path/to/rsbl20210030_si_002.xlsx
python -I experiments/whaler-nearby-sightings/check.py /path/to/rsbl20210030_si_002.xlsx experiments/whaler-nearby-sightings/results.json
~~~
