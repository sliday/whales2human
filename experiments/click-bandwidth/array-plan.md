# T-2107 · Can we separate an early pulse pair from a surface copy?

23 December 2026 · @AlexandrYZ with OpenAI Codex · [#2107](https://github.com/DenisSergeevitch/whales2human/pull/2107)

The [previous test](../../theories/failed/click-bandwidth-pair.md) failed.
The lag on A can disagree with Top even at full bandwidth. A surface
reflection could masquerade as the second pulse. Now test the same
prediction on intervals that also have independent spatial evidence.
Use all four synchronous hydrophones on one [S09](../../SOURCES.md#s09-whalesonic)
tetrahedron. Require two pulses from the same direction **and** evidence
of a later, separately resolved reflection of the first. Test 3–11 vs
3–7 kHz on A only after freezing the full-band decisions.

## Data and prior exposure

Use Rec-C, 19.4 m deep, Tetra-Top, A, B and C (serials 1205018,
1205017, 1205021 and 1205019). These are four observations per event.
All share one GPS-locked 100 kHz recorder, with no applied clock offset
or drift. Verify identical channel time bounds and 10 µs periods.
The [guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md)
specifies sub-microsecond UTC precision. This does not calibrate
relative channel phase. Use zero-phase filters throughout.

| File in [release manifest](../pace-coupling-archives.sha256) | Seconds from start, end excluded | UTC time | Use |
| --- | ---: | --- | --- |
| 2023-12-07--08-22-00--01-15-10.hdf5 | 3240–3840 | 09:16:00–09:26:00 | test |
| 2023-12-11--22-17-30--02-03-33.hdf5 | 5880–6480 | 23:55:30–00:05:30 | test |
| 2023-12-19--21-55-13--01-42-19.hdf5 | 1560–2160 | 22:21:13–22:31:13 | test |
| 2023-12-24--23-05-40--01-02-52.hdf5 | 2880–3480 | 23:53:40–00:03:40 | test |
| 2024-01-12--09-40-29--01-18-54.hdf5 | 1423–1444 | 10:04:12–10:04:33 | speaker control only |

Keep midnight crossings intact and group by start date. The four test
windows come from different deployments and dates from all previous
T-2107 panels. We used the logs for activity and coverage. None has
logged speaker emissions. The same files occur in [T-85](../pulse-path.md),
[T-1030](../pace_coupling.py) and [#2110](https://github.com/DenisSergeevitch/whales2human/pull/2110).
Our windows avoid their 180 s, 480 s and 240 s excerpts, respectively.
Longer surveys may overlap, and whales can recur. Treat the dates as
used in the project. I have seen the earlier results, HDF5 metadata
and control signal spectrum. The speaker analysis is for instrument
validation only. No test waveform selected or scored by outcome.

## Four-channel decision before looking at either reduced band

1. Check release entries and decoded hashes. Process consecutive 120 s
   pieces, independently. Reuse the [Top trigger and lag](plan.md#fixed-measurement)
   and [Top to A matching](pair-plan.md#before-looking-at-reduced-bands)
   unchanged. In brief, take the loudest 3–15 kHz peak per 250 ms block,
   require 12× median and local ±25 ms dominance, then an unambiguous
   Hann-windowed 2–8 ms autocorrelation peak. A must pass the original
   positive correlation, level, uniqueness and flat-top rules. Keep all
   such pairs as a separate replay, including missing or discordant A
   full-band lags. Count those before scoring. Repeat the 137 ms
   circular A shift as a control. Retain the original decoy veto.
2. At the main Top center require the same match on B and C.
   For each side take the best signed cosine of 71 samples at integer
   offsets ±36, ≥0.70 and >0.05 ahead of any rival ≥10 samples away.
   Match a second pulse independently. Use the stronger absolute Top
   value at ± the reference lag (earlier on ties), requiring at least
   25% of the main peak. Require the same cosine and uniqueness on all
   three sides there, with each offset within three samples of its own
   main offset. Reject earlier contamination on any sensor as in the
   [two-channel diagnostic](pair-plan.md#before-looking-at-reduced-bands)
   (≥50% of the local main peak from 8 to 0.5 ms before the earlier
   aligned pulse). No reduced-band or A lag agreement screen.
3. For **each** pulse let d be the four arrival offsets relative to Top,
   including zero. Require √2 times the norm of d minus its mean to be
   22–36 samples inclusive. This spans the [T-85](../pulse-path.md)
   effective and nominal edge transit times (0.38 and 0.50 m at 1,450
   m/s), with allowance for matching error. Require mean side offset
   u ≤ −3 samples for both. A rising plane wave hits the lower sensors
   earlier on average. This is a bearing relative to the array's
   vertical axis, with unknown yaw. Report this same-direction subset
   separately even if the reflection test below yields few cases.
4. Verify the first path under the upright, distant-source, flat-surface
   model of T-85. For a Top gap g samples from the **earlier** pulse,
   the predicted extra delay on each lower sensor is p = g H / 19.4
   with H = 0.38 √(2/3) metres. Search integer g from 200 to 2800
   with |p + 2u| ≤ 6 samples, using u from the earlier pulse. Require
   g at least 100 samples beyond the second pulse for a pair. Use each
   sensor's own 71-sample template at the earlier pulse. Score the
   inverted copy at g on Top and g + round(p) on each side, optimizing
   each side within ±2 samples. Use the smallest of the four signed
   cosines after inversion. Require the copy's norm on each channel
   ≥20% of its template norm. Choose the highest score, earliest tie.
   Require ≥0.60 and a margin ≥0.10 over the best corresponding
   common-delay model (p set to zero on the same g grid, same ±2).
   Count the effect of replacing 0.38 with 0.50 m. Also search for
   reflected **single** main pulses on four-sensor triggers, including
   those without a qualifying lag. No second-pulse or separation rule
   there. Require the same early, directional and reflection evidence.
   A single verified arrival supplies no interval by itself.
5. Report every screen and freeze the reference table. Inspect aligned
   full-band traces for every qualifying interval and at least the first
   single example on each date where present. No hand edits. Independently
   verify the selected echo and common-delay scores by direct products.
   Check a planted four-channel direct pair with an inverted surface
   copy, and a same-delay impostor. These checks cannot rule out tilt,
   bottom paths, missed weaker arrivals or coincident sources.

## Decision

Keep the [original tolerance and targets](pair-plan.md#one-decision-per-arrival).
The primary denominator is the four-channel pairs passing step 4.
Count one decision per arrival, a miss for no estimate, a hit within ten
samples of Top inclusive. Require ≥10 pairs on ≥3 dates, <10% shifted
matches relative to real matches on each eligible date, ≥90% recovery
at 3–11 kHz on ≥3 dates and a ≥10 percentage point equal-date gain.
Withhold the verdict for low coverage or excess shifted matches.
Otherwise a missed target fails. Give results separately for all
Top/A matches and through step 3. Never substitute either diagnostic
for the primary. Report paired wins and losses, date omissions,
first misses and direct-product recounts. No training or causal claim.
We cannot identify species, individual or recipient from this test.

## Implementation notes before the wildlife run · 23 December

For the early screen compare to the absolute peak in ±35 samples around
each channel's main match. Exclude if the earlier pulse has less than
800 samples before it or 2,900 samples through the end of its piece
(require index + 2,900 strictly before the end). For a single, use the
main peak itself as the first pulse and no second-pulse screen. Compute
the echo curves at 3–15 kHz. Give an underpowered copy a score of −1,
round predicted delays to the nearest integer with ties to even and
apply thresholds before printing six decimal places. Use the same
shifted A in the entire matching pipeline, holding Top, B and C fixed.
Compare shifted counts to real counts at each stage. Confirm every
primary pair and the first passing single per date visually by plotting
the four aligned traces including the later path. Keep all decisions.

### Separate calibration

This instrument check is exploratory. I inspected the transmitted
spectrum and several matched-filter peaks when choosing its settings.
Use the first entry of the January file's emissions group. It has
the shortest initial range to Rec-C in that file. Compare the archived
speaker voltage to each pressure channel in the same 21 UTC seconds.
Bandpass both at 3–22 kHz using the original fourth-order filter.
Take the stronger broadband segment, seconds [6, 10), in 16 consecutive
250 ms windows. At each delay 40–65 ms inclusive compute the cosine
between the source window and equally long receiver window. Pick local
maxima of absolute cosine ≥0.15, separated by ≥60 samples, using
SciPy `find_peaks`. Read the first two in time order. Check a control
with the receiver advanced by 137 ms. Recount all peak products directly.

Use the first 1 Hz positions in each window. For horizontal separation
r, receiver depth h and source depth z, divide hypot(r, h − z) and
hypot(r, h + z) by 1,450 m/s to predict the direct and surface times.
Require the first time within 4 ms (allowance for positioning, sound
speed and electronics), spread across sensors ≤36 samples, and second
minus first within 0.30 ms of the predicted difference on all four.
This shallow, known transmitter checks separate arrivals and timing.
It cannot validate the direction rule for a deep animal. No calibration
outcome or window enters the wildlife denominator.

## Locked full-band review and extension · 23 December

Before running the reduced bands, I froze [the four-date screens](array-screens.csv)
and [per-event digests](array-lock.sha256). Both arithmetic methods gave
the same rows. Eleven single arrivals passed. Of 788 Top/A references
only one passed the direction screen, and none passed the reflection
screen. At Top sample 597081816 on 11 December a burst near 23.92 ms
was visible after the 3.50 ms candidate interval. Its minimum cosine
was 0.577558, below 0.60. The first passing single on that date
(597254463) had a distinct later burst. On 24 December at 302774760
the oscillations continued through the proposed echo. The screen is
model-based. Visual review excluded nothing.

For a **separate reanalysis** add Tetra-B and Tetra-C to each of the
four [previous Top/A windows](pair-plan.md#four-date-groups). Their
1,707 matches and band outcomes are known. B and C have not yet been
examined for this test. Reuse every spatial rule and both edge lengths
unchanged to check how many of the original lags survive. Verify all
Top/A reference rows and scores against the previous run. Keep this
audit separate from the four fresh dates, even if it qualifies.
For both panels, also list the band estimates for every single with a
Top/A opportunity to see whether the nominal interval can coincide
with a reflection. That overlap check is descriptive, outside the
original decision rule.

### Earlier recordings before the score replay · 23 December

The [screen table](previous-array-screens.csv) and
[locked rows](previous-array-lock.sha256) agree across calculation
methods. One pair passed. I inspected the first passing single on each
of these four dates and that pair (11 January, Top sample 196188749).
Unlike the isolated bursts at 72004859 on 15 December, the January pair
shows sustained oscillations. Keep the score. As a post hoc check of
that ambiguity, report the 3–15 kHz reference lag at each of the four
main centers with the original estimator, without changing eligibility.
