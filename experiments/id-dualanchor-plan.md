# Does envelope or absolute-peak localization preserve intervals across recorders?

Offline repeatability, using anonymous BLE AMAR384/705 tracks. S19A #768
and #1424 compare timing and pulse structure from tables without local
paired PCM. S04 #1185 and #1205 have two linked windows on one date.
These data cannot support a multi-day paired coda experiment. Instead
use the #1600 landers. #1612 and [lagtag](id-lagtag.md) studied timing
matches and assignment. #2206 moved a query cut in an identity model.
Here compare measured intervals for fixed candidate correspondences.
No coda, species, same animal or correct arrival time is established.

Use the same [20 file pairs](id-twoarrays.csv) and frozen full-file
automatic marks. First pair per day is a reused clock screen, always
separate. On the other 14, timing inventory alone gives 296 adjacent
intervals across 11 files and six dates before measuring either method.

- Keep -51 s correction and lagtag seeds including singleton links.
  In nine 20 s blocks per file use A [2,7) and B [0,10) only for
  unique track links and lags. In A [12.02,16), take unique one-to-one
  automatic matches on the linked B track within 10 ms of prediction.
  Both endpoints must be consecutive on both tracks. Never fit a late
  lag, clock slope or change these correspondences after localization.
  Report denominator of adjacent A intervals, also redo matching with
  +0.5 s predictions as a chance check. Full-file tracks already use
  later samples and several channels. The timing gate conditions the
  comparison and might favor detectors resembling the original marks.
- On channel 2 of each 16 kHz file, zero-phase Butterworth order 4
  2–7.2 kHz following #2206, 0.5 ms boxcar on Hilbert magnitude. Use
  largest envelope within 1 ms of automatic mark, then largest absolute
  filtered sample within 1 ms of that envelope anchor. Include endpoints,
  earliest tie. Secondary symmetric search for absolute peak around
  original mark. Report original marks too. Process 50 ms either side
  per mark. No level filtering or selecting channels by outcome.
- Primary loss is absolute difference between B and A intervals in
  microseconds. Mean over intervals per track link, then equal weights
  over links per block, blocks per file, files per day and days overall.
  Constant offsets cancel. Stress multiplying B intervals by 1 ±100 ppm
  (illustrative, not measured drift), and report absolute difference
  of normalized consecutive interval pairs (first / sum of two) where
  available, invariant to constant speed scaling. Check channel 3,
  a tighter 5 ms original gate, and each day omission separately.
- Require at least four transfer days with intervals, at least five
  times the shifted interval count overall, and the same strict winner
  on all day omissions, both drift tests, normalized pairs, symmetric
  search, tighter gate and channel check to favor either method. Report
  ties, changed positions and raw losses even on failure. Adjacent gaps
  share endpoints and repeated windows may share a source. No independent
  trial counts or generalization to identity or human annotation.
