# A shared acoustic compass? Local plan 19, 2026-12-23

Exploratory, after inspecting column ranges, quality, missing data, counts and
dates, before comparing clicks with directions, testing preferred directions
or joining geomagnetic activity. Earlier work reused these records. This is
a dated local plan, not an external preregistration. T-1481 tested call
length and click count against daily Ap. T-1784 considered resting posture.
Here the unit is a regular echolocation train in Norway. No receiver,
social-coda meaning, destination, long-range migration or sense organ is
observed. Restrict conclusions to these tests.

## Inclusion and coordinates

S299R Supplement_data.csv SHA256
6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d.
Exclude 2016 because of known magnetometer issues. Also exclude tags with
over half the adjacent available headings (all rows in sfromtot order)
within 0.01 degree circularly, a quality screen prompted by the observed
flat tracks including sw17_184a. Keep both focal and non-focal tags. Only
BP (baseline or post-exposure), label RC, states 2,3,4, duration > 0,
ClickN > 5, ClickN/duration <= 5, positive ICI_first and ICI_med,
absolute pitch_first < pi/4, finite required data. Expect 2,186 series.
Groups by deployment prefix ind without last letter (5, with a/b together).
Average within each tag, then across tags of a group, then groups equally.

Course = heading_whale at the start of the train. Assume this is geographic
based on the published bearing method. Subtract east-positive WMM2015v2
declination at sea level, position and UTC decimal year. This is the model
main field, without local anomalies or disturbances. Report range and
repeat with uncorrected geographic course. Track estimation may itself
use magnetic sensors. Course is not a GPS validation of magnetoreception.

## Primary acoustic prediction

A common code in first and typical click timing should help decode absolute
course on a new deployment date. Leave each group out in full. Predict
cosine and sine by ridge regression with intercept, penalty 10 on slopes,
training-fold z-scales (population SD, constants to 0). Fit on individual
training rows. Angle from atan2. Score smallest absolute error in degrees.
Base inputs depth_first (km), its square, pitch_first, vspeed_mean,
indicators for states 2 and 4 and log duration. Add natural logs of
ICI_first and ICI_med, their squares and product. Also report rhythm-only
error with intercept and the 5 timing features. No tuning.
Success requires at least 5 degrees less error than base on average,
positive gain in at least 4/5 groups, and upper-tail p <= .05 against
4,999 independent uniform angle rotations per group (one common offset
within each group, including both tags, refit all models). The reference
preserves the records, within-group turns and their time ordering. It
assumes group orientations exchangeable under rotation, not guaranteed near
a coastline. Use (1 + exceedances including ties)/5000. For a magnetic
interpretation additionally require a gain over the geographic decoding
of at least 1 degree in full model error. These are exploratory practical
thresholds. A sensitivity uses only first ICI and its square, dropping log
duration and mean vertical speed from both models. Check pipeline on
artificial logs proportional to cosine and sine of the target.

## Two secondary movement probes

1. Does travel favour the magnetic N-S axis? Fold course to the nearest
pole (0..90 degrees). Lower mean than random axis rotations, using the
same rotations. Uniform expectation 45 degrees. Contrast geographic axis.
Other navigation strategies need not have this preference.
2. Is travel less straight under higher geomagnetic disturbance? For each
start take the closest eligible start on the same tag to 240 seconds later,
within 120..360 seconds and the same three-hour UTC bin (earlier wins ties).
Use the absolute circular difference in geographic courses. Use the same
data selection for both endpoints. These are overlapping pairs, not
independent. Residualise on tag indicators, elapsed seconds, depth at start,
pitch, vspeed_mean and state 2 and 4 indicators by least squares. Average
both residuals and raw turns by UTC bin across tags. Use bins with >= 5
pairs. Correlate residual means with log(1+ap) after centering both within
deployment group across bins. Reference shifts the whole GFZ three-hour ap
series by each non-zero integer day from -90 to +90 (same UTC slot, same
spacing), upper tail with plus one. Report the range, number of bins with
ap >= 30 (descriptive threshold, not a local storm definition), raw analog
and group deletion range. A planetary index does not measure local field.
S1481K via T-1481 ap.csv SHA256
b4a7cafca01441e3fb6c84789d5505830d75c392d73042140aba12d213a7765f.
Report both secondary comparisons, Bonferroni .025 each, descriptive only.
Shared RNG NumPy default_rng(191223) with 4999 x 5 angles U[0,2pi), groups
sorted. Record per-group and sensitivity results regardless of direction.
