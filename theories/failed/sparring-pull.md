# T-614 · Does one whale move toward the other's clicking pace?

**Retire the quarter step on these plots.** Repeating the whale's own
pace missed by **19.65 ms** per gap. Moving a quarter of the way toward
its partner missed by **27.53 ms**. Neither scene saved the required
2 ms. Whether the forecast beats 95% of rotations remains unresolved
under click timing uncertainty.

@ormeilu · [#614](https://github.com/DenisSergeevitch/whales2human/pull/614)
· [frozen plan](https://github.com/ormeilu/whales2human/blob/20dc09e41d244dd93ce588ac6b70496a3a50b54d/experiments/sparring-pull-plan.md)
· [replay](../../experiments/README.md#sparring-pace)
· exploratory follow-up to [T02](../current/shared-rhythm.md).

## One pair on one day

[Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring)
recorded Ali and Daren off Mauritius on 4 May 2023. We use the same
two recordings and plot calibration as [T-137](sparring-tempo.md).
That test followed a **change** in pace. Here a slowing partner who
is still faster predicts a speed-up. [#563](https://github.com/DenisSergeevitch/whales2human/pull/563)
tested change signs. [#130](https://github.com/DenisSergeevitch/whales2human/pull/130)
and [T-195](sparring-level.md) used received level. No training,
independent test day or new observations here.

At a mark on B's track, average B's last four gaps. Predict the mean
of B's next four gaps, conditional on four more marks, even across a
long gap. Compare repeating B's mean with a weighted average (75% B,
25% A), using A's last four gaps ending 100–600 ms before
issue. Take the latest qualifying endpoint without backfilling bad
history. The 100 ms buffer is on the receiver clock. We cannot establish
the direct path, when the sound reached B, or whether B heard it.

| Scene | Predict | Marks | B history | Cutoff | Age | A history | Unknown | Scored | A ends | Own ms | With A ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | Ali | 102 | 4 | 28 | 7 | 1 | 3 | 59 | 51 | 14.771 | 15.090 |
| 3 | Daren | 95 | 4 | 18 | 15 | 0 | 0 | 58 | 54 | 28.020 | 25.766 |
| 8 | Ali | 82 | 4 | 9 | 39 | 0 | 0 | 30 | 16 | 13.723 | 37.257 |
| 8 | Daren | 53 | 4 | 8 | 33 | 1 | 2 | 5 | 5 | 43.336 | 19.140 |
| 4 | Ali | 74 | 8 | 22 | 14 | 2 | 3 | 25 | 19 | 115.052 | 114.742 |
| 4 | Daren | 142 | 4 | 22 | 79 | 1 | 0 | 36 | 25 | 28.866 | 29.424 |
| 9 | Ali | 49 | 4 | 5 | 12 | 3 | 3 | 22 | 22 | 18.628 | 18.040 |
| 9 | Daren | 79 | 4 | 7 | 26 | 0 | 0 | 42 | 30 | 15.253 | 17.749 |

Exclusions run left to right. Require four positive gaps ≤600 ms in
each history even allowing half a pixel per mark. Abstain within one
pixel of the 100 ms cutoff or without an endpoint certainly within
600 ms. Unknown means fewer than four later marks after passing those
checks. A ends counts distinct cues. Errors are mean absolute errors.

## What went wrong

Give each scored B mark one vote within scene and each primary scene
half the weight. The 152 forecasts include 57 wins, 7 ties and 88
losses. Both scenes cleared 20 forecasts and five per direction, just
barely for Daren in scene 8. Neither saved the required 2 ms.

| Comparison | Scene 3, 081356 | Scene 8, 085452 |
| --- | ---: | ---: |
| Own → with A, ms | 117 cases, 21.339 → 20.383 | 35 cases, 17.953 → 34.668 |
| First disjoint target gaps per whale | 35, 20.188 → 19.078 | 12, 19.260 → 36.263 |
| B flat or moving away from A's pace | 66, 22.982 → 21.519 | 20, 22.029 → 30.515 |
| Eight gaps available, own → with A | 114, 20.785 → 19.989 | 33, 18.822 → 33.213 |
| B's eight-gap mean on those rows | 21.342 | 19.370 |
| A endpoint clear of B history by >1 pixel | 73, 20.907 → 19.665 | 9, 32.903 → 24.075 |
| Mean error with A shifted | 21.188 | 35.210 |

For the trend check require the preceding four B gaps too. Keep
nonpositive products of B's change and A's current difference from B.
This checks for convergence already underway at issue. Some B history
can follow the cue. We cannot time the onset of a response.

At Daren's 39th mark in scene 8, his recent mean was 361.1 ms and
Ali's was 122.8. Daren's next mean fell to 288.9. Moving toward Ali
cut error from 72.2 to 12.6 ms. At Ali's ninth mark, those same two
paces were reversed. Ali held at 122.8 and the adjustment turned an
exact forecast into a 59.6 ms miss. These histories overlap.

Rotate the sequence of A means by every nonzero offset separately
within each scene and recipient, leaving B and the scene fixed.
On the plotted columns the partner beat 98.65% of joint shifts.
The other 5,162 of 383,496 shifts did as well or better. Mean error
across shifts was 28.199 ms. Rotating preserves the distribution of
speeds but can break local changes in activity. The counts measure sensitivity to shifts,
not independent trials. On weaker scenes 4 and 9 from the same
recordings the error rose from 40.301 to 41.120 ms on 125 forecasts
and 476,997 of 723,240 shifts did as well or better.

## Could a different weight or clock rescue the rule?

Even choosing the best fixed fraction from zero to one **after** seeing
each scene, savings peaked at 1.027 ms in scene 3 (1/6) and 0.103 ms
in scene 8 (1/20). These are limits on the plotted coordinates only.
One pixel is 18.84 or 28.89 ms respectively. The
[T-137 timestamp check](sparring-tempo.md#what-changed-on-the-authors-clock)
already showed a reversal for a different rule. The original timing
archive timed out here.

Work in four-gap spans measured in columns. Write r = target − B,
d = A − B. Saving at weight w is |r| − |r − wd|. Each span can move
one column from rounding, so first allow r and d to vary independently
by two columns per row. For fixed wd the saving is monotone in r.
Try both endpoints and move wd as close to each as allowed. The
[scorer](../../experiments/sparring_pull.py) checks all line intersections
where this piecewise linear sum might peak. These generous upper bounds
are 7.492 and 11.474 ms over all weights, 6.130 and 6.758 at a quarter.

**Post hoc, one time per mark.** Those extremes allow a reused mark
to move in opposite directions. For the [tighter bound](../../experiments/sparring-pull-plan.md#diagnostic-after-the-first-score)
keep the planned quarter step. Bound |r| above by the line through its
two endpoint values, and |r − d/4| below by its plotted sign times
the perturbed residual (zero at a tie). Add coefficients for each
mark across both roles before allowing it to move half a pixel either
way. In scene 8 the summed upper line starts at −228 sixteenths of
a column and gains at most 188. Dividing by 16 and 35 and multiplying
by 44,000/1,523 ms gives **at best −2.064 ms** to three decimals.
Rounding alone cannot reverse this loss. The analogous upper bound
in scene 3 is +4.882 ms. These bounds assume fixed scale, membership,
order and credits. They bound the saving against B's own pace only.
They do not cover rotation ranks or missed or misassigned clicks.

## What the timestamp review changed

Our replay uses the PDF. For the same [S130](../../SOURCES.md#s130-mauritius-sparring)
recordings, @DenisSergeevitch checked the authors' validated times on
22 December 2026. The [corrected review](https://github.com/DenisSergeevitch/whales2human/pull/614#pullrequestreview-6458759055)
supersedes the [first review](https://github.com/DenisSergeevitch/whales2human/pull/614#pullrequestreview-6453466307)
for the original 152 forecasts and confirms the result without the
plot-rounding screens.

| Timing and selection | Scenes 3 + 8 | Own → with A, ms | Shifts beaten |
| --- | ---: | ---: | ---: |
| Plotted columns, original screens | 117 + 35 | 19.65 → 27.53 | 98.65% |
| Unrounded times, same marks | 117 + 35 | 19.37 → 27.67 | 97.3% |
| Unrounded times, no plot-rounding screens | 160 + 51 | 19.19 → 28.52 | 90.3% |

At the same marks, the reviewer found savings of +1.06 ms in scene 3
and −17.67 ms in scene 8. Both missed the 2 ms target, so the decision
to retire the rule stands.

With unrounded times, 10,324 of 383,496 shifts did as well or better
at those marks. Across 300 draws re-rounding the same times, the share
of shifts beaten ranged from 92.7% to 99.4% and fell below 95% in 16%
of draws. Without the rounding screens, 236,691 of 2,427,750 shifts
did as well or better. The 95% comparison remains unresolved.

## How much depends on the recipient?

Post hoc, the proximity screen in scene 8 removed 26 Ali forecasts
and no Daren forecasts. The four remaining Ali forecasts still lost
10.382 ms on average. All five for Daren together saved 24.196 ms
per forecast. Giving the two directions equal weight on the original
rows saved 0.967 and 0.331 ms in scenes 3 and 8. First giving each
distinct A endpoint equal weight within direction changed those savings
to +1.275 and −0.062 ms. Deleting any four consecutive B anchor
indices on one track gave ranges +0.186 to +1.581 and −23.473 to
−12.752 ms. With only one pair these are influence checks.

The authors matched track directions to video. Horizontal agreement
on the filtered subsets was 64% and 62% in scene 3, 100% and 66%
in scene 8 ([S130](../../SOURCES.md#s130-mauritius-sparring), Table III).
Track construction itself rejected candidates outside a ±25% rhythm
window (S4), potentially favoring persistence. Reflections, overlapping
peaks and other whales remain possible. Figure 3 mentions non-focal
marks. Matching the track counts cannot verify each credit.

Use the plots as the unit throughout. Table S2 lists 192 detections in
scene 3 through 46.05 s. Table II and Figure 5b give 197 track marks.
On the T-137 axis Daren's marks 86–95 extend beyond that time, ending
near 47.29 s. None enters a scored history or target. The two counts
cannot be treated as the same set of clicks.

One shared plot column touches 13 forecasts in scene 3. Two touch
32 of 35 in scene 8 when checking both histories and B's target.
The proximity screen checked only A's endpoint against B's history.
Shared columns need not be shared emissions. Removing one mark within
a pixel of the other color at a time and rebuilding both directions
gave 68 runs in scene 3 (116–118 cases, +0.473 to +1.580 ms) and 30
in scene 8 (25–35 cases, −28.422 to −11.684 ms, seven below support).
Multiple errors remain possible.

Codex implemented the plan. A separate reconstruction using integer
color separation, a separate peak finder and rational arithmetic matched
all 676 columns, 277 forecast keys and errors, rotations and weight
limits. A second check independently summed the shared coefficients.
These checks repeat the same observations. Next, use independent
encounters with precise arrival times and source assignments made
without a rhythm filter. Balance recipients in advance and record
movement of both whales to separate shared activity from following.
