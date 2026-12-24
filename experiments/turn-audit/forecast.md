# What would change the answer?

2026-12-23. Prospective specification and synthetic power check for
[#1916](https://github.com/DenisSergeevitch/whales2human/pull/1916).
No reserved set, biological score or chosen animal. The [audit](plan.md)
uses known #1522 results. Here the alternative is that an unexpected
turn by A predicts **how much** B will turn even when their group is
already changing course. A common prey patch, changing current or
different errors in measuring A and the group can still do this.

## Future movement comparison

Use natural foraging encounters with at least three continuously
separated sperm whales. Require calibrated common-frame 3-D positions,
linked direct arrivals on two synchronized arrays or reference tags,
sample rates confirmed in headers, signed geometry, known clock drift
and position uncertainty. A future source-specific plan must bind the
raw detector, calibration, aliases, independent custodian, splits and
availability masks **before** opening test tracks. Do not score the data
in this PR. Join same and contiguous UTC dates, simultaneous views,
shared histories, repeated identified whales and social units before
splitting. Train on earlier groups only. Unknown identity limits any
generalization to encounters. Exclude uncertain overlap with prior work.
For a blind test require independent reservation and no-access attestations.

Take UTC grid points t every 120 s. Use only fixes already available
at t, including transmission and processing delays. Freeze prefix
assignments and mutate the suffix to verify invariance. Reject ambiguous
echoes, track crossings with alternative assignments, clipping, unresolved
axis sign, relative timing error above 1 s, or a 95% course half-width
above 10 degrees. Compute horizontal velocities by straight-line least
squares on fixes within each disjoint 60 s bin in [t−480,t), one vote
per occupied second (median coordinates). Require at least 45 seconds
per bin, no gap over 5 s including edges and speed ≥0.5 m/s. Require
A and B below 300 m on average in the last minute with regular search
clicks (at least 30 assigned clicks, median gap 0.4–2 s). Use every
ordered pair. Require at least one other whale passing the same prefix
rules and a resultant length ≥0.5 for the equally weighted mean of
other whales' unit headings in each bin. Never include A or B. Without
that information abstain and count the opportunity separately.

Use smaller unsigned angles in degrees. A's turn is the change from the
penultimate to last minute. Regress it on A's three preceding minute
turns, prior speed, depth, vertical speed and median click interval in
[t−120,t−60), and the other whales' last turn and mean speed, excluding
both focal whales. The continuous innovation is observed minus expected
turn. B's target is its angle from the final prefix velocity to the
velocity fitted on [t+5,t+125), with ≥90 occupied seconds and the same
speed, gap and uncertainty requirements. Never use future fixes for
smoothing or defining a pair. No follow-up means unknown. Record every
decision, failure and cause. Report lost fractions by site and sign of
innovation, and worst-case loss differences over 0–180 degrees for lost
outcomes. Check pre-existing movement with B's last 15 s versus preceding
45 s course change and A's prior innovation ending 180 s earlier.

Compare nested linear models. Own uses B's last three turns, last speed,
depth, vertical speed, last median click interval and pre-existing turn.
Context adds other whales' last turn and speed, sine and cosine of B's
relative course to them, pair distance, A's earlier predictors and site.
Full adds A's innovation. Fit all slopes by ridge with weighted mean squared
error plus 0.01 times sum of squared slopes, unpenalized intercept, training
mean and SD scaling, zero slopes on constants. Clip final angles to [0,180].
Give equal weight to independent groups and then equal weight to rows
within group. Fit placebo models replacing innovation with its earlier
value or the nearest other group's innovation at the same site by Euclidean
distance on standardized context features, tie by timestamp then track ID.
Use only earlier training donors outside the group, mark unmatched cases,
compare on identical support. Check site results, leave each test group
out and repeat at sensor and clock bounds. Inspect any future-A comparison
only as a diagnostic. No optional lag scan.

Primary gain is 1 − mean full loss / mean context loss. Require at least
2% (a design choice to exclude negligible predictive gains), positive
innovation coefficient, positive lower two-sided 95% t bound on paired
group MSE differences, and positive gain over both placebos. Require
positive gain per site and without the most influential group. If losses
or sensor bounds allow reversal, report inconclusive. A supported movement
effect would require a separately frozen acoustic contrast and independent
recordings before asking about added sound information. No causal claim.

## Synthetic design only

Test the primary score in residual space, conditional on an already
fitted context model. This checks sensitivity of the loss comparison,
not localization or complete protocol power. Seed 1916, 1,000 runs per
condition. For 20, 60 and 120 independent test groups of 12 decisions each,
train one innovation slope on another 60 groups. Use unit normal variables
with independent group and row components (variance fractions .3 and .7).
Residual target = beta × true innovation + independent unit noise.
Use beta 0, 1/7 (oracle 2% variance reduction), .30 (8.26%). Compare
perfect measurement with additive unit noise on innovation and 50% random
row loss. Stress a common driver with no response by adding the same
independent latent variable times .7 to each of the two variables at beta
zero. Report positive coefficient, ≥2% gain and positive lower t bound
jointly, including failure for <2 observed groups. This is an optimistic
screen before controls. It gives no count of whales needed in the wild.

## Clarifications from review, 23 December 2026

After synthetic scoring and before any biological test, count a predictor
shared by A's model and the context model only once. Otherwise ridge would
give it a different penalty. In the stated minute take mean depth and
the time slope of depth (positive down), horizontal speed from the fitted
velocity, median interval between consecutive assigned search clicks
within the bin and distance between fitted endpoints. Use the last
minute for B. For the separate 15 s versus 45 s check require the same
75% occupancy, gap, speed and angle-precision limits, rounding the
required occupied seconds up. The simulation used residuals only and
none of these raw features.
