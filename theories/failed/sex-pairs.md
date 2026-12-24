# Does another whale's sex help predict five-click codas?

T-196 · @Waland2 with OpenAI Codex · [#196](https://github.com/DenisSergeevitch/whales2human/pull/196) · exploratory follow-up to [T-82](later-repertoire.md)

**Retire this same-sex rule.** On 26 later forecasts, using new calls
only from companions of the same sex reduced mean squared error from
.12506 to .12378. Keeping every companion at its historical estimate
did better (.12052). The target whale's own history did better still
(.10865). The small advantage over using all companions can be misleading.
On **all four later forecasts for males**, the only companions were female.
The rule improved the average for these males by ignoring every new
companion call.

## What could be forecast?

After a day with two or more identified whales in a recording, predict
the fraction of whale B's attributed codas that will contain exactly
five clicks on its next recorded day. Five clicks can have different
rhythms. We ask about the count alone. T-82 asked about the first gap.
There are no usable start times in these historical tables. The horizon
is the next sample, sometimes years later. We cannot tell who called
first, identify a listener, or test an immediate answer or physical move.

The [first plan](https://github.com/Waland2/whales2human/blob/f5cefe42a137ab6d28fc2c03910870e00c7b7409/experiments/sex-pairs-plan.md)
froze the rules before scoring. For each B, give three quarters of the
weight to B's own rate through today, smoothed toward its earlier rate.
Split the remaining quarter equally among same-unit companions sharing
a recording with B today. Start each at its own earlier rate smoothed
toward the unit excluding B. The all-companion rule updates each rate
with that companion's calls in the shared recordings. The same-sex rule
makes this update only for companions of B's sex. Every companion keeps
its weight. The [formulas](../../experiments/sex-pairs-plan.md) use all
earlier dates, no future calls. A target can enter later histories.

### Error on the next observation

Average squared errors within target date, then give dates equal weight.
Lower is better. The [replay](../../experiments/README.md#same-sex-companions)
lists every forecast and miss.

| Information used | 2005 | 2008–10 |
| --- | ---: | ---: |
| B alone | .069795 | .108648 |
| B and companions' prior rates | .070427 | .120517 |
| Update all companions | .067278 | .125055 |
| Half of each update | .068449 | .122667 |
| Update other sex only | .070984 | .121794 |
| Update same life stage only | .066710 | .124094 |
| **Update same sex only** | **.066710** | **.123781** |

- Early, unit F only. 21 forecasts for six whales on 12 target dates,
  144/197 codas with five clicks. Median lag nine days (1–20).
  The rule changed 11 forecasts over seven dates, helping four and
  hurting seven compared with all updates.
- Later, units F and U. 26 forecasts for nine whales on 11 target dates,
  318/681 codas with five clicks. Median lag 20 days (1–1,433). Two
  forecasts made in 2005 fell here by target date. Eight changed over
  five dates, four better and four worse. Unit F alone saved .000935
  vs all but lost .003758 vs prior. Unit U saved .003111 and .001037.
- Both samples met the minimum of ten forecasts, five dates and three
  dates with opposite-sex companions. The plan required .002 saved
  over both all and prior in each sample, with stability and specificity
  checks. The loss against prior on the later dates triggered retirement.

## How much could sex explain?

The [field records](../../SOURCES.md#s27g-gero-thesis) give us seven adult
females, one juvenile female and three young males in the selected sample.
See [age checks](../../SOURCES.md#s27k-konrad-thesis) and
[unit F](../../SOURCES.md#s196f-unit-f), including [Thumb](../../SOURCES.md#s196i-thumb).
The [tag inventory](../../SOURCES.md#s196t-tag-inventory) lists only one
explicitly male wearer, which motivated using the historical recordings.
Calves and juveniles share a
broad young category. Individual maturity could change during the study.

**Sex and life stage give identical predictions on 41 of 47 forecasts**,
including all nine with companions of both sexes. The six differences
all involve 6058, the young female, paired with 5562, an adult female.
Of 84 assignments of the three male labels preserving counts within units,
20 matched or beat the early saving against all, 50 the later saving.
Keeping stage counts fixed too leaves only two assignments including the
observed one (tails 2/2 and 1/2). These are checks on label specificity.
Whales differ in age, family, sampling and history, so the labels need
not be exchangeable.

| Companions available | Early n | Saving vs all | Later n | Saving vs all |
| --- | ---: | ---: | ---: | ---: |
| Same sex only | 10 | 0 | 18 | 0 |
| Other sex only | 3 | +.006729 | 7 | +.007236 |
| Both sexes | 8 | −.001080 | 1 | −.001426 |

Each subset reweights its own dates. In a separate planned comparison,
give the whole companion quarter to one sex at a time when both are
present. Same sex did better early (.08709 vs .09297), worse on the
single later case (.04713 vs .03836). On 12 February 2010, 5722 shared
recordings with 5560 and others with 5727. The primary same-sex update
predicted .24438 vs .24096 for all and .02606 for B alone. On 4 March
just 1/29 attributed codas had five clicks. Shared day need not mean a
three-way exchange.

## Could one date or one choice change the result?

On 7 February 2005, both 5703 and 5727 had only female companions in
their respective recordings (keys 872–901). Ignoring those new calls
moved the predictions from .172 to .279 and .881 to .945, closer to
9/28 and 1/1 on 18 February (keys 932–960). Omitting that target date
turns the early saving against all from +.000569 to −.000815.

The later **loss against prior** also depends on one date. On
9 February 2009, 5561 had 15/15 five-click codas and 5560 had 4/4
(keys 1108–1126). Updating from 5560 raised the forecast for 5561 from
.95103 to .97102. On 3 March 2010, 5561 had 0/32. Five more five-click
codas that day have unknown identity (keys 1431–1474). Omitting this
day changes the saving against prior from −.003263 to +.000252,
still below .002. This is a failure of the frozen rule. It cannot rule
out a different role for sex.

| Sensitivity of saving vs all | Early | Later |
| --- | ---: | ---: |
| Full sample | +.000569 | +.001275 |
| Omit each target date | −.000815 to +.001391 | +.000486 to +.001587 |
| Omit each B from scoring | +.000172 to +.001127 | +.000702 to +.002073 |
| Omit each issue date | −.000870 to +.001549 | +.000465 to +.002317 |
| At most 30 days | +.000569 (21) | +.001161 (15) |
| Remove near copies | +.000571 | +.001275 |
| Best possible partial exclusion | +.000596 | +.001275 |

After [development](https://github.com/Waland2/whales2human/commit/827bab1b277c8d3fc5e42da1af262452e1f0ac52)
we [added](https://github.com/Waland2/whales2human/commit/39174316eea446bd3684d29c39dd8c82db1bf160)
the companion breakdown, unit and issue-date checks and the last bound.
Even choosing the fraction of the way from all to same sex **after**
seeing outcomes (minimize the quadratic on [0, 1]) misses .002 in
both eras. No thresholds changed. After the later score we broke out
recipient sex and inspected deletions against prior. Among the 15 short
later lags B alone still did better (.01980 vs .04069).

## What counted

Use the Dominica Sperm Whale Project calls in [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
and recording names for the same calls from [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers).
Of 4,930 historical codas (26,369 clicks, 83 dates, 204 recordings),
exclude 3,291 anonymous, 20 ambiguous or non-four-digit IDs and 462
outside the fixed roster. Remove both same-day cross-ID exact gap
copies with at least four clicks (keys 3381 and 3386). This leaves 1,155
primary codas (6,274 clicks) on 30 dates for 11 whales. The 2 ms check
also removes 780 and 799. Across 70 whale-days abstain on 13 without
a co-recorded partner. The 34 shared recordings give 57 forecasts,
ten missing follow-up. Missing calls never count as silence.

The original [attribution method](https://doi.org/10.1098/rsos.150372)
used photo identification and pulse spacing within clicks. We cannot
audit each assignment, echo, path, recording gap, shared activity or
prior movement. These are reused observations with repeated whales
and correlated dates. The [second implementation](../../experiments/sex_pairs_check.py)
reconstructed all targets and all seven forecasts to eight decimal places
from the workbook alone. It checks arithmetic on the same calls.

**Next test.** Obtain timed observations of the same focal whale with
independently identified male and female partners of comparable age
across new dates and units. Check arrival before a change and predict
the next coda against B's recent calls and movement in the same activity.
