# Two sparring forecasts on the validated lists

[Long gaps](../../theories/failed/sparring-list.md) · [Next track](../../theories/current/sparring-clock.md#what-the-lists-add) · [First plan](plan.md) · [Forecasts](forecast.md) · [Required checks](checks.md) · [Limits](limits.md) · [S130](../../SOURCES.md#s130-mauritius-sparring)

## One pair already studied

Lara Berkenbaum and colleagues recorded Ali and Daren on 4 May 2023. We used their final track assignments. Each forecast uses only earlier or current marks given those assignments. Later sound and rhythm could enter the labels. [T-614](../../theories/failed/sparring-pull.md) flags the ±25% rhythm screen in S4. The [dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) says the list omits clicks that the detector missed. Automatic clustering recall in [the plan](forecast.md) compares clusters with manual tracks. It cannot verify the manual labels.

The [S130 entry](../../SOURCES.md#s130-mauritius-sparring) and [use log](../../SOURCES.md#use-log) record earlier work on this encounter, including T-130, T-137, T-195, T-563, T-614, T-678, T-789 and T02 ([#1790](https://github.com/DenisSergeevitch/whales2human/pull/1790)). For the graph checks we follow [@SeiOkami’s panel calibration](../sparring-plan.md) and [T-137’s stem reader](../sparring_tempo.py). The maintainer already checked list times in [#130](https://github.com/DenisSergeevitch/whales2human/pull/130#pullrequestreview-6451424877), [#137](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585), [#563](https://github.com/DenisSergeevitch/whales2human/pull/563#pullrequestreview-6452344208), [#614](https://github.com/DenisSergeevitch/whales2human/pull/614#pullrequestreview-6458759055) and [#789](https://github.com/DenisSergeevitch/whales2human/pull/789#pullrequestreview-6452638116). @Shalimov04 tested copying a tempo change in [#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545). The three CIAN tables here match that study’s published hashes. [#2548](https://github.com/DenisSergeevitch/whales2human/pull/2548) targets image position. Here the targets are a track and a long gap.

## Repeat the comparison

Use the [v1 article](https://arxiv.org/pdf/2609.12593v1), the two validated click lists, the optical table and the dictionary from [CIAN](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/). Keep them outside the repository in the relative paths in [sources.sha256](sources.sha256). The dictionary is documentation only. No notebook, recording or video is needed. No redistribution terms for the tables were found. Python 3.12.3, pypdf 7.4.2, Pillow 13.0.0, NumPy 2.5.5 and SciPy 1.18.1 were used. From this directory run

```sh
python3 -IB check.py
python3 -IB score.py "$INPUT"
```

Set `INPUT` to the folder holding the PDF and both subdirectories. The [invented checks](check.py) need only Python. [Read the sources](reading.py), [apply the rules](forecast.py), [calculate the bounds](limits.py), [check the last marks](ending.py) and [print results](score.py). Output is one named record per line. Forecast fractions are exact. Exact arithmetic does not improve graph resolution. The checks use assertions, so leave optimization off.

Expect `listed3` and `listed8` to give A changes of **0 and 2** and B improvements of **−.019282 and −.002754**. `phases_ticks` gives no common passing grid. `deletions8` finishes the replay. A is unresolved, B fails.

## What ten points would mean

The reference begins at ½. It also learns from close pairs. Adding the full ten points can therefore overshoot. Keep the order of the questions on each track and give them fresh independent answers, with a constant .05 chance of a long gap, rising to .15 for a close pair. The [calculation added after the main score](last.md) averages over all answer sequences.

| Scene | Expected saving | Starting at .05 instead of ½ | Mean reference on real close cases, Ali / Daren |
|---|---:|---:|---:|
| 3 | −.013015 | −.003255 | .075231 / .140771 |
| 8 | −.001058 | +.003101 | .098899 / .023999 |

With the illustrative probabilities, a reference fixed at .05 throughout would give a mean saving of .01 × 101/114 = .00886 in scene 3 and .01 × 24/49 = .00490 in scene 8. On the actual labels even that fixed .05 loses .00895 in scene 3, since only five of 101 close cases are long. Expected scores do not give the chance of passing. Some sequences can pass. In real trains the answers can change which questions come next.

## Reading the inputs

The lists contain 835 and 458 rows. The selected tracks account for 197 and 135. Order within each track gives the comparison to the figures. No offset is fitted. The signed range below is list time minus graph time in horizontal pixels. All four tracks pass both planned origin checks.

| Scene, track | Listed | Between ticks | Omitted | Signed range | Median | Beyond ½ pixel |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| 3, Ali | 102 | 94 | 8 before | −.777 to +.678 | −.043 | 19 |
| 3, Daren | 95 | 95 | 0 | −.581 to +.415 | −.033 | 5 |
| 8, Ali | 82 | 76 | 6 after | −.465 to +.670 | +.108 | 2 |
| 8, Daren | 53 | 53 | 0 | −.529 to +.528 | +.022 | 2 |

**Earlier scores.** Graph centres reproduce [T-678](../../theories/current/sparring-clock.md). No A changes, with 15/22 and 4/7 correct. B gives 6/112 and 2/28 long after close pairs, 0/12 and 0/25 after far ones. Error rises from .053822 to .072068 and from .048614 to .054237. At half-pixel uncertainty T-678 kept 23 close cases in scene 3 and none in scene 8. The replay here checks the centres before using the list outcomes.

**Assignment.** Following [#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545), 71 of 332 selected marks failed the unique link, three more the labels, eleven more the 1 ms limit, none the isolation check. Of 247 left, 182 agree horizontally to 10°. Neither A change has all nine marks linked. Of the 101 and 24 close cases in B, 27 and 7 have all seven marks linked, 17 and 3 also agree horizontally. Replacing linked times alone by the optical table's time field preserves both scores. The links use later information and never select scored cases. Neither missing clicks nor mistaken labels are ruled out.

## Counts and sensitivity

**A.** Eight and 60 grid times fail history. No other grid times drop. Consecutive scored times share history marks in all 40 and 20 comparisons. Both changes in scene 8, at indices 42 and 56 from zero, predict Daren over Ali. Ali wins both. Requiring a full column of separation as for the graphs leaves 21 correct of 28 with no changes, and 11 falling to 10 of 14 with one change.

| Scene | Eligible intervals | After a repeat | Median difference exceeds one gap | Could switch without 50 ms cutoff | Switch targets | Changes on any 250 ms grid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 153 | 26 | 0 | 0 | 0 | 0 |
| 8 | 57 | 25 | 24 | 8 | 7 | 1 to 5 |

Each target has just one eligible interval. The winner and both predictions stay fixed inside it. Among the seven possible switch targets, switching was right five times and wrong twice. The best phase selected after scoring in scene 8 gains 5/21 among grids with at least five changes. All its best qualifying phases switch on five distinct targets. We kept the original phase.

**B.** Long / resolved by timing class, with the exclusions first. Only close and far enter the mean error.

| Scene, track | History or edge | No next | Close | Middle | Far | No recent partner | Own error → updated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3, Ali | 4 | 1 | 0/50 | 3/31 | 0/8 | 0/0 | .011374 → .032966 |
| 3, Daren | 4 | 1 | 5/51 | 1/20 | 0/5 | 0/14 | .091979 → .108869 |
| 8, Ali | 8 | 0 | 1/12 | 0/5 | 0/23 | 0/28 | .038497 → .042993 |
| 8, Daren | 4 | 1 | 1/12 | 0/2 | 0/2 | 0/32 | .069116 → .067516 |

**Independent checks.** Separate Grok 4.7 workers received the plans and inputs without the original program or list scores. They agreed on the list counts, switches, savings and primary shift counts. Two further implementations also agreed on the three added classes, the ceilings at .95 and the five distinct targets. They use the same inputs.

**Shifts.** One reconstruction initially stopped at the graph check. It kept only originally close and far cases for the shifts. That gives 2 and 28 shifts beaten on the graphs instead of 12 and 82, and 0 and 62 on the lists instead of 16 and 98. The replay prints both graph readings. After the failed check the worker restored the original pool. As in the [original program](../sparring_clock.py), all resolved histories can become close under a shift. On the shorter span from the first to the last selected mark, stepping by a hundredth of that span gives 21 and 98. Keeping the original step and wrapping on that shorter span gives 20 and 96. Separate implementations used these two readings. The choice of shift comparison leaves both error scores untouched.

**Three censored cases.** In [a later check](last.md), all three had no further assigned mark by their deadlines. In scene 3 Ali's last case is in the middle and Daren's has no recent partner. Daren's in scene 8 is in the middle. None changes an actual forecast error. The expected sign change did not occur. Shifts can turn them into close cases. Counting these as long yields 6 and 87 shifts beaten, or 0 and 62 on the restricted set. The two readings of the shorter span above yield 9 and 90, then 7 and 88. The upper limits at .95 stay put. A track end need not be a pause.

**Bounds.** With the original starting probabilities, the best common increases are zero and .02188. The following upper limits use the more generous [calculation](limits.md) that allows any starting probabilities up to the indicated ceiling. Values below .005 exclude a pass for the respective comparison.

| Ceiling | Scene 3, +.10 | Scene 3, best increase | Scene 8, +.10 | Scene 8, best increase |
| --- | ---: | ---: | ---: | ---: |
| Earlier weighted histories, 7/8 and 2/3 | −.000088 | .002171 | .003265 | .003401 |
| .90 or .95 | −.000088 | .002171 | .003265 | .003401 |
| .99 | −.000088 | .027102 | .003265 | .031882 |
| 1 | .008333 | .043860 | .007755 | .040816 |

**Scene limits.** In the paper's Table S2 windows, 101 and 85 selected marks remain in scene 3, 81 and 53 in scene 8. The corresponding exclusions are 1 and 10, then 1 and 0. The number of possible target intervals in scene 3 rises to 166. Its 26 repeats still give no switch. Scene 8 retains the same seven switch targets. The grids give 0 and 2 changes. B saves −.017270 and −.002754 and beats 32 and 97 shifts.

**One omission.** Dropping each of the 189 and 129 marks in turn, A changes 0 and 1–4 times, B remains supported and its saving ranges from −.022340 to −.016085 and from −.007770 to +.003044. Shifts beaten range from 4 to 47 and from 74 to 99. Neither scene can pass either rule after one deletion. This says little about multiple errors or a click missed by both lists.
