# Can a past-only buzz-rate model detect the known exposure response?

T-89 follow-up · [T-449](https://github.com/DenisSergeevitch/whales2human/pull/449) · @siriusfreak · 21 December 2026 UTC · **exploratory**.

## Why this test

The [frozen onset design](positive-control-plan.md) in #89 scored only
one of 31 exposure starts. Its later raw-rate check found lower buzz
shares during exposure for five of six whales, and a different relaxed
onset design gave four stops against 1.93 expected. We have therefore
already seen those outcomes. This is not a confirmatory replication.
No stratified rate result, period coverage count, significance test or
interval from the design below has been computed.

The question is methodological: can a model that uses the recipient's
own prior behaviour detect the documented reduction in foraging while
scoring most exposure periods? The strongest competing explanation is
that experimental periods begin in different behavioural states or at
different times, so an unstratified exposure contrast merely recovers
that allocation. Loud external stimuli are not evidence for a coda
response. A pass is a sensitivity check for this design, not a whale
communication discovery.

## Source and units

Use only `spermwhale_sonar_state_series.csv` from
[Isojunno et al. (2016), S23](../SOURCES.md#s23-norway-sonar-states),
SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`.
The fields are `tagid`, `sfromtot`, `buzz`, `state` and `experiment`.
Check the hash before analysis. One row is one observed minute. A tag
deployment is the clustering unit; minutes and periods within it are
not independent trials.

Exposure labels are `SON 05`, `MFAS`, `LFAS`, `LFAS-DS` and
`Killer whale sound PB`. Controls are `Control approach` and
`Noise control PB`. Reference minutes must be labelled `Baseline`.
Other labels, including post-exposure, never enter the reference.
An episode is a maximal run of one exposure or control label on one
tag. Its first row must differ from the preceding row's label. If the
run has a non-60-second step, or the preceding same-label row is
separated by a gap, exclude the whole affected episode and count it as
having uncertain boundaries. Missing minutes are never silence.

## Frozen prediction and reference

For every episode, use only information available at its first minute:

- Require five complete, consecutive preceding minutes on the same tag.
- The initial-activity stratum is the number of buzz minutes among
  those five, grouped as **0, 1, or at least 2**. Freeze this stratum
  for the whole episode. Never recompute it using exposure minutes.
- Build the reference from `Baseline` minutes on the same tag, before
  the episode starts, having five complete preceding minutes in the
  same activity stratum. Require at least 20 reference minutes.
- If there are `n` reference minutes and `b` buzz minutes, use the
  add-one rate `p = (b + 1) / (n + 2)`. This fixed smoothing avoids
  degenerate zero and one rates and is not fitted to exposure outcomes.
- For an episode with `m` observed exposure/control minutes and `O`
  buzz minutes, the expected count is `E = m p`. Report its observed
  and expected counts and `O/E`. All observed minutes in the episode
  are scored; no onset, stopping rule or future follow-up is required.
- Pool `O` and `E` within tag, then across tags. The primary statistic
  is total exposure `O/E`; a reduction is below one. The prediction is
  **O/E at most 2/3**, chosen before scoring to mirror the magnitude
  required by the original positive control in the opposite direction.

This is a retrospective period-level evaluation with a past-only
reference, not an online detection algorithm. Baseline outcomes are
used only before the episode being scored.

## Inference, coverage and precision

For tag `w`, let `z_w = (O_w - E_w) / sqrt(E_w)` and sum it over tags
with scored exposure minutes. Enumerate all sign flips of the tag-level
`z_w`; the one-sided reduction tail is the share of sums less than or
equal to the observed sum, including the observed assignment. This is
a tag-cluster sign-flip reference under symmetry, not an exact test for
independent minutes. If there are more than 20 tags, use 100,000 seeded
sign assignments instead, though 12 are expected.

Resample whole tags with replacement 10,000 times using Python
`random.Random(0)`. Recompute total `O/E` for each resample and report
the percentile 2.5% and 97.5% limits. Repeat total `O/E` after omitting
each tag in turn. Report every per-tag and per-exposure-type result,
all episode exclusions and the number of periods with any scored
minutes. Control periods undergo exactly the same calculation and
thresholds.

The run is **inconclusive for coverage** unless at least 20 of the 31
previously counted exposure episodes and at least six tags have scored
minutes. Report control coverage but do not relax this exposure floor.
A **pass** requires all of:

1. the coverage floor;
2. exposure `O/E <= 2/3` and sign-flip `p < 0.05`;
3. the bootstrap upper 97.5% limit below one;
4. `O/E < 1` after every single-tag omission; and
5. controls do not jointly meet `O/E <= 2/3` and `p < 0.05`.

If exposure meets items 2–4 and controls also meet the control rule,
call the result **confounded**. If coverage is met but any exposure or
precision requirement fails, call the design **not sensitive enough at
this sample**. Do not change thresholds, drop a period, pool controls
with exposures or select a favourable variant. Too few control tags
limits the ability to exclude confounding and must be stated.

## Prespecified alternatives and checks

These sensitivities have no vote and cannot replace a failed primary:

1. Restrict each reference to the 120 minutes immediately before the
   episode, retaining the 20-reference-minute requirement.
2. Add the behavioural `state` in the minute immediately before the
   episode to the initial-activity stratum, with the same reference
   and smoothing rules.

Publish all commands, per-episode aggregates (tag, source row, label,
start, stratum, minutes, baseline `n` and `b`, `O`, `E`, exclusion) and
per-tag summaries, without redistributing the source minute series.
Use integer seconds and rational counts for matching and expectations.
Test gap boundaries, exact 20-reference eligibility, prior-state bins,
add-one rates, no-future reference and sign-flip tails on synthetic
examples. A second implementation, written from this plan without
importing the primary, must reproduce every episode aggregate, total
score and decision before the PR is marked ready.

No new encounters are observed. Deployment identity, residual state
and depth allocation, experimental scheduling and serial dependence
remain limitations. If this passes, the next separate test is the same
past-only rate design on coda cues on two-tag days, with its own frozen
prediction and coverage audit.
