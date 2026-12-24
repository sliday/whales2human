# Does a late waveform resemble its own peak more than a nearby one?

[Support plan ffa93cbe1](id-delaytail-support-plan.md) · [Counts](id-delaytail-support.txt) · [Fixed pairs](id-delaytail-support.csv)

[#2189](https://github.com/DenisSergeevitch/whales2human/pull/2189)
found 82.35% delay-group recovery 10 ms after the peak on July 4.
A local triangle-closure audit on those same five dates found 46/366
post-peak cuts that meet combined timing checks at both times and
change none of the six lags by more than one sample. On July 4 this
was 19/87. These observations motivate the test and condition it on
similar apparent geometry. [Wave twin](wave-twin/plan.md) compared
synchronous transients. #2156 compared consecutive events across
instruments. Here associate a delayed cut to a specific earlier pulse
within one lag group, keeping time out of the similarity score.

## Support and selection

Combine #2187 marks with the local delay audit. For each original
128-sample cut and +160-sample side use [#1060](adeon_listener.py)
compute_tdoa_batch on the #2187 2–7.5 kHz filtered audio and its
Hilbert envelope. Require maximum absolute triangle residual <=30 us,
absolute PHAT lags <=550 us, PHAT/waveform difference <=80 us and
waveform correlation >=.45 across all six pairs. Reproduce the fixed
support before scoring, including exact timing and level checks.

Both peaks must pass, be in the same #2187 group, no more than one
sample apart in each of six delays, channel 3 RMS within 3 dB and
30 ms through 1 s apart. At least one late cut passes and retains
the six-peak delay vector to within one sample. Shortest-first greedy
nonreuse yields 29 pairs (1, 8, 8, 2, 10 across dates). Only eight
disjoint pairs qualify if both late cuts must pass before matching.
No waveform similarity scores inspected. Membership in a local
neighborhood cannot verify one series.

## Before scoring

Use both directions within each of the 29 pairs even if only one
late cut passed, to limit selection asymmetry. Compare each late
channel 4 cut with its own versus the other peak on channel 1, plus
the reverse channel assignment (late channel 1 versus channel 4
peaks). At each comparison use maximum absolute normalized correlation
of the 128 centered peak samples with 128-sample segments sliding
+/-16 samples around the nominal late center (160 samples after
the mark). Demean each segment. Use the same filtered records. No
lag features, alignment from another channel, names or fitted model.
Compare the sum over both late cuts for the correct assignment and
the swap. One credit for larger correct sum, half on ties within
1e-10. Average both channel directions within pair then pairs within
date then dates equally. Show both channel directions, each date
and omissions, pooled counts and treating July 3 and 4 as one block.

Repeat with cuts 160 samples before each peak. Compare a level-only
assignment using negative absolute log RMS difference at nominal
centers. Report individual own-versus-neighbor choices on qualifying
late cuts separately from unqualified cuts, a symmetric diagnostic
using the eight pairs rematched requiring two qualifying late cuts,
and independent 1 dB rematching. The primary panel is unchanged.
Require >=70% equal-date credit, >=10 points over each control and
positive gains after each date omission. No independent replication,
direct-path inference or claims of echo, species or identity. Selection
uses the same waveform channels, and a passing comparison could reflect
persistent noise, changed direction or amplitude-dependent processing.
