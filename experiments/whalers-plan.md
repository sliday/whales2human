# Plan: did sperm whales get harder to harpoon, or did the logbooks change?

Written before any strike rate was split by time since the first sighting, except as listed under "Seen before this plan". The design comes from a separate agent (Claude Fable 5.2). This program and the checks are by Claude Opus 5.6.

## Question

[Whitehead, Smith and Rendell 2021](https://doi.org/10.1098/rsbl.2021.0030) report that whalers' success at harpooning sighted sperm whales fell by about 58% over the first years on a new North Pacific ground, on a scale of 2.4 years. They read it as whales learning defence from one another. Is the fall still there when logbooks that record no harpooning at all are set aside, and when ships are the unit in place of days?

This project asks what passes from one whale to another. This paper is the strongest published claim that something did, fast and across family units. It uses no sound.

**What the paper leaves open.** We read the author's posted copy, the supplement and the code (read, not run).

- The logbooks come from two compilations. In 70 of the 194 voyages from Maury's, not one strike is recorded for any species, on 13 to 183 days with whales. The analysis counts those days as failures. They are 4 of 182 sighting days in the first 2.4 years and 597 of 2,043 from 5 to 26 years on.
- The 182 early days come from 18 voyages. The standard errors treat days as independent. The legend of Fig. 2 says they may be too narrow.
- 138 of the early days are on grounds first sighted in 1822. Time since the first sighting is there nearly the calendar year.

**Closest results.** No page or pull request here uses whaling logbooks (searched on f9863b5a9 for logbook, whaler, whaling, harpoon, struck, social learning; titles up to #1825). A web search by the design agent found no published comment on the paper.

| Explanation | Predicts, without the sightings-only logbooks and with ships as the unit |
| --- | --- |
| Whales learned | The early rate is about twice the later one, in each early ship |
| Logbooks without strikes | Little or no difference |
| A few successful ships | A difference that goes when one ship is left out |
| Place or season | A difference that goes when they are held fixed |
| The period: crews, competition, record keeping | A difference. This test cannot tell it from learning |

## Seen before this plan

- The paper's figures: 58%, 2.4 years, its Table 1.
- The later days alone, seen by the design agent: 0.437 whales struck a day with all voyages, 0.618 without the sightings-only ones.
- **These two together let one guess the raw answer.** The published curve puts the early rate at 2.1 times the later one, about 0.92 a day. Against 0.618 that is a log ratio near 0.4. The design set the limit of 0.37 below without noting this. So the raw estimate is likely to land close to the limit, and "undetermined" is a likely verdict. We keep the rule. What is unknown is the estimate with place and season held fixed, the interval, and how much one ship carries.
- Counts of days, voyages, years and places. In sightings-only voyages all encounters have 0 struck and 0 tried out, and 61% name no species ("Whale"). No voyage is in both compilations: of the pairs with 15 or more days in common, none is within 30 km on more than 7% of them.

## Data

`rsbl20210030_si_002.xlsx`, sheet 1, 83,664 rows, from [figshare](https://doi.org/10.6084/m9.figshare.14198524.v2), CC BY 4.0. Checksum in [whalers.sha256](whalers.sha256). Logbooks compiled by Maury (1851) and by the Census of Marine Life project (Smith, Reeves, Josephson and Lund 2012). Columns used: `VIDYearSSeq` (voyage : year : part), `Lat`, `Lon` (positive west), `Day`, `Month`, `Year`, `Jul`, `Enc`, `Species`, `NStruck`, `NTried`, `Activity`, `Source`.

1. Rows with the same `VIDYearSSeq` and `Jul` are one day. Position, date and activity come from its first row in file order. It is a sperm day if any row has `Species` "Sperm". Whales struck and tried out are summed over those rows.
2. A day is dropped if `Activity` is not "Unspecified". A day with a single row is dropped if the same `VIDYearSSeq` has no row on the day before or after. This leaves 77,749 voyage-days.
3. Sperm days with 10 < `Lat` < 50: 2,405.
4. First sighting: the smallest `Jul` among the 2,405 days within 1,000 km (great circle, 1 degree = 60 × 1.852 km). Lag = (`Jul` − first) / 365.25 years.
5. Voyage = the first field of `VIDYearSSeq`: 240, of which 133 have sperm days in range.
6. **Sightings-only voyage:** over all 83,664 rows at least 10 rows with `Enc` other than "NoEnc" and none with "Strike". There are 70, all from Maury. They are left out, but their sightings still count in rule 4. Four more voyages without a strike have fewer than 10 encounters and no sperm day.
7. Early: lag under 2.4. Late: 5 to under 26.

| | All voyages | Without sightings-only |
| --- | ---: | ---: |
| Early, days / voyages | 182 / 18 | **178 / 14** |
| 2.4 to 5 years, not used | 96 / 9 | 77 / 7 |
| Late | 2,043 / 102 | **1,446 / 71** |
| 26 years and more, not used | 84 / 29 | 46 / 19 |

1,624 days of 78 voyages, 7 of them in both arms. Days per early voyage: 64, 29, 26, 24, 12, 11, 3, 2, 2, 1, 1, 1, 1, 1. The first four are of 1822 and 1823. One voyage (15481) carries a third of what is left of the early flag after place, season and source are taken out. So there are in effect few independent ships, and one opening of new grounds.

## Primary test (one)

Poisson regression with log link of whales struck a day on: early (1 or 0), (Lat − 30)/10 and its square, (East − 190)/10 and its square with East = (360 − `Lon`) mod 360, sine and cosine of 2π·doy/365.25 with doy = (Month − 1)·30.4 + Day, and Census source (1 or 0). **b** is the coefficient of early, the log ratio of the early rate to the late one.

**Interval.** The 78 voyages are drawn with replacement 20,000 times (seed 20261223), each time with a new fit. Draws without an early day are skipped and counted. 2.5 to 97.5%.

**Published size.** The paper's curve is proportional to 1 + (.58/.42)·exp(−lag/2.4). Averaged over the lags of our days it gives a ratio of 2.115, so b = 0.75. Half of it is 0.37.

**Leave one out.** Each of the 14 early voyages is removed in turn, with a new fit and 2,000 draws.

- **The decline holds:** b at least 0.37, the interval above 0 and all 14 leave-one-out intervals above 0.
- **Not at the published size:** the upper end below 0.75 and the lower end at or below 0.
- **Undetermined:** all else, with the case named: "hangs on one voyage" (the first two conditions met), "a smaller decline" (interval above 0, b under 0.37) or "too wide".

**Planned second quantity, no part of the verdict:** how much of the difference comes from the sightings-only logbooks. b with all voyages minus b without them, with an interval from the same drawn voyages (5,000 draws).

## Planned checks

None changes the verdict.

1. The paper's strike rate by yearly lag and its curve, with all voyages. **If the fall of 58% and the 2.4 years do not come back, stop: we have misread the paper.** The design had this before the freeze. It moved behind it, because it shows the early rate. Then the same without the sightings-only voyages.
2. The share of days with at least one strike (logistic regression, same terms), and whales tried out.
3. Matching in place of smooth terms: late days within 500 km and 30 days of the season of an early day.
4. Census voyages only. Then without voyages with strikes on under 10% of their days with whales.
5. Days whose whales are named only as "Whale" added as sperm days. If crews named the species mainly after a catch, failures are missing, and perhaps not equally in both arms.
6. Calendar years drawn in place of voyages. Each pair of early voyages left out. All days on grounds first sighted in 1822 left out.
7. Early under 1 and under 5 years; late from 10 years; grounds of 500 and 2,000 km; exp(−lag/2.4) on all days under 26 years in place of the early flag.
8. Calendar year added to the model, with its correlation with lag.
9. The paper's models refitted without the sightings-only voyages: exponential, learning within a unit (H3), learning between units (HX) and vulnerable individuals (H2). Weights as in their code, the square root of the number of days. 2,000 draws of voyages: the time scale, and how often HX beats H3 by more than 2 AIC.

A second program, written apart from the first, repeats the counts, b and the interval. By another method it takes one rate per voyage and arm, weights voyages by days, and moves whole voyages between the arms 20,000 times.

## Controls on made-up strikes

Real days, voyages, places, seasons and sources. Strikes are Poisson draws with mean 0.62 · exp(b · early) times a factor per voyage (gamma, mean 1, SD 0.3) and per day (gamma, shape 2, mean 1). 400 tables, 300 draws each. Here a leave-one-out interval counts as above 0 if its estimate minus 1.96 SD of the draws is.

| World | Holds | Not at the published size | Undetermined | Mean b | Limit |
| --- | ---: | ---: | ---: | ---: | --- |
| No difference | 0.8% | 91.8% | 7.5% | −0.01 | holds at most 5%, not at the size at least 80% |
| b = 0.75 | 76.0% | 1.8% | 22.2% | +0.74 | holds at least 70%, not at the size at most 5% |
| b = 0.37 | 23.2% | 43.5% | 33.2% | +0.35 | report |
| No difference, rate rises by 5% per degree of latitude | 1.2% | 92.2% | 6.5% | 0.00 | holds at most 5% |
| No difference, late voyages with 29% of the late days lose all strikes, kept in | 11.0% | 26.5% | 62.5% | **+0.37** | report: this is what such logbooks alone produce |
| The same, voyages of 10 days or more without a strike left out | 1.5% | 84.0% | 14.5% | +0.05 | holds at most 5% |
| No difference, 3% of all voyages lose all strikes, then left out in the same way | 1.0% | 90.2% | 8.8% | +0.01 | report |

All limits are met. The intervals cover the truth in 91 to 93% of tables where the rule applies, a little under 95%. All seven worlds were run before the score.

## Limits known now

The time since the first sighting and the calendar year move together, and there is in effect one opening of new grounds. "Holds" would not show that whales learned. "Not at the published size" would not show that they did not. We do not know why 70 of Maury's voyages list no strikes. If they are true failures, leaving them out is wrong; check 4 looks at the Census voyages, where there are none.
