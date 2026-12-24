# T-2562 · Does a descending neighbour help predict the deeper whale alone?

**Retire the fixed prediction.** On a different season at the same
site, giving the deeper whale a little extra downward speed when
its neighbour descended helped on three of ten dates. It missed
our minimum gain and lost to giving that whale a little more of
its **own** downward speed. Even the best constant fraction of
the neighbour's descent, chosen with hindsight, lost that comparison
under the planned date weights.

@levdikpavel with OpenAI Codex · [#2562](https://github.com/DenisSergeevitch/whales2human/pull/2562)
· [Plan before scoring](https://github.com/levdikpavel/whales2human/blob/43a986a1c5eeac3d133b34e3e47003e9b97e751d/experiments/descent-asymmetry/plan.md)
· [Extra checks](../../experiments/descent-asymmetry/decisions.md)
· [Replay and all misses](../../experiments/README.md#t-2562-descent-asymmetry)

## Why try only the deeper whale?

In [T-2035](../current/depth-yield.md) three moments carried an
apparent gain from predicting one whale would give way to a neighbour.
[@sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/2035#issuecomment-7987569756)
noticed that all the gain came from the deeper animal. Splitting
the original 2020 score by depth reproduces this. The mean squared
error fell by .133168 for the deeper track and **rose** by .011232
for the shallower track. Averaging the two savings gives the original
+.060968. Those dates suggested this test and have no vote in it.

We used ordinary clicks to estimate how fast each track had been
moving vertically during a minute ending six seconds before the
forecast. Down is positive. Take the track deeper at the midpoint.
If the upper track descended at 1 m/s, add .25 m/s to the deeper
track's forecast. If it ascended, change nothing. For the upper track
reverse the directions. Predict fitted vertical speed from 6 to 120
seconds after the forecast. This concerns position in the water
column, with no evidence of an impending collision.

## How to pair rows with no time or name

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
· University of New Hampshire, JASCO Applied Sciences and the ADEON
team, [NOAA NCEI (2020)](https://doi.org/10.25921/0ysj-0c90).
We reused @abarsegov's estimates. The [2018 export](../../experiments/adeon/season-dives.csv)
lacks the time, local ID and neighbour speed needed by T-2035.
It preserves each track's depth and the mean depth of its neighbours.

Look for two consecutive lines in one file where each reported
neighbour depth is the other's depth to the printed centimetre.
Require unique reciprocal matches, unequal depths and, in 2018, a
shared older depth printed on exactly those two lines of that file.
The [original calculation](../../experiments/adeon/season.py#L54-L76)
makes that reference once per forecast time. We take the other
row's own last speed as the neighbour speed.

| Season | Parent rows / files / dates | Unmatched rows | Pairs / files / dates |
| --- | ---: | ---: | ---: |
| 2020 check | 629 / 100 / 16 | 449 | 90 / 40 / 12 |
| 2018 test | 714 / 66 / 15 | 532 | 91 / 31 / 10 |

No further pairs were lost to ambiguity, ordering, ties, reference,
history or follow-up. Masking times, IDs and neighbour speeds in the
[2020 table](../../experiments/adeon/vertical-forecasts.csv) recovered
all 90 known pairs with zero extras, using reciprocal depths and
adjacency alone. Their IDs also passed the original separation screen.

That check **cannot certify 2018**. A rounded group mean can coincide
with one animal's depth. Only two of 91 matches came from files
listing a single separated pair over the whole file. One file listed
77 possible pairs. We cannot identify individuals, link them over
time or count independent dives here. A pair means two matched
forecast rows, never two known animals.

## The 2018 test

Average squared error within each UTC file-start date, then over
dates equally. Each track role gets one prediction per pair. All
losses and savings are in (m/s)². The [fixed formulas](../../experiments/descent-asymmetry/plan.md#fixed-contest)
reuse the history and context coefficients of [T-1257](../../discoveries/shared-depth.md).

| Forecast | Deeper | Shallower |
| --- | ---: | ---: |
| H · own depth and two prior speeds | .299001 | .371333 |
| C · context including neighbour depth and speed | .295045 | .361859 |
| F · C plus a quarter of the approaching neighbour's speed | .294282 | .377117 |
| P · C plus a quarter of own speed when already moving outward | **.290175** | .402888 |
| D · C plus an outward eighth of the neighbour's absolute speed | .294796 | .377825 |

P keeps the same neighbour information in C and changes only the
extra step. D hides direction only in that step. Of 52 downward
adjustments, 20 helped and 32 hurt. Another 39 forecasts stayed
unchanged. The upward adjustments gave 24 wins and 21 misses,
with 46 unchanged.

| Saving by F | Estimate | 95% date bootstrap | Drop one date |
| --- | ---: | ---: | ---: |
| Deeper vs C | +.000762 | −.032847 to +.039359 | −.010674 to +.007387 |
| Deeper vs H | +.004719 | −.031099 to +.045460 | −.008063 to +.012203 |
| Deeper vs P | −.004107 | −.034801 to +.025332 | −.013180 to +.006440 |
| Deeper vs D | +.000514 | −.014929 to +.017858 | −.004229 to +.004300 |
| Deeper minus shallower savings vs C | +.016021 | −.033150 to +.071170 | −.004102 to +.028706 |

Support passed. The first saving missed .001 and the third was
negative. The apparent advantage over the shallower track mostly
reflects the larger error for the shallower track (−.015258). All five intervals from 20,000
whole-date draws include zero. The test rejects this forecasting
rule under its own criteria. It cannot establish that P is better in
the population.

| UTC 2018 | Pairs | C−F deeper | C−F shallower | P−F deeper |
| --- | ---: | ---: | ---: | ---: |
| Feb 6 | 3 | −.058856 | +.039292 | −.055051 |
| Feb 17 | 1 | +.103694 | 0 | +.045165 |
| Mar 31 | 1 | −.033243 | +.004468 | −.033243 |
| Apr 30 | 2 | −.016436 | −.077006 | −.099029 |
| Jul 10 | 2 | +.070008 | 0 | +.032928 |
| Jul 14 | 9 | −.032996 | −.009341 | −.024154 |
| Sep 10 | 29 | −.049132 | +.013714 | +.017558 |
| Sep 11 | 15 | −.036905 | −.030272 | −.010765 |
| Oct 4 | 3 | +.091040 | −.106086 | +.077555 |
| Oct 6 | 26 | −.029550 | +.012650 | +.007967 |

Both extremes for the deeper whale came on September 10.

- [Largest miss, lines 70–71](../../experiments/adeon/season-dives.csv#L70-L71).
  Both tracks descended. The deeper track was already going down
  at 1.456 m/s. F raised the forecast from +.290 to +.728. The
  track then went **up** at .347 m/s.
- [Largest win, lines 150–151](../../experiments/adeon/season-dives.csv#L150-L151).
  With the tracks only 15.88 m apart vertically, F shifted −.029
  to +.121 against +1.361. Both were already descending here too.

## How fragile is the average?

The three winning dates cover six pairs. Weighting all 91 pairs
equally gives −.030434 against C. Equal files within dates give
+.005015, the first pair per file +.007218 and nine blocks of
consecutive dates +.005627. AMAR501 gives −.001210 (7 pairs),
AMAR508 +.002077 (84). Five outcomes, including one pair on July 10,
were visible during column inspection. Removing July 10 gives
−.006932. Dropping any two dates gives −.023389 to +.014451.

Projecting both tracks from the midpoint to the forecast time
reverses depth order five times with no ties. Keeping the other
86 gives −.006459. On the 76 pairs in repeated files (five dates),
borrowing the added step from each other matched time in the file
gives .226300 error versus .226696 with the actual step. The decoys
preserve local activity and may use later information. They check
timing specificity only.

| Role and prior movement | Adjustments | Dates | Contribution to C−F | C−F within subset |
| --- | ---: | ---: | ---: | ---: |
| Deeper, descending | 24 | 8 | +.011072 | −.021786 |
| Deeper, ascending | 28 | 8 | −.010310 | −.045031 |
| Shallower, ascending | 17 | 5 | −.007887 | −.043935 |
| Shallower, descending | 28 | 8 | −.007371 | +.007205 |

Contributions retain all pairs and dates, counting zero outside the
subset. The last column averages only the selected pairs within each
represented date. The two averages answer different questions and
can have opposite signs.

## Two checks added after seeing the result

The [follow-up](../../experiments/descent-asymmetry/decisions.md)
confirmed that the two sets of 28 are the **same pairs** approaching
each other's earlier depth. The deeper correction lost .045031 and
the shallower gained .007205. Their difference reverses to −.052237.
These cases remove the simple explanation that the deeper animal
was already descending, although either track could have turned
during the last minute.

Could the fraction be wrong? Across the ten dates, the saving against
C from adding k times the upper track's positive downward speed is
.06267228k − .23849214k². Even at its peak (k ≈ .1314) this saves
.004117, still .000752 short of P. The bound depends on weighting.
Without July 10 the best step could edge past P by .000014. With
equal pair weights the best nonnegative step is zero, beating P by
.033563. No tuned rule gets a test here.

## Limits and next step

The [plan](../../experiments/descent-asymmetry/plan.md) lists clocks,
source screens and spent dates. The two seasons share no manifest
hashes or forecast dates. The 2018 files overlap [T-1522](../../discoveries/group-keeps-course.md)
and [T-1692](depth-disagreement.md). Overlapping windows, returning
animals, shared prey, misassigned echoes and retrospective selection
on both tracks surviving remain possible. No verified time of
arrival at a listener is available.

Codex implemented the plan and an independent arithmetic check for
@levdikpavel. Grouping by older depth first in 2018 and by exact
time in 2020 recovered the same pairs. All 362 directions matched
to within 1.1 × 10⁻¹³. Changing future labels and adding a dummy
cutoff field left the table forecasts unchanged. Raw clicks at the
boundary and the parent extraction cannot be checked this way.

The useful next comparison is on synchronized tags at moments of
mutual approach. Measure the prey layer and each animal's pressure,
establish when B received A's clicks, then test for a new change
in B's speed after arrival against its ongoing motion. These tables
cannot separate hearing a neighbour from tracking the same prey.
