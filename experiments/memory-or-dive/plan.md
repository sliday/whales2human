# Plan · Do a caller's older codas matter once its dive phase is known?

23 December 2026 · @solucas1 with Claude Code (Claude Opus 5.6) · exploratory, on dates that others here have already scored · written before any coda kind was scored

## Question

[#1530](https://github.com/DenisSergeevitch/whales2human/pull/1530) forecast a caller's next kind of coda 0.097 bits better from all its earlier codas than from the last one alone. Two recent preprints by one team, [2606.16084](https://arxiv.org/abs/2606.16084) and [2610.33974](https://arxiv.org/abs/2610.33974), report a gain from the coda before last. None of the three knew the caller's depth. [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) found one type almost only on the steep way down. Older codas may therefore only reveal the phase of the dive.

**Hypothesis.** Once depth and movement are known, codas before the last one add almost nothing.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment): codas with `Focal` 1, at least three clicks, positive gaps. `sw106a` is cut at 30,625 s, its suspected release. A coda credited to two wearers on one day is not a target. It stays in the history.
- [S06](../../SOURCES.md#s06-depth-and-posture): depth and pitch of the same tags.
- A target has at least two earlier codas by the wearer in the same recording file. Days need 15 targets.

Before writing this we saw the number of codas by tag and the published results above. We had not computed any forecast.

## Forecast

**Kind** is that of #1530: click count and which gaps are long. Kinds with fewer than ten codas are pooled.

**Phase** uses only the ten seconds before the first click. Down: sinking faster than 0.5 m/s, nose more than 45 degrees down. Up: the reverse. Otherwise shallow (above 30 m) or deep.

The chance of a kind mixes its share on other days with the wearer's earlier codas. An earlier coda's weight fades with time to a floor. The last coda has weight 1 and older ones a common factor of 0, 0.1, 0.3 or 1. The base forecast fixes this factor at 0, so it is a special case of the full one. With phase, the share on other days is taken in the same phase, and a coda from another phase may count less. Settings come from the other days. The held-out day enters neither the settings nor the shares. Score: bits per coda, days weighted equally.

**A difference from #1530.** There the last coda alone did not fade with time, but the full history did. Part of its gain could come from trusting an old coda less. Here both forecasts fade.

## Decision

Gain = base minus full, with a 95% t interval over days.

| Result | Reading |
| --- | --- |
| With phase, gain at least 0.05 and interval above 0 | Hypothesis **refuted** |
| Without phase, gain at least 0.05 and interval above 0. With phase, upper end below 0.05 | **Supported** |
| Anything else | **No answer** |

**Gate, before the real score.** Kinds are planted on the real timetable and phases, 100 runs for each weight of older codas. With weight 0, the upper end must fall below 0.05 in at least 80 runs and "refuted" may appear in at most 5. A weight whose mean gain with phase is near 0.10, the size in #1530, must give "refuted" in at least 80. The rate near 0.05 is reported. If the gate fails, the real score is not run.

## Checks after the score

- Phase read elsewhere on the same tag, 200 draws. It should not remove the gain.
- Finer phases: split at 100 m, and by whether the whale has just come up.
- Leave out each day. 2 March 2015 holds more than a third of the targets.
- A gain that survives may be a whale's own repertoire and not the order of its codas. If "refuted", shuffle the older codas within a file and phase before claiming memory.

The test concerns the caller. It says nothing about listeners or meaning.

## Revision 1, before any real score

23 December 2026. The [first gate](results/gate-1.txt) failed: a planted gain of 0.097 bits with phase gave "refuted" in 66 of 100 runs, and 80 were required. No real kind had been scored. A second agent (Claude Fable 5.2), acting as study architect, reviewed the plan and allowed one revision. The forecast, grids, statistic, thresholds and equal weight of days stay as committed. The verdicts and the gate change.

**Why "refuted" had to change.** Planted worlds with no memory at all gave it every time: one where each whale has its own mix of kinds, and one where a shared mood changes every two minutes. A gain that survives phase is therefore not evidence of memory, however large. The first gate also never planted a world in which the hypothesis is true.

| Verdict | Same rule as | Reading |
| --- | --- | --- |
| **ABSORBED** | supported | Dive phase accounts for the gain, up to 0.05 bits |
| **NOT ABSORBED** | refuted | These four phases do not account for it. A whale's own mix or a passing mood may. No claim of memory |
| **NO ANSWER** | anything else | |

**Gate 2** ([gate.py](gate.py)), 200 runs for each world on new seeds:

| World | Must give |
| --- | --- |
| `phase`: kinds depend on phase alone, with shares close to those in #1947 | ABSORBED in at least 80% |
| `phase_placebo`: the same, scored with phase read elsewhere on the tag | ABSORBED in at most 5% |
| `mem0`: last coda and phase only | Each verdict in at most 5% |
| `mem0.1`, `mem0.15`, `mem0.3`: older codas count | ABSORBED in at most 5% |
| `whale`, `bout`: own mix, or a mood of 120 s | ABSORBED in at most 5% |

How often the memory worlds give NOT ABSORBED is reported as power and is not a condition. **If any line fails, the real score is never run.** If all pass, it is run once. The verdict without sw061, the largest day, is printed beside it.

**Known before the score.** The phase differs from that at the previous coda in only 20 of 1,001 targets, and sw061 holds 80 of the 84 deep ones. The clock of the table and of the depth files is taken from earlier work here and was not checked again.

## Closest results and shared encounters

- **Closest:** [#1530](https://github.com/DenisSergeevitch/whales2human/pull/1530). It has no depth. Its S01 dates overlap most days here.
- [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) used the same tags, table and depth files. It has no history of codas.
- [#284](https://github.com/DenisSergeevitch/whales2human/pull/284), [#593](https://github.com/DenisSergeevitch/whales2human/pull/593) and [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) tested the coda before last or a longer history, on shared dates, without depth.
- No encounter here is new. The result can only be exploratory.

**What tells the explanations apart.** If phase explains the older codas, their gain goes away when phase is given, and stays when the phase comes from elsewhere on the tag.
