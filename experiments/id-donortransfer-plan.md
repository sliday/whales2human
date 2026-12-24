# Does a donor's fragmentation recur on another background date?

#1857 compared aggregate recovery by gain. #2234 traced adjacent
steps on the same host. Here predict two or more qualifying pieces
at each gain using outcomes on other background dates. This concerns
a repeated playback template, not whale identity or fresh animals.
The same table has already been explored.

In #1857's adeon_trains_quality.py, members depends on the donor
and train. laid fixes its lower position bound and changes only the
upper bound by host length. Thus equal donor, train and laid count
imply the same subset of donor positions under that procedure.
The waveform is scaled to each host noise floor. Original sample
indices are unavailable. One train splits into two different counts.
Among 150 hosts, 81 have a matching template on another date, covering
27 templates, 21 donor files, 14 donor dates and 33 host dates on
AMAR384 and AMAR705. Do not equate dates with independent encounters.

Hold out the query host date from training hosts and donors alike.
Also remove training hosts on the query donor date. Use only same
recorder templates. These exclusions retain 81 queries and at least
ten available templates per fold. Average binary outcomes by training
host date within each template. Use all five gains as one vector.
Zero pieces counts as no fragmentation. No measured host outcomes
or click detections enter predictors.

- Baselines are the mean over other templates at the same gain, and
  the mean over five other templates closest in absolute log laid
  count ratio (lexical template tie break). Exclude other templates
  from the query donor file for these baselines.
- Predict by averaging the five-neighbor estimate and the query
  template's own training mean with equal weight. Show the unshrunk
  own-template rule too. Use Brier loss, mean over the five levels,
  then hosts per held date, then dates. Also report per-gain results,
  recorder splits, equal template weighting and omission of each
  held host date or query donor recording from the scored rows.
- Permute whole training-template means, preserving the five gains
  together, within each fold and recorder. Sort templates by count
  then key and partition into consecutive groups of five, appending
  any remainder to the last group. Use 4999 draws (NumPy seed 1857).
  Retain the five-neighbor term unchanged. Share each permutation
  across identical folds. This is a descriptive local permutation
  comparison. Repeated donors, overlapping folds and unequal history
  lengths prevent independent inference.

Require lower loss than both baselines overall, within each recorder
and after each omission, and lower than the fifth percentile of
permuted losses. Report support, missing histories, count distances
and failures. No fitting of weights or thresholds.
