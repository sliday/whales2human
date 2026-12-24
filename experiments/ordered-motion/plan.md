# T02 · Does a tightening sequence precede slower vertical movement?

2026-12-23 · @Nafarion with OpenAI Codex · exploratory plan.

[Listener map](../../theories/current/listener-map.md) tested nine
cues on six dates. [#1816](https://github.com/DenisSergeevitch/whales2human/pull/1816)
proposes movement forecasts at grid points. [#1706](../../theories/failed/train-braking.md)
tested a single hunting train and a one-minute rule on other data.
[#1658](../third_contour.py) found an interaction in three social
openings could be expressed in pairs. Here test a signed difference,
without claiming irreducible syntax. [#1839](https://github.com/DenisSergeevitch/whales2human/pull/1839)
found no reliable gain for another marked ending. Change the outcome
to tag motion, including when there is no further marked train.

After local non-wearer openings a,b,c in that order, predict at
t = c onset + .8 s. Does a **shorter** first-to-third click span
in b than a forecast a decrease in the magnitude of the tag's
vertical speed, beyond momentum, recent surrounding marks, c, the
two earlier spans without order and timing? Compare against reversing
the earlier two spans with everything else fixed. This tests additional
prediction conditional on the available movement. A response may have
already started before t. Pressure measures net movement and misses
within-window turns. Surface constraints, smooth changes in dive stage,
common activity, variable detection and identity are strong rivals.

## Sources and roster

All dates have been used. No reservation or independent confirmation.
Use Assayag et al. S19A with S01 for REC repair on the same Gero/DSWP
tags, Jacobs et al. S06 v2 (27 PRH hashes from frame-qc/files.tsv),
S1639B on_whale_s and off_whale_s only as retrospective quality
bounds. No other S1639B labels. S04 and S62R lack paired on-animal
motion on the same verified clocks. S05 has no independent exchange
replicates. S02 and S782M lack clock order.

- Use one tag per date. Follow #1658's 106a,114b,119a,061b,078a,
  085a,090a in development, then 091a,097a,100b,103a,115b,134a
  on already spent later dates. Include S19A's additional 133a
  between 115b and 134a in transfer. Calendar from tools/encounters.csv.
  Keep all simultaneous views on a date out of training. Ignore onset
  gaps to other tags. No travel or alignment correction. Treat S19A
  TsTo as recorder seconds on the matching S06 clock. S01 only
  restores parts of sw061b00 by unique REC characters 7–9 on sw061b
  within .0001 s of TsTo. No bridge across REC or part.
- Within each (tag, REC, restored part, Whale integer >1), sort by
  onset then source row, header at 1. Use every three consecutive
  rows. No skipping a failed middle call. Each onset unique in its
  stream. Adjacent onset lags both inclusive 1–10 s, each ICI1
  and ICI2 at least .01 and sum <=.8 s. Missing fails. Only these
  first two gaps of each call are used. Ignore other values and
  future clicks, type labels, total length and inferred ends. Role
  labels and boundaries are retrospective. These are local groups
  on a recorder. No verified speaker, direct arrival, recipient,
  hearing or cause. No reliance on assigning role 1 calls to a wearer.
- Require t−31 >= on_whale_s and t+11 <= off_whale_s−30
  (buffer following experiments/README.md). Use sample j at j/fs
  from MAT with zero-based j and actual fs. Define p(s) by the last
  sample at or before s. Decimal comparisons and floors. Last feature
  time u=t−1. Require finite p,pitch and three A components from
  floor((u−30)fs) through floor(u fs) inclusive. Require finite
  target pressure endpoints. Log eligibility before outcome checks.
  Input PRH processing may itself smooth the trace. This is a forecast
  with archived values as released, not an online acquisition claim.
- Take v(d)=[p(u)−p(u−d)]/d in m/s, depth positive down. Outcome
  y=abs((p(t+11)−p(t+1))/10)−abs(v(5)). A negative outcome means
  lower absolute net vertical speed. No restriction on direction,
  initial speed, future activity or movement. Carry-forward predicts 0.

## Models

Each row at t. Define z(i)=ln(ICI1+ICI2 in seconds), lags h=b−a
and k=c−b in onset seconds. Use the following nested predictors.

1. Motion M: p(u), ln(1+max(0,p(u))), indicator p(u)<10, v(d)
   and its absolute value for d=2,5,15,30, v(5) minus the speed in
   the preceding five seconds (signed), abs(v(5)) squared, v(5)
   squared times the surface indicator, pitch at u in radians and
   change from u−5, root mean squared Euclidean deviation of A
   from its three-axis mean on (u−5,u]. No compass or roll.
2. Context C adds h,k, number of all onsets and number of distinct
   non-wearer role labels in [t−10,t) within this REC and part,
   z(c) and ln(ICI2/ICI1) of c. Counts include c, no gap validation
   on context marks. Labels describe annotated activity, never group size.
3. Unordered U adds (z(a)+z(b))/2 and abs(z(b)−z(a)).
4. Ordered O adds z(b)−z(a). Expected coefficient positive. R reverses
   only this last column at evaluation before standardization, same fit.
5. Interaction I also adds that signed contrast times abs(v(5)), the
   indicator p(u)<10, and the indicator for two or more non-wearer
   labels in the context, separately. Exploratory counterpart to O.

Training weighted so each date totals 1, rows equal within dates.
Center and population-standardize features in training (SD below
1e−9 becomes 1). Ridge minimizes weighted squared error plus 1 times
squared slope norm, unpenalized intercept. Predict without clipping.
Hold out a development date and all dates within one calendar day.
Transfer only from development excluding any such neighbors of each
test date, including March 31 on April 1. No tuning. Also give the
unadjusted persistence score and fit all models with every single
training/evaluation date removed in turn. No overlapping samples
across train and test.

## Decision and falsification

Score mean absolute error in m/s by date then equal dates. Show squared
errors too. Require >=4 dates with at least one opportunity in each
panel, otherwise insufficient. For O require a positive signed
coefficient on a majority of distinct training sets, lower average
error than U,C,M,0 and R on both panels, more than half the dates
in each panel beating U, and positive average gain over U after any
single date deletion with refitting where at least three dates in
each panel remain. Also require O to beat at least 950 of 999 random
order versions on each panel. I must beat O,U,C,M,0 and its own
reversal in both, majority-date wins over O, and pass the same
deletion and swap gates over O. These cannot establish causality.
Report accumulation U vs C descriptively even if O fails.

Randomly reverse a,b for each whole (tag,REC,part,role) group with
probability half. Use sorted group keys and NumPy default_rng(2303)
uniform draws in (999,groups) order, reverse if below .5. Refit O
and I on each draw. Shared rows retain a common orientation perturbation.
Also replace signed terms by the previous eligible contrast in the
same group circularly, refit as a diagnostic only. No future inputs
in real forecasts. Reference draws assume no meaningful orientation
and do not establish exchangeability.

Repeat with matching test IDN excluded in training, separately exclude
matching Unit. Each tag's unique Whale 1 IDN and Unit define this proxy,
unknowns 9999 and ZZZ treated as own categories. These labels do not
establish group composition. Check exclusion of 061b and 106a in
particular. Evaluate fixed predictions on disjoint windows greedily
by t then source row of c within date, retaining only when t exceeds
last accepted t by >42 seconds. Report onsets with one vs multiple
other labels in context and shallow vs deeper at u. Verify feature
invariance when future sensor samples and marks from t onward are
removed. Independently reconstruct main events and scores. Do not
declare replication from two readings of the same tags.

### Before extraction · timing and diagnostics

S1639B flags skipped seconds on 091a ([clock audit](../../theories/current/coda-clock.md)).
Report that deletion explicitly and also omit 091a, 061b and 106a
together. Recompute primary with the decision and both sensor windows
translated relative to sound by −.5 s, then +.5 s (sound features
unchanged). These are alignment diagnostics, not alternative forecasts.
Use A in archive units. M,C,U,O,I widths 17,23,25,26,29. Reverse
all signed columns including products for I. For circular diagnostics
order within group by time then row and shift only the contrast,
rebuilding products with the current modifiers. The count includes
all roles. Do not include 1 or nonpositive labels among distinct other
roles. Matures at sample floor((t+11)fs). Verification of prefixes
uses only archived samples through u and marks with onset < t,
accessing ICI1 and ICI2 only at the three selected starts. Equal-date
averages on subsets include dates with surviving cases only.

## Post-score · Is the unordered gain local to the right opening?

O failed, with all eight distinct coefficients negative. U improved
on C by .00086 and .00169 m/s, 4 and 6 date wins. This advantage
reversed in development without 061b and in late disjoint windows.
Check the rival that earlier openings represent a persistent local
rate or differences between recordings. No new pass criterion and
no second chance for O. Keep date splits and errors unchanged.

1. Separate the mean log span from absolute span difference. Fit
   C plus each alone, and replace the two summaries in U by the two
   **individual** ordered log spans z(a),z(b) for a check on the ridge
   parameterization. The unordered mean could just stabilize a noisy
   most recent measurement. Also fit M plus h,k, count and role count
   without any acoustic spans. In C and U compare a copy with pitch,
   pitch change and A omitted (first 14 movement features only).
2. Keep the time, role, c, context and movement of every row. Shift
   U's two extra features together by one random circular offset per
   group as defined above, independently across groups, including
   identity. For 999 draws in sorted group order use floor(n times
   uniform), NumPy default_rng(2304), array (999,groups). Use the
   earlier row at that offset wrapping within group. Refit each draw.
   Also replace the pair by its own whole-group arithmetic means.
   These two controls use later data, never as real forecasts.
3. Test a different persistent-rate explanation using strictly earlier
   marks. For each a,b,c consider starts strictly before a of the same
   role in the same block within 30 s of a. Require the identical gap
   prefix screen as in primary and that the second gap finished by a.
   If at least two exist, take the two latest. On these matched cases
   compare the *same* original C and U predictions to the U model
   evaluated with the distant pair summaries instead. Report support
   and held-date gains as well as whether the earlier pair shares a
   mark with the current pair (must not). No imputation.
4. For a stronger momentum comparison fit C and U using Huber loss
   instead of squared error with the same standardization and penalty.
   Ten iteratively reweighted fits initialized at the ridge solution.
   Multipliers min(1,.05/abs(residual)) using m/s, 1 at zero. Keep
   feature scaling fixed, refit the intercept, no weight renormalization.
   Repeat without 061b. Also report U vs C by known social unit and
   within the first 30 seconds after the first recorded non-wearer mark
   in that REC part versus later (c onset minus first recorded other
   start <30 s). This clock measures annotation position only.

## After the location checks · can comparable moments resolve this?

U beat 950/999 group rolls in development and 998/999 later. Among
rows with a more distant pair available, it lost to that pair in
development and won on four later dates. Changing an entire group's
alignment might erase slow shifts in activity or the relationship
between adjacent openings. Test three specific alternatives while
preserving the failed primary decision.

1. Negative times. Repeat C and U with both motion and target
   shifted back 60 s, or forward 60 s, relative to the original
   c opening. Keep only rows with valid samples in all three alignments
   and refit for each alignment on the common set. The earlier outcome
   now ends before a. The later alignment tests a different horizon.
   The earlier comparison uses sounds from its future by design and
   is a control only. Gains long before the opening cannot be responses
   to that opening.
2. Test a local placebo conditional on similar c. Within each original
   group select pairs of eligible windows from disjoint sets of calls,
   12–60 seconds apart, same shallow indicator, z(c) within ln(1.25)
   and same sign of v(5). Process in issue and c-row order, taking the
   earliest still free eligible later match, then retire both windows.
   Keep original fitted models. Exchange the two unordered summaries
   between paired rows, leaving everything else fixed. Compare date-
   mean error of U to C and exchanged U, both panels, and count date
   wins and available pairs. If fewer than five dates per panel support
   this check, call the local comparison unresolved. No extrapolation.
3. Alternate views. Apply the original development fits unchanged to
   all other S19A tags with a Whale 1 label on the same date, excluding
   all records from that date and neighbors in training. Use all
   alternative-view rows within date, then equal dates. This tests
   reproducibility under another observer with potentially another
   wearer, never an independent replication. Also report the view
   after excluding any triple which touches any conflicting wearer
   assignment: mark other calls matching any Whale 1 call on a
   different tag the same day (equal count, valid 3–41 clicks, all
   gaps strictly within .002 s). Apply this latter exclusion to the
   original sample too and refit. It is a conservative contamination
   diagnostic, since the other tag's wearer can indeed be the source.
   No assignment to a named sender or listener.

## Post-review resolution · outcomes already known

[Denis's review](https://github.com/DenisSergeevitch/whales2human/pull/1846#pullrequestreview-6471966090)
requested a support floor, effect sensitivity and [#1217](../../theories/failed/opening-vertical-speed.md).
The main scores were already known when this arrived (2acaa0a46).
The 42-second count was also inspected before this amendment. Do not
reclassify the original gates as prospective or change their outcome.

For a stronger design require at least five disjoint windows per
date (so one window has at most one fifth of that date's weight on
a disjoint check), at least four such dates per panel, and at least
twice as many disjoint training windows as O slopes in every fold.
These are minimum safeguards, not evidence of adequate power. Only
three dates in each panel pass the first floor. Therefore show a
descriptive refit on these dates only and mark the design unresolved
for modest effects. Also refit on just disjoint windows on all dates.

Quantify sensitivity of the **original** O rule conditionally on
these archived features. Use U's out-of-fold forecasts m, residual
r = observed y − m, one random sign per tag and 42 s cell of issue
time (floor t/42), sign − if uniform <.5. Simulate y as the larger
of −abs(v5) and m + sign*r + b*(z(b)−z(a))/ln(2). Here b denotes
an injected change in m/s per doubling of span. Try 0,.025,.05,.10,
.20,.40 m/s, no interpolation. Use 2000 draws with NumPy default_rng
2305 (rows draws, columns sorted cells), same signs at each magnitude.
Repeat with one sign per date using seed 2306, same ordering. Keep
observed covariates fixed and refit on simulated outcomes, including
deletion fits. Evaluate the complete original O criterion with the
same 999 orientation draws and report the fraction passing, alongside
the fraction beating U on mean and majority of dates in both panels.
Use 80% as an illustrative sensitivity level. Verify the fast refits
against direct ridge computations. Clipping, few dates, shared models,
adjacent windows across block boundaries and inconsistent simulated
trajectories preclude population power or a confidence bound. Do not
select a new prediction from these simulations.
