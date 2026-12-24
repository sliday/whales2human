# Only one possible same-day, same-type contrast survives all crop screens

[Plan](id-marktwins-plan.md) · [Per-date counts](id-marktwins-dates.csv) · [Type cells](id-marktwins-cells.csv) · [Component checks](id-marktwins-results.txt)

The S07 mono feature panel has 84 clips labelled 5560 and 52 labelled 5561. Four of seven dates contain only one of those names. Both occur on Jan 23, Feb 3 and Feb 17, 2005. Their day alone can constrain a catalogue guess. Recorded coda types constrain it further. Only four date-by-type cells contain both names before filtering.

| Screen applied cumulatively | Clips | Marklocal requests retained | Cells containing both | Potential contrasts | Contrasts among retained requests |
|---|---:|---:|---:|---:|---:|
| Original | 136 | 60 | 4 | 23 | 12 |
| No identical marked window shared with any label | 111 | 44 | 3 | 19 | 8 |
| Single labelled crop in each of both overlap graphs | 66 | 27 | 3 | 9 | 4 |
| One optimal detection set as well | 35 | 17 | 1 | 1 | 0 |

A contrast counts one clip per label without reuse in each day-type cell, bounded by the smaller count. These are potential comparisons, not independent episodes. The final row contains only 1+1+3 on Feb 3, with one 5560 versus three 5561. Among the 17 retained natural marklocal requests with both names as finalists, **no cell contains both actual labels**. This request count holds the original finalists and prior support fixed. It does not imply trainability after exclusion.

## Why the screens matter

Both #2141 and #2144 connect the two labels in 24 mixed PCM components, comprising 29 cross-label crop pairs (9, 19 and 1 on the shared dates). Fourteen identical 441-sample feature windows occur across these labels, four in January and ten on Feb 3. Shared-window exclusion counts any label, explaining why 25 clips disappear even though 14 is the number of cross-label windows for this pair alone. No component crosses a date. Restricting to singleton components without requiring unambiguous peaks leaves 1+1+3 on three dates, but only one possible contrast on the last date. No 5561 survives both restrictions there.

[#1414](https://github.com/DenisSergeevitch/whales2human/pull/1414) compared held dates on an earlier panel. Callerblind restricted both training and evaluation to isolated crops across several labels. This audit asks whether even the two adults alone support a recurring comparison with date, type, repeated audio and peak ambiguity jointly controlled. They miss the prescribed minimum of three matched dates. No classifier was fit.

## Source ceiling

[#1011](s07-join-audit/README.md) documents a crop-to-row mapping without per-file field metadata. [#1395](id-waveform.md) uses the 2005 mono boat clips. The [S01 catalogue](../SOURCES.md#s01-dominica-dialogues) records a coda ID, date, rhythm, group and IDN but no original recorder-file field or per-coda independent emitter proof. [Gero and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC4736920/) describe attribution using photographic and acoustic evidence. An acoustic size proxy may share information with classifier features. A separate WAV or isolated overlap graph does not certify a separate encounter. **Zero comparisons can be certified against independent per-coda source truth here.** A stronger test needs original continuous recording and time identifiers plus independent source localization, with both labels producing comparable types across multiple dates.

## Replay

Use Python standard library, S01 under ../inputs/S01 and the #2141 edges and #2144 anchors in ../inputs. The remaining inputs come from [markambiguity](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markambiguity-sets.csv) and [marklocal](id-marklocal.md). Input digests are checked.

```
python3 -IB experiments/id_marktwins.py ../inputs ../research-id-markambiguity/experiments/id-markambiguity-sets.csv experiments/id-marklocal-decisions.csv | cmp - experiments/id-marktwins-results.txt
```
