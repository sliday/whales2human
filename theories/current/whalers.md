# T-1834 · Did sperm whales teach each other to escape whalers?

**Whalers' success did fall, but 70 logbooks that list no harpooning at all made the fall look larger and faster.** Without them, whalers still struck about 1.8 times as many whales per sighting day in the first 2.4 years on a ground as 5 to 26 years after its first sighting (95% 1.3 to 2.2). **This is mainly the story of one opening, the grounds first sighted in 1822.** Without those grounds the fall is not shown (1.5 times, 0.8 to 2.0). On grounds first sighted after 1823 the first ships struck no more than ships of the same years on grounds known for at least five years, but they had only 23 days there. The best estimate of the time scale goes from 2.4 to about 9 years, but it is loose: 2.4 is not excluded. **The model of learning between family units no longer fits better than the others:** learning from own experience, or losing the easy victims first, fits as well. Learning is not excluded.

2026-12-23 · check of a published claim on its own data · @solucas1 with Claude Code · [#1834](https://github.com/DenisSergeevitch/whales2human/pull/1834) · [Plan](../../experiments/whalers-plan.md), programs and controls committed before the score (635033a2a) · [Output](../../experiments/whalers-output.txt) · [Replay](../../experiments/README.md#t-1834-whalers) · corrected 2026-12-23 after a review by @siriusfreak, see [Revisions](#revisions)

The [other-voyage sighting comparison](../../experiments/whaler-nearby-sightings/README.md) found a near-zero short-term association after recorded strikes. It uses the same logbooks and considers possible local displacement through reports from nearby vessels. [#2425](https://github.com/DenisSergeevitch/whales2human/pull/2425)

A second published hint of learning from map and dates alone, sperm whales robbing fishing lines off Alaska, was tested on 13 later years in [T-2624](line-robbing-spread.md). The shift lasts, only just, and learning is not shown there either.

## The question

[Whitehead, Smith and Rendell 2021](https://doi.org/10.1098/rsbl.2021.0030) counted whales harpooned ("struck") per day with sperm whales in sight, in logbooks of American whalers in the North Pacific. The rate fell by 58% on a scale of 2.4 years after the first sighting in a region. Of their models, the one in which family units learn from each other fitted best. They also cite whalers' own accounts of changed behaviour, which we did not examine. For this project it is the strongest published claim that something useful passed quickly between whales. It uses no sound.

We read the authors' posted copy, supplement and code. The journal page was closed to us.

## Logbooks without strikes

Their data join two compilations of logbooks. **In 70 of the 194 voyages from Maury's (1851), no strike of any species is recorded**, over 13 to 183 days with whales. The analysis counts these days as failures. The paper, supplement, code and the workbook's own notes do not mention these voyages. They are almost certainly gaps in the record, not failures. Three things say so, all counted after the score.

**The ships came home with cargo.** The list of American voyages gives the oil and bone landed. Of the 70, 69 are in it, and all 69 landed some. 40 of the 70 met sperm whales in the area studied. All 40 are in the list, and 37 of them landed sperm oil, median 825 barrels over the 40. Part of it may come from other seas.

**The archive warns of it.** [whalinghistory.org](https://whalinghistory.org/av/logs/maury/about/) says that one of the original indexers did not separate whales struck from whales only seen, above all for voyages from Sag Harbor. All 6 of Maury's voyages from Sag Harbor are among the 70. So are all 4 from Mystic, all 4 from Cold Spring Harbor and 9 of 10 from New London, but only 28 of 113 from New Bedford. For our result this warning matters little. The 70 voyages add 601 days with sperm whales to the two arms. Sag Harbor gives 5 of them, the four ports together 34. Most come from New Bedford, Nantucket and Fairhaven. For those the cargo is the evidence.

**No species is ever recorded as struck:**

| Encounters with a strike | 70 voyages | Other voyages from Maury | Census of Marine Life voyages |
| --- | ---: | ---: | ---: |
| Sperm whales | 0 of 664 | 615 of 1,352 | 316 of 584 |
| Right whales | 0 of 967 | 1,162 of 4,338 | 259 of 936 |
| Bowhead whales | 0 of 127 | 28 of 78 | 165 of 569 |
| Species not named | 0 of 2,847 | 488 of 1,564 | 408 of 1,570 |

Among voyages with 10 or more encounters, the lowest share with a strike after 0 is 3.3%.

The gaps are not spread evenly. These voyages make up 4 of the 182 sighting days in the first 2.4 years, and 597 of 2,043 from 5 to 26 years. In year 5 they are 44 of 45 days, in year 6 95 of 131. That is where the paper's curve reaches its floor. On made-up strikes with no change at all, such logbooks alone gave a fall of half the published size (log ratio 0.37).

## Result

**Planned test: the decline holds.** Voyages without strikes left out, place and season held fixed, voyages as the unit:

| | Days, voyages | Struck a day |
| --- | --- | ---: |
| First 2.4 years | 178, 14 | 1.00 |
| 5 to 26 years | 1,446, 71 | 0.62 |
| **Log ratio b, adjusted** | | **+0.574 (+0.277 to +0.803)** |

The rule asked for b of at least 0.37, an interval above 0, and the same after leaving out each of the 14 early voyages. The lowest of those 14 intervals starts at +0.20. The rule finds a fall of the published size (0.75) in 76% of made-up tables and gives a false "holds" in 0.8%.

**How much came from the gaps (planned).** With all voyages b is +0.964. Without the 70 it is +0.574. The difference is +0.390 (+0.093 to +0.657).

**The speed and the learning model (planned).** With all voyages we get the paper's curve back: a fall of 59% (paper 58%), 2.41 years, and the same model parameters. Then we left out the 70:

| | All voyages | Without the 70 |
| --- | ---: | ---: |
| Fall | 59% | 54% |
| Time scale | 2.4 years | **8.9 years** |
| Voyages drawn 2,000 times, 95% | under 1 to about 7 years | 0.5 years to no limit |
| AIC, learning between units (HX) | −14.4 | −24.5 |
| AIC, learning within a unit (H3) | −9.7 | −25.2 |
| AIC, easy victims taken first (H2) | −9.5 | −25.1 |
| HX better than H3 by more than 2 AIC, voyages drawn | 63% of draws | **3% of draws** |

Lower AIC is better, and only within a column. The draws with all voyages were added after the score. They show that with ships as the unit the preference for HX was not firm to begin with. On the same draws the scale is longer without the 70 in 96%.

**Two choices matter here (after the score).** The learning models need the rate at which a whale is met, taken from the number of sighting days. We first took it from the days left. Those sightings did happen, so the rate from all voyages is the better one: then HX −22.5, H3 −25.4, H2 −25.4, and HX wins by more than 2 in 0.7% of draws. The size of a ground matters too. Without the 70, HX does not lead at 500 km (−7.9, H3 −9.1), but leads slightly at 2,000 km (−26.7, H3 −25.0).

By lag, without the 70 (after the score): 0.99 whales a day in year 1, 1.02 from 1 to 2.4 years, 1.04 from 2.4 to 5, then 0.64 from 5 to 8, 0.67 from 8 to 11, 0.65 from 11 to 16 and 0.54 from 16 to 26. No fall shows inside the first five years: b of the first 2.4 years against the next 2.6 is −0.04, but the interval is wide (−0.62 to +0.64).

## How far the fall reaches

Added on 23 December, after publication and after the score. @siriusfreak found these points in a [review](https://github.com/DenisSergeevitch/whales2human/pull/1834), and we recomputed them.

**One opening carries it.** The four largest early voyages (143 of 178 days) all worked grounds first sighted in 1822 or 1823.

| | Early days | b |
| --- | ---: | ---: |
| Planned test | 178 | +0.57 (+0.28 to +0.80) |
| Without the four largest early voyages | 35 | +0.54 (−0.21 to +0.85) |
| Without the grounds first sighted in 1822 | 40 | +0.37 (−0.22 to +0.68) |
| Only grounds first sighted after 1823 | 23 | −0.12 (−1.44 to +1.03) |

The +0.54 without those four rests on one more ship: voyage 1488, 12 days on grounds first sighted in 1819 and 1820, 1.67 whales a day. Without it too, b is +0.24 (−0.46 to +0.89).

The planned rule left out one early voyage at a time. It could not see that several of them belong to one opening. On grounds first sighted after 1823 the early days gave 0.52 whales a day (0.29 to 0.80, 9 voyages, 11 of the days from one ship). In the same calendar years ships on grounds known for 5 to 26 years struck 0.67 (0.59 to 0.75). These are raw rates: place, season and source are not held fixed. So the later openings show no early excess, but 23 days cannot exclude one.

**The paper's own curve and models rest on it too.** With all voyages, the model of learning between units leads the one within a unit by 4.7 AIC. Without the grounds of 1822 it leads by 0.2 (10.3 and 10.5), or by 0.9 if whales are met as often as in the full data. Without those grounds the curve still gives a fall of 44% in 2.7 years, but it fits no better than a flat line (AIC 10.6 and 10.8; with all grounds −14.4 and −1.9). Without those grounds and without the 70, no time scale can be fitted, and H3, HX and H2 are all at 15.8.

**The size depends on how many of the 70 are left out.** The sign does not.

| Left out | b |
| --- | ---: |
| None | +0.96 |
| The 16 of the 70 with 100 or more encounters | +0.95 (+0.53 to +1.28) |
| The 43 with 50 or more | +0.78 (+0.42 to +1.06) |
| The 59 with 30 or more | +0.65 (+0.33 to +0.90) |
| Only those from Sag Harbor, Mystic, Cold Spring Harbor and New London | +0.94 (+0.51 to +1.27) |
| Only those from other ports | +0.62 (+0.32 to +0.84) |
| All but the three that landed no sperm oil | +0.58 (+0.28 to +0.80) |
| A random half of those with sperm whales, 500 draws | median +0.80 |
| All 70 (planned) | +0.57 (+0.28 to +0.80) |

A voyage with few encounters and no strike could also be real bad luck. The numbers alone cannot tell.

## What we tried against it

- **Another outcome.** Days with at least one strike: 58% early, 46% late, log odds ratio +0.79 (+0.09 to +1.33). Whales tried out: +0.54 (+0.16 to +0.83).
- **Matching.** Late days within 500 km and 30 days of the season of an early one: +0.76 (+0.45 to +1.37), 139 early days of 7 voyages.
- **Census voyages only,** where no logbook lacks strikes: +0.50, but too few to tell (−0.33 to +1.10, 5 early voyages). Without the one voyage with strikes on under 10% of its days with whales: +0.56.
- **Unnamed whales.** Days with only "Whale" added: +0.57 (+0.21 to +0.77). They are 48% of early days and 22% of late ones. The archive says that in about a third of Maury's abstracts "whale" stands for right whale, so this check mixes species and says little.
- **Ships that share a season.** Calendar years drawn in place of voyages: +0.57 (+0.24 to +0.78). Any two early voyages left out: +0.41 to +0.70.
- **Other limits.** Early under 1 or 5 years, late from 10 years, grounds of 500 or 2,000 km, a smooth decay: +0.43 to +0.62, all intervals above 0.
- **One opening.** Without the grounds first sighted in 1822: +0.37 (−0.22 to +0.68). See [above](#how-far-the-fall-reaches).
- **Calendar year held fixed:** +0.38 (+0.03 to +0.68). Year and lag go together (correlation 0.87), so this splits them badly. A change across the whole fleet in the late 1820s cannot be told from learning. Inside the late arm the correlation is 0.90.
- **The same ship early and late (after the score).** Seven voyages have both, with only 19 early days between them. They struck 11 whales then, and 13.2 would be expected from one rate per ship. **So the fall is seen between ships, not within one.** The data are too few to say more.
- **Second program.** Written separately with pandas. It returns all counts, b = +0.5739 and +0.269 to +0.800. When whole voyages change places between early and late, the raw ratio is reached in under 1 of 1,000 draws.

## What it does not show

- **It does not show that whales did not learn,** alone or from each other. It shows that, at the paper's 1,000 km, these data do not favour one way over another.
- **It does not show that whales caused the fall.** Crews, competition and record keeping changed with the same years. The first ships may have been better or luckier. The paper compares crews in other oceans, which we did not recheck.
- A strike is a harpooned whale, not an attack. Larger groups, or more boats, give more strikes too.
- Four of the 14 early voyages carry 80% of the early days. Nine have 11 days or fewer.

## What would decide it

Maury's abstracts are scanned at the US National Archives, with links by voyage in the archive's list, and some original logbooks survive. First check whether the scanned abstracts of the 70 voyages show the strikes. If the abstracts themselves left them out, the original logbooks are needed. Then ships that worked the same ground both in its first years and later. And other oceans or species where the first years are on record.

## Limits and choices

- The limit of 0.37 was half the published size. Before the score we noted that the paper's curve and the later days alone already pointed to a raw value near 0.4. The raw value is +0.48. So the verdict was not a full surprise. The adjusted value, its interval, the leave-one-out runs and the model comparison were not known.
- **Our AIC values and the paper's.** With all voyages ours are 0.4 to 3.1 higher than in its Table 1. The checking agent found why. On three days with three rows the authors' code drops the strike in the third row. With those left out, the usual AIC is −14.55, −10.14, −14.71 and −9.95 for the exponential, H3, HX and H2. The table has −17.55, −12.14, −16.71 and −9.95: the first three are lower by exactly the number of fitted parameters, H2 is not, perhaps because their last fit of it also frees the chance for easy victims, which we hold at 1. The order of the first three does not change. Adjusted R² agrees (.42, .28, .40).
- The plan names the models but not their formulas. They are below.
- The first version of the draws used one starting value and gave a lower end of 1.2 years. The checking agent saw that it depended on the start. The scale is now searched on a grid.
- The plan let the 70 voyages still date the first sighting of a region.
- Without the 70, year 5 of the curve has a single day.
- The 70 were chosen by their missing strikes, after the design agent had seen the late rates with and without them (0.44 and 0.62, stated in the plan). The cargo, the archive's warning and the table by species were looked up after the score.
- Rule 1 of the plan can be read as strikes summed over all rows of a day. The program sums the rows of sperm whales. It differs on one day (voyage 11281, 1833). With all rows b is +0.573.

## The models

One point per whole year of lag, 0 to 25, counted as in the authors' code (the first year has 367 days). y is whales struck per sighting day, x the year, the weight is the square root of the number of days. Weighted least squares.

- **Exponential:** y = k · ((1 − f)/f + exp(−x/c)), f the fall, c the scale. For each of 400 values of c from 0.05 to 1,000 years the rest is solved exactly.
- **Rate of being met:** s = N · 10 · g / (365 · 170,000) per whale and day. N is the mean number of sighting days per year of lag, 10 stands for one logbook in ten, g = 21.75 whales in a group, 170,000 whales.
- **H3, learning within a unit:** y = g · (a·E + b·(1 − E)), E = exp(−365·s·x).
- **HX, learning between units:** the same with E = exp(−365·s·x·g/u), u = 10.5 whales in a unit.
- **H2, easy victims first:** y = g · (A + v·B)/(A + B), A = p·(1 − s)^(365x), B = (1 − p)·(1 − s·v)^(365x). p is the share of easy victims, which are always struck, v the chance for the others.
- **AIC** = m·ln(2π) + m + m·ln(S/m) − Σ ln(weight) + 2·(number of parameters), m points, S the weighted sum of squares. Parameters: 3, 2, 2, 2.

## Revisions

2026-12-23, after publication, from the [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1834). The lead now says that the fall rests on one opening. Before, only a line far down said so. New: the section [How far the fall reaches](#how-far-the-fall-reaches), what the archive's warning covers, the reading of rule 1, when the evidence on the 70 was found. Planned programs, scores and verdict are unchanged. Said next to 0.52 and 0.67 that they are raw rates, after a [recount by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/2065).

## How this came about

A separate agent (Claude Fable 5.2) chose the question, found the 70 voyages from counts alone and designed the test. Claude Opus 5.6 wrote both programs and ran them. A third agent checked the branch twice before publication. Its corrections are included. This is not an outside review. We have not written to the authors.
