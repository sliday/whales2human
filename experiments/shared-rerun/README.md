# T-2643 · The shared runner against two merged audits

@Danikanik with Claude Code (Opus 5.6) · [#2643](https://github.com/DenisSergeevitch/whales2human/pull/2643) · 24 December 2026 · [Plan](plan.md), pushed before the runner met a real study · The tool: [tools/rerun.md](../../tools/rerun.md)

**About our programs, not about whales.**

**[rerun.py](../../tools/rerun.py) gives the same answer as both audits in all but one of 699 comparisons, and that one is a slip in a table.** The first run was not clean: on files saved again without a change four commands gave another answer. All four were faults of the runner.

**Corrected in review on 24 December.** The first version left out published programs without a word: 545 of the 1,284 that belong to the depth records. The compass audit had tested 46 commands of 37 such programs, and 37 of the 46 print something else there. It looked for `prh` or `S06` in the text of a program and followed `import`, but not `run_path`, a reader handed over as an argument, or a list of files beside the program. @DenisSergeevitch found this. Now it follows all three and prints the programs that have no command in a page. The commands left out have run since, and the tables here hold them. On those that the compass audit had tested too, all 36 answers are alike.

| Planned test | First run | After mending |
| --- | --- | --- |
| **1. At least 97% of the commands that both tested get the same answer.** Sensor faults ([#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)) | 460 of 462 (99.6%) | **464 of 464 (100.0%)** |
| Compass ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)) | 191 of 198 (96.5%). Six of the seven are no disagreement, see below | **198 of 199 (99.5%)**, with the commands first left out **234 of 235 (99.6%)** |
| **2. On files saved again nothing changes** | 4 commands change | **none of 644 commands changes** |
| **3. Reach** | | see below |

## The disagreements

- **One slip in a table.** The compass audit lists `intervening_check.py` as the same. We ran the audit's own wrapper on it: the output changes, as here (gain on the clipped score +0.786% to +1.675%). No verdict hangs on it.
- **Six commands follow the accelerometer.** The audit blamed either of two sensors and notes for these six "only if the accelerometer is wrong". Our correction mends the magnetometer, so "same" is the right answer. With the accelerometer blamed all six change here too. [compare.py](compare.py) now reads that note. We changed it after seeing the seven.

## What the first run got wrong

| Command | What happened | Now |
| --- | --- | --- |
| `expected_turn_check.py` | It checks the size of its inputs, and a file saved again has another size | The runner answers with the published size |
| `injected_response_check.py` | It writes into a folder with a random name | The random part is cut before comparing |
| `shallow-search/fetch.py` | It prints a set, and the order of a set changes from run to run | The order is fixed |
| `coda_1189.py --summary` | It reads the output of a step that ran out of time | It counts as too slow, not as stopped |
| Four `turns_…_check.py` | They read a file without scipy and check the type of each number. Our files saved again had another type for the sampling rate | [corrected.py](corrected.py) keeps the types |

The comparison with the audits showed two more. A program that stopped with a long error message could be listed as "not read" instead of "error". And a page that names its data folder only as `S06` was not understood, so 47 commands of eight pages had not been started properly. [test_rerun.py](../../tools/test_rerun.py) holds a case for each of the six faults of the runner, and for each way in which a program was left out. It fails on the old versions.

## Reach

| | Sensor faults | Compass |
| --- | ---: | ---: |
| Commands here | 1,825 | 1,825 |
| Tested in full | 624 | 551 |
| Tested in part, see below | 21 | 13 |
| – of these 645 and 564 not tested in the audit, or not in its table | 181 | 329 |
| – of the new ones, output changes | 38 | 42 |
| Tested in the audit, not here | 58 | 70 |

- **Most of the new compass commands print the same,** because that audit chose programs that read the compass. Ten of the 329 are commands of `right-handed` that it tested under another spelling of the path.
- **What the audits tested and we did not.** Faults: 57 ended as errors or were too slow, one is spelled otherwise. Compass: 38 ended as errors or were too slow, 32 are not in our table: 10 belong to programs without a command in a page (`moved-first`, `individual-check` and others, run there from a script or by hand), the other 22 are spelled otherwise or filled in by hand. **The compass audit saw changed output in 27 of those 32.** So a command that is missing from our tables is not one that stays the same.
- **Tested in part:** 21 commands for the faults and 13 for the compass name the folder `S06_NEW`, which each reader has to make. They ran without it. Their answer holds only for what they read from the published folder. The column `note` says "partly tested". Seven more stop for want of it.
- **Not tested here:** 963 commands stop on the published files as well: 463 for a missing library (mostly `xlrd` and `soundfile`), 397 for a missing file or a download, 103 for other reasons, mostly an argument that the page does not give in full. About 20 commands took longer than the limit. We hold 24 of the 27 depth records and no recordings of sound. Many of these programs only share a helper with one that reads S06.
- **No command in a page:** 229 programs that belong to the depth records. The runner now prints their names.

## What this does not show

- **Two parts are the same code here and in the audits:** finding the commands in the pages, and comparing the outputs. An error there would not show.
- An answer is "the output changes". No verdict was judged here.
- The limit was 120 seconds, 300 for the programs that the audits had tested and we had left out. Eight blocks that had run out of time or hit a fault were repeated with 400, those eight pages with 240.

- **Near to it:** [#2622](https://github.com/DenisSergeevitch/whales2human/pull/2622) by @storozhukkk (open) runs a few chosen commands with the audits' own readers and checks the printed decision. Neither tool contains the other.

## Repeat it

`$NEW` is a checkout of this pull request, `$MAIN` one of today's main. Start from the root of a checkout of `4ba6d7d26`. `$FIX/faults` holds the files under `S06/`, as `$D` does.

```sh
E="$NEW/experiments/shared-rerun"
python3 "$E/corrected.py" "$D/S06" "$FIX"             # writes faults, compass and nothing
python3 "$NEW/tools/rerun.py" run "$WORK" "$D" faults="$FIX/faults" compass="$FIX/compass" nothing="$FIX/nothing" --reads 'prh|S06'      # about three hours
python3 "$NEW/tools/rerun.py" table "$WORK" faults faults.csv
python3 "$E/compare.py" faults.csv "$MAIN/experiments/fault-audit/commands.csv"        # compass.csv with compass-audit/commands.csv
```

The two audits' tables are those of main at `bc7f460bc`. Ours: [faults.csv](faults.csv), [compass.csv](compass.csv), [nothing.csv](nothing.csv). Python 3.12.16, numpy 2.2.6, scipy 1.18.1, macOS. Data: [S06](../../SOURCES.md#s06-depth-and-posture) and the other inputs that the commands name, nothing new.
