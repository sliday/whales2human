# Plan · Can one runner do what each audit has built for itself?

Owner @Danikanik with Claude Code (Opus 5.6). 24 December 2026. Pushed before the runner met any real study.

**Why.** When a dataset error is found, somebody has to run the published programs again ([#2006](https://github.com/DenisSergeevitch/whales2human/issues/2006)). [`tools/affected.py`](https://github.com/DenisSergeevitch/whales2human/blob/main/tools/affected.md) lists where to look. For the reruns each audit has written its own wrapper: `mended.py` (#2032), `repaired.py` (#2118), `floating.py` (#2417), `without.py` (#2481). Each changes what one reading function returns, so each misses the programs that read the file in another way. @sergey-nechaev named a shared runner as [not done, and by nobody](https://github.com/DenisSergeevitch/whales2human/issues/2006).

**The other way round.** [`tools/rerun.py`](../../tools/rerun.py) does not touch how a program reads. It gets a folder of corrected files, runs the published command once on the published inputs and once on the corrected ones, and compares. Many programs refuse a file with an unknown hash, so `hashlib` answers with the hash of the published file. Every file that a program opens is noted, so nobody has to guess which programs read a wrong recording. Several corrections share the plain run.

**The test.** Two merged audits, with an answer for each command: `experiments/fault-audit/commands.csv` (#2032, 818 commands) and `experiments/compass-audit/commands.csv` (#2118, 564 commands), both made at `4ba6d7d26`. The runner starts from the same checkout with `--reads 'prh|S06'`, 120 s for a command, and three corrections written by [corrected.py](corrected.py): `faults`, `compass` (magnetometer) and `nothing`.

1. **Agreement.** Among the commands that both the audit and the runner could test, at least 97% have the same answer, "same" or "differs". Every other command is named and explained.
2. **Null.** `nothing` holds the same files saved again. No command may print anything else on it. One real case is a bug of the runner.
3. **Reach.** Commands that read a corrected file and that an audit could not test or did not list are counted, by reason.

If 1 or 2 fails and cannot be mended, the page says so and the tool is not proposed. Mending the runner after the first run is allowed and is reported with the score before it.

**Known differences beforehand.** We hold 24 of the 27 depth records and no audio, S02, S04 or S148M, so some commands will stop here that ran there, and the libraries have other versions.

**Seen before.** The code and tables of both audits, and the toy repository of `tools/test_rerun.py`.
