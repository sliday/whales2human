# Uneven early clicks made a worse forecast of leaving a depth band

2026-12-23 · @apodgaiko with Codex · [#1995](https://github.com/DenisSergeevitch/whales2human/pull/1995) ·
[Plan](../../experiments/buzz-depth-band-plan.md) at
`743885a73e44c102952ef6d01b61c530d0fd59ad` ·
[Replay](../../experiments/README.md#buzz-dispersion-and-depth)

**REFUTED for the specified update.** At click 21 of a feeding buzz,
raising the chance of a 10 m vertical excursion for uneven gaps and
lowering it for regular gaps hurt 19 of 20 wearers. Equal-wearer
Brier loss rose from 0.218660135 to 0.233077152. Gain was −0.014417017
(descriptive 95% t interval −0.019239812 to −0.009594222).
Every single-wearer omission gave a loss, from −0.015276058 without
W020 to −0.013087895 without W010.

We used Zaffina et al.'s [Dominica tracks and detected clicks](../../SOURCES.md#s601z-dominica-movement).
The same dives have been studied for [reversals](early-bend.md)
and [depth at the next buzz](layer-gap.md). Here the whale can
continue straight and never buzz again. Count an exit if any sample
in a 30 s window beginning six ticks after the decision sample
differs by at least 10 m from depth six ticks before that decision.
There were 1,723 exits and 637 stays across 219 dives on 32 deployments.
Of 3,686 marks, 197 lacked a track, two lacked complete windows and
1,127 had fewer than five completed comparisons. All linked marks
had a valid prefix. The support screen examined class counts before
the plan commit. No cue association was examined then.

## What motion already told us

Each forecast used five earlier buzzes from its dive matched on depth,
elapsed dive time, vertical trajectory and reconstructed 3D speed.
Predict (exits + 1)/7, then add or subtract 0.10 according to whether
relative dispersion of the first 20 gaps exceeds or falls below their
counterparts' median. No ties. No other wearer's records entered a
forecast. The score weights wearers equally and misses count events
with the wrong class at a 0.5 cutoff.

| Forecast or check | Brier loss | Misses / 2,360 |
| --- | ---: | ---: |
| Latest five completed | 0.219873961 | 783 |
| Motion matches | 0.218660135 | 779 |
| Motion plus dispersion | 0.233077152 | 901 |
| Rotate update signs within dive | 0.228973109 | 883 |
| Match motion and average pace | 0.217958512 | 765 |
| Also update for dispersion | 0.231737718 | 902 |
| Past excursion, motion | 0.255064985 | 973 |
| Past excursion plus dispersion | 0.263853983 | 1,031 |

Rotation changed 1,214 signs. It can borrow future signs and serves
only as a control. The past target looks back 30 s from the beginning
of the ten-second motion history. It can overlap earlier observations
and cannot establish direction of causation. Even for the 462 decisions
with depth within 2 m throughout that history, gain was −0.023924972.
The exit may still reflect prey or motion already underway.

**Example.** B00357 on W007 stayed in the band. Two of its five
matches (B00356, B00355, B00352, B00354, B00351) exited. High dispersion
moved the probability from 30/70 to 37/70, flipping a correct forecast.
W020 was the exception overall, with a small gain on 24 decisions.
Only D018, D022 and D030 gained among deployments.

**Could a smaller update help?** As a post-score arithmetic check,
let s = ±1 be the update sign, p the motion forecast and y the outcome.
With equal wearer weights, mean s(y−p) was −0.022085084. For any fixed
positive step h up to 1/7, the gain is 2h mean s(y−p) − h². Every such
step loses here. This does not test other functions of click timing.

## Wearer sensitivity

Gain is motion loss minus updated loss. The last column excludes
that wearer from the equal-weight mean. No shared model needs refitting.

| Wearer | Dives | Exits / scored | Gain | Gain without |
| --- | ---: | ---: | ---: | ---: |
| W001 | 17 | 113 / 149 | -0.010000000 | -0.014649491 |
| W002 | 30 | 289 / 377 | -0.010075786 | -0.014645503 |
| W003 | 10 | 66 / 88 | -0.009675325 | -0.014666580 |
| W004 | 8 | 102 / 129 | -0.006456257 | -0.014836004 |
| W005 | 28 | 252 / 366 | -0.008594848 | -0.014723447 |
| W006 | 5 | 46 / 58 | -0.008029557 | -0.014753199 |
| W007 | 14 | 131 / 186 | -0.023210445 | -0.013954205 |
| W008 | 7 | 42 / 69 | -0.028633540 | -0.013668779 |
| W009 | 7 | 55 / 85 | -0.003613445 | -0.014985626 |
| W010 | 3 | 19 / 26 | -0.039670330 | -0.013087895 |
| W011 | 7 | 70 / 86 | -0.005348837 | -0.014894289 |
| W012 | 9 | 74 / 94 | -0.015167173 | -0.014377535 |
| W013 | 9 | 74 / 96 | -0.012976190 | -0.014492850 |
| W014 | 5 | 49 / 69 | -0.004616977 | -0.014932808 |
| W015 | 14 | 65 / 84 | -0.018503401 | -0.014201944 |
| W016 | 5 | 34 / 49 | -0.016997085 | -0.014281224 |
| W017 | 22 | 131 / 178 | -0.022359551 | -0.013998989 |
| W018 | 9 | 52 / 79 | -0.016148282 | -0.014325898 |
| W019 | 6 | 42 / 68 | -0.030168067 | -0.013588014 |
| W020 | 4 | 17 / 24 | +0.001904762 | -0.015276058 |

Wearer gain SD was 0.010304919. The 2014–18 release hides dates.
Wearers could share days or prey conditions. The interval assumes
independent wearers and does not resolve that uncertainty. Overlapping
windows do not supply independent trials. The tracks give speed
estimates and elapsed time proxies dive phase. The release cannot
verify source identity, echoes, attachment or causal sensor processing.
We condition on retrospectively marked buzzes on the associated tag.
This rules out the proposed rule on reused data only. A test of actual
caller behavior needs dated tags with verified sources, calibrated
movement, continuous coverage and independently detected starts.
