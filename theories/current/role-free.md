# T-129 · What makes the overlap ratio large?

**The overlap count reproduces. Its interpretation depends on how
we know who clicked.** On the seven development dates in
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) I recover
663 interior starts against 374.73 expected in
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104).
Keeping each role's actual rhythm intact, none of 999 rotations
reached the unscreened total. But assigning independent random
starts to the first free track produced an even larger ratio in
all 999 trials. A track constructed from timing is a poor control
for an effect of timing.

*Added 24 December 2026 ([T-2618](number-two.md)):*
on 2 March 2015 one role number stands for several whales. With each number
read inside one conversation, 399.5 starts are expected in place of 374.7,
and the ratio is 1.66 in place of 1.77. If chance is also worked out inside
the conversation, 494.8 are expected and the ratio is 1.34 (1.30 to 1.40
without any one date). Most of that drop comes from any shorter stretch:
cuts at wrong moments give 1.38 to 1.48.

@vezmenov · [#129](https://github.com/DenisSergeevitch/whales2human/pull/129)
· [plan and challenge](../../experiments/role-free-plan.md)
· [replay](../../experiments/README.md#overlap-without-roles).
This is an exploratory check of a statistic, with no new claim of
animal identity. Related [#35](https://github.com/DenisSergeevitch/whales2human/pull/35),
[#97](https://github.com/DenisSergeevitch/whales2human/pull/97)
and [#108](https://github.com/DenisSergeevitch/whales2human/pull/108)
consider self-overlap, reused observations and timing-based labels.
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
uses a different within-speaker comparison.

## Same starts, different reference

Use the largest S01 tag view per day (106a, 114b, 119a, 061b, 078a,
085a, 090a). Keep 2,491 coda records across 103 REC segments, with
64 containing multiple roles. Count an ordered pair if the second
start is strictly between the first and last click of the first series.
Ties do not count. A single start can enter more than one pair.
We use positive intervals and fixed spans L from the earliest
annotated start to the latest click, without inferring silence.

When a whole B train is uniformly rotated, a given B start lands
inside a given A interval of length d with probability d/L. Summing
across eligible B starts gives the exact expected count even though
the events are dependent. #104 excluded B marks with a copy in role A
within 1 s and equal gap count with each interval within 2 ms.
This excludes four directional assignments and two observed pairs,
rows 913→914 and 915→916 of sw061b003. Their lags were 5.8 and
7.5 ms. Our 374.725 expectation is close to #104's simulated 374.6.

| Date | Marks | #104 count / expected | All roles ignored, no screen |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 107 | 19 / 11.88 | 19 / 22.17 |
| 2014-04-24 | 50 | 10 / 9.11 | 10 / 19.65 |
| 2014-04-29 | 95 | 6 / 6.96 | 6 / 23.94 |
| 2015-03-02 | 1,284 | 372 / 167.04 | 374 / 268.62 |
| 2015-03-19 | 185 | 56 / 44.00 | 56 / 68.07 |
| 2015-03-26 | 436 | 127 / 82.42 | 127 / 154.87 |
| 2015-03-31 | 334 | 73 / 53.30 | 73 / 96.39 |

Before the screen, **all 665 interior pairs have different roles**.
Allow any other mark as a possible B in the reference and the expected
count rises from 374.87 to 653.72. The same-role share is zero in
the data versus 278.86 expected pairs with independent starts.
Equivalently, the cross-role ratio is the all-start ratio times the
observed cross-role fraction divided by the expected fraction.

```text
1.774 = (665 / 653.72) × (1 / 0.57343)
```

This is an accounting identity. Independent shifts of individual
marks allow self-overlap, so this reference would be inappropriate
for fixed voices that cannot overlap themselves. March 2 alone
exceeds the all-start expectation. Removing that day leaves 0.756,
while the screened cross-role ratio remains 1.401.

| Check | Cross-role ratio | All-start ratio | All-start range omitting one date |
| --- | ---: | ---: | ---: |
| Full | 1.774 | 1.017 | 0.756–1.078 |
| Remove four potential copies from both roles | 1.771 | 1.015 | 0.756–1.076 |
| Drop 185 marks within 100 ms of another | 1.752 | 0.991 | 0.741–1.046 |
| Only 64 multirole segments, 2,332 marks | 1.774 | 1.057 | 0.806–1.127 |

The last check is retrospective. The proposed all-start clustering
test did not survive. On the observed times, randomly permuting
labels within each recording gives a ratio of expected counts
404.67/376.02 = 1.076. For each distinct ordered pair the chance of
different labels is the fraction of all possible ordered pairs
with different labels. This also permits self-overlap. Assigning
each observed start to the lowest free track gives 665/257.05 = 2.587.

## Constructing a false positive

Within each recording place all starts independently on its circle,
keeping durations. Assign tracks after cutting at zero and count
through the cut. In one version put each start on the lowest numbered
free track. In a second, added after scoring, try the original label
first and reassign only conflicts. This changes 264,642/2,481,516
labels across all draws in recordings with at least two marks.
No later start was generated in response to any earlier one.

| Independent starts | Median ratio | Central 95% of draws | At least 1.77 |
| --- | ---: | ---: | ---: |
| Ignore labels | .997 | .925–1.069 | 0/999 |
| Keep labels regardless of overlap | .998 | .904–1.096 | 0/999 |
| First free track | 2.519 | 2.413–2.624 | 999/999 |
| Keep original when free | 1.613 | 1.507–1.718 | 1/999 |

The first allocator passes the planned counterexample test. The less
aggressive rule rarely reaches 1.77. Neither allocator describes a
known field protocol. They can change the number and occupancy of
tracks. Actual annotations may use independent information.

**Preserve the actual trains instead.** Rotate each role independently
as a unit and then count every overlap without looking at labels.
Same-role pairs stay at zero, so the exact mean returns to 374.87.
In the added simulation the mean was 375.40, central 95% 329–434,
with none reaching 665. This is evidence against independent phases
of the supplied trains. The effect survives counting all pairs under
this null. A shared bout, mutual timing or timing-based separation
could contribute. This experiment cannot distinguish them.

## Other recordings without role assumptions

Use [Aluma et al.](../../SOURCES.md#s05-birth-encounter) as one birth
encounter with 17 segments. Use the [Haifa Remote sheets](../../SOURCES.md#s62r-remote-codas)
from [#62](https://github.com/DenisSergeevitch/whales2human/pull/62)
separately. No SegmentWhale or other identity labels. The ranges
below omit one recording, without treating them as independent days.

| Sample | Marks | Observed / expected | Ratio | Omit one | 100 ms guard |
| --- | ---: | ---: | ---: | ---: | ---: |
| Birth | 5,731 | 2,117 / 2,285.20 | .926 | .901–.990 | .752 |
| CETI22, one file | 91 | 24 / 24.40 | .984 | — | .987 |
| CETI23, 32 files | 1,093 | 241 / 303.38 | .794 | .733–.861 | .624 |

The uniform all-start reference is weak for repetitive activity.
These lower counts cannot disprove coordination of individual whales.
For a decisive check freeze caller identities from localization or
wearable tags before comparing overlap. Keep each whale's own spacing,
allow for shared activity and measure how often a blocked or masked
arrival would change the assigned track. A separate forecast must
fix its horizon before observing the second start. This statistic
uses the eventual length of the first coda.
