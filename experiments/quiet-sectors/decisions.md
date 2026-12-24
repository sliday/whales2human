# T-2121 · Decisions before scoring

**23 December 2026, after the plan and before localization.** The
[90 archive objects](audio.csv) cover all 72 expected recordings.
No file crosses midnight. Six early recordings use four mono files
each, including channel one of the CHB recording in the nested
`audio/audio/` folder. Use the complete recording from sample zero.
Record clipping on the decoded or upsampled 16 kHz signal supplied
to the detector. Test ranges are left closed and right open unless
the plan says otherwise. For noise take the 10 log10 of each second's
reference power plus 1e-20 inside the log as in T-2069. Retain the
parent's float32 peak time and SNR before promoting for subtraction.
Use the full relaxed list for possible echoes even outside the search
minute. The angle to a potential earlier reflection source is measured
from each candidate arrival. Apply the same veto in the outer band.

Every object passed the archive generation, byte count and MD5 checks.
We matched 12 SHA-256 values from T-1523, four MD5 values from T-1524
and two SHA-256 values from T-2038. These counts include one file on
both of the first two lists. We did not download the rest of the
59,833-recording parent screening set or verify its initial selection.

**23 December, before comparing the sectors.** Two full extractions
used NumPy 2.2.6 (Accelerate, warnings on matrix products) and 1.26.4
(OpenBLAS, no such warnings). All 235,370 strong and 382,197 relaxed
times and SNRs matched. The maximum absolute azimuth difference was
0.000211° and the maximum elevation difference was below 0.000007°.
Use 1.26.4 for the main replay and check decisions under 2.2.6.
The six mono-channel sets have a non-finite reference in a final
fragment shorter than 100 resampled samples, by construction in
`lander.detect`. Reject a run if such a value enters a noise comparison.
The timing guard requires a further check in the report. For any
early train subtract 5 s from its last-click lead over p for a lower
bound on its lead over A's final bin, allowing for binning alone.
The windows on their own do not guarantee a positive clock-error budget.

**23 December, first score.** The plan was pushed in 327956d6d and the
scorer in 9ba61f197. The second implementation checked every pairing,
sector, comparison, first quartet and exclusion using the localized
peaks. Both extractions gave identical [decisions](cases.csv) and
[estimates](results.txt). No non-finite reference entered a comparison.
There was one prior train among the 57 forward pairs, at line 1092
of the source table. With controls available, 1/52 against 1/7 of a
case expected. Net 3/182, date interval −0.00779 to +0.06079,
below the target 14/57. The reverse check gave 26/29. Retire the
planned size of detectable excess. Keep the question of actual silence
open. No thresholds or cases were changed.

**23 December, checks chosen after seeing the score.** The one
quartet fell on the opposite edge of B's sector to its first loud
arrivals. We saw a later cluster near the quartet's angle. Check
each of the six delays directly on this record. Compare all four
quiet peaks to the strong arrivals inside B's sector in the first
5 s, then to the first later active 5 s bin on the quartet's side.
Retain weak, disputed and multi-peak cases. A difference between
bearings can also be one moving source. This check cannot undo or
promote the original vote.

The 29 reverse cases test audible trains. To assess sensitivity to
faint ones, plant a known train in each of the 57 forward backgrounds,
**in memory only**, after resampling. Take the first four strong B
arrivals from [q,q+120) at least 0.25 s apart, with no searches for
cleaner templates. Copy all four channels from 3 ms before to 5 ms
after each peak. Taper the outer 1 ms at each end with a half cosine
(16 samples, endpoints included). Use the measured ratio of the
template's original peak power to its second's noise and scale the
whole snippet for nominal 10 dB above the destination second's noise
(near the one observed quartet). Use 16 dB as a loud check.
For a template at u and destination v multiply by
10^((noise(v) + target − noise(u) − SNR(u))/20), in dB.
The destination already contains sound. This sets **added** power,
not realized SNR.

Use p−55, p−35 and p−15 s plus 0.4 s to start, four arrivals 0.75 s
apart. Give each of the six combinations its own unmodified copy of
[p−70,p) before implanting. Repeat detection and search on this cut
with a local p of 70. Check no-implant cuts first. For each level
report both the fractions with a recovered train (all four peaks
within 4 ms of their planted times, passing the original train and
echo tests) and with any flag. Report separately the implants that
would have broken the empty-sector rule, a strong mark in B on
[p−65,p−5). Report clipping. Three placements in a pair are repeats.
A case with fewer than four distinct templates abstains. These are
selected waveforms placed in real backgrounds. They do not estimate
the distribution of natural source levels. Keep this diagnostic
separate from the decision above.

