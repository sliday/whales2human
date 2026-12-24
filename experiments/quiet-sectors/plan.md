# Did the second direction really start after the first stopped?

23 December 2026 · @karasunokami with OpenAI Codex · exploratory acoustic audit

**Closest result, overlap and discriminator.** [T-2069](https://github.com/DenisSergeevitch/whales2human/blob/3d66ba7b632cdf8edec0ebebfaef5a85e1ab4c07/theories/failed/start-stop.md)
and [@lwroo's recount](https://github.com/DenisSergeevitch/whales2human/pull/2069#issuecomment-7989617432)
supply **all 72 recordings on 68 dates** in this [inventory](recordings.csv).
If a quiet gap is a missed train, the original sound should contain
more faint trains in B's eventual direction **before A's last strong
five seconds** than in comparably empty directions on the same array.
A genuine first appearance of that train after A stopped predicts none.

## What this tests

A and B are sectors on one four-hydrophone seafloor array. A's apparent
stop at p is followed by B's apparent start at q, 20 to 55 seconds later.
The rival is a threshold crossing as the two sources turn or the
background changes. [T-1523](../../theories/failed/dive-follow.md)
found faint extensions under a different tracker. A response to A's
last click cannot explain a train already reaching the receiver before
that click, **if the assignments and direct paths are right**. Going
via B cannot beat a direct path. A later bout could still be a response.

This is a test of a **necessary timing condition**, with prior B activity
as the outcome. It is retrospective. Even a perfect recount cannot use
this stop to forecast these starts in real time. The label requires
120 seconds of further observations, and the direction search uses the
whole recording. We do not observe movement or reception at a whale.
We will not equate a direction, a hunt, an animal and a dive.

## Population frozen before waveform analysis

We have seen the published 57 forward and 29 reverse pairs, the parent
methods, file identifiers, headers from the archive service and prior results.
No sound was scored for this audit. No training, new test split or claim
of replication. All sites, channels, parallel views and repeated
pairs on a UTC date stay together. Every date is spent. Identifiers have
full UTC stamps. Combine dates crossed by any recording, if any, even
across sites. Individual recurrence is unknown.

Use @abarsegov's [five files](https://github.com/abarsegov/whales2human/tree/3d66ba7b632cdf8edec0ebebfaef5a85e1ab4c07/experiments/start-stop)
at the revision above, [SHA-256](inputs.sha256). From all rows of
`hunts.csv` take every stop A × start B in the same row with different
direction IDs, both reported elevations <45°, circular bearing
separation ≥90° and |q−p| in 20, 25, …, 55 s. Times are **five times**
the reported step, zero at file start. Keep every pairing, including
shared endpoints. Use q>p for the question. Hide the sign from the train
search and use q<p only as positive controls. These have B's marked
start in the search window by construction. They cannot measure
sensitivity to a weak source. Retain the original denominators.

Get the entire corresponding NOAA objects from the folders of
`inputs.csv`, verifying membership in `inputs-recordings.txt.gz`,
archive checksums, any earlier file hashes available and the new
per-object SHA-256 manifest before scoring. Sources are University of
New Hampshire and JASCO Applied Sciences, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [AEON](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI.
The inventory notes **exact recording names** in the file lists of
[T-1523](../dive-starts/recordings.csv), [T-1524](../adeon-codas-files.csv)
and [T-2038](https://github.com/abarsegov/whales2human/blob/aed1dc507a9bf656c0f03425b56cc0e24f6ffbe7/experiments/slow-listeners/sha256.csv)
(the same list used by [T-2105](https://github.com/DenisSergeevitch/whales2human/pull/2105)).
These are examples. A blank still shares the parent recording.
Our earlier T-2105 asked about continuation after slow clicks.

## Receiver and checks

* Decode in recorded channel order as float32. Use the four simultaneous
  16 kHz channels or, where stored separately, channels 1–4 at 8 kHz,
  equal lengths, upsampled together by SciPy `resample_poly(x,2,1)`
  along time. No offsets or cross-instrument joins. Use nominal rates
  and synchronous channels. A common clock offset cancels. No external
  calibration of drift, direct paths or channel offsets is available.
* Replay the [base detector](../adeon/lander.py) unchanged at SHA-256
  `05c8b96bbc307f11a2cdb5f7b092a93283eb67accde51f1aeabd9d45162df556`.
  Use `detect` defaults (fourth-order 2–7.6 kHz bandpass, energy ratio
  >15, h=48) or `LOW_KHZ` for original 8 kHz (1.4–3.7 kHz, >8, h=64).
  The reference is median summed eight-sample mean-square energy
  sampled every eight samples in each file second. Keep the stronger
  peak within 8 ms. Times are energy peaks without filter delay
  correction. Estimate six cross-channel delays with maximum integer
  lag nine samples and refinement as in that function.
* As in the parent, apply `usable` (RMS misclosure <0.5 sample, raw
  vector length strictly between 0.4 and 1.6, minimum correlation >0.35).
  Cast to float32, use `directions` with the recorder's T and up from
  the two JSON files, length within 0.12 of one, minimum correlation
  >0.4 and SNR >11.8 dB, then `azel`. Use relative angles only.
* Recheck the selected sectors directly, with the published centers.
  Use |wrapped azimuth difference| <6° at any elevation. For B
  require zero such strong arrivals on [q−120,q), ≥2 on [q,q+5)
  and ≥2 in at least 10 of the 24 successive 5 s bins on [q,q+120).
  For A reverse those conditions about p (last active bin [p−5,p)).
  See [parent event construction](https://github.com/abarsegov/whales2human/blob/3d66ba7b632cdf8edec0ebebfaef5a85e1ab4c07/experiments/start-stop/hunts.py).
  Use the listed centers and heights, without searching for replacements.
  Report mismatches. Abstain on any missing coverage, failed replay,
  or sample with |amplitude| ≥0.999 over either 240 s window.
  Missing inputs or changed bytes stop the run until resolved.

## Faint train rule

Reprocess the same audio with only energy ratio changed to >4 and
`directions` SNR to >6 dB, retaining all other coherence and geometry
checks. This admits roughly 6 dB less power than the strong list.
Use a single search on **[p−65,p−5)**, before A's final active bin.
Even at the longest forward lag this lies wholly in B's nominally
empty two minutes. It leaves at least one complete active bin
unsearched. A timing stress check ends five seconds earlier and
retains the same lower limit.

1. Keep arrivals within <6° in azimuth of B's center and ≤8° in
   elevation of the published B height. Sort by time and greedily keep
   the earliest, then each at least 0.25 s from the last kept.
2. Require four consecutive kept arrivals with all three intervals
   strictly between 0.25 and 1.6 s as in the parent's train screen,
   offset azimuth span ≤4° and elevation span ≤6°. Four require
   three plausible gaps without demanding a full loud minute.
3. Guard against an echo of a different, louder train. For each of the
   four arrivals list every higher-SNR arrival on the relaxed list
   ≥12° away in azimuth that preceded it by 8 ms to 1.25 s inclusive.
   Veto the quartet if a 10 ms wide closed delay interval covers
   matches for at least three of the four. Report vetoes and the
   result with no veto. Slowly varying reflections, unobserved
   primaries and a third whale remain possible.
4. Take the earliest surviving quartet or record a miss. For a common
   background control, rotate B by 15°, 30°, …, 345° keeping its height
   and times. Use all centers ≥90° from A that pass the same strong
   emptiness test on [q−120,q). Apply the identical train rule.
   Average these binary results per pair. Require at least three
   controls for the matched estimate. Keep unpaired results visible.
   These controls test generic accidental matches. They do not match
   the later presence of a strong source at B.

## Decision and attempts to break it

The prediction is a **material** excess of prior trains. The primary
score is the pair mean of hit minus mean control on supported forward
pairs. The scale is 14/57, enough cases to challenge half the original
28-pair difference if each flag invalidated one apparent wait. Report
the raw count against 14 and 28 too. Never transfer flags into the
reverse group or present a corrected response rate.

Require ≥45/57 matched forwards and ≥20/29 reverse pairs with a train
after replay and clipping checks. Otherwise unresolved. Resample whole
UTC date groups of matched forwards, in sorted order with replacement,
same number of groups, 10,000 draws using NumPy default_rng(2069),
and recompute the pair mean. Use linear 2.5 and 97.5 percentiles.
Support the prediction if the estimate reaches 14/57, the lower limit
is positive and omitting any one date leaves it positive. Retire this
size of detected excess if the upper limit falls below 14/57.
Otherwise inconclusive. Show each date, each recording, leave-one-date
and deployment ranges, and the mean giving each date equal weight.
Treat intervals as descriptive on this selected sample.

Additional checks cannot promote a failed prediction. Repeat the search
with the earlier end and without the echo veto, separately. Look for
a train **just outside** the sector (6° ≤ absolute offset <12°,
same other rules) to diagnose bearing drift or a neighbor. Apply this
also to the same rotated controls. Report how often the median noise
level over the interval between p and q exceeds the mean of the two
equal-duration flanking medians by >2 dB (per-second detector noise
in dB, [T-1523 motivation](../dive-starts/plan.md)). Tabulate by order.
Neither this check nor angular proximity establishes an identity.

Before reporting, independently enumerate pairs from the original CSV
and verify decisions from the localized arrivals with separate code.
For any forward hits inspect the six delays again on the waveforms and
report disagreement. No manual rescoring. Record individual misses,
including unreplayed cases. From the repository root the planned replay is
`python3 -IB experiments/quiet-sectors/run.py D`, followed by
`python3 -IB experiments/quiet-sectors/check.py D` with a fresh external
directory D containing the five pinned files and audio under `audio/`.
No new thresholds after looking at outcomes without a dated exploratory
note and preservation of the original score.
