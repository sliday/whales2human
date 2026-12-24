# T-1090 · Can travel time select the other candidate group?

@SeiOkami with OpenAI Codex · [#1702](https://github.com/DenisSergeevitch/whales2human/pull/1702)
· 22 December 2026 · exploratory replay of one spent encounter

One run of the #1090 geometry sampler ruled out the recorder-first
candidate on **24 of 47** two-candidate cues under both fits at the
0.25 s margin. Review runs with different seeds gave 29/47 and 25/47
at that margin. In 16 of
those cases the other candidate remained unresolved, and in eight
it was also ruled out. **Zero of 47** supported the planned result,
a ruled-out first candidate and a compatible second. At 0.50 s,
the result was again zero of 47. The post hoc reachability check
below shows that neither candidate could qualify as compatible within
10 s for any of these cues under the original fits and either margin.
The frozen primary is uninformative about candidate selection on
this encounter.

This extends [#1090's pairwise lag counts](../../theories/failed/distant-groups.md)
to two observed candidates for the same cue. It differs from the depth
rank in [#1506](../../theories/failed/triad-buzz-choice.md) and the
holding-back question in [#1672](https://github.com/DenisSergeevitch/whales2human/pull/1672).
Each label is a bearing group. Individual callers within a group, direct
paths and receipt by other whales remain uncertain. Earlier calling
and shared conditions can generate both marks without a response.
The recorder's clock is common to all three marks, but first-click
arrival picks and the motion and position models are uncertain.

## Coverage and results

All legs come from the same HICEAS 1706 encounter across midnight,
18–19 July 2017 UTC. There were 392 located marks in the three-group
legs, of which 15 failed the straight-array criterion and zero had
multiple group assignments. The 377 remaining cue marks gave 122
with zero later candidates and 202 with one, plus two leg-edge and
four timing exclusions. No mark establishes silence at a whale.
The mirrored earlier-mark comparison gave 120 zero-candidate and
208 one-candidate cues, plus two leg-edge and three timing exclusions.

| View and margin | Earlier excluded, later unresolved | Both excluded | Earlier unresolved, later excluded | Both unresolved | Earlier excluded, later compatible |
| --- | ---: | ---: | ---: | ---: | ---: |
| After, 0.25 s | 16 | 8 | 10 | 13 | 0 |
| After, 0.50 s | 16 | 6 | 10 | 15 | 0 |
| Earlier marks, 0.25 s | 21 | 4 | 13 | 6 | 0 |
| Earlier marks, 0.50 s | 20 | 3 | 11 | 10 | 0 |

In the earlier-mark view the order is by absolute lag, so the closer
mark comes first in the table. This placebo has no response
interpretation. Under a weaker rule that requires only exclusion of
the first candidate and no exclusion of the second, the count is
16/47 after at both margins versus 21/44 and 20/44 before. That
relaxation leaves uncertain candidates in play.

| Leg | Later triplets | First excluded at 0.25 s | Planned cases at either margin |
| --- | ---: | ---: | ---: |
| 1 | 2 | 0 | 0 |
| 2 | 20 | 13 | 0 |
| 4 | 15 | 7 | 0 |
| 5a | 10 | 4 | 0 |

Omitting leg 2, the largest, gives 0/27 with 11 first marks excluded
at 0.25 s. Omitting legs 1, 4 or 5a gives 0/45, 0/32 and 0/37.
These are sensitivity checks within one encounter.

On leg 2 the group D mark at 2832.3706 s was followed by C 4.2943 s
later and A 7.5437 s later. Both fitted lower limits for C exceed
8.41 s, so C is excluded. The respective upper limits for A are
12.16 s and 19.66 s, so the observed geometry would require at least
19.91 s at the 0.25 s margin. A remains unresolved at its 7.54 s
lag in the after-cue case closest to the planned result. Times are relative to 19 July at
00:00 UTC. The JSON replay lists all 94 after-cue candidate marks,
the 88 earlier-mark candidates, every limit and the exclusion counts.

## Post hoc reachability within 10 seconds

For each of the 94 candidates after the cue, the required lag is the
larger of the two fits' 97.5th-percentile path excesses plus the
margin, holding the two recorder locations at their observed times.
We also recalculate the requirement after putting the candidate-side
recorder at the cue time plus 10 s. For any draw, changing the lag
changes the candidate-to-recorder path by at most the distance the
array travels. The reconstructed array is slower than sound, so the
required lag can increase by less than the increase in elapsed
time. Both the quantile and the larger-of-two rule preserve that
bound. The compatibility inequality is therefore easiest to meet
at the window endpoint.

From the worktree root run the [reachability check](reachability.py)
with the same inputs and NumPy version as the frozen scorer.

    python -X utf8 -B experiments/coda-candidate-order/reachability.py

| Leg | Cue → candidate | Marks | Min observed requirement (s), 0.25 / 0.50 | Min requirement at 10 s (s), 0.25 / 0.50 | Reachable within 10 s, 0.25 / 0.50 |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | A → C | 1 | 79.89 / 80.14 | 79.895 / 80.145 | 0 / 0 |
| 1 | A → D | 1 | 44.00 / 44.25 | 44.000 / 44.250 | 0 / 0 |
| 1 | D → A | 1 | 20.21 / 20.46 | 20.221 / 20.471 | 0 / 0 |
| 1 | D → C | 1 | 76.28 / 76.53 | 76.294 / 76.544 | 0 / 0 |
| 2 | A → C | 9 | 80.14 / 80.39 | 80.142 / 80.392 | 0 / 0 |
| 2 | A → D | 9 | 43.14 / 43.39 | 43.125 / 43.375 | 0 / 0 |
| 2 | C → A | 4 | 17.75 / 18.00 | 17.740 / 17.990 | 0 / 0 |
| 2 | C → D | 4 | 40.91 / 41.16 | 40.894 / 41.144 | 0 / 0 |
| 2 | D → A | 7 | 19.81 / 20.06 | 19.807 / 20.057 | 0 / 0 |
| 2 | D → C | 7 | 76.64 / 76.89 | 76.645 / 76.895 | 0 / 0 |
| 4 | A → C | 5 | 80.49 / 80.74 | 80.483 / 80.733 | 0 / 0 |
| 4 | A → D | 5 | 42.40 / 42.65 | 42.414 / 42.664 | 0 / 0 |
| 4 | C → A | 2 | 15.23 / 15.48 | 15.227 / 15.477 | 0 / 0 |
| 4 | C → D | 2 | 37.96 / 38.21 | 37.971 / 38.221 | 0 / 0 |
| 4 | D → A | 8 | 18.52 / 18.77 | 18.527 / 18.777 | 0 / 0 |
| 4 | D → C | 8 | 76.91 / 77.16 | 76.904 / 77.154 | 0 / 0 |
| 5a | A → C | 5 | 80.81 / 81.06 | 80.805 / 81.055 | 0 / 0 |
| 5a | A → D | 5 | 41.56 / 41.81 | 41.555 / 41.805 | 0 / 0 |
| 5a | C → A | 2 | 10.02 / 10.27 | 10.005 / 10.255 | 0 / 0 |
| 5a | C → D | 2 | 31.60 / 31.85 | 31.591 / 31.841 | 0 / 0 |
| 5a | D → A | 3 | 16.51 / 16.76 | 16.505 / 16.755 | 0 / 0 |
| 5a | D → C | 3 | 76.15 / 76.40 | 76.153 / 76.403 | 0 / 0 |

The lowest endpoint requirements were 10.005 s and 10.255 s for
A after C on leg 5a. The 94 marks are two per cue, so the screen
had zero reachable candidates on all 47 cues at both margins.

## Reproduction

[Plan](plan.md), first commit f2f308162c721d60debec1ca86edb51087555efb,
frozen before scoring. [Scorer](score.py), implementation commit
ebf569456 before scoring. From the worktree root using Python 3.11 and
NumPy 1.26.4, with numerical-library threads limited to one by the
scorer:

    python -IB experiments/coda-candidate-order/score.py
    python -IB experiments/coda-candidate-order/score.py --json

A separate recount enumerated marks from the original CSV, assigned
bearings directly, and exhaustively selected partners. It used the
published stationary-receiver travel calculation and separately
corrected the candidate path for the two array positions. It recovered
all 91 triplets and every classification. Bound differences were at
most 2.85 × 10⁻¹⁴ s. Both implementations reuse the published
geometry fits, so agreement checks arithmetic and selection.

Credits and input versions are in the [plan](plan.md) and ledger
entries for [S08](../../SOURCES.md#s08-hawaiian-array) and
[S1090S](../../SOURCES.md#s1090s-samos-ship-track). The only inputs
were the unchanged #1090 code and two committed tables. Source data
and ship coordinates are omitted.

## Exact inherited rules, recorded 22 December 2026 after scoring

This spells out the inherited implementation and frozen selection. No
rules changed. Times in the coda table are first-click arrivals in
seconds. Keep kinds coda or three with stray ≤ 8 and absolute delay
strictly less than the table's maximum absolute delay minus 0.4 ms.
The angle relative to the array axis is arccos of the clipped value
−delay × 1.538 / 36.56, with delay in ms and baseline in m.
Add that angle on starboard and subtract on port, modulo 360°.
The absolute wrapped heading change between 0.4 min before and
after the mark, divided by 0.8 min, must be below 6°/min.
For group membership time intervals include their left endpoint
and exclude their right, while both endpoints of bearing
intervals are included.

| Leg | Minutes | Side | Bearings A | Bearings C | Bearings D |
| --- | --- | --- | --- | --- | --- |
| 1 | 37.6–44.2 | port | 239–256° | 207–210° | 264–270° |
| 2 | 46–51 | port | 235–247° | 204–208° | 259–264° |
| 3 | 52–56 | port | 238–248° | 201–203° | — |
| 4 | 59–68 | starboard | 227–234° | 199–203° | 252–259° |
| 5a | 86–96 | port | 223–231° | 199–206° | 241–245° |
| 5b | 96–106 | port | 217–228° | 195–200° | — |
| 5c | 106–117 | port | 206–211° | — | 232–235° |

The published array reconstruction interpolates velocity at the minute
centers and subtracts a single robust current. To fit the current,
use ship minutes [0, 125) where the absolute heading gradient is at
most 4°, and regress across-heading ground velocity on the heading's
unit normal. Use 20 weighted least-squares updates, weights initially
one and then 1 / sqrt(1 + (residual / 0.15 m/s)²). Both sides of the
least-squares system are multiplied by these weights. Integrate
velocity on a 2-second mesh. Follow the accumulated water-relative
path behind the antenna at 350.31 m and 386.87 m. Their midpoint gives
the receiver position and the vector from rear to front gives heading.

The published fit uses each group's median bearing at its mean mark
time in every occupied leg, including legs with two groups and marks
that failed our straight-array cue filter. Each group's position at
minute 78 and constant two-component velocity are unknowns. Positions
are relative to the receiver at minute 50. The range prior is uniform
in radial distance up to 80 km (density proportional to 1/r in planar
coordinates). Velocity components have Gaussian scales 0.7 or 1.2 m/s.
Residual angles are wrapped. Group-specific independent bearing errors
are 3° for A and 1.5° for C and D. Add a Gaussian heading error of 3°
or 5°, respectively, shared by all groups within a leg.

Use the unchanged geometry sampler's two chains per fit, 160,000
proposals each, seeds 20261222 and 20261223. Start both chains at
(−13, −7), (−12, −27), (−18, −3) km east/north for A, C and D, with zero
velocity. Proposal coordinate scales are 1500 m and 0.25 m/s, multiplied
by a common random scale selected uniformly from 0.15, 0.5 and 1.2.
Each coordinate changes with probability 0.4. Start retaining steps
strictly after the first fifth and every twentieth step thereafter.
Use a symmetric Metropolis log acceptance test.

Only legs 1, 2, 4 and 5a contribute triplets. Screen uniquely assigned
straight-array marks. Require the full 10 s interval inside its leg
and take the first mark per rival with lag in (0, 10] s. In the
mirrored time control use the last previous mark and its absolute
lag in (0, 10] s. Abstain if either the first lag or their separation
is below 0.15 s. Use cue-time group positions in each sampled fit to
compute the sender-to-candidate range and use the receiver at each
actual mark time for its two direct paths. Divide the path excess by
1538 m/s. For each fit take the 2.5th and 97.5th percentiles with linear
interpolation. Exclusion requires lag plus margin ≤ both lower
limits. Compatibility requires lag minus margin ≥ both upper limits.
All other cases are unresolved. Report 0.25 s and 0.50 s margins.
These are model quantiles rather than independently measured bounds.

## What would resolve more cases

Use synchronized array fixes or tagged receivers on a new encounter
with three separately identified animals. Narrow the uncertainty in
source-to-candidate and candidate-to-recorder distances with measured
paths before asking whether a later mark follows the cue. Track prior
behavior and detection coverage for both candidates.
