# T-2107 · A separate receiver for the reference

23 December 2026 · @AlexandrYZ with OpenAI Codex · [#2107](https://github.com/DenisSergeevitch/whales2human/pull/2107)

The [first two panels](../../theories/current/click-bandwidth.md) had too
few qualifying dates. Both filters saw the same audio as the reference.
Here the measured lag at **Tetra-Top** sets the answer and we score
**Tetra-A** on the same buoy. The rival is that band agreement depends on
the receiver or an echo. A gain against the separate channel, especially
when both subpulses have consistent travel delays, would distinguish these.
The [T-85 reflection study](../pulse-path.md) used the first 180 s of
these four recordings. [#2110](https://github.com/DenisSergeevitch/whales2human/pull/2110)
tested attribution persistence, including wider-band cues. Neither supplied
these scores. I saw their results, the earlier T-2107 counts, public logs,
metadata and file layout before committing this plan. No development fit
or previous inspection of the new waveform scores.

## Four date groups

Use [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) GPS-locked buoy
Rec-C. [Archive guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md)
reports timing precision under 1 µs to UTC. Verify identical channel
start and end, 100 kHz sampling and distinct hydrophone serial numbers.
Both are on the same recorder with a 10 µs sample interval, common
clock, zero applied offset and no drift correction. The timing
specification does not bound analog phase response. The side length
is nominally 0.50 m (T-85 inferred a smaller effective scale).
At a conservative 1,400 m/s allow ±36 samples to cover the path.
The receiver-to-receiver delay is separate from a lag *within* a click.

Use the four files below in the [S09 release manifest](../pace-coupling-archives.sha256).
Each row is one ten-minute interval, half-open seconds from the file's UTC
start. Keep all microphones and any other views of the date together.

| UTC filename | Seconds | UTC interval |
| --- | ---: | --- |
| 2023-12-15--21-24-43--00-50-34.hdf5 | 720–1320 | 21:36:43–21:46:43 |
| 2023-12-29--17-12-53--01-55-12.hdf5 | 1920–2520 | 17:44:53–17:54:53 |
| 2024-01-01--17-01-42--00-25-39.hdf5 | 720–1320 | 17:13:42–17:23:42 |
| 2024-01-11--08-00-48--04-35-27.hdf5 | 1800–2400 | 08:30:48–08:40:48 |

Selection used the overview's reports of prominent or dense sperm whale
clicks and coverage after earlier short samples. These dates are independent
of the California and Svalbard panels. The same Norway deployments occur in
[T-1030](../pace_coupling.py), [T-85](../pulse-path.md) and #2110.
The windows avoid their listed primary excerpts. They also avoid the
600–720 s and 1800–1920 s Top samples on the two December dates in
[the timing replays](../spread_fetch.py). Treat the dates as reused within
the wider project, with possible overlap from long surveys and repeated
individuals. No listed speaker transmissions on these four dates in
the 180 keys of the archive's emissions file. Other cetaceans, machinery
and echoes can contribute. These are anonymous arrivals with no listener
or behavior assigned.

## Before looking at reduced bands

1. Verify the official source filenames and checksums against the published
   list, record hashes of the actual decoded slices, then use only those
   slices for scoring. Read pressure in Pa, split at 120 s from each
   selected start, filter pieces independently in float64. Require finite,
   nonconstant, distinct channel arrays. Stop on invalid data.
2. Use the [original method](plan.md#fixed-measurement) steps 1–3 on Top.
   Use full 250 ms blocks, ±25 ms local peak, amplitude ≥12 times block
   median, ±16 ms Hann windows, 2–8 ms reference autocorrelation peak ≥0.25,
   rejecting the specified ambiguous peaks. No DCPP-C phase mask here.
   Both channels use 3–15 kHz for matching. On each retained Top center
   take samples −35 through +35. Search integer offsets −36 through +36
   in A for maximum signed normalized dot product of equal-length snippets
   (no mean removal, zero norm scores zero, earliest maximum wins).
   Require ≥0.70 and reject an alternative at least 10 samples away within
   0.05 of the winner. Require the maximum absolute A signal within ±35
   samples of the matched center to be at least 12 times the median absolute
   A signal in the same 250 ms block as the Top center. Reject flat tops
   of three identical consecutive raw samples at maximum absolute value in
   either ±16 ms window. No ADC full-scale value is assumed.
3. Shift A by +137 ms (circular within each 120 s piece, so a sample
   at t reads A at t+137 ms) and repeat the same match screens on the
   same Top references. Report accepted decoys. They test spurious pairing,
   not common reflections. If decoys reach 10% of real pairs on any
   eligible date, withhold the verdict as ambiguous.
4. Log the unambiguous 3–15 kHz A lag at the matched center, including
   disagreements and missing estimates **before** applying either reduced
   filter. Keep all matched Top references in the primary denominator.
   As a separate diagnostic flag a plausible common early path. Pick the
   stronger absolute Top sample at center ± reference lag (earlier on
   ties). Require it to be ≥25% of the center amplitude, match its own
   ±35-sample waveform to A using step 2's correlation and uniqueness
   rule, and require the two travel delays to agree within 3 samples.
   In each full-band channel exclude from this diagnostic any absolute
   sample ≥50% of that channel's main ±35-sample peak between 8 ms
   and 0.5 ms inclusive before the earlier of the two aligned subpulses.
   A common echo can still pass. Save the reference and matching decisions
   before computing reduced-band scores. No hand selection or use of
   reduced-band success in pairing.

## One decision per arrival

Use the original 3–11 and 3–7 kHz filters and estimator on A, centered at
the matched sample. A missing estimate is a miss. Compare each estimate
with Top to within 0.10 ms inclusive (10 samples). This is retrospective.
Reuse the [original decision](plan.md#fixed-measurement) without pooling
the panels. Require at least ten pairs on each of at least three dates,
≥90% recovery at 3–11 kHz on at least three dates, and ≥10 percentage
points gain over 3–7 kHz averaged equally across eligible dates.
Insufficient coverage or the decoy veto is inconclusive. Otherwise
a missed target fails. Report both bands, per-date counts, first misses,
omission of each eligible day and the range of gains. One recording
site, so there is no separate site average. Report recovery for the
common-early-path subset and for references that agree at full bandwidth
as diagnostics only. Independently recalculate autocorrelations by direct
products, compare row by row and recount paired wins and losses. Check an
artificial delayed pair and off-path decoy before scoring real audio.

### Implementation details recorded before scoring · 23 December

Center the A-window at the best matched delay, including for flat-top
and noise checks. Apply the shift to the filtered and raw A arrays
after filtering the piece. In the early-path screen align the second
subpulse by its own best offset. Require positive signal even for
zero background. Record all real and shifted matches by date. Before
reduced-band scoring, also inspect the two full-band traces for the
first ten early-path candidates per date (all if fewer). This visual
check is descriptive only. Retain every matched event regardless of
the inspection. A side-by-side trace cannot prove an unobstructed path.

### Full-band observations before scoring · 23 December

[Screens](screens.csv) gave 1,707 matches and six shifted matches. Full-band
lags agreed within ten samples in 883 pairs. A had no unambiguous reference
in 562 and a different lag in 262. Keep all 1,707 [rows](references.csv).

I inspected the first ten `early` rows per date (40 pairs) at 3–15 kHz.
To repeat, align each channel at its matched center. Plot both traces
divided by their own peak magnitude from 1 ms before the earlier subpulse
through 1 ms after the later one. Mark ±0.15 ms around zero and the
signed Top repeat time. On 29 December at Top sample 195822251 the
two bursts are distinct on both receivers. On 15 December at 74638224
there is a third burst between them. On 1 January at 75518331 there are
oscillations throughout the interval. On 11 January at 182160399 two
bursts are visible but A has no unique accepted lag. None were removed.
