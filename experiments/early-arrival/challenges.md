# Attempts to break the initial result

23 December · follow-up fixed after the first tables and #914 replay, before the tests below.
This cannot promote a missed primary criterion. Other results consulted include
[#917](../../theories/failed/pre-entry-cues.md), [W03](../../discoveries/paired-starts.md),
[#1766](../click-bend/fingerprint-plan.md), [#864](../../theories/failed/audible-start.md),
[#1647](../../theories/current/missing-codas.md) and the new
[#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) on rapid codas and diving.

* The actual-versus-maximum residuals were 56.1 and 16.7. To give the challenger more
  power, independently move the relative time of **each cue start and third mark**
  by at most 2, 5, 10, 20, 50 and 100 ms at every candidate. This over-relaxes real
  clock drift and allows the same observation to move in opposite ways in different sets.
  Keep the original sets, labels and probabilities; do not claim these allowances cover
  unrecorded calls. A cue is certain if its entire start interval lies in the preceding
  second, possible if it intersects. Use closed error intervals, [t−1,t) start gating
  and strict third-click readiness. A candidate can be E if a cue is possible and no
  cue is certainly ready (relax to any possible not-certainly-ready cue even if another
  is certainly ready for a conservative bound). For a tight rowwise relaxation allow
  early if some cue can be present without readiness and no other cue is necessarily
  ready. Allow G if any cue could be ready. Allow outside if none is certain. Bound
  E probability by putting all possible E mass against only forced-outside mass.
  Subtract this upper bound from the number of forced E winners. Divide by an upper
  bound on C excess from possible winners and forced candidate mass, only when the
  excess stays positive even under the reverse extremes. Report a conservative floor,
  never interpret its division when negative as a lower bound on the fraction.
* Allow an arbitrary common odds factor in favor of E after suppressing G. Find the
  minimum factor needed to match the observed E count. Also delete whole risk sets
  at fixed forecasts in the most adverse order. Count deletions to cross zero
  and the 50% hurdle. No conversion into numbers of bad codas or independent trials.
* Exclude from the S19A **cue stream** every annotated A with five positive-timed
  clicks spanning less than .5 s, retaining all sets and fixed baseline predictions.
  Repeat for nonrapid target B and on occasions with B outside steep descent
  (positive-down speed over 15 s ending .3 s earlier, threshold .4 m/s).
  These subtype, future and state screens are retrospective. A rapid prefix is the W02
  proxy, not a claim to have identified 5R1. Also remove other rows that share a first
  click within 1 ms of any B mark or two marks within 1 ms of one B. On the older
  rhythm-phase analysis check #1927 overlap at the 115 decision origins and grid times.
* Independent stereo chronology. For all 37 J737 cases in #914, search for equal
  sequences of 4096 stereo frames using anchors every 2048 frames in B, exact raw
  16-bit PCM and **no start-time search window**. Accept a single offset explaining
  every sample of at least 8192 frames of overlap. Verify against nearest equivalent
  whole-waveform cross-correlation on the overlap. Pick the largest summed two-channel
  absolute peak within ±2 ms of each local timestamp in both passbands. Require
  separation of directions in all four previous screens on the whole coda and first
  click, a unique overlap with matching PCM, and B1 at least 20 ms before A3
  (then A2 separately) on both bands. Report any ties or multi-cue events. Review
  intervals with competing labelled marks within 10 ms of either endpoint separately.
  Direction is a cue against duplicate assignment only. Under W03's direct-path
  assumption, an arrival later at the same receiver cannot reach B and elicit
  the observed B click in time. Keep this conditional on the mark being a direct
  arrival, the physical path and correct assignment. Inferred crop links do not
  give a second independent observation.
* In May, explain why only 20 of 53 B starts pass the strict pulse check. Report
  clipping, independent peak prominence and missing evidence separately. Keep the
  primary threshold unchanged. Compare the absolute peak strength at each mark
  against shifts ±5,10,...,50 ms including clipped peaks, within each file and band.
  This checks alignment, not the source or direct path. No reassignment.

## Joint uncertainty after the separate bounds

The first separate worst-case numerator and denominator bounds dipped below one
half at ±10 ms on S19A. Record a sharper check *after* seeing them. Hold all
probabilities, origins, risk sets and winner indices fixed. Within each set and
for each alternative separately, allow every category admitted by the preceding
interval relaxation. Earlier, later and impossible marks may thus move differently
across repeated uses. For a fraction t, minimize early count minus its maximum
possible expected mass minus t times the total joining excess **under exactly the
same assignment**. Include assignments where only the winner changes category.
Test t=1/2, verify denominator positivity separately and bisect on t only when
appropriate. Find the first failed tolerance on an integer-ms grid from 0 to 100.
Compare to a separate finite enumeration with nonuniform probabilities including
degenerate categories. This certificate is for table-timing robustness only, not
a confidence interval. Preserve the initial bounds.

## Replication of the order check after seeing the stereo cases

The 12 strict pre-second cases are on one March 2015 recorder. The May primary
screen excludes 33 of 53 B firsts for clipping. On sw140a clip 15 there are
two marked cases (B lines 9 and 16). For 16 an earlier B1 than A2 is already
known on this tag. This exploratory measurement check cannot make either day new.
It asks whether [#749](../../theories/current/two-tag-labels.md)'s overlapping views
could independently support the **order**, not its proposed caller identities.

1. For the 53 May marked joins, require all of A1,A2,B1 (A3 instead of A2 for
   the other contrast) to pass the original 8× criterion in both bands, no foreign
   mark within 10 ms of these endpoints and B1 at least 20 ms before the chosen A
   mark in both bands. Report separately the count allowing clipped peaks. Count
   pulses and apparent roles only. For a negative control apply the same peak test
   with all picks shifted by each of ±5,10,...,50 ms without moving the recording.
   Exclude another indistinguishable cue, if present.
2. Read 140b clips 19 and 21 against [the dual-view hashes](../third-pulse-views.sha256)
   as additional sensors only. For each case in a15/b19 and a16/b21 search for
   an X′ on the other tag matching X=A,B separately. Require equal count and
   **all adjacent intervals** within 2 ms and a start difference within .1 s of
   the published approximate clock in either sign (absolute lags 1.190 and 18.280 s).
   Require a unique partner and mutual consistency of A and B offsets within 20 ms.
   Report timing and signal peaks, and any change in the role assignment. The
   correspondence depends on the same gaps and is not independent synchrony evidence.
3. A different check with no timing from A1,A2,A3 or B1 used to select links.
   Estimate a median common offset from all other unique full coda links, leaving
   the two source rows out. Require at least three. Give B1 no vote in identifying
   B′, give the first three A marks no vote in identifying A′, require at least two
   remaining marks on each and residual range at most 4 ms, median within 20 ms of
   that common offset. Require a unique match for each source. Check the held-out
   order at the matched marks with 20 ms clearance in both bands, and report if
   this is infeasible. Keep unavailable results separate from conflicting evidence.
4. Quantify the March evidence using actual sample positions and both channel delays
   at the **same first marks**. Check the stricter 12 cases with a second delay
   estimator: time-domain normalized correlation at 8× interpolation, parabolic
   peak, ±40 µs. Recount at the same 4 µs difference, stricter 8 µs and on the
   second microphone only for the timing. Record disagreements and retain the first
   estimate. Separate early timing from validation of individual identity.

## Secondary waveform-only test after the May sheet join failed

The tables did not yield a pair on both tags for either test. The nine other matches
place b19 1.19045 s later on its local clock. Both a15 pairs (11 then 9, 17 then 16)
have B1 well before A2 on tag a. Their first tag counts are 7 and 5, then 7 and 9.
This follow-up is written before scoring the second audio on these pairs.
The second worksheet will not be used to locate any test peak. Use 1.19045 s
as a fixed prior offset, not as proof of an audio alignment.

Independently for each row, use only A4 onward or B2 onward to fit one offset
to b19. In the 2–20 kHz zero-phase band, in each 1 ms frame take maximum absolute
sample. Rank its amplitude against all frames within 100 ms of the frame in question
(including the frame, ties count against it). Compute minus natural log upper rank
fraction. Search integer frame offsets ±20 around the rounded nominal frame for
maximum summed value over the training marks. Break ties toward zero, then earlier.
Validate A1, A2 and B1 at the two fitted offsets using maximum rank score within ±2
frames. Compare the minimum of their three scores to each entire procedure repeated
with a simultaneous shift of all marks by each of ±.05,±.10,...,±5 s. Count ties
against. To support the pair, require each real held score at least ln(20), offsets
within 20 ms of each other, real pair minimum strictly above at least 190 of the
200 shifted minima, and the resulting B1 at least 20 ms before A2. For positive
controls run the suffix and held-first-two procedure for the nine already matched
rows (at least two suffix marks needed). Repeat in 4–18 kHz without tuning. No
assignment of the actual caller. A failure does not prove the calls missing.

**Edge clarification.** The first run stopped before printing any result. A positive
control lacked room for every ±5 s shift. Require all 201 placements of each control,
including ±20 ms search and ±2 ms scoring plus 100 ms of background at both ends.
Report the dropped controls. Both real pairs must pass the same coverage test.
