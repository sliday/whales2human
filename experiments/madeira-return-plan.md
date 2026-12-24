# Can we tell which train produced the next click?

T02 · @Shalimov04 with OpenAI Codex · 24 December 2026

[#470](../theories/current/monterey-overlap.md) mixed different
months to test missing peaks. [#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149)
found similar delay profiles for the same impulse at two receivers.
[#2410](https://github.com/DenisSergeevitch/whales2human/pull/2410)
tested following a speed-up by direction. No shared recordings with
any of these. On two Madeira dates test whether a pulse profile
can keep **the next** impulse with its own history even when another
source would fit the clock. A gain for following the other train
that exists only with guessed labels could be a measurement error.

## Before opening the samples

Used catalogue, file sizes, checksums and audio headers only.
[Redaelli et al.](https://doi.org/10.5281/zenodo.17952229),
[article](https://doi.org/10.1038/s41597-026-07675-5), CC BY 4.0.
Lead from [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011212523).
Metadata.xlsx rows 34–36 list regular clicks on both dates, codas
in the first and third files. The other sperm whale file follows a
biopsy, exclude it. Test both November files separately against
February. All mono 288 kHz PCM16. Original WAV SHA-256 in Dataset/Pm:

```text
0c90d124b1974c6384e38c1adeb4c26116dadf6360e711bcc7910956facb6745  20231102_1_Pm.wav
e50f694d25f6203e7fb0d7bf57da6d30605d2aa068610ef9039c0a113207bb4a  20231102_2_Pm.wav
95e0d451e2db294076ec47c931fcec6fbc7d52dbc834da5ef0478bec10ffe1a4  20240226_1_Pm.wav
```

Two dates, one instrument type and no individual tracks. The
smallest one-sided sign tail on two independent dates is .25.
No fitted weights, claim about hearing or confirmatory alpha.
Use the files only as a test of assignment and forecast bias.
A file can contain many animals, echoes and other transient sounds.

## Freeze a history independently on each original

1. Take complete disjoint ten-second blocks from file start. Divide
   signed samples by 32768. Causal order-four Butterworth 4–20 kHz
   bandpass (SciPy SOS, zero initial state per block). Within each
   10 ms bin from 0.50 s onward find the largest absolute output,
   earliest tie. Require strictly more than eight times the median
   RMS of the preceding 50 bins, and positive noise. Take the first
   such peak and then the next at least 100 ms after the last kept
   one. Never replace a peak. Detector delay is uncorrected.
2. Take the first four consecutive kept peaks with each gap in
   [0.25,1.5] s and longest at most 1.25 times shortest. Require
   fourth at or before 8 s. Stop at the first such history even if
   no return follows. Release 20 ms after peak four. Pace is the
   median of its three intervals. Mark clipping if any absolute
   raw sample in a profile window reaches .99.
3. For each peak, take 12 ms of filtered signal starting 1 ms
   before it. RMS over successive 12-sample groups (1/24 ms).
   Subtract the median, autocorrelate without padding at positive
   lags 44–168 inclusive (1.83–7 ms). Divide this vector by its
   Euclidean norm. For the history average the four unit vectors
   then normalize again. Earliest highest bin is the pulse lag.
   A zero norm or clipped window makes that history unavailable.
   Report blocks, histories and exclusions. Recheck selection with
   the samples after release removed.
4. The first kept peak after peak four is the target if 0.10–1.80 s
   later. No replacement for missing, clipped or zero-norm
   targets. Score only complete pairs. Missing marks cannot show
   silence. Never use the target to pick a history.

## A test where the actual recording is known

Take every pair of accepted histories across the two dates.
Place their fourth peaks at zero on a virtual clock. Retain the
separate signals. No amplitude mixing or simulated masking.
Report attempts and absent returns. Given two returns, assign one
to each history to maximize the sum of dot products between
history and return profiles. Compare minimizing total absolute
error from the two paces, and minimizing total absolute lag change
using just the highest bins. Score ties within 1e−12 in seconds,
bins or cosine units as half correct. Pair members have different
known file origins. A correct choice need not identify a whale.

Primary requirement for keeping profile assignment as a candidate
is at least 80% correct, beating both alternatives on **each**
November file paired with February. Require ten distinct scored
histories in each of the three files, otherwise inconclusive.
With enough coverage retire the rule if it misses any criterion.
Check sensitivity to omitting each ten-second history in turn
and give a concrete error. Report separately pairs with history
lags ≥0.25 ms apart (six bins). No inferential test across pairs.

For each pairing predict each next gap by own pace, or .75 own
plus .25 other. Compare absolute errors in ms against the true
file keys and against profile-assigned keys. Average over both
directions and then pairs within each file comparison. Average
the two assignments' losses for ties. Report the difference
between gains for assigned and true returns. An apparent win
only with assigned keys is a false lead. Neither date can be
responding to the other. Independently reconstruct counts and
losses. If assignment fails, do not use it to score interactions
within these recordings.

## Interleaving after the empty comparison · 24 December 2026

At 4701e4ad5 all 159 complete blocks had at least four retained
peaks by 8 s, but only four had any consecutive four passing even
the 0.25–1.5 s range and three had regular histories. All three
came from file two. No cross-date pair. An independent filter
calculation found 87–98% of gaps shorter than 0.25 s.

Try one different model of the scene, frozen here before rescoring.
Previously any intervening impulse ended the run. A louder train
could continue through softer clutter or another train. Permit
weaker intervening detections in both history and follow-up.
Keep the detector, thresholds, time limits, timing regularity,
profile, comparisons and stopping criteria above. This is now an
exploratory **return at the history's level**, no inference of
biological continuity or use as a rescue of the original test.

In increasing fourth-peak order consider every interval of the
kept list from a possible first through that fourth peak. Retain
the four largest absolute filtered amplitudes inside the interval
(earlier wins an exact tie). Require that they include both
endpoints and that every omitted peak between is strictly weaker
than all four. Check the same gaps. At the first eligible ending,
choose the earliest eligible start. Take the first subsequent kept
peak at least as strong as the weakest of those four, under the
original timing and quality rules. No backfilling. Recheck by
deleting all samples after release. Both file contrasts must
pass independently of each other to keep the assignment rule as
a lead. They share February. No more selection variants.
