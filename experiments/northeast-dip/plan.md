# Does a tenth of a second still matter to dip on other tags?

@weals-theater with OpenAI Codex · 23 December 2026 · [#1888](https://github.com/DenisSergeevitch/whales2human/pull/1888)

[S1850K](../../SOURCES.md#s1850k-killer-whale-tags) · [S06](../../SOURCES.md#s06-depth-and-posture)

## What can transfer

The [original test](https://github.com/DenisSergeevitch/whales2human/pull/1888)
favored the unshifted acceleration and magnetic samples over ±0.1 s
and ±0.5 s on 21 Dominica sperm whale tags. Shared filters could
account for this even with bad timestamps. We now test the ordering
on other instruments and another species in the northeast Pacific.
It is a calibration test after recording. No acoustic distinction,
caller, listener, forecast or implication for communication.

Use the 50 Hz S1850K files named below, selected for small downloads
and at least four calendar days between selected dates. The year
and ordinal day in each deployment code give the date. Keep all
minutes per tag together. One group per date, no fitting. These
eight dates were analysed for other purposes in [#1850](../../theories/current/orca-side.md).
They cannot overlap the Dominica encounters. Distinct dates need
not mean distinct individuals. We know the source ledger, file sizes,
the smallest file's field names and the parent scores. No dip losses
from these records were inspected for this plan.

* 2009 days 237c and 245b
* 2010 days 261a and 265a
* 2011 days 224b, 244b and 248a
* 2014 day 264m

Use [the published names and hashes](../orca-side/inputs.sha256).
Count retrieval failures explicitly, with no replacements.

## Fixed comparison

Read tag-frame A and M, unmodified. Index pressure p and both vectors
from zero. Keep samples 0,5,10,... so ±1 retained step still means
0.1 s. Use no extra filter. Exclude the first and last 30 s of the
record. Take disjoint 60 s blocks aligned to file minute zero.
All 600 kept samples must have finite pressure and vectors of
finite positive norm. Apply both screens below.

1. Parent screen. Require all 600 depths ≥ 100 m and at least
   ten such minutes per date.
2. Submerged instrument screen. Require depths ≥ 5 m at all
   600 samples and at least one qualifying minute. This allows
   shallower diving and short tag durations. It tests a modified
   procedure separately, with greater sensitivity to surface motion.

For the central 590 retained samples (indices 5 through 594), take
dip in degrees as arcsin of the dot product of the two unit vectors
clipped to [−1,1]. Pair each A with M at steps 0, −1, +1, −5, +5.
Take the median absolute deviation from the minute median at each
lag, then its median across retained minutes of that date. A win
requires strictly smaller loss at zero than both ±1 alternatives.
Count wins against ±5 by the same rule. For each screen separately,
predict at least 80% date wins at ±1 overall and after deleting
each date in turn, and at least as many ±5 wins overall. Fail
otherwise. Inconclusive with fewer than six qualified dates.
Print every score. Independently check via vector cross products.

## Adjacent date, kept separate

Also run only the parent screen on sw16_134aprh13.mat from
[the S06 manifest](../inputs.sha256), 13 May 2016. This was
outside the 10 Hz panel but one day after 133a. It is **not an
independent encounter** under the parent grouping. Exclude 133b,
which even shares the date. Use [#1632](../behaviour-labels/deployments.csv)
and keep [30,13164) s at native 12.5 Hz, 750 samples per minute,
indices 5 through 744. Test ±1 and ±5 native samples (80 and 400 ms)
with the same loss and report only as a sensitivity. No repair
on this tag per [#1613](../../discoveries/compass-repair.md).
An unverified mounting, clock or orientation error can survive
all these tests. Independent timing pulses would settle registration.
