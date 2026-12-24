# T-2492 · Did a sound generator learn that longer codas are more regular?

**Not shown: the "regularity" unit of this generator shortens the gaps. It does not make them more regular relative to the mean gap.** Beguš, Leban and Gero (2026) trained a network to imitate raw coda sound and turned up its inner units one at a time. They report that one unit makes codas more regular. We recounted their released measurements. The gaps between clicks do become more alike in milliseconds, but only because all gaps become shorter. Set against the mean gap, their spread falls for none of six click numbers and rises for four.

2026-12-23 · @crimeacs with Claude Code (Claude Opus 5.6) · [#2492](https://github.com/DenisSergeevitch/whales2human/pull/2492) · [Plan](../../experiments/generator-rhythm/plan.md) · [Program](../../experiments/generator-rhythm/check.py) · [Later checks](../../experiments/generator-rhythm/context.py) · [Output](../../experiments/generator-rhythm/output.txt) · Source [S2492G](../../SOURCES.md#s2492g-coda-generator)

**When the plan was written.** An earlier version of this page said that the plan was committed before the data file was opened. That was wrong. By the session's record (23 December, US Eastern time): plan written 19:34:43, data file first opened 19:34:52 to list its contents, first counts 19:35:12, plan committed 19:36:26. So the plan came first by nine seconds, but the commits cannot prove it. The plan file has not changed since. Read before the plan: the paper and the authors' code.

## Two things about the measure

1. **It is not the measure the paper defines.** The paper defines regularity as the standard deviation of the gaps within a coda. The notebook's `getStdICI` calls `np.std` without an axis, so it pools the gaps of all codas with the same number of clicks. Differences between codas enter too. Our copy of that count matches the notebook's printed table for 2 to 8 clicks in all 35 cells ([side by side](../../experiments/generator-rhythm/notebook.csv)). Counted within each coda, the deviation still falls, so this slip alone does not change the paper's reading.
2. **It has a unit of time.** If every gap shrinks by a third, the deviation shrinks by a third and the rhythm is the same. The same unit shortens the mean gap, as the paper reports.

## Result for unit 1

2,500 generated sounds at each of 22 settings, −0.96 to 12.5. Slopes per step of 1 in the setting, with 95% ranges from 1,000 redraws of the noise inputs.

| Clicks | Mean gap, first to last setting | Deviation within a coda, slope | Deviation divided by mean gap, slope |
| --- | --- | --- | --- |
| 3 | 514 to 363 ms | −6.3 ms (−7.5 to −5.0) | +0.0057 (0.0033 to 0.0082) |
| 4 | 408 to 262 ms | −5.9 ms (−6.8 to −5.0) | +0.0061 (0.0035 to 0.0084) |
| 5 | 334 to 211 ms | −4.4 ms (−5.3 to −3.6) | +0.0095 (0.0069 to 0.0122) |
| 6 | 287 to 189 ms | −4.1 ms (−5.0 to −3.3) | +0.0040 (0.0012 to 0.0068) |
| 7 | 253 to 176 ms | −3.6 ms (−4.5 to −2.6) | +0.0008 (−0.0027 to 0.0043) |
| 8 | 212 to 158 ms | −3.1 ms (−4.6 to −1.6) | −0.0022 (−0.0086 to 0.0034) |

The plan asked for a fall in at least three quarters of the click numbers. The deviation falls in 6 of 6, the relative one in 0 of 6. By the plan's rule that is "only speed". The plan's words go further than the count: the relative deviation rises for four click numbers (at five clicks 0.70 to 0.81), so relative to the mean gap the codas get less regular, not equally regular. Nine and ten clicks had too few sounds.

**Unit 3 does what was claimed for unit 1.** Its relative deviation falls for 4 of 5 click numbers (for example 0.68 to 0.58 at 4 clicks). We did not predict that. With five units looked at, it needs a second trained network.

Every unit, setting and click number is in [`cells.csv`](../../experiments/generator-rhythm/cells.csv). The gaps of all 39,072 sounds of unit 1 with 3 to 8 clicks are in [`gaps_unit1.csv`](../../experiments/generator-rhythm/gaps_unit1.csv), in samples at 32,000 a second; `step` 0 to 21 is the setting in the order of `cells.csv`, and `input` is the noise input that the 95% ranges redraw. Both derive from the authors' file, BSD-3 ([notice](../../experiments/generator-rhythm/LICENSE-authors-data.txt)).

## Looked at afterwards: is there a coda rhythm at all?

Median deviation divided by mean gap. Exploratory.

| Clicks | Recorded codas, [S01](../../SOURCES.md#s01-dominica-dialogues) (n) | Generated, unit 1 between −1 and 1 (n) | Clicks placed at random |
| --- | --- | --- | --- |
| 3 | 0.27 (103) | 0.55 (2,734) | 0.61 |
| 4 | 0.23 (818) | 0.61 (1,895) | 0.70 |
| 5 | 0.30 (6,384) | 0.67 (1,114) | 0.70 |
| 6 | 0.26 (425) | 0.70 (525) | 0.73 |
| 7 | 0.48 (404) | 0.73 (231) | 0.73 |
| 8 | 0.20 (275) | 0.73 (90) | 0.71 |

The generated counts pool the four settings between −1 and 1. Each setting uses the same 2,500 noise inputs, so these sounds are not independent.

By this one measure the generated sounds are close to clicks thrown at random into the same two seconds, and 1.5 to 3.7 times as uneven as the recorded codas. The authors say that the output is noisy and training may not have converged. The click detector can also miss clicks or count noise, which would raise the generated values. So this does not show that the network learned nothing about rhythm. It does mean that statements about the rhythm of unseen codas need a check against recorded ones first.

## What this does not touch

- That one unit raises the number of clicks and shortens the gaps. Our count agrees with the shorter gaps. We did not recount the number of clicks.
- The two units tied to pitch, and the "coda vowels" the authors later described in recordings ([S293P](../../SOURCES.md#s293p-paired-click-spectra)). Not tested here.
- Whales. Nothing about whale behaviour follows from generated sound, as the authors also say.
- Groups with equal click numbers hold different noise inputs at each setting, because the unit changes the number of clicks. That limits the paper's stratified result and ours alike.

## What would change this

A second trained network (the authors released one with six units) in which one unit lowers the relative deviation at most click numbers, with generated codas clearly more regular than random clicks.

## Repeat it

```sh
git clone https://github.com/andleb/Approaching-an-unknown-communication-system cdev && git -C cdev checkout 1560b630c8
F=cdev/data/singlefiwepoch14600_step496400.hdf5   # SHA-256 ab47d3e5173cbe11ec06ef788050940329ec3104ff0b0278bfc5da2f9d90c100
uv run --with h5py --with numpy python experiments/generator-rhythm/check.py $F result.json
uv run --with h5py --with numpy python experiments/generator-rhythm/tables.py $F   # the three CSV files
uv run --with h5py --with numpy python experiments/generator-rhythm/context.py $F DominicaCodas.csv   # S01 file
```

The file holds a pickled table. The program reads it with a loader that accepts plain number arrays only and refuses everything else. The authors' notebooks were read, not run.
