# Recheck a study after a data correction

[Which studies should I open?](affected.md) is a read-only lookup. Once you have checked the code and the inputs, [recheck.py](recheck.py) compares individual commands. You can reuse a command table across different corrections. No discovery or ledger is updated by the tool.

@storozhukkk with OpenAI Codex · 24 December 2026 · [Request for a shared runner](https://github.com/DenisSergeevitch/whales2human/issues/2006#issuecomment-8028534284) · [Depth audit](../experiments/fault-audit/README.md) · [Compass audit](../experiments/compass-audit/README.md) · [S06 reader](s06.md)

## Start with a preview

Python 3.11+ from the repository root. Listing and the offline tests need only the standard library.

```sh
python3 -IB tools/test_recheck.py
python3 -IB tools/recheck.py experiments/fault-audit/commands.csv --match compass-repair/repair.py
python3 -IB tools/recheck.py experiments/compass-audit/commands.csv --match 0420
```

**Only `--run` starts studies. It executes the selected code with your permissions.** Follow the [review rules](../REVIEW.md#one-decision-at-a-time). Read the scripts, imports and arguments first. Use an isolated environment without network or credentials, a read-only checkout and inputs, and a writable temporary directory. Python `-I` and a fresh working directory do not enforce isolation. Skip commands that write outside `$O`. For example, fault row `0412` can overwrite a tracked model beside the script. Inspect reports before sharing them. Error messages and diffs can contain private data.

## Three-file pilot

This tests the tool on a deliberately small subset. Each file contributes a separate diagnostic. No inference about animals or independent encounters follows. Use exactly these three original files in `"$D/S06"`, outside the repository. [S06](../SOURCES.md#s06-depth-and-posture) is by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [manifest](../experiments/inputs.sha256) covers all three. Tested with Python 3.11.1, NumPy 2.2.6 and SciPy 1.15.3.

```sh
python3 -IB - "$D" <<'PY'
from pathlib import Path
from runpy import run_path
import sys
verify = run_path("experiments/check_inputs.py")["verify"]
for tag in ("sw14_106bprh10", "sw15_091aprh10", "sw16_134aprh13"):
    key = f"S06/{tag}.mat"
    verify(key, Path(sys.argv[1]) / key)
    print("OK", key)
PY
```

The [check command](../experiments/compass-repair/repair.py) chooses signs for each tag independently. It examines the data it receives and never applies a repair itself in `check` mode. Use the winning signs as a narrow, visible decision for this example. This is a diagnostic selected after looking at the outputs.

```sh
table=experiments/fault-audit/commands.csv
python3 -IB tools/recheck.py "$table" --data "$D" --run 0131 --repair depth --diff \
  --verdict '^sw16_134a .* signs (\([^)]+\)):'
python3 -IB tools/recheck.py "$table" --data "$D" --run 0131 --repair compass-mag --diff \
  --verdict '^sw14_106b .* signs (\([^)]+\)):'
python3 -IB tools/recheck.py "$table" --data "$D" --run 0131 0034 --repair end --diff
python3 -IB tools/recheck.py tools/recheck.csv --data "$D" --run dip label --repair depth
python3 -IB tools/recheck.py tools/recheck.csv --data "$D" --run label --repair compass-mixed
```

| Command and correction | Expected result |
| --- | --- |
| `0131` depth | `differs`, verdict `same`. On sw16_134a the runner-up spread goes from 35.4° to 35.5°. The signs stay (1, 1, 1). |
| `0131` compass-mag | `differs`, verdict `changed`. On sw14_106b the signs go from (−1, 1, 1) to (1, 1, 1), as expected when the first sign has already been turned. This does not settle which sensor was wrong. |
| `0131` and `0034` end | `differs` on the full-file check for this subset (all three rows), `same` for the label at second 9000 on sw15_091a. Both have `end reported`. |
| `dip` depth | `same`, repair applied. The [S06 control](../theories/current/northeast-dip.md) still prints 436 complete, 218 valid, 860 checks. |
| `label` depth and compass-mixed separately | `same`, repair applied both times. [Method A](../experiments/behaviour-labels/README.md) prints `surface unlabelled 1.3 m` at second 9000 on sw14_106b. |

Two negative controls for the runner. **Both commands below should exit 1.**

```sh
python3 -IB tools/recheck.py "$table" --data "$D" --repair depth --run 0034 0168 0420 0012
python3 -IB tools/recheck.py experiments/compass-audit/commands.csv --data "$D" --repair compass-mixed --run 0034 0420
```

- `0034` has no depth fault and no compass repair. `0168` runs a self-test without reading depth. Neither counts as an unchanged comparison. `0012` needs `0011`.
- Both versions of `0420` supply a path as the first argument. The depth table names a missing path on this layout. The compass table reaches a `KeyError`. [The study](../experiments/northeast-dip/run.py) looks up a checksum by **bare filename**, then reads the second argument. The `dip` row of [recheck.csv](recheck.csv) follows the [published command](../experiments/README.md#t-1903--does-a-tenth-of-a-second-still-matter-to-dip-on-other-tags). The archived tables stay intact.

## Reuse with another correction

1. Start with a reviewed CSV. It needs `program` and `arguments`. Keep `id` if present, including leading zeros. Otherwise IDs count data rows from 1. `page` links the result. A nonempty `first` defers the row for manual replay. Review prerequisites even if the column is absent. A program must be under `experiments/`. Arguments are split as shell words without running a shell. `$D` names the input root, `$O` an empty output folder. Pipelines, redirects and dependent steps need separate review.
2. Use one of the modes below or supply a second verified tree with the same layout. For example, `python3 -IB tools/recheck.py "$table" --data "$D" --against "$CORRECTED" --run 0131`. Verify that the study reads the changed data, that both trees contain the required files and that its checksum policy permits this comparison. The tool never edits checksums or infers coverage from a directory name.
3. Read one JSON object per ID. Each command runs twice on each side in fresh processes, with temporary home, working and output directories. Compare UTF-8 stdout (normalize CRLF and root paths) and the names and SHA-256 of files under `$O`. Stderr supplies repair messages and errors. Use `--diff` for up to 40 lines of stdout changes. `same` and `differs` describe stable output only. Exit 0 means listing or complete comparisons, 1 includes incomplete rows, 2 means invalid invocation.
4. `verdict` defaults to `unknown`. Supply a reviewed `--verdict` regular expression with one group to compare exactly one nonempty capture per side, as literal text. Missing or ambiguous matches stay unknown. Only a reviewer can link this to a published decision and assess the evidence. A numeric difference alone settles nothing.

| Mode | Reader and evidence |
| --- | --- |
| `depth` | [#2032](../experiments/fault-audit/mended.py) bridges faults in `p`. A 1 in its log confirms a changed array, including in-memory loads. |
| `compass-mag`, `compass-acc`, `compass-mixed` | [#2118](../experiments/compass-audit/repaired.py) reports a replacement on sw14_106b, sw14_114b or sw14_119b. Mixed uses the magnetometer on 119b and the accelerometer on the other two. Skip studies that already repair these fields. |
| `end` | [#2428](s06.md) with `S06_REPAIR=end` only. A reported cut identifies a tag with a known end. Check which samples the study actually uses. |

The trace is evidence from the reader. It cannot establish that a decision used the altered samples. Use single-process commands only. Workers or custom readers may bypass the patch. The timeout defaults to 300 seconds per pass and targets the main process on Windows. A timeout, failure, absent repair trace, missing input, empty result or disagreement between repeats needs review. Two matching repeats cannot rule out all randomness.
