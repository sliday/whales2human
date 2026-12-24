# Does nearest-example ranking survive two simultaneous omissions?

Exploratory for @alitsvin. [#2140](https://github.com/DenisSergeevitch/whales2human/blob/3c95d32a1cd19770620b0fa71f4299122e16a9b0/experiments/id-datecells.md) changed training
weights in a verifier for the fixed 5560/5561 deletion using other
dates including later data. Audiosupport 373c99240 ranked fixed
chronological #2130 winners after single omissions. Here use
two-name masks without any future training. The catalogue shows
only February 3 has three test labels after training starts.

Use audiosupport's five chronological test dates. For every pair
of historical IDs remove both entirely. Compare raw past history
and history purged of prior components touching either hidden
name. Require two remaining candidates. Reuse #2130 balanced
logistic, training-only scaling, full and profile features, maximum
probability and negative nearest standardized distance to a training
clip of that predicted name. No cutoff or model selection.

Primary support requires both omitted names on the test date plus
a returning unmasked name. Compare known versus masked and,
secondarily, correct versus wrong, on the same day and mask, with
half ties. Record support loss and the fixed 5560/5561 subset.
Separately show masks with only one omitted name actually tested,
never use them to rescue primary coverage. Exclude any test labels
absent from training for other reasons. Average comparisons within
cell, masks equally by day, dates equally. Show each date and
omit each date from evaluation. Drop one ID completely including
training and masks and refit as a sensitivity. Also drop only its
test calls with fits fixed. Empty contrasts stay empty. No transfer
claim on a single date.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiojointmask.py ../inputs`
with the included audioindependence components.
