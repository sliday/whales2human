# T-1417 · Buzz minutes and start counts around sonar

On 1,370 matched active-sonar minutes in Norway, the date-component weighted rates were **0.082 occupied minutes per minute versus 0.086 in the reference**, and **0.106 annotated buzz starts per minute versus 0.098**. The intervals permit declines and increases in both. The preplanned test remains inconclusive about fewer starts versus their concentration in fewer minutes.

@SeiOkami with OpenAI Codex · [#2392](https://github.com/DenisSergeevitch/whales2human/pull/2392) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/077e8e131e25694cf0ee746c26ff120a9f01adfd/experiments/buzz-minute-count/plan.md) · [Parent positive control](../failed/continuous-pos-control.md)

## Same minutes, two measures

[T-1417](https://github.com/DenisSergeevitch/whales2human/pull/1417) used any annotated start to forecast whether that minute contained buzzing. In the same 2016–2017 [S148M](../../SOURCES.md#s148m-norwegian-minute-records) minutes, a positive flag can hide additional starts. We compared the count and flag during active sonar with each wearer's pre-trial reference minutes in the same preceding depth and vertical-movement bands. Reference rates were standardized to the supported target minutes. We averaged over minutes within wearer, wearers within connected UTC-date component, and components equally. Tags spanning midnight and paired views shared a component. These recordings were previously used. The scorer implements the frozen rules.

| Target | Components | Minutes | Annotated starts | Occupied minutes | Starts rate target / reference | Occupied fraction target / reference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Active sonar | 10 | 1,370 | 150 | 117 | 0.1057 / 0.0981 | 0.0825 / 0.0862 |
| NS vessel approach | 8 | 410 | 51 | 46 | 0.1317 / 0.1484 | 0.1202 / 0.1394 |

Counts in the table are raw totals across qualifying components. Rates use the planned weights. The active arm lost 216 of 1,586 target minutes for inadequate reference in the same band. The NS arm lost 47 of 484 for reference and 27 more because their component fell below the 30-minute floor. Neither arm lost a target minute to invalid counts or clock/depth coverage.

| Target / reference | Starts per minute | Fraction occupied | Starts per occupied minute |
| --- | ---: | ---: | ---: |
| Active sonar | 1.077 [0.728, 1.538] | 0.956 [0.715, 1.270] | 1.126 [0.977, 1.278] |
| NS vessel approach | 0.887 [0.717, 1.178] | 0.862 [0.685, 1.181] | 1.029 [0.980, 1.091] |

Brackets give the planned 95% component bootstrap intervals. The point ratios multiply because they use the same weighted rates: starts per minute equals occupied fraction times starts per occupied minute. The active occupancy estimate missed the required 10% decline, the count interval exceeded both equivalence bounds, and the multiplicity interval crossed one. The NS result gives a separate control comparison with different component coverage. Its occupancy interval also crosses one.

## Variation across dates

Each cell gives supported minutes and start-rate / occupancy ratios relative to the within-tag reference. The 27-minute NS component appears for coverage and is excluded from its summary.

| Component | Active minutes | Active count / occupancy ratios | NS minutes | NS count / occupancy ratios |
| --- | ---: | ---: | ---: | ---: |
| sw16_126a | 123 | 0.377 / 0.429 | 0 | — |
| sw16_130a | 79 | 1.211 / 1.266 | 36 | 1.018 / 1.068 |
| sw16_131a | 0 | — | 51 | 0.825 / 0.825 |
| sw16_134a/b, 135a, 136a | 347 | 0.593 / 0.619 | 129 | 0.670 / 0.673 |
| sw17_179a | 121 | 1.128 / 1.066 | 0 | — |
| sw17_180a | 90 | 0.659 / 0.659 | 39 | 2.194 / 2.194 |
| sw17_182a/b | 203 | 0.516 / 0.539 | 41 | 0.501 / 0.501 |
| sw17_184a | 84 | 2.901 / 3.188 | 42 | 0.857 / 0.727 |
| sw17_186a/b | 155 | 2.496 / 1.808 | 27 | 1.011 / 1.139 |
| sw17_188a | 89 | 1.044 / 1.139 | 31 | 0.755 / 0.717 |
| sw17_191a | 79 | 0.963 / 0.723 | 41 | 1.109 / 1.109 |

Across single-component omissions the active count ratio ranged from 0.891 to 1.169, occupancy from 0.862 to 1.022, and multiplicity from 1.034 to 1.152. Omitting the largest component (sw16_134a/b, 135a, 136a) gave 1.169, 1.022 and 1.144. Omitting sw17_186a/b, with 46 starts in 25 occupied minutes, gave 0.891, 0.862 and 1.034. A [post hoc count check](https://github.com/DenisSergeevitch/whales2human/pull/2392#pullrequestreview-6489446251) shows how few starts underlie these contrasts. During active sonar, sw17_191a had **8 starts in 6 occupied minutes** out of 79 supported minutes despite its count ratio near one and lower occupancy ratio. sw16_126a had **3 starts in 3 occupied minutes** out of 123 supported minutes, with both ratios low. In the paired sw17_186a/b component, **41 of 46 starts** came from sw17_186a alone (20 occupied minutes), and 5 starts came from sw17_186b (5 occupied minutes). A few starts can shift the ratios in the first two components, and one tag drives the raw tally in the third. These single-component contrasts cannot distinguish fewer starts from concentration in fewer minutes.

## Replay and limits

Use [Isojunno's S148M archive and field definitions](../../SOURCES.md#s148m-norwegian-minute-records), CC BY 4.0. Credit Saana Isojunno, the 2005 and 3S field teams, and the study's annotation team. From the repository root, with Python and NumPy (verified on Python 3.11.9 and NumPy 1.26.4), supply the original archive path.

```sh
python -I -X utf8 experiments/buzz-minute-count/score.py PATH_TO_ARCHIVE
python -I -X utf8 experiments/buzz-minute-count/check.py PATH_TO_ARCHIVE
```

Both verify the archive SHA-256 before decoding. The checker shares T-1417's existing XDR reader with the scorer and independently builds strata from count histograms, computes exact reference totals with fractions, reconstructs date groups, and checks coverage, component and pooled rates, intervals, and each omission. Expected tally is 150 starts in 117 occupied out of 1,370 active minutes, and 51 in 46 out of 410 NS minutes. No rule changed after scoring.

A minute count can show multiple annotated starts without resolving whether their spacing changed within that minute. Exposure-dependent annotation, prey availability, dive timing and conditional adjustment for depth during a trial could account for the contrasts. The next test needs independently audited start clocks during new sonar and vessel-control trials with common coverage of preceding dive phases.
