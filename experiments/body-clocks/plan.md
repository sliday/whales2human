# T02 · Do voice clocks stay together when bodies differ?

2026-12-23 · @unomat20b with OpenAI Codex. Exploratory, all dates spent.
We saw 116/192 concurrent early/late errors vs 98.96 under rotation
outside March 2 in our earlier local analysis. Without close starts
the excess weakened. We reuse those dates and the same two clocks.
[Swim rhythm](../../theories/failed/swim-rhythm.md) found no recurring
preferred phase across bouts. [Paired pitch](../../theories/failed/paired-pitch-rhythm.md)
predicted pitch from sound. Here we reverse that forecast. If two tag
wearers move differently but their vocal clocks still deviate together,
a single shared swimming rate is a weaker explanation. Other shared
activity, role assignment and chance alignment remain possible.
See [#2068](https://github.com/DenisSergeevitch/whales2human/pull/2068)
on local tempo and [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940)
on disputed sources. No new encounter reserved or inference of hearing.

## Inputs

Use the 14 date groups of [S19A](../../SOURCES.md#s19a-retagged-deployment)
(17b37605, all 3,933 entries). Onset TsTo in seconds from tag start,
round to nearest microsecond, ties even. Group by tag and REC.
Split sw061b00 with the unique sw061b [S01](../../SOURCES.md#s01-dominica-dialogues)
(1856c8bf) REC characters 7–9 within 0.0001 s inclusive as in
[period change](../period-change/plan.md). S01 overlaps, never count it
again. A is local Whale 1, B is local Whale 2. Use the tracked
[Dominica tables](../galapagos-ocean/extensions/DOMINICA.md) for dates
and cross-view flags by S19A row number, header 1. Independent
wearer-credit screen requires Whale 1, Focal 1 and dual_credit exactly
0. A credit is a catalogue assignment. It cannot prove identity.

All [S06 v2](../../SOURCES.md#s06-depth-and-posture) sensors needed for
three-start A histories and paired views, names and hashes from
[manifest](../behaviour-labels/inputs.sha256). No A history possible
on 114a (one mark). Use [deployment bounds](../behaviour-labels/deployments.csv)
on inclusive, off exclusive. No spans across 091a 6432 s or beyond
078c 16316 s. [Clock gaps](../../theories/failed/next-click.md).
Use S19A times on 133a, not the longer S01 clock. Treat pitch, three
accelerometer axes A and magnetometer M as tag movement, not observed
fluke beats. No cross-tag clock required for single-tag periods.

## Body measurement, fixed before scoring

For an anchor t use the 20 s immediately **before** t. Sample zero
at local zero, end index ceil(t × fs) exclusive. Use native 10 or
12.5 Hz. Require finite p, A, M, pitch and full wear. Fit separately
to A, M and pitch (radians), each with an intercept, linear trend
and sine and cosine at a common frequency across its axes. Grid
0.125 to 0.350 Hz inclusive by .005. Maximize fraction of linear
residual sum of squares explained, summing over axes. Lowest frequency
on ties. Use the A period 1/f if A explains ≥30% and A detrended
vector RMS ≥0.02 in source units. Corroboration requires M explaining
≥20% and within 0.03 Hz of A. Same check separately for pitch, which
is derived and not independent. Retain all usable sensors including
weak oscillations for vertical motion. Speed down = (median of final
1 s of pressure − median of first 1 s of final 11 s) / 10. For these
medians take nearest whole number of samples to 1 s (ties even),
begin earlier slice round(11 fs) samples before end.

## 1. Can the body predict the next interval?

For each A start t with two prior consecutive A intervals both
1.25–10 s inclusive in the same block, use P = their mean. Require
all three A credits. Never skip a disputed intervening A to form
history. Predict at t, conditional on the catalogue role. Score the
very next A start only if credited and within 15 s with interval >0.
Report missing and removed outcomes. Primary requires corroborated
A + M. Show A only and pitch-corroborated. Keep March 2 separate
for every result. No training. Primary absolute error in s, mean
within each date then equally across dates. Compare P, movement
period H, (P+H)/2, (P+5)/2 and constant 5 seconds. Report a relative
gain for the mix against P. To check for real movement information
compare to blending with each H cyclically displaced within the same
tag and prior vertical class (ascending ≤−0.5 m/s, descending ≥0.5,
other). Order by t then line. Exact mean including identity and
singleton groups. Report scorable support, date deletions and
cos(2π actual interval/H) against the same rotations as a diagnostic
of returning at the same projected phase. The latter extrapolates
the previous rate. No future samples set the period. Require ≥30
returns on ≥5 main dates, ≥5% error reduction vs P, beats the fixed
blend and rotated mean, positive after deleting each date and the
same direction on March 2 to keep a lead.

## 2. Vocal synchrony during different movement

First reconstruct our local earlier analysis from the original
records. One REC and recorder, all role 1 and 2 times. For each
A start t issue at t+1 if no other A in [t,t+1]. Use last three
starts each through issue. Both consecutive intervals per role must
be 1.25–10 s and B's last start ≥t−5. Project each next time from
its own last start plus mean of its two intervals. Require P for
A ≥2 s and B prediction strictly after issue. Keep first per latest
B line in block before seeing outcomes. Take first actual A and
B after issue, both required by t+15. Drop exact ties to predictions.
Score same sign of the two timing errors. For every comparison
regroup within date, tag and REC after filtering. Require at least
two pairs per block. Expected count rotating B signs in each block
= (both early marginal count product + both late marginal count
product)/n, summed. Report observed/expected, pooled excess and
equally weighted date excess. A positive excess can reflect common
context and dependencies between overlapping forecasts. Each date
is a cluster at best. Repeat excluding actual pairs ≤250 ms apart.

Use only measured tag pairs below. Seconds added to the second
recorder's local coda and sensor times to map onto the first.
[Paired swing](../paired_swing.py) and [restart clocks](../restart-dose/plan.md).
For 091 use only post-skip times on a. No offsets fitted to the
outcome. Do not mix 078b into the 078a/c pair.

| Date | Tags | Add seconds | Use |
| --- | --- | ---: | --- |
| 2014-04-29 | 119a,b | 1870.161 | both |
| 2015-03-02 | 061b,c | 3833.84 | context only, no 061c coda table |
| 2015-03-19 | 078a,c | 2466.838 | both, before cutoff |
| 2015-03-31 | 090a,b | 1449.715 | both |
| 2015-04-01 | 091a,b | 2000.202 | both |
| 2016-05-12 | 133a,b | 109.238 | context only, no 133b credited A |

At t before the outcome use the same common instant on both recorders.
Prior motion differs if the two speeds differ by ≥0.5 m/s in absolute
value. Separately count opposite travel (one ≥+0.5, one ≤−0.5).
Also compare body periods differing by ≥20% (max/min ≥1.2) vs
closer for two A-quality traces. Show corroborated subset. For
each contrast count raw signs even when regrouping has no support.
Rebuild speed and cycle groups with ±0.5 s on second clock.
One-recorder two-role views are contextual. B need not be the other
wearer. A single exchange can appear on both recorders.
Check support also taking the first recorder only. No unseen days.

For the direct check, anchor on the first tag, then repeat reversed
as sensitivity only. Use each tag's role 1 sequence on its own
clock. Use the same joint forecast and comparison, requiring all
six anchor starts and both outcomes to pass the wearer-credit
screen. For the second tag choose the block of its latest role 1
at issue, require the three and the next in that same block.
Group by both REC keys. Rebuild under clock shifts. Also audit
whether each B start of a one-recorder pair maps uniquely to a
credited other wearer within 0.5 s with same click count (3–41)
and every active interval positive and within 2 ms, requiring the
B mark itself to have Focal 0. Report all four B marks and last
B mark alone. Absence of such a match leaves identity open.

To claim persistence require ≥20 direct discordant pairs, ≥3 dates
with positive excess, positive after each date deletion and both
clock shifts, also excluding close outcomes. Otherwise incomplete
support or failed prediction. Same-date aliases, consecutive dates
and repeated wearers are not biological replication. Earlier cases
143, 864, 3209 have been inspected. Show them if measured. S04 May
2018 has no paired S06 motion here. No translation or caller claims.
Check central forecasts separately and compare a truncated input
prefix before reporting. Python 3.11+, NumPy and SciPy.

## Secondary checks after the main results

Main failed on 95 scored intervals. Across 11 direct paired outcomes
none had a 0.5 m/s speed difference at t and the eight with two
clear accelerometer cycles all had ratios below 1.2. The two-role
context on March 2 had 56 speed disagreements with neither caller
identity nor a 061c coda list. These new questions were chosen after
seeing that shortage. No change of the primary outcomes.

1. Does a **change** in the measured cycle add information even if
   one call per cycle does not? For the original single-tag returns
   use equal, adjacent, non-overlapping 20 s windows ending just
   before t−20 and t. Require qualified cycles on both windows
   (A then A+M separately). Test P plus half of current H minus
   half of previous H against P and the same adjustment subtracted.
   Score MAE by date and count same signs of (H now minus H before)
   and (actual minus P) dropping exact ties. Report March separately.
   Also show hours or bouts are not independent by equal-weighting
   within tag/REC first, then date, on primary returns. Show pooled
   errors, omit the two dates May 12 and 13 as a group and report
   the number of cases with more than one rotation choice.
2. Do **individual starts**, without needing six earlier series, ever
   coincide when movement differs? Compare S19A credits on both tags
   directly on the four paired coda dates. Use each credited first-tag
   start t with two full movement windows at t and at least one mark
   of any role on the second tag within ±10 s. This bounds the search
   to nearby annotation. It is not proof of continuous coverage.
   Compare to all second-tag starts with wearer credit and an in-wear
   local onset in the allowed clock span. Count maximum one-to-one
   matches at absolute lag ≤250 ms, sorted time, earliest possible
   eligible pair first. Give reference counts for the same anchors
   shifting the second acoustic stream by ±1,2,...,9 s, without
   wrapping. Repeat timing matches with ±100 ms, and swap the
   reference tag as a separate check. For the unshifted matches
   require in a stronger audit that each series is also uniquely
   observed as nonwearer on the opposite recorder (same linkage
   tolerance as above). This tests agreement of annotations, without
   identifying the source independently. Also give exact line pairs.
   Report equal and different speed, opposite, equal and different
   strong cycle rates, one strong with the other weak, and dates.
3. Two similar vertical speeds can mask different changes of posture.
   Compare detrended pitch traces on the two tags over [t−20,t),
   200 samples at 10 Hz (all four dates). Require RMS ≥1 degree each
   after a linear fit. Use simultaneous Pearson correlation of the
   residuals, not best lag. Describe r≤0 and r>0 separately for
   direct forecasts and individual starts. Report the extremes and
   the same matched examples perturbing the sensor clock ±0.5 s.
   A nonpositive r is a different course of tilt, not necessarily
   opposite tail strokes. A sensor can shift on the body. Mark both
   tag positions at t from behaviour-labels/bouts.csv for retrospective
   context only. For the original context list which disagreeing
   forecasts were supported by all eight source credits. Compare
   2 March's absolute depth separations, split <10 and ≥10 m.
4. Illustrate 143, 864, 3209. Trace the movement values up to the
   forecast cutoff only and show why the role may be uncertain.
   Dates with one tag or with no peer annotation do not supply a
   negative paired result. Use no additional significance claims.

## Audit following the individual-start check

Four of 14 close starts passed both opposite-recorder checks. The
March 31 triplet (2072, 2074, 2076) has differing coda labels between
voices, negative tilt correlations on the first two and visible but
less exact matches on the opposite recorder. For all 14, show both
local onset separations on each recorder where both marks are
uniquely found. Keep the 2 ms limit. Describe sensitivity at 5 and
10 ms per gap, no claim of validated identity at those limits.
Also compare the original maximum matching with shifts using only
marks with a 2 ms reciprocal candidate, filtering both sides first.
This asks whether both marks also have support elsewhere in the
catalogue. The catalogue may share annotations across devices.

## Repeated coincidences · exploratory, 2026-12-23

After inspecting the March 31 triplet and the 14 matches, count runs
of at least three. Scan the same 152 eligible first-tag anchors. Form
all matches again at 0 and ±1 through 9 s. Require consecutive credited
in-wear starts on each tag with both successive gaps in 1.25–10 s
(inclusive), skipping no intervening eligible credits on either side.
Count maximal runs and distinct dates, show both acoustic labels and
2 ms support. Repeat with tags reversed. As a stronger timing control,
align each possible triple on its first start and ask whether the
other two onsets are within 250 ms of one another after alignment.
Pair first-tag triples with all second-tag triples on the same pair
whose initial starts are within 10 s before alignment. Separate
initially close (≤250 ms) from the others. This is descriptive and
does not control for the shared phase of an ongoing conversation.
Watch out for overlapping triples and delayed arrival. No selection
of label or motion class for inclusion.
