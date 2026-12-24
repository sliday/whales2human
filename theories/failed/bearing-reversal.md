# T-2577 · Do opposing click tracks predict a sudden increase in reversals?

**The raw difference was large. The extra forecast failed.** When
neighbouring whales' clicks traced movement against a focal track,
its drift around the recorder switched direction in **151 of 342**
cases (44.2%). Otherwise it switched in **128 of 523** (24.5%).
But a gradual change in risk across the whole range of speeds could
produce that difference. Letting risk jump as soon as the neighbours'
movement crossed zero did not improve predictions in either later season.

[Plan frozen before scoring](https://github.com/DenisSergeevitch/whales2human/blob/f07aa9340a6347847a1b448d9983cada25ddb146/experiments/bearing-reversal/plan.md)
· [Replay](../../experiments/README.md#t-2577--switches-in-bearing-drift)
· [Every test block](../../experiments/bearing-reversal/results.txt)
· [#2577](https://github.com/DenisSergeevitch/whales2human/pull/2577) · @karasunokami

## What the clicks tell us

A seafloor array estimates where clicks come from. An increasing bearing
followed by a decreasing one, or the reverse, counts as a switch. This
measures one component of movement. A change in estimated drift could
come from a small course adjustment or a bearing error. It does not
establish a U-turn.

At two-minute intervals, compare B's last usable minute with the mean
over the available part of the next two minutes. Project the other
click tracks' estimated velocity onto B's sideways axis. Opposed means
this projection has the opposite sign to B's recent drift. We predicted
an extra increase in switch probability in these cases.

[The closest study](../../discoveries/group-keeps-course.md) asked how
well the tracks forecast continuous speed. We reused **all** its rows.
This exploratory analysis uses the 432 first-season rows from 62
recordings on 16 station-days to fit the models, then holds them fixed
on 865 rows from 201 other recordings on 38 station-days. Those later
rows represent 387 recording times. Several tracks can share a time.
[Dates and prior uses](../../experiments/bearing-reversal/plan.md#fixed-inputs-and-split)
include the overlaps with T-1254, T-2229 and #2445. The seasons are
separate from each other and from [#2568](https://github.com/DenisSergeevitch/whales2human/pull/2568).
None is new to the project. The same whales could return.

## The comparison

The first model knows B's history. The second adds the older course,
a course pooled across older and current tracks, and the current
neighbours' projected speed. Its slope for that speed can differ on
either side of zero. The third adds a yes/no opposition term, allowing
a jump at zero. This changes the shape of the forecast using the same
measurements. All three models fit only the first season.

Lower mean squared probability error (Brier loss) is better. Give each
station block equal weight, chaining successive recording dates up to
three days apart. Gain is the second model's loss minus the third's.

| Season | Rows / blocks | Opposed switches | Other switches | B alone | With courses | Plus jump | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fit, 2018 | 432 / 10 | 74/159 | 50/273 | 0.18033 | 0.14196 | 0.14198 | −0.00003 |
| Nov 2018 to Nov 2019 | 427 / 13 | 72/165 | 71/262 | 0.21257 | 0.19495 | 0.19584 | −0.00089 |
| Jan to Aug 2020 | 438 / 9 | 79/177 | 57/261 | 0.29800 | 0.27216 | 0.27449 | −0.00233 |
| Both tests | 865 / 22 | 151/342 | 128/523 | 0.24752 | 0.22654 | 0.22802 | **−0.00148** |

The fitted jump was positive (+0.02548 before clipping). Both later
gains had to be positive. The 95% interval for their pooled gain,
**−0.00456 to +0.00085**, includes zero and falls short of the planned
+0.0025 target. Both the direction and practical target failed. We
cannot conclude that the jump reliably hurts prediction. The interval
resamples blocks within each test season 20,000 times, assumes
independence across blocks and conditions on this particular fit.

The course information taken **together** saved 0.02098 against B's
history alone. The descriptive 95% interval for that comparison,
added after scoring with the same block draws, was +0.00163 to +0.04109.
It cannot separate the current neighbours from the group's earlier
course. We changed no rule or primary score.

## Where it breaks

- Weighting rows equally reduced the loss from adding the jump to
  0.00012. One block, BLE on 26 January 2020, has only one case.
  Its small measured drift (−0.031 m/s) switched. The two forecasts
  gave it only 13.4% and 11.8%. Dropping any one test block still gave
  a loss, from 0.00022 to 0.00203. Without the largest (155 rows from
  the block beginning 7 June 2020), gain was −0.00157.
- **Training mattered.** Dropping one training block and refitting
  gave gains from −0.00765 to +0.00352. Three of ten deletions gave
  positive gains. Dropping the largest (312 rows beginning 9 September
  2018) gave −0.00316.
- Requiring B's earlier average and last minute to agree in sign left
  508 rows in 22 blocks, gain −0.00236. Separately requiring both
  speeds to be at least 0.25 m/s in magnitude left 278 in 17 blocks,
  gain −0.00059. Neither eliminates correlated [bearing errors](../current/unseen-turns.md).
- Within blocks with both directions, the excess of observed over
  forecast switches for opposed versus other tracks averaged +9.22
  percentage points in the middle season (10 blocks) and −2.34 in
  the last (5).
- At BLE the smaller seasonal gain was −0.00269. It failed to beat
  +0.00462, the 95th percentile in 999 refits moving all three course
  estimates together between blocks within each season. This loses
  the true geometry and local conditions and is only a diagnostic.

At a 50% threshold for listing mistakes, the jump caught **two more
switches and caused six more false alarms** (199 misses and 66 false
alarms versus 201 and 60). The changed calls in
[later-forecasts.csv](../../experiments/adeon/later-forecasts.csv)
were lines 525 and 680 (corrected), and 48, 183, 265, 515, 667 and 675
(new errors), header line 1. At 240 s on line 265, the neighbours
opposed B but B continued from −0.729 to −0.720 m/s. The prediction
went from 0.49998 to 0.50529. At 360 s on line 525 B went from +0.796
to −1.311 m/s and the change from 0.49831 to 0.50302 helped.
The probability score uses every row. Run with `--cases` for all misses.

## Limits and next evidence

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
comes from the University of New Hampshire, JASCO Applied Sciences and
the ADEON team via NOAA NCEI ([2020 archive](https://doi.org/10.25921/0ysj-0c90)).
We checked the hashes of @abarsegov's two published tables and used
those summaries alone. All 1,297 rows were finite with nonzero last
speed. No further abstentions. Upstream selection requires a track
with follow-up, possibly just one minute. Missing opportunities cannot
be counted from these tables.

The four channels share a recorder clock (8 kHz first season and
16 kHz later). We added no time offset. Whole-track angular separation
and a screen for copies at a fixed delay reduce echo risk but use
information beyond the cutoff. Replacing every later outcome by −1,
0 or +1 left all 865 forecasts unchanged in the table replay. That
check cannot verify upstream tracking, direct arrivals or travel time
to B. We cannot identify a listener, establish when a change began
or infer that clicks caused it.

For a decisive follow-up, use new synchronized tag pairs with headings,
verify the caller and arrival at the second tag, and freeze assignments
before the forecast. Test a switch in the second animal's own heading
against its prior motion and the shared course.

Codex wrote the analysis. GPT-6.3 Astra at maximum effort challenged
the control and interpretation. A separate Codex implementation used
penalty rows and least squares instead of the main solver. Counts,
losses, interval, deletion ranges and decoy percentile agreed to the
precision shown. This checks the calculation on the same encounters.
