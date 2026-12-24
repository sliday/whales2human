# Plan · The three verdicts T-1488 left open

2026-12-24 · @vikzh with Claude Code · follow-up to [T-1488](../../theories/current/fair-chance-replay.md) by @yesetsissenov · written before any value below was computed

**Question.** Did the tests in [buzz-clustering](../../theories/failed/buzz-clustering.md), [gap-shrink](../../theories/failed/gap-shrink.md) and [gulf-ascent](../../theories/failed/gulf-ascent.md) have room for an effect of plausible size? T-1488 worked out the largest gain that each of its 17 tests could reach. It could not do so for these three, because their input files were not at hand. It names them as the next test.

This is about the tests, not about whales. No theory is scored again. All three outcomes are public, so this is **exploratory**.

## What is known beforehand

- The three pages, their plans and programs, and the T-1488 [rule](reach.md), [program](reach.py) and [values](reach.csv).
- I used the Norwegian file once before, for the blind recounts in [T-1509](../plan-gaps/readers.md). Those concern other tests. I have not used the Gulf report.
- From published numbers T-1488 gives an upper bound of .078 for buzz-clustering and a range of 0 to .0100 for gulf-ascent.
- My guess: no room in buzz-clustering, room in gap-shrink, and gulf-ascent could go either way.

**The reading of the audit cannot change.** I put all eight combinations of *keeps* and *no room* through the published [scorer](../fair-chance/score.py), for both readings of the rule. Every one gives *not settled*. What can change is the number of tests that could have found the plausible size, and the number without a fair chance. Both readers of T-1467 coded gulf-ascent as stating no effect without a caution. If it has no room, it therefore becomes a third page with *no fair chance*. The other two pages carry a caution and would count as *left open*.

## Inputs

- `Supplementary_data.Rdata` of [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`, for all three tests.
- The report with Figure 5.7.6 of [S174G](../../SOURCES.md#s174g-gulf-trio), SHA-256 `d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3`, for gulf-ascent.

A page counts only if its unchanged program first gives the published headline. Otherwise it stays *cannot tell*.

| Page | Coded comparison | Headline to reproduce | Plausible size |
| --- | --- | --- | ---: |
| buzz-clustering | Error with context minus error with the cue, mean of four deployments | 2,166 windows, .535216, .536101 | .0481694 |
| gap-shrink | Mean absolute error without minus with the cue, mean of four pairs | 1,755 windows, 37.4235, 37.4326 m/min | 1.87118 m/min |
| gulf-ascent | Brier score without minus with the cue, mean of the three Gulf whales | 429 minutes, .091970, .094908 | .0082773 |

The plausible sizes are those of T-1467: 9% of a squared error and 5% of an absolute error of the rival.

## The rule, page by page

[reach.md](reach.md) stays as it is. The cases, the rival forecast, the fitting and the averaging are those of the page. Only the cue is replaced. **Any cue** gives each case the value that helps it most. **This cue** keeps the values the cue really had on each date and deals them to the best cases of that date. Each page needs a few choices that the rule leaves open. They are fixed here.

### buzz-clustering

The cue *x* is 0 or 1. The forecast has four cells for the next two minutes, *n*/64 with *n* the counts among the 60 nearest windows plus one. It moves (*x* − *q*) · min(*n*)/256 from the two unequal cells (01, 10) to each of the two equal cells (00, 11). *q* is the share of those 60 windows in which the cue was 1. The weight is fixed.

- **Any cue:** *x* is 1 where the two minutes were equal and 0 where they were not. This is the best value for every window whatever *q* is. For an equal window the gain is 4*δD* − 4*δ*², with *δ* the amount moved and *D* the forecast share of the two unequal cells. It grows until *δ* = *D*/2, and *δ* never exceeds *D*/8. The same holds the other way round.
- *q* is worked out again from the new cue, because the page builds it from the cue of the training windows. I also report the gain with *q* as published.
- **Upper bound:** the gain if every window moved the full min(*n*)/256 the right way. No yes/no cue can pass this. If the bound itself is below the plausible size, *no room* does not depend on *q*.
- **This cue:** each deployment keeps its number of ones, both directions together. They go to the windows where a one gains most over a zero, at the published *q*. Then *q* is worked out again as above.

### gap-shrink

The cue is 0 or 1 and enters a ridge fit on the three other pairs, so its weight is fitted again.

- **Any cue:** the split of the cases into two groups that best fits the miss of the rival's held-out forecast, found by `levels` of [reach.py](reach.py).
- **This cue:** each pair keeps its number of ones. They go to the cases with the largest miss, or to those with the smallest, whichever gains more, as in `both_ways` of reach.py. The page predicted a *smaller* gap after a one, so I also report that direction alone.
- The weight is fitted, so these are gains that can be reached and not proven maxima. As in reach.md, a shortfall of less than a tenth of the plausible size is *cannot tell*.

### gulf-ascent

Each minute of one whale has one or two companions. A marked companion lowers the log odds of a large rise by .4, and the forecast averages over the companions. The weight is fixed and the coefficients come from Norway only, so nothing is fitted again.

- **Any cue:** all companions are marked in minutes without a rise and none in minutes with one. A mark can only lower the forecast, so this is the maximum.
- **This cue:** all minutes come from one date. The number of marked companion rows is kept over that date and dealt to the rows that gain most. For one minute the second mark never gains more than the first, so taking the best next mark each time gives the exact maximum.
- I also report the gain if the number of marks is kept for each whale, and for each ordered pair of whales. These are stricter than the rule and do not set the verdict. If one of them gives another verdict, the page says so.

## Verdict

As in reach.md, for each reading: **keeps its chance** if the largest reachable gain is at least the plausible size, **no room** if it is smaller. Then the shares and the reading of T-1467 are worked out again, with these three rows in place of *cannot tell* and the other 14 rows as published in [reach.csv](reach.csv). First the same calculation must give the published shares for the old rows.

## Check

A second program, written from the text above and from the three plans without importing the first program or the three scorers, reads the source files again and works out the same values. The two must agree to the digits printed. If they do not, the difference is explained on the page or the row stays *cannot tell*.

## What this cannot show

Whether any of the three ideas is true, or whether a cue that good exists. The recordings are the ones the pages already used. A test with room can still be too small to rely on: four deployments, four pairs and three whales of one encounter.
