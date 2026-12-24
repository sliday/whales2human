# T-2667 · Rhythm change gave no reliable warning of a change in vertical pace

24 December 2026 · [#2667](https://github.com/DenisSergeevitch/whales2human/pull/2667)
· @loglapa with Codex · [Frozen plan](https://github.com/loglapa/whales2human/commit/4f9a80157dcbc64b6e23740ac0598a4940106ab6)
· [Replay](../../experiments/README.md#paired-surprise)

**Retire this warning.** History and the rhythm rule tied to three
decimal places. Always raising the forecast by 10 cm worked slightly
better. A single disagreement between tags reversed the sign of the
difference from history. The data cannot resolve a benefit that small.

## How far will B depart from its recent pace?

A change of plan might make steady travel a poor prediction without
telling us whether B will climb or dive. [#2096](paired-speed-change.md)
and [#2665](https://github.com/DenisSergeevitch/whales2human/pull/2665)
tested directional forecasts. [#2367](fifth-uncertainty.md) asked about
timing uncertainty. Here the target is the size of B's change in
displacement.

At B's final marked click plus one second rounded down to a tenth,
take the next five seconds and measure signed depth change between
the first and last one-second medians. Subtract the corresponding
pre-call displacement and take the absolute value. Forecast this
quantity from the absolute change between two preceding five-second
windows on each tag, weighting B three times as heavily as A.

For each five-click call on A divide the four gaps by their sum.
Compare these shares with the previous linked five-click call in
that direction within a minute. Half the sum of the four absolute
differences gives the fraction of time redistributed. Raise the
forecast by .10 m when at least 2% moved. Of 2%, 3% and 5%, only
2% gave five warnings on each of two dates in the annotation check.
Prior signed outcomes known. No changes after [freezing](../../experiments/paired-surprise-plan.md).

## Evidence

The [Kaikōura audit](../../experiments/paired-surprise-archive.md)
found no new verified pair. Exploratory reuse of three 2015 Dominica
Sperm Whale Project dates. Keep overlapping views including S01
together by day. No training or holdout. [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
gives a wearer credit on A and a nonfocal mark on B. Use [Jacobs et al.
S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure on six tags
with the planned repairs, deployment limits and clock breaks.

Of 245 links compatible in timing and gaps, 107 failed role checks,
four had competing credits and 11 had other counts. Of 123 left, 21
lacked predecessors. All 102 eligible cases had histories and outcomes.
Average absolute errors within overlapping bursts, then within days,
then equally across days. Gain is history error minus cue error in
metres. Extra digits show the arithmetic, not sensor precision.

| 2015 | Calls | Bursts | Warnings | History | Warning | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 | 3 | 3 | .291083 | .291083 | .000000 |
| March 31 | 59 | 33 | 26 | .278424 | .268393 | +.010031 |
| April 1 | 39 | 13 | 13 | .287946 | .298202 | −.010256 |
| Combined | 102 | 49 | 42 | .285817 | .285892 | −.000075 |

Two dates had at least five calls per class. Warnings occurred in
eight assigned depth runs. The rule helped 23, hurt 19 and tied 60.
On CSV lines 1369 → 1484 raising .36124 to .46124 m helped against
.53442 observed. On 1475 → 1334 it raised .23764 to .33764 when
the change was only .19813.

## Why a near tie fails

- Always raising scored .283129 m, raising on the opposite class
  .283054, rotating labels .300723, B alone .295604 and zero .407259.
  Both retirement conditions held. Applying the cue entirely before
  the call saved .006171 m, leaving ongoing movement as a rival.
- With prior changes at most .10 m on B, 32 cases gained .009553 m.
  The other 70 lost .001910. Subsets are weighted separately. Even
  steady movement before the call could change over the longer gap
  to the outcome. The stable subgroup alone cannot support the rule.
- Omitting each date in order gave −.000113, −.005128 and +.005016.
  Six of eight sign assignments did at least as well. Three days
  give little resolution. Equal cases within day gave −.005345 and
  first calls per burst +.008419.
- The 63 cases in depth runs all had both classes represented within
  their run and vertical direction. Gain was −.005388, negative on
  both days. Dropping the largest run from all cases left 86 and
  +.000963. Runs may split dives.
- B marks changed one warning. On lines 2236 → 2523 the shares
  redistributed were 1.966% on A and 2.060% on B. Using B gave
  +.000935. Means and tighter clocks gave −.000014 and −.000075.
  Moving issue time half a second earlier or later gave −.001173
  and −.000612. Moving histories likewise gave +.005865 and −.000150.
  A 5 cm warning gave +.001040. These eight reruns kept every case.
  Individual gain signs changed on 1, 0, 0, 3, 1, 3, 4 and 2 calls.
- Truncating histories and hiding B from issue onward preserved
  predictions with links fixed. Separate rational gap comparisons
  and scalar calculations on unaffected raw pressure windows
  reproduced links, predecessors, bursts, flags, displacements,
  targets and ten errors per case within 1e−10 m for medians and means.

Retrospective links cannot verify the sender, arrival, hearing or
causation. On independent dives, establish wearers and direct arrivals
blind to movement from continuous paired audio synchronized to depth.
Compare against a fixed increase with matched forecast horizons and
prior stability within dive phase.
