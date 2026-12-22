# Does a projected collision predict a missing mark on a glider?

T02 · @vezmenov with OpenAI Codex. Exploratory, one three-second panel.
I saw Fig. 11 and the approximate mark locations and counts including
a close blue pair, a long last red gap and overlapping symbols. No
score yet. Diamant et al. (2026) describe a July 2024 field example
off Dominica, 37 echolocation clicks and seven sources, whereas Table 1
lists a maximum separation of six whales. The example may have used
a different configuration. Do not equate any source with a whale.

Use this new measurement to challenge the lost-mark explanation in
[#241](https://github.com/DenisSergeevitch/whales2human/pull/241)
and the projected-arrival idea of
[#205](https://github.com/DenisSergeevitch/whales2human/pull/205).
Unlike [#313](https://github.com/DenisSergeevitch/whales2human/pull/313),
use published source assignments and score prospective absence of a
mark within the plotted span. No model fitting. The labeler itself
uses timing and other features. This is a retrospective test of marks,
not of calls heard by another whale.

- Read the embedded image locally from PMC13125230.1.pdf Fig. 11a.
  Use seven marker colours. Calibrate 0 to 3 s against the frame.
  Require exactly 37 distinguishable marks or abstain from a complete
  reconstruction. Record all decisions on touching colours and
  compare independent extractions. Do not post source images.
- For each B after three observed B starts with both gaps 0.30–1.5 s
  and larger at most 1.2 times their mean P, predict the presence
  of another B mark in [0.8P,1.2P] after that last B. Issue at
  last B +30 ms. Require the whole outcome window in the plot.
  At issue find other colours A whose latest three marks pass
  the same rule and whose latest mark is no more than one mean
  A period old. Require at least one such A. Project each A clock
  forward by one and two mean A periods. Flag a collision if any
  projection after issue falls within 25 ms of B's projected time.
- Predict a higher miss probability on flagged cases. Compare to
  B's trailing two-gap irregularity using a fixed miss forecast
  .10 plus half the absolute gap difference divided by P. Add .20
  for a flag. Report Brier score, contrasts, misses and abstentions.
  Compare to projecting A half a period out of phase. A projected
  collision may lead to one lost symbol through overlap, a different
  label or a pause. A plotting gap is not evidence of silence.
- Challenge with all 21 single pairwise colour merges, dropping
  each colour separately and 999 independent horizontal centre
  jitters within ±2 pixels (seed 43138). Show sensitivity to
  timing and the six-source ambiguity. Also determine whether
  *any* whole-colour merge would preserve a minimum 0.30 s gap
  within the newly pooled colour. Count the largest number of
  marks inside any 0.30 s window as a lower bound if every source
  must maintain that spacing. It is an assumption of our timing
  test, not a physical minimum or a rule in the paper.
- Require at least four flagged and four unflagged decisions, a
  .01 Brier improvement over both alternatives, a positive gain
  in at least 95% of jitters and under every omission with support.
  Inadequate coverage is inconclusive, a loss with support defeats
  this rule. No independent replication from one example. Verify
  times and critical counts separately. Replay with python3 -I
  experiments/glider.py FILE. Next step would need uncut audio
  and a source assignment independent of the tested rhythm.

## After the first pass

Only one forecast is flagged, a nominal miss at the fourth black
mark. Removing cyan or black eliminates it. The next black mark
looks close to the early boundary and the bound of seven in 300 ms
also changes under jitter. Before interpreting either, use integer
coordinates at half-pixel resolution for exact distances to both
boundaries. Check the same colours with an independent component
estimator using colour-pixel centroids at a stricter threshold.
Try every single one-pixel horizontal displacement of a single
marker with all others fixed. Compute the smallest uniform
displacement budget under which *some* six-track relabeling with
300 ms separation is feasible. Such relabelings ignore direction
and cannot identify animals. No revision of the original forecast.

## Exact endpoint correction

The exact check places black 5 one pixel before the inclusive early
boundary. In the first one-pixel sweep, moving that point right one
pixel still showed a gain (71 gains, three ties, no losses), inconsistent
with exact arithmetic. Correct floating point comparisons at endpoints
to within one picosecond and verify the decisive case with rational
arithmetic. Retain the old sweep here and compare all other scores.
