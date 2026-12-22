# T02 · A missed return by one pixel

**One projected collision qualified. One pixel changes its outcome.**
The apparent gain in this three-second glider example is inconclusive.
The same figure also shows why the source count matters.

[Plan, checks and correction](../../experiments/glider-plan.md) ·
[Replay](../../experiments/README.md#glider-overlap) ·
[Shared rhythm](shared-rhythm.md).
[#205](https://github.com/DenisSergeevitch/whales2human/pull/205)
tested displaced arrivals,
[#241](https://github.com/DenisSergeevitch/whales2human/pull/241)
tested a missed return after an irregular train and
[#313](https://github.com/DenisSergeevitch/whales2human/pull/313)
checked overlapping histories at a towed array. Here we test
projected proximity as a warning of a gap in published marks.

## One separate field observation

Diamant et al. [S321G](../../SOURCES.md#s321g-glider-field-example)
show a July 2024 field example in Fig. 11, separate from the
controlled experiment. They report 37 marks in seven groups.
Table 1 lists six as the maximum separation. The example may use
a different configuration. Panel b shows angular clusters but
cannot resolve each point's time. The algorithm also uses temporal
structure and reflected paths. Ground truth was unavailable.
Interpret the colours as **plotted assignments** only.

Read panel a in the pinned PDF. Between the frame at columns 127
and 704, one pixel spans 3/577 s. Locate connected red, green,
blue, cyan, magenta, yellow and black regions with over 20 pixels,
each channel within 90 levels of the corresponding colour. Use
horizontal bounding-box midpoints. Score all 37 apparent marks
(6, 5, 7, 6, 4, 4 and 5 respectively). Different colours can
touch. Do not separate fused same-colour marks or infer a hidden
pulse from the waveform. The figure was seen before planning.
There is one window, no fitting, no independent test date.

## Did another projected arrival warn of a gap?

Thirty milliseconds after B's third or later mark, estimate B's
period P by its last two gaps. Both must be 0.30–1.5 s and neither
can exceed 1.2P. Require the whole predicted window in the plot.
Project other recent, similarly regular groups forward by one and
two of their own periods. Flag a predicted collision within 25 ms
of B's expected return. Count a miss when no B mark falls between
0.8P and 1.2P inclusive. See the plan for the B-only forecast from
recent irregularity. The cue adds .20 to the miss probability.
For a control use 1.5 and 2.5 periods on the other groups.

Nineteen anchors lack B history, four hit the edge and one lacks a
current donor. Of 13 decisions, **1/1 flagged and 3/12 unflagged**
missed. Mean Brier error was .242010 for B alone, .223160 after
the warning and .224016 for the displaced warning. This fails the
minimum four flags and .01 advantage over both alternatives.
Removing either cyan or black eliminates all flags.

- At the fourth black mark the nearest projected cyan arrival was
  22.097 ms from the projected black return. Black 5 falls exactly
  **one pixel** before its early boundary in half-pixel arithmetic.
  Move it one pixel later and B alone wins .209297 vs .221216.
  Of 74 single-pixel moves 70 give a gain, three a tie and one a
  loss. The first floating-point pass missed that loss (71 gains).
  A one-picosecond comparison tolerance restored the inclusive
  boundary. Rational arithmetic independently verifies both counts.
  The original score and all 999 perturbations stayed unchanged.
- A second extraction takes centroids of eight-connected regions
  within RGB distance 70. All 37 marks remain, but the largest
  centre shift of 1.323 pixels is enough to matter. Now there are
  **three** flags, Brier .276725 → .272636 vs .228373 displaced.
- In 999 independent uniform ±2 pixel perturbations, only 187
  have enough flagged and unflagged cases. Across all perturbations
  379 show a gain over B history and 39 beat both alternatives by
  .01. These are sensitivity counts on one panel, not frequencies
  over independent encounters.

## What if there were six tracks?

No whole-colour merger among the 21 possibilities preserves a
300 ms minimum spacing within the merged colour. No merger reaches
four flags. Blue alone has a pair just 28.60 ms apart. The minimum
is a condition of this regular-train test, not a physical limit.

Even allowing arbitrary reassignment without regard to angle, ranks
4 through 10 span 55.5 pixels, or 288.56 ms. With this spacing
rule that requires at least seven tracks. The same lower bound
holds in 885/999 perturbations. The remaining 114 give six.

**How far would the centres need to move to permit six?** The
allowed 300 ms corresponds to 57.7 pixels. Moving the two ends of
that seven-mark window apart therefore requires at least 1.1 pixels
of tolerance per mark. This bound is attainable. Give each sorted
point its earliest permissible time at or after the previous point
and at least .30 s after the point six ranks back. The script checks
every point stays within its tolerance and the full panel, then
the six positions can repeat cyclically. Sorted order suffices
because swapping two crossed assignments inside equal-radius
intervals keeps them feasible. This construction ignores geometry
and cannot determine the actual number of animals.

A missing symbol can reflect detection, plotting, clustering or
actual timing. Obtain native click times and independent angular
assignments on new recordings before forecasting a whale's reaction.
