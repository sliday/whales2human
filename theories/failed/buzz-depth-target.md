# T-163 · Does a feeding buzz predict movement toward that depth?

**The forecast got worse on three of four whale pairs.** A burst of
rapid clicks can mark an attempt to catch prey. We asked whether it
points to a depth the other whale will swim toward in the next minute.
Adding that cue raised mean squared error from **1,323.69 to 1,328.55
m²**. The other whale’s own history alone did best at 1,286.46 m².

[Plan and decisions](../../experiments/buzz-layer-plan.md) ·
[Reproduce both calculations](../../experiments/README.md#movement-toward-a-buzz) ·
[Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) ·
[@Waland2, #163](https://github.com/DenisSergeevitch/whales2human/pull/163)

## What could we predict?

Call the possible sender A and the other tag wearer B. At the start
of each eligible minute predict B's change in depth in metres, positive
down. Look back to a complete minute on A that ended **66.2–113.8 s**
earlier. Did A start at least one feeding buzz in that minute? Use
the average of A’s start and end depths as the reference layer.
Require both that layer and B to be at least 100 m deep and at least
50 m apart vertically. A shared prey patch or similar dive phases
might explain an apparent response.

1. **H** uses B's depth, five minutes of motion and buzz history and
   recent external sound flags. **C** adds the corresponding history
   for A, A’s displacement and strokes during the cue minute, and
   the difference between the layer and B’s depth.
2. Estimate how likely A was to buzz from those same C inputs.
   Subtract this estimate from A’s observed 0 or 1. Multiply by +1
   for a deeper layer or −1 for a shallower one to get *u*.
3. **F** adds 5 × *u* metres to C. A surprise buzz shifts the forecast
   toward the layer. An explicit zero when a buzz was expected shifts
   it away. A zero means no marked start in an assessed minute. It says nothing
   about ordinary clicks or silence.

Fit all three regressions on the other three experiments each time.
Keep both roles, overnight recordings and shared minutes in one fold.
Average squared errors within each recipient, then weight recipients
equally per pair and pairs equally. Lower is better.

| 2019 experiment and deployment dates | Recipient tags | Buzz / minutes | H | C | F | Saved vs C |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 · Aug 29 | 241a/b | 338/740 | 1661.66 | 1760.19 | 1762.23 | −2.04 |
| 3 · Sep 1–2 | 244a/245a | 73/270 | 1099.12 | 1089.39 | 1103.08 | −13.68 |
| 8 · Sep 12 | 255b/c | 197/442 | 1189.96 | 1278.31 | 1275.23 | +3.08 |
| 9 · Sep 16 | 259a/b | 170/285 | 1195.12 | 1166.85 | 1173.67 | −6.83 |
| **Equal pairs** | **8 wearers** | **778/1737** | **1286.46** | **1323.69** | **1328.55** | **−4.87** |

All four cleared the planned floor of 60 forecasts, both directions
and ten minutes per class. We needed a 1% reduction and consistent
gains. Overall loss or two losing pairs retires this rule. Repeating
B’s last displacement scored 1539.76, reversing the correction 1327.27,
and adding 5 m toward A every time 1351.45.

## Could a smaller adjustment work?

For any fixed weight *k* in metres, the saving over C is
`2k × mean((observed − C) × u) − k² × mean(u²)`. With the same weights
as above the two means were **−0.063856** and **0.169107**. Every
positive *k* makes error larger on this sample. Even choosing a
separate nonnegative weight for each experiment after seeing all its
outcomes saves at most 0.88 m² on average (0.066%). This bound applies
only to this correction with C and the estimated buzz probabilities fixed.

F helped 771 times, hurt 745 and tied 221. Large misses mattered.
At B row 32882 (244a), after A row 33513 (245a), the shallower buzz
moved the prediction from +0.74 to −3.13 m. B went **87.67 m deeper**.
At B row 29155 (241b), A row 27815 (241a) improved −10.01 to −6.29 m,
still the wrong direction for +82.74 m. Neither case had a B buzz
marked in an overlapping bin. Locators are original `mtab` row names.

## Attempts to disprove it

| Check | Minutes | C | F | Saved |
| --- | ---: | ---: | ---: | ---: |
| B's previous displacement did not point in the forecast direction toward A | 890 | 1444.93 | 1448.07 | −3.14 |
| Both tags in their first control stretch | 1092 | 1271.69 | 1270.94 | +0.75 |
| No overlapping B buzz mark | 688 | 855.30 | 853.82 | +1.48 |
| A one minute earlier, reselect and refit | 1765 | 1315.84 | 1319.00 | −3.17 |
| A one minute later, reselect and refit | 1766 | 1342.69 | 1348.47 | −5.78 |

Both positive subsets missed 1% and lost to H. They share data with
the main comparison. Omitting each experiment and refitting left
savings from −8.69 to −2.87 m². Circularly shifting the buzz residuals
within 18 recipient and control-run combinations gave equal or larger
savings in 1,129/1,999 draws (add-one tail .565, central 95% of shifts
−11.38 to +3.14 m²). Shifts preserve cyclic order among eligible
minutes but can cross dive phases. Four experiments limit uncertainty
estimation. The minutes are correlated.

**Post hoc.** Marked minutes contributed −5.32 m² to the overall
saving and zeros +0.45. Dropping any single test loss with fits fixed
left −5.55 to −4.21. Adding the same correction to H raised error to
1291.90. B moved in the layer’s direction after 415/778 marked and
485/959 zero minutes. In **291 of those 415** and **285 of those 485**,
B moved that way also from four to three minutes before prediction,
entirely before A’s bin, with the layer on the same side of B at −3
and 0 minutes. These are signs of displacement. They cannot show
continuous motion, horizontal approach or when a turn began.

## Which records count?

The [3S-2019-OPS team](../../SOURCES.md#s160w-norway-2019-paired-tags)
identified animals in the field and used photo identification.
The team assigned wearer click trains by ear and spectrogram and
marked buzz starts from amplitude and click spacing. Use Table 1
pairs, never behavior matching. Exclude unpaired records, same-animal
deployments and 255d with a failed pressure sensor. See also the
[duplicate-tag check](https://github.com/DenisSergeevitch/whales2human/pull/164).
These are the same encounters as [#160](https://github.com/DenisSergeevitch/whales2human/pull/160),
which forecasts buzz occurrence. They are separate from the 2005
[depth comparison](https://github.com/DenisSergeevitch/whales2human/pull/100)
and the 2017 [stroke test](https://github.com/DenisSergeevitch/whales2human/pull/148).

Of 17,710 rows, 8,774 belong to these eight tags. Sequentially remove
1,796 without B control history, 25 without an eligible endpoint,
3,059 without aligned A coverage, zero further missing inputs,
1,893 shallow and 264 too close in depth. The 778 positive minutes
can each contain multiple buzzes. The archive gives no click counts.
Each tag window needs five
previous bins through the next boundary in the source control mask,
which includes some post-exposure time. The first bins are 6.2–111.2 s
after the listed UTC tag-on minutes, with 60 s steps. A post hoc
clock check found overlapping test-sonar flags for 5/5 on 241a and
10/10 on 244a against their partners, zero with ±10 minute shifts.
Pair 8 had four flags on 255b and none on 255c. Pair 9 had none. Flags
may share a clock and cannot verify propagation or synchronization.

This is an exploratory test on minute summaries. We cannot check
individual pulses, echoes, exact buzz depth, distances between whales
or whether B heard A. The [independent audit](../../experiments/buzz_layer_check.py)
reconstructed all matches in the opposite lookup direction and
recovered the forecasts within 1e−8 m on these same data. A decisive
next test needs new encounters with synchronized recordings that
verify arrival at B, movement before arrival and independent prey
depth measurements.
