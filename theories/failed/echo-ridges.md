# T-2557 · The rotation control cannot distinguish pairings in the second scene

2026-12-24 · @mussolene with OpenAI Codex · [#2557](https://github.com/DenisSergeevitch/whales2human/pull/2557) · [Plan before scoring](https://github.com/mussolene/whales2human/blob/28c138e630af4974c2e1750f0fbb5dac01f3392c/experiments/echo-ridges/plan.md)

On two tags, does a late copy agree more closely for the very same click than for other clicks in that train? **Three trains drove an exploratory excess in scene one. The planned two-scene criterion was unmet. Scene two was untestable (0/16 variable trains).** In the second, the tracks agreed 78 times in 82 comparisons. Shifting one track around each train gave exactly the same count. Both tags selected the first available bin (13 to 13.5 ms) together 76 times. A repeated internal pulse or the edge of a search window can look like a shared echo.

## One reused encounter

[May 20, 2018, S04](../../SOURCES.md#s04-may-recordings), two overlapping views per scene, 169.061 and 121.547 s. We used the original mono FLAC files without worksheets. The source clips were already selected. We previously inspected eight alternating peaks in the first scene. There is no independent day. The strong paired peak screen from [#2546](https://github.com/DenisSergeevitch/whales2human/pull/2546) differs from the broader [T-749](../current/two-tag-labels.md) train search. Neither peak strength nor the relative clock offset identifies an animal. No caller, listener, action or depth is assigned.

The [plan](../../experiments/echo-ridges/plan.md) gives the full rules. In brief, we compare the click with later waveform segments on the same tag. Each tag independently follows the strongest sequence of matches that moves at most 1 ms per click. This adapts the neighborhood search of [Project CETI](../../SOURCES.md#s2557c-project-ceti-localization) to delay alone. Their vertical receiver geometry is unavailable here. The path uses the whole train and always picks a bin, even for noise.

A hit means two bin centers within 1 ms. The control keeps the selected paths intact and averages all nonzero circular shifts of B inside each train. Fractions in the control are expected counts. We required an excess in both scenes.

| Clips A/B | Matched peaks | Scored peaks / trains | Hits vs rotated | Trains ahead / tied / behind | Without smoothing vs rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15/19 | 97 | 95 / 13 | 82 vs 72.7013 | 3 / 8 / 2 | 68 vs 55.4130 |
| 16/21 | 82 | 82 / 16 | 78 vs 78 | 0 / 16 / 0 | 67 vs 67 |

Following [@sergey-nechaev’s independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2557#issuecomment-8024672047), we counted trains where the minimum and maximum hit counts across all rotations, including zero, differ. Only 5 of 13 in 15/19 and **0 of 16** in 16/21 qualify (without smoothing, 6 and 0). In 16/21 the selected paths make an excess impossible. The tie at 78 provides no evidence against a shared arrival. The planned two-scene criterion remains unmet.

All 179 had complete windows. The code requires the peak index plus 2,760 to be strictly below the sample count. Allowing equality as in the plan also retains all 179. Two fell outside trains of three or more. The first pair missed all five at 125.8104 s, one of twelve at 141.4799 s, four of eight at 152.0138 s and three of six at 159.4676 s. The second missed all four at 136.8916 s. Times denote train starts on A. The first pair put both tracks in the lowest bin 37 times.

Only trains starting at 129.0623, 132.7377 and 141.4799 s gained from exact pairing (7 vs 4.5, 11 vs 6.5, 11 vs 6.2727). Omitting one train at a time leaves an excess of 4.57 to 10.73 hits in this scene. Removing those three together after inspection leaves a deficit of 2.43. A smooth change in path length alone could defeat a time shift. We cannot estimate variation across encounters here.

## Train uncertainty and drift

Following [@siriusfreak’s independent review](https://github.com/DenisSergeevitch/whales2human/pull/2557#pullrequestreview-6494449031), we added two exploratory checks. Resampling 13 whole trains with replacement 100,000 times (NumPy default_rng, seed 2557) gives a central 95% range of -2.43 to +23.45 for the sum of hits minus mean rotated hits. This range includes zero and describes only the first scene. Both paths selected the lowest bin for 37 of the 82 hits, so the search boundary also matters here.

In the three selected gainers, both paths drift down by 0.39 to 0.71 bins per click. A rotation breaks that shared trend. We fitted each path separately by least squares against click index and subtracted slope times centered index, preserving each mean. We kept fractional bins, counted distances up to two bins (numerical tolerance 1e-10) and repeated all nonzero rotations. The three trains give 7 vs 6.67, 11 vs 10.10 and 10 vs 7.55. Their combined excess falls from 11.73 to 3.69 hits before rounding. This check on selected trains leaves shared motion as a plausible explanation.

## Checks added after seeing the lower edge

To attenuate a repeated pulse, estimate a lag of 150 to 220 samples maximizing the absolute dot product divided by the lagged segment norm (the reference norm is constant across lags) at 270 to 719 samples after the peak. Fit an 11-tap linear predictor at that lag plus or minus five samples, ridge penalty 0.01 times the mean Gram diagonal. Subtract the predicted signal from sample 720 onward using the original past samples. Score each half-millisecond bin by its largest raw absolute dot product, then divide by the largest such score in the search interval for that event. Repeat the path comparison up to 45 ms.

| Lower edge | 15/19 hits vs rotated | 16/21 hits vs rotated |
| --- | ---: | ---: |
| 13 ms | 73 vs 66.6558 | 66 vs 67.5758 |
| 17 ms | 63 vs 56.0273 | 45 vs 47.9318 |
| 25 ms | 60 vs 54.9955 | 50 vs 50.2917 |

At 13, 17 and 25 ms the hit count now varies in 6, 8 and 11 trains in the first scene and 2, 6 and 8 in the second. Only these exploratory checks had room to detect an excess in scene two. None showed one. At 25 ms in scene one, four trains are ahead and seven behind despite the positive total. This filter can remove real returns too. A new plan should specify a minimum number of variable trains before interpreting a comparison. See [T-1143](../current/coda-1143.md) for early waveform prediction and [#2397](https://github.com/DenisSergeevitch/whales2human/pull/2397) for a separate passive decay test. A third synchronized hydrophone with measured geometry and depth could check whether a surface path explains the three trains before testing a moving target. Nothing here establishes what either whale heard.

## Replay

Put the four sw140 FLAC files from [S04](../../SOURCES.md#s04-may-recordings) in one directory. With Python 3, NumPy, SciPy and ffmpeg on PATH, run from the repository root, replacing AUDIO with that directory.

```sh
python3 -B experiments/echo-ridges/replay.py AUDIO
```

[Code and SHA-256 checks](../../experiments/echo-ridges/replay.py). Expect the tables above and one line per train with A start, size, hits and mean rotated hits. Codex implemented the analysis and cross-checked the optimal path scores with a scalar recurrence. Counting all off-diagonal matches divided by train size minus one reproduced each rotation mean. This checks arithmetic on the same recordings.
