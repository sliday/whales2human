# Do separating whales turn toward the caller?

23 December 2026 UTC · @khakhulin with OpenAI Codex · local design before scoring

## Scope

A social coda may help restore contact while two whales are moving apart.
The decisive prediction is a turn **toward the source** that switches sign
when the source switches sides, specifically when distance is increasing.
This could also reflect a common movement, generic orientation to noise
or an ordinary reversal. A forecast cannot by itself establish meaning.

The nearest test is @svetamorag’s [#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474)
on exactly the same Dominica stereo deployment as here. Its published
overlap forecast worsened. We ask if the side helps **conditioned on a
preceding turn away**, versus an automatic return after any turn.
[#1272](https://github.com/DenisSergeevitch/whales2human/pull/1272) tested
unsigned movement. [#1235](https://github.com/DenisSergeevitch/whales2human/pull/1235)
used the partner's heading, which cannot give its location. We know those
results and earlier work with these tag dates. [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255)
and [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) tested
foraging transitions, with limited sensitivity. All our material has previous uses.
No unused recordings have been reserved. No contact or playback.

We can test two necessary pieces on **separate data**. A side estimate is
possible on one social recording but there is no pair distance there.
We have estimated positions in the Bahamas but no verified calls with
identities there. Never join these samples. The Watkins 1991 archive in
[issue 1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7972159498)
is not in hand. It remains unscored. The contact hypothesis stays open.

## A · Conditional side forecast, exploratory

- Input hashes in [pins.sha256](pins.sha256). Use the S19A table's
  Focal=0 starts TsTo for candidate other voices, elapsed seconds on B's
  recorder, and S06 v2 10 Hz MAT data for B. Use only sw061b on 2 March
  2015 for acoustic evaluation. First 218 data rows, ten REC chunks, S07
  1204–1422 stereo WAVs (1390 unmatched), including overlapping and separate
  calls. S01 and every other view of that day stay out of training.
  All are the same date. Label 0 does not prove a second whale.
- For movement training use one other S06 tag per date with S19A incoming
  annotations. Calendar year and ordinal date are in the filenames.
  sw14_106a, sw14_119a, sw15_078a, sw15_085a, sw15_090b, sw15_097a,
  sw15_100b, sw16_103a, sw16_115b and sw16_133a. These avoid the listed
  compass faults, the paired March 31/April 1 duplication and other
  sensors on the test date. Repeated individuals remain possible.
  Use all Focal=0 rows for those tags, no other label screen.
  Stop 30 s before the earlier of file end or the W02 suspected release
  (file seconds 106a 30655, 119a 33470, 078a 35600, 085a 34260,
  090b 32485, 061b 26830). For remaining tags only file end is known.
- Use sensor index i=floor(10 TsTo), index 0 at zero, and decide at i+10.
  Use trailing ten-sample circular heading means through i−100, i−50,
  i−20, i, i+10, and for the outcome i+60. Require full windows, finite
  headings, resultant length at least .90 at each and |pitch| below 60
  degrees at i and i+10. Depth, pitch and roll features must be finite.
  Record target failures separately. Keep the first qualifying start then
  the next at least 60 ticks later in tag order (sort by index then row).
  Apply acoustic gates before spacing on 061b, none on training tags.
  Reserve spacing before inspecting target availability. Report unspaced
  evaluation too. Assume sensor alignment, preprocessing and attachment
  as supplied. Shift the entire evaluation sensor index by ±5 ticks as
  stress tests, recomputing eligibility. These are not known error bounds.
- Model the clockwise turn from i+10 to i+60 in degrees, wrapped to
  [−180,180). Use ordinary change of heading, not total angular motion.
  Training predictors in degrees are changes between i−100 and i−50,
  i−50 and i, i−20 and i, i and i+10, their absolute values, pitch at
  i+10 and its change from i, sine and cosine of roll at i+10,
  log(1+max(depth,0)) at i+10, depth change since i−50, and the product
  of the five-second pre-turn and the during-call turn. Fit ridge with
  training column means and population SDs (constant SD replaced by one),
  unpenalized intercept and penalty 10 on sum of squared errors. Pool
  training rows. Bound predictions to ±45°. Also report zero and continuing
  the previous five-second turn. No future motion chooses a direction.
- Stereo assignment follows [#914](https://github.com/DenisSergeevitch/whales2human/pull/914).
  Order by REC first occurrence, numeric Whale and row. Assign WAVs
  in increasing order, skipping 1390. Require duration minus 1 s within
  two samples of Duration. Use only the prefix through i+10 (minus the
  clock fraction lost by flooring), never a coda end as a predictor.
  Each click at 0.5 s + cumulative ICI. Keep only clicks at least 10 ms
  before that cutoff. Exclude clicks within 3 ms of another listed train
  in the 218 rows. Filter the truncated clip with SciPy zero-phase
  Butterworth order 4, 2–45 kHz, 120 kHz sampling. For each annotated
  click locate max summed absolute channels within ±240 samples of rounded
  sample (inclusive). Take ±60 samples inclusive, reject raw peaks
  ≥.999 of full scale and filtered peaks in either channel <10 times its
  median absolute prefix. Apply a Hann window to both channels, compute
  normalized linear cross-correlation ch2 relative to ch1 by 32-fold
  Fourier interpolation of the two windowed signals padded to 256
  samples, use dot products of circular shifts up to ±5 samples. Reject
  edge maxima or coefficient below .70. Require ≥3 accepted clicks,
  median absolute lag deviation ≤2 µs. Use their median delay d (µs).
  Flag a possible echo when three distinct clicks match one other prefix
  with lags of absolute value ≤50 ms spanning ≤1.5 ms. Reject it.
- Use #1474's previously reported calibration d0=−.99 µs, b=+18.50 µs,
  without re-fitting to movement. A diagnostic regresses measured wearer
  medians on the forward projection by REC medians for chunks with ≥5
  measured Focal=1 rows. The inferred sensor sign is conditional, with
  unknown multipath and label error. Compute R from unit gravity, unit
  horizontal magnetic vector and their cross product, mapping tag (A,M)
  to wearer (Aw,Mw) at i. Let h be the tag y-axis mapped by R and u be
  horizontal right in body coordinates, normalize(Aw × [1,0,0]).
  With k=h·u and q=d−d0, abstain unless |q| ≤ b+1.5 and
  |q| > b sqrt(1−k²)+1.5 µs, and |d−(d0+b h_x)| > 4 µs. The second
  inequality excludes the full projection attainable from the opposite
  half-space even at unknown elevation, with an allowance for error.
  For other cases s=sign(q k), right positive. This fixes the distinction
  between the side of a rolled tag and the direction of a horizontal turn.
  Also check the cruder body-right axis u=[0,1,0], zero allowance
  on the cone (same physical ceiling), reversed channel interpretation,
  and ±.5 s clocks separately. A reversed label is only a diagnostic.
- Additional diagnostic on distinct sources. Restrict to a wearer start
  in that REC already within one second either side of the other onset,
  with three measured wearer clicks by the same issue and lag difference
  >4 µs. Passing cannot verify identity. Report matched counts.

## Score and attempts to disprove

Let H be the motion prediction and p the pre-turn from i−50 to i. Our
rule adds **5s degrees** (five degrees times side s) to H only when
s p ≤ −3°. This is a fixed test of a correction, never inferred separation.
Use every eligible case, including zero corrections. Rivals are H, H+5s
at every call, and H−2.5 sign(p) for |p|≥3 (H otherwise), the average
of our two predictions if the side were unknown. On selected away turns
alone a return toward the sound is indistinguishable from a reversal.
Also compare the mirrored side and the sign from the preceding retained
call in the same REC, wrapping to last as a retrospective control.
Compare with the same calculations 10 s earlier, using the real side
as a deliberately unavailable future cue. Report actual and prior on
shared cases. As a fixed specificity diagnostic apply the correction
only when ≥5 annotated clicks have arrived by the acoustic cutoff
and separately for its complement.

Mean squared wrapped forecast error in deg², equal weight per retained
start. Positive gain = rival loss minus proposed loss. Report counts,
direction and errors by REC, both sides, active subset, all margins,
leave-one-REC ranges, date limitations and row locators of misses.
Enumerate every circular shift of sides within each REC, keeping
directions in sequence (or 10,000 independent uniform shifts per REC
with NumPy default_rng(1474) if product exceeds 100,000). Compare gain
over H to this reference, including ties. No population p-value.
Require ≥20 starts, ≥5 corrections on **each** side, ≥3 RECs,
gain ≥1 deg² over H, positive gains over reversal, unconditional,
mirrored and displaced rules, and over H after each omitted REC,
a larger gain than before the call and an upper fraction ≤.05.
Otherwise no candidate. Sparse support is inconclusive even if the
numerical rule loses. One day cannot be confirmatory.

### Sensitivity on other real motion

Hold out each training date, refit H on the rest and report scores
without any simulated side. Then at these real incoming times assign
random sides to the retained calls (equal independent probabilities).
Compare our forecast to both H and automatic reversal. Under a null
keep movement unchanged. Also plant a 10° turn toward the true side
on every qualifying away call, and separately on half with probability
.5. Test 0 and 20% independent sign errors. Add the change to the
final trailing heading window only, identically rotating its ten
samples, leaving prior data, forecasts and other trial windows
unchanged. This is a separate simulated intervention per trial,
equivalent to adding the angle to the endpoint and wrapping, not a
continuous synthetic history. Use 1,000 repetitions per condition,
default_rng(610), condition order null, half, all, then sign error
0, .2 within each. Draw a vector of true signs, a vector of response
uniforms and a vector of error uniforms per replicate. Report the
fraction beating both controls on average over dates and beating
automatic reversal on at least 9/10 dates. Diagnostic sensitivity only.

### B · Geometry rehearsal and future receiver

Use all five verified S185B position tables as five track hypotheses in
one reused 2002 Bahamas encounter. No measured coda is assigned here.
Many positions are interpolated, and paths may use later data. Use
horizontal positions only. At every multiple of 10 file seconds with
positions at t−20, t−10 and t, choose the nearest other track present
at t−10 and t (tie by ascending track ID). Require current distance ≥50 m,
B displacements ≥5 m in both prior 10 s periods and absolute sine of the
angle from B's last displacement to A's position at t ≥.25. Record
whether range grew by ≥5 m from t−10 to t. No future of A used. Predict
B's signed next 10 s course change using the angle from its previous
displacement to its last, clipped to ±45°, multiplied by .5. Also use
straight ahead. Turn correction = 5° toward A only during separation.
Use atan2(cross,dot) and the same coordinate convention for both angles.
Missing B at t+10 or displacement <5 m is a later exclusion. Report
paired loss and omission by B track. Use the exact same cases with each
track reflected across the first axis, plus a planted +10° toward A on
separating examples to verify the change in score. A favourable result
without any signals would be a warning about geometry alone.

For possible new paired tracks preserve [the prospective protocol](FIELD.md).
All raw inputs stay outside Git, only safe aggregates and diagnostics leave.
Use Python 3.12, NumPy and SciPy. Run python3 -IB run.py D OUT then
python3 -IB audit.py D OUT from this folder. A separate calculation will
verify the key measurements and prediction errors. No PR is opened here.
