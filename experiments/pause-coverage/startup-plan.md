# Startup check after seeing the scores

2026-12-23, 09:39 UTC. Retrospective. The original strict bracket uses
the first and last native pressure readings over 20 m on a tag.
[Sensor faults](https://github.com/DenisSergeevitch/whales2human/pull/1927)
include large excursions at startup. [A separate audit](https://github.com/DenisSergeevitch/whales2human/pull/2032)
identified a false opening boundary on 134a in another analysis.

We already know the 183 main cases and the original 163 stricter ones.
Before this addition, a local diagnostic replaced all listed faults plus
one rounded second on each side by interpolation. It retained 162 in the
stricter subset with 119 any and 58 joint returns. Log losses K, T, R, M
for any return were .60873, .61068, .56031, .44708. The paired check
still had 31 stricter windows, ten empty on the first tag, one with marks
on the other. These observations motivated the check below.

Without replacing any pressure values, disallow the first five seconds
on every tag as evidence of depth over 20 m when computing the stricter
bracket only. This covers the longest flagged interval starting at zero
(4.6 s) in the published table. Leave all other screens, sensory values,
clock estimates, models and targets intact. Recount losses on that
subset, report changed membership, and rerun the paired listing check.
Confirm the raw and modified passes have identical unrestricted cases.
No new significance test. This is an exclusion sensitivity, not proof
of attachment, a way to recover missing audio, or a new encounter.
