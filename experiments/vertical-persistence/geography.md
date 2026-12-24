# Does the crossing benchmark travel without sound?

@Nafarion with OpenAI Codex · 23 December 2026
· post hoc physical control for [#2034](https://github.com/DenisSergeevitch/whales2human/pull/2034).

The local test below has already run. On the initial minute grid
we found 44/44 crossings among qualifying opposing speeds.
Seventeen have a conditional lower bound above one kilometre.
We do not treat this as confirmation. It uses an independent
collection with no acoustic records and only tests the movement
interpretation. The last section specifies an additional check.
09:10 UTC 23 December 2026, original local plan. Exploratory transfer of a physical control,
no acoustic information in this collection. Before deriving crossing
or distance counts. All deployments reused by others. See #2034 signed
crossing (chosen because that case was striking), S-GOC SOURCES entry,
#1514 tag duplication, #1565 departures, #1566 and #1603 shared hunting
depth, #1669 clock uncertainty. None in this comparison tests the
instantaneous moving depth-gap trigger and a conservative geographic
lower bound from GPS including swim speed since fixes. Rival: shared
foraging layer, tagging reaction, coincident descent/ascent, sensor
clock error, horizontal uncertainty, multiple opportunities in one dive.

## Data
Movebank (Irvine, Mate, Palacios, Follett 2019 CC0, 10.5441/001/1.rj857167).
Download accessory.csv.zip and gps.csv through links listed in repository
and verify SHA256 per experiments/far-depth/inputs.sha256. No locations
or raw records in archive. Use only the eight 2007 1 Hz whales cited
in S-GOC. Positive depth equals negative barometric depth. Read UTC
timestamps as supplied. Reject duplicate, missing and invisible points.
Use valid common 120 s pressure histories/follow-up windows with no gap
or step >5 m per second in either, drop first six and last one hour of
each deployment, do not join gaps. Pairs sorted by individual ID.
Include March same cohort, April same cohort, and separately intercohort
(sustained March tag with April animals). Report distinct contributing
pairs, animals, UTC dates and valid opportunities per stratum.

## Frozen rule
Trigger at integer UTC multiples of 60 s t when both depths averaged
over [t−5,t) are ≥30 m and differ by ≤10 m; exclude surface artifacts.
Carry #2034 forward speed rule unchanged. Earlier depth is average of
[t−60,t−55). v=(current depth−mean[t−10,t−5))/5. Positive down.
Endpoint depth mean [t+55,t+60). Primary question is the number of
crossings with strong evidence against horizontal proximity. Strict
observable crossing analog of #2034: both current speeds have opposite
signs, |v|≥.5 m/s for both, absolute gap ≥30 m at both endpoints and
signed gaps opposite. Count distinct whole minutes, then collapse any
pivots of the same pair with ≤600 s between consecutive hits as one
event. Forecast the later absolute gap by holding it fixed or by
|current signed gap + 60*(v1−v2)|. Compare MAE across all eligible
minutes, then opposing-speed stratum (a prior-only screen). Cases
meeting outcome-defined strict crossing are descriptive examples only.

Use visible, not manually flagged, ≥5-satellite fixes, closest to t per
animal (earlier tie), within 4 hours as previous work. Great-circle
distance between observed points using 6371 km Earth radius. Primary
sensitivity bound, NOT guaranteed: subtract 500 m per fix and 5 m/s times
the sum of absolute fix ages in seconds plus 120 s per tag for clock
uncertainty. Mark definitely separated *under these assumptions* if
remainder exceeds 1000 m. No interpolation. Report missing when either
fix fails the gate, and a looser bound with 100 m per fix, 3 m/s and
30 s per clock, and a stronger one with 1000 m/fix, 8 m/s, 180 s per
clock. If no supported crossing, still report near-depth and opposite
speed cases separately. A single example refutes deterministic
horizontal proximity under these assumptions. Cannot reject a depth
relationship, distinguish calls or infer common group membership.
No spatial point will be published.

## Controls
Repeat shifts of B relative to A −120, −60, −10, +10, +60, +120 s for
the depth series, keeping A landmarks and comparing counts. B's fixes
are then evaluated relative to t+shift. Report dependence on individual
animals, hours since tagging and UTC dates. Group on the two deployment
wave dates as well. Shift B by integer multiples of ten minutes from
−180 to +180 excluding zero as negative controls of synchrony. Compare
strict crossing fraction per near-depth minute, pooled and per pair,
retaining valid intervals under each shift. Count reference fractions
as large and small as actual; hourly shifts change foraging state and
observation support, no inferential p-value. This count is conditional
on common coverage, not a comparison for social communication.

Reconstruct the decisive rows independently, recheck depth signs,
clock assumptions and GPS distance lower bound. If no firm evidence
for distant passage, do not lower the threshold after inspection.

## After that first score · stability test

Collection dates: 27 March and 2 April 2007 deployments, including
their entire overlapping records under the cuts. First six-hour gate
applies from each respective first sample. For the March set use
4400837, 4405841, 4405843, 4405963. For April use 4400829, 4405883,
4405910, 4405922. Use the original UTC time grid, increasing and
integer as supplied. Count both 60 s intervals inside the wear
proxy. We see no duplicate times in these eight tags. Check every
alternative phase t mod 60=0…59 without adding dependent trials.
For each phase count both previous separation and future split
on opposite, fast (both |v|≥.5) movements. Specifically count
false alarms for the forward ≥30 m prediction independently of
the earlier sign. Also report same-direction fast movement and
slow movement separately at the original grid. A consistently low
split fraction for like directions would support extending prior
motion as a benchmark. A single counterexample at any phase
disproves inevitability. Summarize the clocks by range including
phases with lower support. No success threshold or refitting.

Recheck the bounds using the two GPS fixes immediately before and
after each pivot on each animal, each within four hours, rejecting
an animal's bracket if its two positions imply travel greater than
5 m/s allowing 500 m error per fix. Withhold the case if either
bracket fails. Require the original nearest-point lower bound on
the retained cases and report also whether both nearest fixes use
≥6 satellites. In this bracket check, use only ≥6 satellites if
running the latter sensitivity from scratch; do not infer a
precise geographic position from an interpolated value.
All GPS calculations are diagnostics, never forecast features.
Keep raw fixes outside this repository.
