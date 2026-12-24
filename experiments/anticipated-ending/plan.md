# H09 · Does an expected ending help time the next start?

21 December 2026 · @danissimov · Exploratory. Signed before this analysis.
H02 exposed the return times on every date. H06 found shorter first
intervals in longer codas, sensitive to the mix of lengths. Neither result
tests whether the remainder is predictable in seconds. All dates are spent.
Motivation · [related work on observed endings](https://github.com/DenisSergeevitch/whales2human/pull/359)
· [inputs and credit](../second-gap-surprise/README.md#repeat-it).

## What is observable

At A's third click on the tag, estimate the distribution of time to its
last **annotated** click, capped at five seconds. A is a local non-wearer
role. Include a point mass at zero for three-click calls. In a separate
test predict time from that same instant to the next recorded onset by
the wearer B, conditional on one in (0.10, 5] seconds. A longer predicted
remainder should predict a later B start. B need not wait for A to stop.
We cannot infer silence, reception, intention or a continuous dialogue.

Use unmodified H02 S19A date groups, one recorder per date and H02
microsecond rounding. For A use every H02-clean non-wearer opening,
regardless of B. Require all declared gaps to be present for scoring the
annotated end. Use the H04 possible release screen with a 30 s buffer,
requiring A3 plus five seconds strictly before the buffered cutoff.
This keeps the decision independent of the actual ending. Tags without
a flag remain uncertain. For B start with the 186 H02 cases, keep only
eligible A, and exclude release-flagged B histories or targets. Keep
H02's tied, competing mark, echo, disputed credit, prior activity, one
forecast and first-return rules. No substitutions. Count exclusions.

## Two stages with separate tests

1. History distribution H uses up to five most recent previous clean
   A triples within REC and role, ordered by third click then source row,
   with third click plus five seconds strictly before A's onset.
   Each contributes one observed capped remainder. Add two observations'
   weight from the entire training remainder distribution. If history
   is empty this is the training distribution. Compare with F, an equal
   mixture of H and N. N is the empirical remainder distribution of
   the 32 nearest eligible **training** openings in the two log gaps,
   squared Euclidean distance rounded to 12 decimals, then source row.
   Use all training rows if fewer than 32. No B selection in this stage.
   Primary score is mean continuous ranked probability score (CRPS,
   seconds), lower better. Also show mean absolute error of the forecast
   means, zero-tail count, and CRPS on the B subset.
2. Predict log seconds to B using H02 ridge (training population scaling,
   penalty 10, unpenalized intercept, clipped to log 0.1 through log 5).
   Compare B pace alone, H02 pace plus raw timing and activity plus
   mean(H), then add mean(N). Given H this supplies the information
   in mean(F) without duplicating H. The primary metric is reduction in
   mean squared log error versus the second model. Show absolute errors
   in seconds. The actual A suffix and final length never enter predictors.
   A transformed representation of raw timing can improve a restricted
   model even without a biological response.

Use H02's seven development dates, leaving each date and all other dates
with its known wearer out. For later dates train only on development,
again excluding a shared wearer. For **each training row** of the
second stage generate H and N with an inner date-and-wearer exclusion
inside that outer training set. Fit the all-development slope on similarly
cross-fitted predictors. Local history is observed past information.
All means weight calls equally within date and dates equally within panel.

## Challenges and decisions

- Hold both fitted models fixed. Rotate N means over all nonzero shifts
  among B cases in the same REC, Bout and A role. Use groups with at least
  two distinct N values. Compare actual and rotated losses on the same
  rows. As a second control substitute the N mean from another eligible
  A on that tag in a different REC and different Bout. Choose the closest
  opening span within a factor of 1.20 by absolute log ratio, then row
  number. Allow reuse. Do not select by either outcome. These are offline
  controls. Keep the true H, raw gaps and B history.
- Report date errors, leave-one-date score ranges, and refit both stages
  after removing the development date with most B cases. Also show B
  results on leads above 300 ms, H02 S01 agreement and prior B calls with
  complete marks ending before A starts. Include individual misses.
- Require at least 30 calls on three dates for each stage per panel, and
  ten movable and ten matched B cases per panel for the controls.
  For exploratory support require ≥2% CRPS and ≥2% log MSE reduction
  in **each** panel, gains on most dates in each stage, positive gains
  after refitting, positive all-development B slope and lower B error
  than pace, rotations and matched controls. Nonpositive primary gain
  with adequate cases and dates fails that stage, as does a nonpositive
  development slope for B. Missing control support prevents a positive
  conclusion. Otherwise mixed results are inconclusive. Score both stages
  even if one fails. No tuning on later outcomes.
- Check original row IDs and times, independently recompute the primary
  scores and grouped fits, and run time-order, no-leakage and planted-effect
  tests. Keep all row-level files private. No independent localized data
  have been reserved here. New encounters are needed for replication.

Run `python3 -I -B experiments/anticipated-ending/ending.py "$W/inputs" --out "$W"` as in the [README](README.md#repeat-it).
