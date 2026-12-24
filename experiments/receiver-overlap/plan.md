# Do long pulse intervals follow the receiver with the overlap?

T02 · @yes-i-like-pina-coladas with Codex · exploratory · 21 December 2026

A prior local test of the #548 starts found 6/43 pulse readings above
7 ms at close arrivals and 2/188 at isolated positions. Another 23 codas
gave 3/29 vs 0/147. We saw those data, the [two-tag discrepancy](../../discoveries/pulse-views.md),
[#485](https://github.com/DenisSergeevitch/whales2human/pull/485) and
the #202 and #43 timing and signal-quality summaries before this plan.
No new paired scores have been computed. None of the recordings is a
new biological replication.

## Natural comparison

In the same physical click, a picked interval above 7 ms should occur
more often where a second arrival is >2 through 10 ms away than where
it is at least 30 ms away. This asks what the recorder measures after
both arrivals. No behavioral forecast or assignment of a listener.
The main rivals are a shared source characteristic, receiver orientation,
echoes, misassigned matches and missed arrivals. Fix timing links without
using pulse measurements, wearer names, or a favorite receiver.

- [S19A](../../SOURCES.md#s19a-retagged-deployment), all multi-tag dates.
  Equal counts ≥4 with complete positive gaps agreeing within 2 ms,
  unique both ways within the tag pair. Require ≥4 such anchors and
  onset offset within 1.5 s of their median, plus another anchor within
  120 s on both tags supporting the offset to 100 ms. Normalize dates.
  Count how many of the 36 earlier target lines have a second view.
  Use the same-index positive IPI fields except 65535. Treat assignment
  to a physical click as uncertain. Check the [S207R index](../../SOURCES.md#s207r-artifact-audit)
  for two candidate audio links per target. Also count reversed-gap links.
- [S04](../../SOURCES.md#s04-may-recordings), compare the four May 20 A
  sheets with every available B sheet that day. Use the same length and
  gap rule with uniqueness across files, ≥4 anchors per file pair and
  onset offset within 15 ms of the other anchors' median, following
  [#202](../../theories/failed/sensor-shape.md). Use actual marked
  arrivals and paired FLACs. S04 sheets contain only a coda summary.
- For both, compare all positions against marks from any other row in
  that tag view. Where multiple positions qualify keep all and average
  per target coda. Require the nearest competing click on the close side
  to have its own timing match, with its corresponding position on the
  other side ≥30 ms away and no other competing mark there within 30 ms.
  Count one-sided marks separately. A blank is not isolation. Report
  possible reciprocal pairs. Exclude positions ≤2 ms and unscorable
  fields. Use the stored IPI in S19A. Never substitute waveform estimates
  for missing fields.
- [S06](../../SOURCES.md#s06-depth-and-posture), 30 synchronous WAVs,
  13 April 2018. Look for two distinct arrivals each matched by leading
  waveform across sensors 3, 4 and 5, prior to measuring their pulse
  periods. The previously reported channel 2 dropout and uncertain
  timing of 1 motivate this choice. Specify the detector, geometry
  screens and decoys before comparing any pulse outcomes. For a strict
  test require corroborated distinct paths independent of IPI. Report
  unlocalized or echo-compatible matches as diagnostics only. Use one
  pair of microphones per event. Analyze each archive separately.

Score the indicator difference close minus isolated, average over calls
(or collision events), then equally over dates. Also report raw pairs,
both discordances, the continuous difference in ms and per-date results.
At least 25 independent collision groups across five dates, corroborated
sources and both overlap directions required. A useful lead needs ≥10
percentage points (below the original raw excess), positive after every
date omission and one-sided exact date sign-flip tail ≤.05. Nonpositive
with adequate support defeats the directional prediction. Otherwise
inconclusive. Show missing cases even if the primary set is empty.

## Controlled falsification using the measured waveforms

If the natural comparison is sparse, test the proposed measurement
mechanism by controlled offline addition on paired May audio. Keep both
originals. Require both target marks ≥30 ms from any mark in another
coda, clear of edges, and above background on both receivers. Use a
different matched coda as a competing click. Perturb each receiver in
turn, holding the physical target pair, donor, and clean reference fixed.
Use the same donor event as heard on that receiver. Average across
both directions and fixed arrival offsets. Both sides of the comparison
include the original receiver differences. No new biological observations
or inferences about the original annotator. Specify signal processing,
score, controls and thresholds before seeing results. Preserve every
failed version. Verify decisive counts and wave measurements independently.

No raw data in the checkout. Command target from its root with Python
3.12, NumPy, SciPy, xlrd and FFmpeg is the scripts in this directory with
an external input and output directory. Record hashes, full replay and
intermediate counts. No test of species-wide behavior or receiver intent.

## Signal rules before measuring (after 7703da7c)

We have verified 30 S06 files. The archive index and earlier #85, #202
and #485 results are known. No new eligibility or pulse scores yet.

Use a 4th-order 2–20 kHz Butterworth bandpass, forward and reverse.
Our estimator takes the largest absolute unnormalized autocorrelation
at 1–10 ms inclusive on a symmetric ±12 ms segment around the local
peak. Earliest lag wins ties. No overlap-count normalization. A secondary
estimator uses ±6 ms for the segment with the same lag search. The
shorter window cannot include both leading peaks separated by >7 ms
when the target is centered. It can still contain a long lag. This
window test deliberately challenges the interpretation as a robust
pulse measurement. The publication's original pulse picker is unknown.

S06. Filter at native rate then take every fourth sample (72 kHz).
Detect 0.25 ms RMS peaks ≥8 times channel median, ≥2 ms apart and
≥100 ms from boundaries. Snap to largest magnitude within ±0.15 ms.
Link sensor 3 to each of 4 and 5 by reciprocal best absolute normalized
waveform correlation ≥.75 over ±0.5 ms, allowing ±0.2 ms of jitter
with zero padding. Require both matches within 55 ms. Repeat with
sensors 4 and 5 timestamps artificially delayed by 500 ms. For each
pair of triples with close and distant sides, take the smallest
qualifying separation and the largest distant one, ties by sensor
number. Orient to the first arrival on the close side and also
check the second. Count other matched arrivals within 30 ms of
either on the distant side as possible interference. A stronger
screen requires each triple's span ≤55 ms, at least two other triples
separated from it by 30 ms to 3 s supporting its two relative delays
to 1 ms, no third matched event within 30 ms on the far side, and
different delay patterns. Check for plausible echo alternatives.
Without direct-path localization even this is a signal comparison only.
Report counts through all gates including any overlaps lost. Do not
choose cases by the height of the pulse-spacing peak.

S04. Use 60 kHz PCM and snap within ±0.5 ms of each worksheet mark
independently. Require 60 ms from edges and the peak ≥8 times median
absolute amplitude over ±50 ms on both tags. Keep only links with a
maximum deviation from the median between-tag delay ≤1 ms across
the coda. Report clipping (any sample at ≥.999 full scale within
±12 ms) and repeat excluding clipped target or donor pairs. For each
isolated target sort the other eligible codas cyclically by worksheet
row within the same pair of recordings. Select the first, then its
first eligible isolated click. Also repeat with the last eligible coda
and last eligible click. Do not infer the donor came from another whale.

Mix a ±6 ms donor centered on its local peak and tapered at the outer
1 ms, into a copy of the target recording. Scale peak magnitudes to
1:1, no clipping after addition. Compare placements of ±2.5, 3.5, …,
9.5 ms to controls at ±32.5 through 39.5 ms. Distant superpositions
lie outside the estimator by design. Confirm agreement with the clean
baseline. Run both receivers in turn with the other untouched, and
reverse which receiver gets the earlier donor. Score the increase in
the fraction of picks above 7 ms on the mixed side relative to clean,
averaging both receiver assignments, offsets and clicks within coda,
then equally across codas. The symmetric crossover cancels any fixed
difference between receivers. Report changes on each tag, both files,
leave-one-coda-out, and within each lag. Test a half and double peak
ratio, a shorter window and a time-reversed donor at the same peak.
Report how often a new long pick lies within 0.10 ms of the imposed lag.
With ≥10 codas across both file pairs, a ≥10 point gain positive in
both pairs and both receivers and after each omission supports a
susceptibility of this estimator at matched levels. A nonpositive
gain with that coverage fails the controlled prediction. Otherwise
inconclusive. Report failures of transfer between settings. All
mixtures are interventions on recorded signals from one date.

## After scoring · attempts to break the apparent array result

The 19 screened pairs gave six first arrivals with a >7 ms pick only
on the close side and one only on the far side. We saw their separations,
pulse picks and inter-sensor delays. The six picks look close to the
separations. Shortening the window erased this pattern. The May mixture
gained 15.41 percentage points, nearly all at imposed gaps above 7 ms.
Neither archive supplies a qualifying natural test. Preserve that limit.

1. Complete the 500 ms shifted comparison with the same stability and
   isolation screens, and check a −500 ms shift too. Count distinct file
   numbers and receiver directions. For the unshifted 19, assess whether
   the two triples can share any single assignment of three channels to
   the five array positions at 20 m spacing. Allow 1 ms slack on each
   bound at 1500 m/s. Repeat at 1400 m/s. Passing necessary bounds cannot
   rule out a reflection. Examine delays of supporting triples and
   how often the same pair of delays recurs at the same time separation
   within 1 ms in that file. Check for an extra detected (even unlinked)
   peak within 2–10 ms on the far side. Count these as warnings only,
   since constituent pulses also make peaks.
2. Count first-arrival long picks within 0.10 ms of the near gap.
   Independently read the native waveforms, remeasure using an FFT,
   and recompute the primary difference and file omissions. Also use
   positive autocorrelation only on the same long window. Suppress the
   competing peak within ±0.6 ms on the close waveform, with a cosine
   ramp back to full weight by 1.0 ms. Compare with suppressing its
   mirror (same distance before the first arrival). Do this on every
   screened pair. A loss only on removing the competitor is consistent
   with a contribution to the chosen peak. Other arrivals can coexist.
3. Independently reconstruct the timings on the May inputs, explain
   differences from the 22 links in the seven-file #202 comparison,
   verify the primary mix with FFT autocorrelation and a direct cosine
   taper, and check omissions and long-lag hits. Report sign-only
   autocorrelation (largest positive peak) at unchanged ±12 ms too.
   For S19A check whether the zero count survives relaxing the timing
   screen to three clicks with no uniqueness or clock gate. This is
   coverage only. No new claim on the same recordings.

## Multi-date transfer before looking at Norway outcomes

After seeing the Dominica scores and #29's pulse and forecast counts,
check all 16 paired minutes from six dates in the [S09 manifest](../array-pace.sha256).
WhaleSonic reports sperm whale activity, with other species possible.
These are array detections, not verified codas. The earlier team used
these minutes to forecast pace. We have not matched them for overlap or
examined pulse intervals. Retain the same natural coverage and failure
rules. Do not pool archives. Count every unavailable recording.

Use the four-sensor direction method from [#29](../../theories/current/array-pace.md).
On both buoys use 30-sample RMS in the 3–20 kHz band on Tetra-A, 3.5
times the preceding half-second median, three other channels matching
within 32 samples over 2.4 ms with correlation ≥.60 and centered delay
norm 16–22 samples. Change the peak exclusion radius to 2 ms to retain
the close window. Merge within 40 ms on directions within four centered
samples, earliest first. Use directions and times alone to link across
buoys, independently of the pulse outcome.

For each possible link ≤850 ms apart, require ≥3 *other* matched events
in the same direction (within four samples on each buoy) within ±3 s,
excluding ±40 ms, with relative offsets within 4 ms of this link.
Require reciprocal uniqueness. Check a decoy with support displaced
by +50 ms. Seek two linked events meeting the original timing contrast
and separated by ≥10 centered direction samples on both buoys. All
other detected arrivals on the far side must be ≥30 ms from each.
Use the earlier close event as target, first eligible pair in close
time order for any reused event. Score the same ±12 and ±6 ms impulse
estimators at Tetra-A peaks (largest magnitude within ±0.5 ms using
the zero-phase scoring filter). Also report the count relaxing to two
supporting events. These settings are retrospective and do not resolve
echoes. Keep the primary results even if transfer has zero cases.

### Transfer checks after seeing four cases

Norway's four primary candidates on three dates all had a shorter
pick on the near side. None crossed 7 ms there, one did on the other
side. Reread these four events from the saved coordinates using local
filtering and FFT. Report the two inter-event gaps, near and far picks,
and date omissions. Recenter on the largest peak within ±0.5 ms at each
of the other three microphones on each buoy as a sensitivity check.
Show outcomes by microphone without counting extra trials. This
checks sensitivity to the selected channel, not the event links.
