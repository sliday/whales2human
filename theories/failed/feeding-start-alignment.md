# T-2029 · Do feeding-bout starts align across paired tags?

**The frozen onset-specific pattern failed on these reused Norwegian tables.**
For all three bout rules, B's new bout start was no more common near A's bout
start than near a later positive minute inside that same A bout. The equal-pair
contrast across the four 2019 groups ranged from **−8.60 to −13.96 percentage
points** on the published clocks and stayed negative under both ±30 s shifts.

@SeiOkami with Codex · 23 December 2026 · exploratory reuse ·
[PR #2029](https://github.com/DenisSergeevitch/whales2human/pull/2029) ·
[Frozen plan](../../experiments/paired-feeding-start-alignment/plan.md) ·
[Scorer and independent checker](../../experiments/paired-feeding-start-alignment/README.md)

## The comparison

Use S148M and S160W published one-minute flags on 199a/b (2005), 182a/b and
186a/b (2017), and 241a/b, 244a/245a, 255b/c and 259a/b (2019). These
recording groups and fields have been used in earlier tests; this is not a
replication. S148M 2005 times receive the documented +2 h correction to UTC.
For each gap rule, one A event is the first positive row in a bout; its control
is the earliest later positive row in that same bout at least 120 s on. A
positive B bout start within 120 s of the anchor time gives outcome 1. The
scored unit pairs A's onset and within-bout control only when both have full
two-tag coverage and finite depths. Within a pair, average the two directions
equally, then give each deployment one vote. Minutes and directions are not
independent animals.

The S148M table is credited to Saana Isojunno and the 2005/3S observation and
annotation teams ([source entry](../../SOURCES.md#s148m-norwegian-minute-records));
S160W is credited to Wensveen et al. and the 3S-2019-OPS teams
([source entry](../../SOURCES.md#s160w-norway-2019-paired-tags)).

| Empty minute rows allowed inside a bout | 2019 complete anchor pairs across both directions | Equal-pair onset rate | Equal-pair within-bout rate | Onset minus control |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 99 | 14.93% | 23.53% | −8.60 pp |
| 3 | 74 | 4.61% | 17.38% | −12.78 pp |
| 5 | 70 | 3.47% | 17.43% | −13.96 pp |

At the published clocks, the 2019 candidate A bouts also show attrition:

| Empty minute rows allowed | Complete onset/control pairs | No later positive control inside the same bout | Incomplete pair coverage or anchor depth |
| ---: | ---: | ---: | ---: |
| 1 | 99 | 158 | 85 |
| 3 | 74 | 48 | 64 |
| 5 | 70 | 30 | 58 |

These counts pool both ordered directions across the four groups; they are
not independent trials.

At the published clocks, pair-level onset-minus-control contrasts (percentage
points) for gap rules 1, 3 and 5 were: 241 **+1.9, +2.6, 0.0**; 244/245
**−26.3, −16.3, −18.3**; 255 **0.0, 0.0, 0.0**; and 259 **−10.0, −37.5,
−37.5**. All four groups had complete paired anchors under every rule.

The earlier groups are also shown, but they are not a transfer sample:

| Group | Gap 1 · cases / Δ | Gap 3 · cases / Δ | Gap 5 · cases / Δ |
| --- | ---: | ---: | ---: |
| 199a/b · 2005 | 21 / 0.0 pp | 27 / 0.0 pp | 26 / +3.8 pp |
| 182a/b · 2017 | 9 / −8.3 pp | 16 / −16.7 pp | 15 / −12.5 pp |
| 186a/b · 2017 | 11 / +5.4 pp | 10 / +8.3 pp | 9 / +10.0 pp |

| Gap rule | B shifted −30 s | Published clocks | B shifted +30 s |
| ---: | ---: | ---: | ---: |
| 1 empty minute | −10.45 pp | −8.60 pp | −5.68 pp |
| 3 empty minutes | −10.97 pp | −12.78 pp | −2.88 pp |
| 5 empty minutes | −11.53 pp | −13.96 pp | −3.47 pp |

The sign is stable across the registered gap and clock grid: there is no
onset-specific excess in the 2019 pairs. The three earlier groups are
exploratory. The corrected scorer and checker print each group's results for
every clock setting; these earlier pairs are not transfer evidence.

## Limits and nearest work

The within-bout control addresses local nonstationarity but cannot remove
shared dive phase, prey availability, movement or persistence by either
whale. The range audit in [T-401](norway-pair-separation.md) has
positive sustained-proximity evidence for only 241a/b, not all groups. The
flag is one or more marked buzzes in a minute, not a localized vocalizer or
an exact onset. The ±30 s shifts cover a documented range of minute-grid
offsets, not an acoustic arrival bound. Nothing here establishes
that B heard A or responded to A. This differs from [T-1273](buzz-after-gap.md),
which forecast B's next-minute start from A's recent timing after two quiet
B minutes; it is a retrospective start-alignment comparison with a
within-A-bout control. It also differs from [T-1263](buzz-stroke-coincidence.md)
and [T-1248](same-buzz.md), which forecast B's buzz/stroke outcome and peak
timing. No cycle-phase test is used.

The next decisive test needs nearby paired tags with independently verified
source and arrival timing, finer event-resolved feeding starts, and continuous
movement through the same bouts. Reused one-minute tables cannot resolve
reception or distinguish communication from shared hunting conditions.

## Dated clock-sensitivity correction · 2026-12-23

Following [review comment #7987640013](https://github.com/DenisSergeevitch/whales2human/pull/2029#issuecomment-7987640013), the ±30-second sensitivity now shifts the second tag of each ordered pair separately. The published-clock estimates are unchanged. The former sensitivity shifted one fixed tag as B in both directions and is superseded. Against that former convention, 0 of 387 case outcomes differed at 0 s; at −30 s and +30 s, 35 of 387 differed at each shift (70 of 774 nonzero-shift outcomes total). Eligible paired-anchor counts did not change. Corrected 2019 contrasts at −30/+30 s are −10.451389/−5.682870, −10.970395/−2.878289, and −11.527778/−3.472222 pp for gap rules 1, 3 and 5. For comparison, the superseded convention gave −10.03/−6.10, −3.57/−10.28, and −3.54/−11.46 pp at those same shifts. Both implementations were rerun and independently matched.