**23 December, after the implants.** [Remeasurement](delays.txt)
put the early arrivals and the first strong ones almost 10° apart.
The [implant check](implants.txt) recovered 0/171 at 10 dB and 5/171
at 16 dB. No complete 10 dB quartet even survived the initial
`usable` test. We instrumented the existing detector to count arrivals
within 4 ms of each plant after peak picking and after `usable`, and
checked the added signal alone by subtraction at the known samples.
No original vote or implant outcome was changed.

**23 December, one post hoc localization check, before scoring it.**
Individual pairwise delay maxima can be inconsistent at low levels.
Instead of choosing six maxima separately, steer all six pairs
together, giving every ray the same chance. Test this alternative on
the same implants and 86 unmodified cuts, including all eligible
rotations. The original rule and decision stand even if this succeeds.
No independent encounters remain in this comparison.

* On each 70 s cut retain the same bandpass, 8-sample power, per-second
  reference, ratio >4, 8 ms separation and peak boundaries as for
  relaxed detection. Estimate direction from 49 samples centered on
  each peak with a symmetric Hann window (±1.5 ms) to emphasize the
  peak itself. Normalize each channel to unit norm. Reject zero norms.
* For each sensor pair i,j use the cross-correlation of j with i,
  interpolated on a 1/16 sample grid by zero-padding its 128-point
  cross spectrum to 2048 (split the Nyquist term). Positive means j
  arrives later. For a unit ray u in the parent azimuth and elevation
  frame, the predicted lag is −16000 (vertex_j − vertex_i) · T⁻¹u /
  1500 in samples, rounded to this grid, nearest even on ties. Use
  [lander](../adeon/lander.py)'s vertices and basis. Take the ray
  with the greatest mean of the six correlations among all integer
  azimuths −180 to 179 at each even elevation −90 through 90,
  increasing elevation then azimuth, first on ties. Require mean
  >0.4 in place of the per-pair, closure and length screens.
* Use those peaks, with sample time and original energy ratio in dB,
  in the same four-arrival search including the spans and veto. Keep
  the original strong list for eligibility, rotated controls and
  judging whether the implant breaks the quiet condition. Count
  recovered implants at each level and in the still-quiet subset.
  Show the unmodified forward and reverse counts, the matched
  estimate and the same date resampling. Extra hits could be real
  arrivals, reflections or false matches. The rotated sectors are
  controls for accidental matches, without ground truth. Do not tune
  another detector on these recordings.

**23 December, post hoc check scored.** Code in 477fc7440. Joint
steering recovered 10/171 and 25/171. It found five forward matches
(all five among 52 with controls), eight matches in the 393 comparison
directions and 26/29 reverse pairs. Three forward matches were on
one deployment. Four had no hit under the primary rule, and even in
line 1092 the two first quartets shared just one peak. We inspected
their times, original sector marks and first strong angles. [All
votes](steered.csv) and [output](steering.txt) remain exploratory.

As an assignment check only, use the same separate delay calculation
as for 1092 on each first steered quartet in the matched forwards and
their rotations, including all eight control hits. At each fixed time
apply a third-order 1.8–7.2 kHz zero-phase Butterworth bandpass on
±640 samples (right excluded) and take ±32 samples inclusive about
the peak. Upsample 32 times by polyphase filtering and use a symmetric
Hann window between the two end samples. Take the largest correlation
for each of the six pairs within ±9 original samples. Fit the vector
by least squares. Report offsets from the center, RMS misclosure and
calibrated lengths. Count peaks that agree to <6° in azimuth and
≤8° in elevation with RMS <0.5 sample and length within 0.12 of
one, as in the geometric part of the original check. No replacement
times or votes. Amplitude ratios and competing correlation lobes can
affect both methods. This is a check on identification at the array,
not an independent observation of a whale.

**23 December, interpretation checks after both searches.** The fixed
time [recheck](agreement.txt) supported all four peaks in one of
five first steered quartets at B and one of eight in rotated
directions. These checks concern each method's first quartet. They
do not rescind the earlier quartet at line 1092, which the primary
search found at different times. Plot that original case and the
one agreeing first steered case (1248). Show both original detection
lists over −120 to +60 s from q and ±9° about B, irrespective of
elevation. Refit the first loud 5 s the same way. This illustration
is selected after inspection.

A difficulty with the implant test is that four distinct strong peaks
inside B need not satisfy the tighter span or height tests even before
attenuation. We inspected this while tracing losses. Only 27 of 57
source quartets met all the angular requirements. Tabulate recovery
also in those 27 × 3 placements at each level, using the original
strong angles and the unchanged limits. We calculated this breakdown
after seeing recovery, before adding it to the replay. Do not drop
the remaining placements from the main diagnostic.

**Reproducibility.** Added native frames, rate and channel count to
the pinned recording list after decoding. These are now checked
against every file header. Added an audio-free replay of both
post-score summaries. The 86 primary votes, 342 placements and 86
steering votes are unchanged. The latest parent revision checked,
`f637f7632`, compressed a separate table. Its five inputs here
are unchanged from the pinned revision.
