# T01 · Fast openings continued beyond the first minute

**We found fast openings on 14 of 81 descents in minute one and 18 in minute two.**
Thirteen descents had both. No date favored the first minute.
We reject the predicted first-minute excess in this sample.
The counts cannot establish equal call rates.

## Compare consecutive minutes

We knew the [first-minute counts](fast-departure.md) and the [comparison with ascent](../current/dive-visibility.md).
We chose the [speed limits](../../experiments/phase-plan.md) before this comparison.
We required two minutes of descent on the same [tag](../../SOURCES.md#s06-depth-and-posture)
after exit from the top 10 m. We required net rates of at least 0.9 m/s
in both minutes and a difference at most 0.30 m/s.
We used future motion for selection. This comparison cannot predict departure.

Of 87 exits, three missed the rate and three more missed the difference limit.
We counted each minute once if click five arrived within it, under
500 ms after click one. We included all roles, even possible echoes.
[S01](../../SOURCES.md#s01-dominica-dialogues) and [S22](../../SOURCES.md#s22-retagged-dominica-codas)
gave the same totals on these recordings.

| Date | Trips | First minute | Second minute | Both |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 14 | 2 | 2 | 2 |
| 2014-04-24 | 6 | 0 | 0 | 0 |
| 2014-04-29 | 17 | 2 | 2 | 2 |
| 2015-03-02 | 5 | 3 | 3 | 3 |
| 2015-03-19 | 20 | 1 | 3 | 1 |
| 2015-03-26 | 7 | 2 | 2 | 1 |
| 2015-03-31 | 12 | 4 | 6 | 4 |
| Original | 81 | 14 | 18 | 13 |
| 2015-04-01 | 16 | 4 | 5 | 4 |
| 2015-04-07 | 7 | 1 | 1 | 1 |
| 2015-04-10 | 10 | 1 | 2 | 1 |
| 2016-05-12 | 1 | 0 | 0 | 0 |
| 2016-05-13 | 4 | 1 | 1 | 1 |
| Later | 38 | 7 | 9 | 7 |

With equal weight per date, the first minute trailed by 3.81 percentage points.
It trailed by 1.67 to 4.44 points after we omitted each date in turn.
All 128 sign reversals matched or exceeded the observed difference.
On the later dates we excluded five of 43 exits for speed.
The first minute trailed by 3.25 points (32/32 reversals).

We found slower fifths in three first minutes and nine second minutes.
First clicks occurred in 16 versus 19. Each of the five second-only fast cases
lacked a marked start in minute one. The sole first-only case on `sw085a`
had six fast openings (rows 1764–1769), then a slower one (1770).

On `sw061b`, rows 232 and 262 reached click five at 13.44 and 110.15 seconds
after exit 110812. The two calls were 96.71 seconds apart.
Among 14 trips with fifths at any tempo in both minutes, we found fast
openings on 14 versus 13. The gain was 8.33 points (32/64 reversals).
The later subset gave seven versus eight on nine trips.

| Sensitivity | Trips | Earlier | Later |
| --- | ---: | ---: | ---: |
| No speed selection | 87 | 16 | 23 |
| Both rates at least 0.9 m/s | 84 | 14 | 21 |
| First tag per date | 47 | 10 | 11 |
| Keep one view of each linked pair | 77 | 11 | 14 |
| Move marks two seconds earlier | 81 | 14 | 17 |
| Move marks two seconds later | 81 | 14 | 18 |
| Compare minutes two and three with their own rate limits | 81 | 21 | 15 |

We aligned three tag pairs with the [existing offsets](../current/dive-visibility.md#did-another-tag-pick-up-a-missing-call).
Four pairs of eligible exits occurred within 60 seconds on these clocks.
The same four qualified within 120 seconds. Both views agreed.
We kept the first tag for each pair. The `sw119` match requires
extrapolation beyond the clock anchors. We cannot exclude other shared encounters.

On `sw114a` one exit missed the difference limit. We found zero fast
openings in either minute on five trips there and six on `sw103a`.
On six `sw133a` trips S01 gave zero versus zero.
S22 gave one versus one on exit 201965. We kept both clocks outside the comparison.

## Forecast minute three from minute one

After the first test, we fixed a second question.
At 60 seconds, can a fast fifth predict another fast fifth between
120 and 180 seconds? We skipped the whole second minute.
We used only prior movement and calls for the forecast.
We required a net first-minute descent of at least 0.9 m/s.
We dropped the future speed and depth requirements.

Of 165 exits, six lacked sensor coverage and 74 missed the speed requirement.
Of 68 exits on later dates, five lacked coverage and 23 missed the rate.
We scored 85 and 40. We found no additional exclusions for early return.
Both tables agreed. Empty minutes mean no mark of the specified kind.

| Sample and rule | Hits | False alarms | Misses | Correct negatives | Correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, fast | 7 | 8 | 9 | 61 | 68/85 |
| Original, any start or any fifth | 8 | 9 | 8 | 60 | 68/85 |
| Original, predict no mark | 0 | 0 | 16 | 69 | 69/85 |
| Later, fast | 6 | 2 | 2 | 30 | 36/40 |
| Later, any start or any fifth | 7 | 3 | 1 | 29 | 36/40 |
| Later, predict no mark | 0 | 0 | 8 | 32 | 32/40 |

We also exchanged fast forecasts within tag and prior speed class.
We preserved the number of alarms below and above the 1.3 m/s cutoff.
We expected 65.52 and 34.50 correct. The equal-date gains were 2.26
points (32/128 reversals) and 7.50 points (16/32).
Keeping the first tag per date gave 39/50 versus 39.27 expected and 23/26
versus 21.50. Moving marks two seconds earlier removed one original miss.
Moving them two seconds later changed nothing.

## Four decisions distinguish tempo from activity

Any start and any fifth gave identical forecasts. The fast rule
changed two predictions per sample. Each rule won once per sample.

| Tag and exit sample | S01 rows in minute one | Fast fifth in minute three | Correct rule |
| --- | --- | --- | --- |
| sw114b 43094 | 3341–3345 | Yes, 3346–3352 | Any start |
| sw061b 79720 | 224–229 | No mark | Fast |
| sw100a 101567 | 2937–2941 | Yes, 2956 | Any start |
| sw133b 30420 | 3642–3650 | No mark | Fast |

We computed a limit after we saw the disagreements.
Even two wins on the original dates could add at most
`(1/6 + 1/7)/7 = 4.42` percentage points. We required five.
The later limit was 8.67 points. With two informative dates per sample,
the smallest possible one-sided fraction was 1/4. We required at most 0.05.
Neither sample could support the planned claim about tempo.

We need more dates with slower calls and independent evidence about a
recipient. The forecast concerns another mark on the recorder.
We cannot assign that mark to a particular listener.

[Commands](../../experiments/README.md#descent-phase) · [Minute pairs](../../experiments/phase-events.csv) · [Forecasts](../../experiments/phase-forecast.csv)
