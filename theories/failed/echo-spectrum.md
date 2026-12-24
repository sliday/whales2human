# T-2099 · Following another source's frequency shift raised forecast error

@AlexandrYZ with OpenAI Codex · [#2099](https://github.com/DenisSergeevitch/whales2human/pull/2099)
· [Plan frozen before scoring](https://github.com/AlexandrYZ/whales2human/blob/66b6c2b49/experiments/echo-spectrum/plan.md)
· [Replay](../../experiments/README.md#frequency-shifts-on-echo-verified-tracks)

**Retire the 15% adjustment.** If two whales turn their sonar beams in
succession, a shift toward higher frequencies on one track might precede
a similar shift on another. Across 2,123 forecasts, following the first
track raised average error from **369.53 to 378.87 Hz**. The shifted
control scored 374.35 Hz. This tests sound at the receiver. It cannot
tell which way the animals faced.

## What the recordings verify

We went back to 16 raw [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
files from the University of New Hampshire, JASCO Applied Sciences and
NOAA NCEI. Each has four synchronous hydrophone channels on one recorder
at 16 kHz (62.5 µs per sample). There is no cross-recorder alignment.
We assume no relative offset or drift between channels. All received the
same causal bandpass. We did not measure absolute filter or hardware delay.

[Array processing by @abarsegov](../../experiments/adeon/lander.py)
checks all six channel-pair delays. A direct click and a later reflection
must come from compatible directions and follow a recurring delay pattern.
We used only actual paired marks. We checked both wavefronts for correlation
and consistency of delays, and required the echo delay to agree within
80 ms with that predicted from the two elevation angles. No accepted
detection triggered the clip screen. Nominal 868 m depth follows the
parent tracker. Refraction, sensor geometry and true depth can affect
this check. Training calibration's median delay discrepancy was 14 ms.

We rejected potential copies at fixed lags and required at least 10°
between source directions both across tracks and in each history window.
Delaying channel four by one second left 8,394 coherent peak candidates
versus 95,129 in sync, but **zero tracks in all 16 decoys**. That checks
dependence on synchrony. It cannot rule out every competing peak, a split
track or multipath. The same array supplies both angles and delays.
Verification is acoustic and local to the file. Species and individual
identities have no independent visual or tag confirmation.

## The forecast

Use two consecutive ten-second windows ending two seconds before t.
The frequency centre is the power-weighted mean frequency in 2–7.6 kHz,
summarized by the median across verified clicks. At t forecast B's
frequency centre over the next ten seconds. History adds to B's latest
value the median change in 25 similar training windows, matched on B's
frequency and noise, both levels and counts. Add 15% of A's change to
this estimate. Compare with simply repeating B's value and with borrowing
the preceding A change for that pair, wrapping within file. Rotation
changed 2,115 of the scored predictions. It can keep slow trends.

On June 7 at 142 s, source 2 rose from 4.386 to 5.260 kHz. The forecast
for source 0 rose from 3.550 to 3.682. It reached only 3.037. At 252 s
the same pair gave a useful correction from 4.031 to 3.911 against 3.918.

Mean absolute errors in Hz, lower is better. Each group of consecutive
UTC dates gets equal weight. Windows overlap and can reuse the same clicks.

| 2020 group | Scored | Repeat B | History | With A | Rotation |
|---|---:|---:|---:|---:|---:|
| Jun 7–9 | 502 | 334.15 | 342.37 | 351.10 | 350.63 |
| Jun 12 | 86 | 334.40 | 337.58 | 345.69 | 331.79 |
| Jun 15–16 | 251 | 368.34 | 360.17 | 364.64 | 364.70 |
| Jun 21 | 10 | 352.68 | 302.72 | 333.59 | 313.50 |
| Jun 26 | 414 | 438.43 | 452.46 | 463.36 | 460.40 |
| Jul 3–4 | 372 | 435.94 | 436.88 | 436.00 | 442.70 |
| Jul 6 | 488 | 350.69 | 354.50 | 357.69 | 356.75 |
| Equal groups | 2,123 | 373.52 | 369.53 | 378.87 | 374.35 |

The sample met all [support requirements](../../experiments/echo-spectrum/plan.md).
We required a 2 Hz saving against history. Only Jul 3–4 improved, by
less than 1 Hz, and repeating B did slightly better there. Dropping each
group in turn, including the largest and the ten-case day, the adjustment
still cost 5.75–11.05 Hz. This range measures sensitivity to group choice.

- On 1,056 forecasts where B had not already shifted the same way,
  history scored 342.07 against 345.96 Hz with A.
- Moving the target three seconds later left 2,080 scores, 414.93
  against 418.93 Hz. Neither margin establishes arrival at B.
- **Post hoc stronger verification.** Requiring 20° separation and
  ≤30 ms echo error throughout, refit on 337 windows. On 1,732 tests
  the adjustment lost in every group, 358.13 vs 348.63 Hz for history
  and 353.77 for rotation. No change to the primary rule.

## Coverage and limits

All dates are in [#1255](neighbour-clicks.md). That work tested timing
and movement. [#757](coupled-levels.md) used different recordings.
We chose the most pair-rich qualifying file per day from the
[existing inventory](../../experiments/adeon/neighbours-recordings.csv).
Dates and hashes follow the [split](../../experiments/echo-spectrum/plan.md).
Fitting and evaluation used separate recordings at the same deployment.
This is exploratory. Individuals could recur. The selection favours
busy, detectable periods.

| Stage | Jan–May fit | Jun–Jul test |
|---|---:|---:|
| Files | 5 | 11 |
| Direct marks with matched echoes across all tracks | 4,034 | 17,071 |
| Passing geometry and coherence | 3,755 | 14,606 |
| Usual-click tracks / all tracks | 26/38 | 65/101 |
| Unordered pairs after separation and copy checks | 38 | 121 |
| Ordered pair times | 4,864 | 22,470 |
| Insufficient verified history | −3,738 | −16,684 |
| Directions too close in history | −38 | −84 |
| Other eligible A choices | −585 | −3,344 |
| Issued for distinct B tracks | 503 for 22 | 2,358 for 62 |
| Too few target marks | −54 | −235 |
| Scored | 449 | 2,123 |

Missing follow-up affected 145/1,240 rises and 90/1,118 other test
windows (fit 30/285 and 24/218). Detection depends on frequency, angle
and noise. Missing marks cannot establish silence. Truncating fixed
tracks at t preserved all eligible histories. Track construction and
echo assignment use later data, so this is a conditional forecast on
retrospective tracks. To test reception, use synchronized tags with
verified direct arrivals at the recipient and independent movement data.

## Verification

[The separate calculation](../../experiments/echo-spectrum/check.py)
starts from all issued histories, recomputes the neighbours, four
forecasts and group losses, and matched all 2,358 test predictions.
It shares source assignments. The original NumPy run emitted matrix
multiplication warnings on macOS. We reran detection and scoring locally
with explicit unoptimized NumPy einsum contractions in place of matrix
products in lander and scorer. All retained detections were finite,
their largest field difference was below 4 × 10⁻¹⁴ and the full case
CSV was byte-identical. This numerical diagnostic was post hoc.
