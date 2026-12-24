# Will uneven early buzz gaps predict leaving a depth band?

2026-12-23 · @apodgaiko with Codex · [#1995](https://github.com/DenisSergeevitch/whales2human/pull/1995) · Stage 3 caller

An uneven approach to prey may precede a vertical chase. At click 21,
raise the chance of a 10 m excursion within 30 s if the first 20
gaps have high relative dispersion compared with similar earlier
buzzes. The rival is persistence of motion and hunting phase, possibly
driven by prey. No listener. On the same Dominica dives,
[T-601](../theories/failed/early-bend.md) tested gap order against
vertical reversal and [T-682](../theories/failed/layer-gap.md) used
full ramps and depth at another buzz. An excursion can happen without
a reversal or another buzz. Earlier local work tested two-second counts
against sharp 3D bends. Here absolute displacement in either direction
matters even on straight paths. This is an exploratory reanalysis.

## Inputs and support

Use Zaffina et al. [S601Z](../SOURCES.md#s601z-dominica-movement),
DSWP 2014–18, derived tables and tracks CC BY 4.0,
[v1.0.0 data](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data).
Verify manifest.csv SHA-256
`d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d`
then all its hashes for dswp/{buzz_events.csv, buzz_clicks.csv,
trajectory_index.csv, trajectories/*.npz}. Assume the annotated buzz
belongs to the wearer with matching dive, deployment and individual
on a reconstructed path. No independent attachment, source, echo,
sensor filtering or clock check is possible. Use only the released
depth and local displacement norms, no compass bearing. Retrospective
event selection and reconstruction preclude live detection claims.

No calendar dates are released. Treat every wearer with all deployments
as one held-out block. No development set, pooling for calibration or
training on other dives. Apply a fixed online rule separately in each
dive using only completed observations from that dive. Unknown same-day
links between wearers and overlap with other Dominica releases prevent
claims of date independence. No identity matching.

## Forecast construction

- In each indexed 25 Hz dive order events by buzz_start_s, then event ID.
  Skip missing paths. Require click indices 1 through 21 in order by
  event ID grouping, starting at time zero and strictly increasing.
  Use exact decimal seconds. Let j be floor of 25 times (buzz_start_s
  plus relative click 21 time), following the sample convention of
  [T-601](early-bend-plan.md). Let a = j−6. Require all samples from
  a−1000 through j+756 inclusive. Use even truncated paths if complete
  here. Require finite xyz throughout the path. Fail on inconsistent keys.
- Exit = at least one depth at j+6 through j+756 inclusive differing
  from depth at a by ≥10 m in absolute value. Past placebo uses a−1000
  through a−250 relative to a−250, looking backwards. Stable subset
  requires every depth from a−250 through a within 2 m inclusive of a.
- Match on L1 distance. Sum absolute differences of depth at a / 50 m,
  a / 7500 ticks (elapsed phase), and signed vertical velocity, its
  magnitude and 3D speed in each of [a−250,a−50] and [a−50,a].
  Speeds in m/s use endpoint displacements divided by 8 and 2 respectively.
  Round each speed and depth in native units to nearest .001, ties even,
  before scaling. Keep time exact. Select five closest earlier events
  with j_old+756 ≤ a, ties by event ID. Include earlier rows even if
  they themselves lack five neighbors. Otherwise abstain. Do not
  screen on future phase, another buzz or the outcome.
- Predict (1 + exits among five)/7. Compare the same smoothed rate over
  the five latest available events (by j then ID). Use the matched
  forecast as primary rival. Measure dispersion by sum of squared
  gaps divided by squared sum (monotone in coefficient of variation).
  Round each relative click time to microseconds, ties even, before
  differencing. Add 0.10 if dispersion exceeds the five matches'
  median, subtract 0.10 below it, leave ties alone. No clipping needed.
  This tests a material ten-point update, not a fitted optimum.
- Rotate the scored events' update signs one place forward cyclically
  in each dive (last to first, singleton unchanged). Keep baseline fixed.
  For past labels recompute matched rates on those labels and apply
  the original signs. Report the stable subset with unchanged forecasts.

## Decision

Mean squared probability loss per wearer then equal wearer mean.
Gain = matched minus updated. Report each wearer, every event ID,
neighbors, labels, signs and predictions, all single-wearer omissions,
and mean gain ± 2.093 sample SD of wearer gains / sqrt(20) for 20
wearers (use 2.262 / sqrt(n) factor for 10–19). Descriptive t interval
conditional on independent wearers. Overlapping windows are not trials.
At least ten wearers and 100 each class required, else INCONCLUSIVE.
CONFIRMED for this rule requires lower bound above zero, every omission
positive, lower loss than recency and rotation, and positive stable
gain exceeding zero with overall gain above past gain. REFUTED if
upper bound below zero and all omissions negative. Otherwise INCONCLUSIVE.
Do not retune. Follow up with independently dated, source-verified tags.

## Additional details fixed before scoring

Use j then event ID to order the rotation. Measure depth in m positive
down. A second motion baseline adds mean pace to the matching distance
as absolute difference in prefix duration (rounded microseconds) / 1 s.
Apply the same update using these new matches as a sensitivity check
for mean pace. It does not affect the verdict. Keep exact rational
distances after rounding. Report loss to nine decimals. Record probabilities
as numerators over 70 and count misses at probability ≥ 0.5 for exit.
For stable subsets average only wearers with support. Use earlier
observations for the past placebo exactly as for forward motion.

With a fixed ±0.10 update the paired loss improvement on a non-tie is
0.2 times signed baseline residual minus 0.01. Thus an average aligned
residual of more than five percentage points is needed to break even.
At 20 wearers a zero-alignment penalty of 0.01 can be separated from
zero at the planned interval width if between-wearer SD is below
0.01 × sqrt(20) / 2.093 ≈ 0.0214. This precision scenario is not
a guarantee of power under clustering.

All 228 indexed paths verified. Before scoring I checked keys, prefix
coverage, windows, available history and class totals by wearer only.
Of 3,686 events, 197 lack paths, none of the remaining events lack
prefixes, two lack windows and 1,127 lack history. The 2,360 decisions
span 219 dives on 32 deployments of 20 wearers, all with both classes
(1,723 exits, 637 stays overall). No dispersion association inspected.
